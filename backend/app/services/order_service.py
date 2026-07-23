from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.cart import Cart, CartItem
from app.models.customer import Address, Coupon
from app.models.order import (
    MetodoPagamento,
    Order,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentStatus,
)
from app.models.user import User
from app.services.cart_service import CartService, _variant_label
from app.services.customer_service import CustomerService
from app.services.payment_service import PaymentService
from app.services.stock_service import StockService

# cashback creditado ao cliente sobre o subtotal quando o pedido é pago (2%)
CASHBACK_BASIS_POINTS = 200


class OrderError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.stock = StockService(db)
        self.payments = PaymentService(db)

    # ---------- checkout ----------

    def checkout(
        self, user: User, endereco_id: int, metodo: MetodoPagamento, cartao: dict | None
    ) -> Order:
        cart = CartService(self.db).get_or_create(user)
        if not cart.itens:
            raise OrderError("Carrinho vazio")

        endereco = self.db.get(Address, endereco_id)
        if not endereco or endereco.user_id != user.id:
            raise OrderError("Endereço inválido", status_code=404)

        resumo = CartService(self.db).build_summary(cart)
        if resumo.tem_indisponivel:
            raise OrderError("Há itens sem estoque suficiente no carrinho", status_code=409)

        # reserva o estoque de cada item antes de criar o pedido
        for item in cart.itens:
            self.stock.reservar_variante(item.variante_id, item.quantidade, user.id)

        order = Order(
            user_id=user.id,
            status=OrderStatus.AGUARDANDO_PAGAMENTO,
            metodo_pagamento=metodo,
            subtotal_centavos=resumo.subtotal_centavos,
            desconto_centavos=resumo.desconto_centavos,
            frete_centavos=resumo.frete_centavos,
            total_centavos=resumo.total_centavos,
            cupom_codigo=resumo.cupom.codigo if resumo.cupom else None,
            endereco_cep=endereco.cep,
            endereco_logradouro=endereco.logradouro,
            endereco_numero=endereco.numero,
            endereco_complemento=endereco.complemento,
            endereco_bairro=endereco.bairro,
            endereco_cidade=endereco.cidade,
            endereco_uf=endereco.uf,
        )
        self.db.add(order)
        self.db.flush()

        for item in cart.itens:
            variante = item.variante
            preco = variante.preco_vigente_centavos
            self.db.add(
                OrderItem(
                    pedido_id=order.id,
                    variante_id=variante.id,
                    produto_nome=variante.produto.nome,
                    variante_label=_variant_label(variante),
                    sku=variante.sku,
                    preco_unitario_centavos=preco,
                    quantidade=item.quantidade,
                    subtotal_centavos=preco * item.quantidade,
                )
            )

        self.db.commit()
        self.db.refresh(order)

        # cria a cobrança no PSP
        payment = self.payments.criar_cobranca(order, metodo, cartao)

        # cartão resolve na hora — reage já
        if payment.status == PaymentStatus.APROVADO:
            self.confirmar_pagamento(order.id)
        elif payment.status == PaymentStatus.RECUSADO:
            self.falhar_pagamento(order.id)

        # esvazia o carrinho (pedido criado)
        CartService(self.db).clear(user)
        return self.get_full(order.id)

    # ---------- reações a pagamento ----------

    def confirmar_pagamento(self, order_id: int) -> Order:
        order = self.get_full(order_id)
        if order.status == OrderStatus.PAGO:
            return order
        # baixa definitiva do estoque reservado
        for item in order.itens:
            if item.variante_id is not None:
                self.stock.consumir_variante(item.variante_id, item.quantidade, order.user_id)
        # conta o uso do cupom
        if order.cupom_codigo:
            coupon = self.db.scalar(select(Coupon).where(Coupon.codigo == order.cupom_codigo))
            if coupon:
                coupon.usos += 1
        # cashback ao cliente
        cashback = order.subtotal_centavos * CASHBACK_BASIS_POINTS // 10000
        if cashback > 0:
            CustomerService(self.db).add_cashback(
                order.user_id, cashback, f"Cashback do pedido #{order.id}"
            )
        order.status = OrderStatus.PAGO
        order.pago_em = datetime.now(timezone.utc)
        self.db.commit()
        return self.get_full(order_id)

    def falhar_pagamento(self, order_id: int) -> Order:
        order = self.get_full(order_id)
        if order.status in (OrderStatus.PAGO, OrderStatus.CANCELADO):
            return order
        # libera as reservas
        for item in order.itens:
            if item.variante_id is not None:
                self.stock.liberar_variante(item.variante_id, item.quantidade, order.user_id)
        order.status = OrderStatus.PAGAMENTO_RECUSADO
        self.db.commit()
        return self.get_full(order_id)

    # ---------- consultas ----------

    def get_full(self, order_id: int) -> Order:
        order = self.db.scalar(
            select(Order)
            .options(selectinload(Order.itens), selectinload(Order.pagamento))
            .where(Order.id == order_id)
        )
        if not order:
            raise OrderError("Pedido não encontrado", status_code=404)
        return order

    def get_for_user(self, user: User, order_id: int) -> Order:
        order = self.get_full(order_id)
        if order.user_id != user.id and user.tipo.value not in ("admin", "funcionario"):
            raise OrderError("Pedido não encontrado", status_code=404)
        return order

    def list_for_user(self, user: User) -> list[Order]:
        return list(
            self.db.scalars(
                select(Order)
                .options(selectinload(Order.itens), selectinload(Order.pagamento))
                .where(Order.user_id == user.id)
                .order_by(Order.created_at.desc(), Order.id.desc())
            )
        )
