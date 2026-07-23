from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import ProductVariant
from app.models.stock import (
    OrigemEstoque,
    StockItem,
    StockMovement,
    TipoMovimento,
)


class StockError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


# origens em ordem de prioridade de consumo: físico antes de dropship
_PRIORIDADE = [OrigemEstoque.FISICO, OrigemEstoque.DROPSHIPPING]


class StockService:
    def __init__(self, db: Session):
        self.db = db

    # ---------- itens ----------

    def create_item(
        self,
        variante_id: int,
        origem: OrigemEstoque,
        fornecedor_id: int | None,
        estoque_minimo: int,
    ) -> StockItem:
        if not self.db.get(ProductVariant, variante_id):
            raise StockError("Variante não encontrada", status_code=404)
        if origem == OrigemEstoque.DROPSHIPPING and fornecedor_id is None:
            raise StockError("Estoque dropshipping exige fornecedor")
        if origem == OrigemEstoque.FISICO:
            fornecedor_id = None
        existing = self.db.scalar(
            select(StockItem).where(
                StockItem.variante_id == variante_id,
                StockItem.origem == origem,
                StockItem.fornecedor_id == fornecedor_id,
            )
        )
        if existing:
            raise StockError("Já existe estoque para esta variante/origem", status_code=409)
        item = StockItem(
            variante_id=variante_id,
            origem=origem,
            fornecedor_id=fornecedor_id,
            estoque_minimo=estoque_minimo,
        )
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def get_item(self, item_id: int) -> StockItem:
        item = self.db.get(StockItem, item_id)
        if not item:
            raise StockError("Item de estoque não encontrado", status_code=404)
        return item

    def list_by_variant(self, variante_id: int) -> list[StockItem]:
        return list(
            self.db.scalars(
                select(StockItem).where(StockItem.variante_id == variante_id).order_by(StockItem.id)
            )
        )

    def set_minimum(self, item_id: int, estoque_minimo: int) -> StockItem:
        item = self.get_item(item_id)
        item.estoque_minimo = estoque_minimo
        self.db.commit()
        self.db.refresh(item)
        return item

    def low_stock(self) -> list[StockItem]:
        items = self.db.scalars(select(StockItem)).all()
        return [i for i in items if i.abaixo_do_minimo]

    def history(self, item_id: int) -> list[StockMovement]:
        self.get_item(item_id)
        return list(
            self.db.scalars(
                select(StockMovement)
                .where(StockMovement.item_id == item_id)
                .order_by(StockMovement.id.desc())
            )
        )

    # ---------- movimentações ----------

    def entrada(self, item_id: int, quantidade: int, motivo: str | None, autor_id: int | None):
        item = self.get_item(item_id)
        item.quantidade += quantidade
        return self._record(item, TipoMovimento.ENTRADA, quantidade, item.quantidade, motivo, autor_id)

    def saida(self, item_id: int, quantidade: int, motivo: str | None, autor_id: int | None):
        item = self.get_item(item_id)
        if item.disponivel < quantidade:
            raise StockError("Quantidade disponível insuficiente")
        item.quantidade -= quantidade
        return self._record(item, TipoMovimento.SAIDA, -quantidade, item.quantidade, motivo, autor_id)

    def ajuste(self, item_id: int, quantidade_absoluta: int, motivo: str | None, autor_id: int | None):
        """Inventário: define a quantidade absoluta em mãos."""
        item = self.get_item(item_id)
        if quantidade_absoluta < item.reservado:
            raise StockError("Quantidade do inventário é menor que o reservado")
        delta = quantidade_absoluta - item.quantidade
        item.quantidade = quantidade_absoluta
        return self._record(item, TipoMovimento.AJUSTE, delta, item.quantidade, motivo, autor_id)

    def reservar(self, item_id: int, quantidade: int, motivo: str | None, autor_id: int | None):
        item = self.get_item(item_id)
        if item.disponivel < quantidade:
            raise StockError("Quantidade disponível insuficiente para reserva")
        item.reservado += quantidade
        return self._record(item, TipoMovimento.RESERVA, quantidade, item.reservado, motivo, autor_id)

    def liberar(self, item_id: int, quantidade: int, motivo: str | None, autor_id: int | None):
        item = self.get_item(item_id)
        if item.reservado < quantidade:
            raise StockError("Quantidade reservada insuficiente para liberar")
        item.reservado -= quantidade
        return self._record(item, TipoMovimento.LIBERACAO, -quantidade, item.reservado, motivo, autor_id)

    # ---------- disponibilidade multi-origem ----------

    def disponibilidade(self, variante_id: int) -> tuple[int, dict[str, int]]:
        itens = self.list_by_variant(variante_id)
        por_origem: dict[str, int] = {}
        for item in itens:
            por_origem[item.origem.value] = por_origem.get(item.origem.value, 0) + item.disponivel
        total = sum(por_origem.values())
        return total, por_origem

    def variant_disponivel(self, variante_id: int) -> int:
        total, _ = self.disponibilidade(variante_id)
        return total

    # ---------- operações por variante (usadas no checkout) ----------
    # distribuem a quantidade entre as origens, físico antes de dropship

    def _itens_por_prioridade(self, variante_id: int) -> list[StockItem]:
        itens = self.list_by_variant(variante_id)
        ordem = {o: i for i, o in enumerate(_PRIORIDADE)}
        return sorted(itens, key=lambda it: ordem.get(it.origem, len(_PRIORIDADE)))

    def reservar_variante(self, variante_id: int, quantidade: int, autor_id: int | None) -> None:
        itens = self._itens_por_prioridade(variante_id)
        if sum(i.disponivel for i in itens) < quantidade:
            raise StockError("Estoque insuficiente para reservar")
        restante = quantidade
        for item in itens:
            if restante <= 0:
                break
            usar = min(item.disponivel, restante)
            if usar > 0:
                self.reservar(item.id, usar, "Reserva de pedido", autor_id)
                restante -= usar

    def liberar_variante(self, variante_id: int, quantidade: int, autor_id: int | None) -> None:
        restante = quantidade
        for item in self._itens_por_prioridade(variante_id):
            if restante <= 0:
                break
            usar = min(item.reservado, restante)
            if usar > 0:
                self.liberar(item.id, usar, "Liberação de reserva", autor_id)
                restante -= usar

    def restaurar_variante(self, variante_id: int, quantidade: int, autor_id: int | None) -> None:
        """Devolve quantidade ao estoque (cancelamento/devolução), na origem física."""
        itens = self._itens_por_prioridade(variante_id)
        if not itens:
            return
        alvo = itens[0]  # físico primeiro
        alvo.quantidade += quantidade
        self._record(
            alvo, TipoMovimento.ENTRADA, quantidade, alvo.quantidade, "Estorno de pedido", autor_id
        )

    def consumir_variante(self, variante_id: int, quantidade: int, autor_id: int | None) -> None:
        """Baixa definitiva do que estava reservado: reduz reservado e quantidade juntos."""
        restante = quantidade
        for item in self._itens_por_prioridade(variante_id):
            if restante <= 0:
                break
            usar = min(item.reservado, restante)
            if usar > 0:
                item.reservado -= usar
                item.quantidade -= usar
                self._record(
                    item, TipoMovimento.SAIDA, -usar, item.quantidade, "Baixa por pagamento", autor_id
                )
                restante -= usar

    def _record(self, item, tipo, quantidade, resultante, motivo, autor_id) -> StockMovement:
        mov = StockMovement(
            item_id=item.id,
            tipo=tipo,
            quantidade=quantidade,
            quantidade_resultante=resultante,
            motivo=motivo,
            autor_id=autor_id,
        )
        self.db.add(mov)
        self.db.commit()
        self.db.refresh(mov)
        return mov
