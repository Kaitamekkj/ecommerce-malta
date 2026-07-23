from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.integrations.suppliers.base import SupplierProvider
from app.integrations.suppliers.fake import FakeSupplierProvider
from app.models.catalog import Product, ProductVariant, TipoProduto
from app.models.dropship import SupplierOrder, SupplierOrderStatus
from app.models.order import Order, OrderStatus
from app.models.stock import OrigemEstoque, StockItem
from app.services.stock_service import StockService

_STATUS_MAP = {
    "criado": SupplierOrderStatus.CRIADO,
    "confirmado": SupplierOrderStatus.CONFIRMADO,
    "enviado": SupplierOrderStatus.ENVIADO,
    "entregue": SupplierOrderStatus.ENTREGUE,
    "erro": SupplierOrderStatus.ERRO,
}


class DropshipService:
    def __init__(self, db: Session, provider: SupplierProvider | None = None):
        self.db = db
        self.provider = provider or FakeSupplierProvider()

    # ---------- pedido automático ao fornecedor ----------

    def processar_pedido(self, order: Order) -> list[SupplierOrder]:
        """Chamado quando um pedido é pago. Para cada fornecedor com itens
        dropship no pedido, cria automaticamente um pedido no fornecedor."""
        por_fornecedor: dict[int, list[dict]] = defaultdict(list)
        for item in order.itens:
            if item.variante_id is None:
                continue
            variante = self.db.get(ProductVariant, item.variante_id)
            if not variante:
                continue
            produto: Product = variante.produto
            if produto.tipo_produto != TipoProduto.DROPSHIPPING or produto.fornecedor_id is None:
                continue
            por_fornecedor[produto.fornecedor_id].append(
                {"sku": variante.sku, "quantidade": item.quantidade}
            )

        criados: list[SupplierOrder] = []
        for fornecedor_id, itens in por_fornecedor.items():
            resultado = self.provider.criar_pedido(itens=itens)
            supplier_order = SupplierOrder(
                pedido_id=order.id,
                fornecedor_id=fornecedor_id,
                external_id=resultado.external_id,
                status=_STATUS_MAP.get(resultado.status, SupplierOrderStatus.CRIADO),
                custo_centavos=resultado.custo_centavos,
            )
            self.db.add(supplier_order)
            criados.append(supplier_order)
        if criados:
            self.db.commit()
        return criados

    # ---------- sincronizações ----------

    def _variantes_dropship(self) -> list[ProductVariant]:
        return list(
            self.db.scalars(
                select(ProductVariant)
                .join(Product)
                .where(Product.tipo_produto == TipoProduto.DROPSHIPPING)
            )
        )

    def sincronizar_estoque(self) -> int:
        """Puxa o estoque do fornecedor e ajusta o StockItem dropship (inventário)."""
        stock = StockService(self.db)
        atualizados = 0
        for variante in self._variantes_dropship():
            qtd = self.provider.consultar_estoque(variante.sku)
            item = self.db.scalar(
                select(StockItem).where(
                    StockItem.variante_id == variante.id,
                    StockItem.origem == OrigemEstoque.DROPSHIPPING,
                )
            )
            if item is None:
                produto = variante.produto
                item = stock.create_item(
                    variante.id, OrigemEstoque.DROPSHIPPING, produto.fornecedor_id, 0
                )
            if item.quantidade != qtd:
                stock.ajuste(item.id, qtd, "Sincronização com fornecedor", None)
                atualizados += 1
        return atualizados

    def sincronizar_precos(self) -> int:
        atualizados = 0
        for variante in self._variantes_dropship():
            preco = self.provider.consultar_preco(variante.sku)
            if variante.preco_centavos != preco:
                variante.preco_centavos = preco
                atualizados += 1
        if atualizados:
            self.db.commit()
        return atualizados

    def sincronizar_rastreio(self) -> int:
        """Consulta rastreio dos pedidos ao fornecedor pendentes e propaga
        o código de rastreio ao pedido do cliente quando enviado."""
        pendentes = self.db.scalars(
            select(SupplierOrder).where(
                SupplierOrder.status.in_(
                    [SupplierOrderStatus.CRIADO, SupplierOrderStatus.CONFIRMADO, SupplierOrderStatus.ENVIADO]
                )
            )
        ).all()
        atualizados = 0
        for so in pendentes:
            info = self.provider.consultar_rastreio(so.external_id)
            novo_status = _STATUS_MAP.get(info.status, so.status)
            mudou = so.status != novo_status or (info.codigo_rastreio and so.codigo_rastreio != info.codigo_rastreio)
            so.status = novo_status
            if info.codigo_rastreio:
                so.codigo_rastreio = info.codigo_rastreio
                # propaga ao pedido do cliente se ainda não tem rastreio
                pedido = self.db.get(Order, so.pedido_id)
                if pedido and not pedido.codigo_rastreio:
                    pedido.codigo_rastreio = info.codigo_rastreio
                    pedido.transportadora = "Dropshipping"
            if mudou:
                atualizados += 1
        self.db.commit()
        return atualizados

    def listar_pedidos_fornecedor(self) -> list[SupplierOrder]:
        return list(
            self.db.scalars(
                select(SupplierOrder)
                .options(selectinload(SupplierOrder.fornecedor))
                .order_by(SupplierOrder.created_at.desc(), SupplierOrder.id.desc())
            )
        )
