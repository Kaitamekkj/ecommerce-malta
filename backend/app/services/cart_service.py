from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.cart import Cart, CartItem
from app.models.catalog import Product, ProductVariant
from app.models.customer import Coupon, TipoCupom
from app.models.user import User
from app.schemas.cart import CartItemOut, CartOut, CouponSummary
from app.services.customer_service import CouponService
from app.services.shipping_service import ShippingService
from app.services.stock_service import StockService


class CartError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _variant_label(variante: ProductVariant) -> str:
    valores = list(variante.atributos.values()) if variante.atributos else []
    return " / ".join(valores) if valores else variante.sku


class CartService:
    def __init__(self, db: Session):
        self.db = db
        self.stock = StockService(db)
        self.shipping = ShippingService()

    # ---------- carrinho ----------

    def get_or_create(self, user: User) -> Cart:
        cart = self.db.scalar(
            select(Cart)
            .options(selectinload(Cart.itens).selectinload(CartItem.variante))
            .where(Cart.user_id == user.id)
        )
        if not cart:
            cart = Cart(user_id=user.id)
            self.db.add(cart)
            self.db.commit()
            self.db.refresh(cart)
        return cart

    def add_item(self, user: User, variante_id: int, quantidade: int) -> Cart:
        cart = self.get_or_create(user)
        variante = self.db.get(ProductVariant, variante_id)
        if not variante or not variante.ativo:
            raise CartError("Variante indisponível", status_code=404)

        item = next((i for i in cart.itens if i.variante_id == variante_id), None)
        nova_qtd = (item.quantidade if item else 0) + quantidade
        self._assert_stock(variante_id, nova_qtd)

        if item:
            item.quantidade = nova_qtd
        else:
            self.db.add(CartItem(carrinho_id=cart.id, variante_id=variante_id, quantidade=quantidade))
        self.db.commit()
        return self.get_or_create(user)

    def update_item(self, user: User, variante_id: int, quantidade: int) -> Cart:
        cart = self.get_or_create(user)
        item = next((i for i in cart.itens if i.variante_id == variante_id), None)
        if not item:
            raise CartError("Item não está no carrinho", status_code=404)
        self._assert_stock(variante_id, quantidade)
        item.quantidade = quantidade
        self.db.commit()
        return self.get_or_create(user)

    def remove_item(self, user: User, variante_id: int) -> Cart:
        cart = self.get_or_create(user)
        item = next((i for i in cart.itens if i.variante_id == variante_id), None)
        if item:
            self.db.delete(item)
            self.db.commit()
        return self.get_or_create(user)

    def clear(self, user: User) -> Cart:
        cart = self.get_or_create(user)
        for item in list(cart.itens):
            self.db.delete(item)
        cart.cupom_id = None
        self.db.commit()
        return self.get_or_create(user)

    # ---------- cupom ----------

    def apply_coupon(self, user: User, codigo: str) -> Cart:
        cart = self.get_or_create(user)
        coupon, motivo = CouponService(self.db).validate(codigo)
        if coupon is None or motivo is not None:
            raise CartError(motivo or "Cupom inválido")
        subtotal = self._subtotal(cart)
        if coupon.valor_minimo_centavos and subtotal < coupon.valor_minimo_centavos:
            raise CartError("Subtotal abaixo do mínimo para este cupom")
        cart.cupom_id = coupon.id
        self.db.commit()
        return self.get_or_create(user)

    def remove_coupon(self, user: User) -> Cart:
        cart = self.get_or_create(user)
        cart.cupom_id = None
        self.db.commit()
        return self.get_or_create(user)

    # ---------- frete ----------

    def set_shipping_cep(self, user: User, cep: str) -> Cart:
        cart = self.get_or_create(user)
        cart.cep_frete = cep
        self.db.commit()
        return self.get_or_create(user)

    # ---------- resumo ----------

    def build_summary(self, cart: Cart) -> CartOut:
        itens_out: list[CartItemOut] = []
        subtotal = 0
        tem_indisponivel = False

        for item in cart.itens:
            variante = item.variante
            produto: Product = variante.produto
            preco = variante.preco_vigente_centavos
            item_subtotal = preco * item.quantidade
            subtotal += item_subtotal
            disponivel = self.stock.variant_disponivel(variante.id)
            indisponivel = (not variante.ativo) or disponivel < item.quantidade
            if indisponivel:
                tem_indisponivel = True
            itens_out.append(
                CartItemOut(
                    variante_id=variante.id,
                    produto_slug=produto.slug,
                    produto_nome=produto.nome,
                    variante_label=_variant_label(variante),
                    sku=variante.sku,
                    imagem=produto.imagens[0].url if produto.imagens else None,
                    preco_unitario_centavos=preco,
                    quantidade=item.quantidade,
                    subtotal_centavos=item_subtotal,
                    disponivel=disponivel,
                    indisponivel=indisponivel,
                )
            )

        desconto = self._desconto(cart.cupom, subtotal)
        frete = self.shipping.calcular(subtotal, cart.cep_frete)
        total = max(subtotal - desconto, 0) + frete

        cupom_summary = None
        if cart.cupom:
            cupom_summary = CouponSummary(
                codigo=cart.cupom.codigo, tipo=cart.cupom.tipo, valor=cart.cupom.valor
            )

        return CartOut(
            itens=itens_out,
            cupom=cupom_summary,
            cep_frete=cart.cep_frete,
            subtotal_centavos=subtotal,
            desconto_centavos=desconto,
            frete_centavos=frete,
            total_centavos=total,
            total_itens=sum(i.quantidade for i in cart.itens),
            tem_indisponivel=tem_indisponivel,
        )

    # ---------- internos ----------

    def _assert_stock(self, variante_id: int, quantidade: int) -> None:
        disponivel = self.stock.variant_disponivel(variante_id)
        if disponivel < quantidade:
            raise CartError(
                f"Estoque insuficiente: {disponivel} disponível(is)", status_code=409
            )

    def _subtotal(self, cart: Cart) -> int:
        return sum(i.variante.preco_vigente_centavos * i.quantidade for i in cart.itens)

    @staticmethod
    def _desconto(cupom: Coupon | None, subtotal: int) -> int:
        if not cupom or subtotal <= 0:
            return 0
        if cupom.valor_minimo_centavos and subtotal < cupom.valor_minimo_centavos:
            return 0
        if cupom.tipo == TipoCupom.PERCENTUAL:
            return subtotal * cupom.valor // 10000
        return min(cupom.valor, subtotal)
