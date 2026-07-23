from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.cart import Cart, CartItem
from app.models.customer import Address, Coupon
from app.models.order import (
    MetodoPagamento,
    Order,
    OrderEvent,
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

        self._evento(order, OrderStatus.AGUARDANDO_PAGAMENTO, user.id, "Pedido criado")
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
        self._evento(order, OrderStatus.PAGO, None, "Pagamento confirmado")
        self.db.commit()
        # dropshipping: cria automaticamente o pedido ao fornecedor (M10)
        from app.services.dropship_service import DropshipService

        DropshipService(self.db).processar_pedido(self.get_full(order_id))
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
        self._evento(order, OrderStatus.PAGAMENTO_RECUSADO, None, "Pagamento recusado")
        self.db.commit()
        return self.get_full(order_id)

    # ---------- ciclo de vida (staff) ----------

    def separar(self, order_id: int, autor_id: int) -> Order:
        order = self._transicao(order_id, {OrderStatus.PAGO}, OrderStatus.EM_SEPARACAO, autor_id)
        return order

    def enviar(
        self, order_id: int, codigo_rastreio: str, transportadora: str | None, autor_id: int
    ) -> Order:
        order = self.get_full(order_id)
        self._exige_status(order, {OrderStatus.EM_SEPARACAO})
        order.codigo_rastreio = codigo_rastreio
        order.transportadora = transportadora
        order.status = OrderStatus.ENVIADO
        nota = f"Enviado — rastreio {codigo_rastreio}"
        self._evento(order, OrderStatus.ENVIADO, autor_id, nota)
        self.db.commit()
        return self.get_full(order_id)

    def entregar(self, order_id: int, autor_id: int) -> Order:
        return self._transicao(order_id, {OrderStatus.ENVIADO}, OrderStatus.ENTREGUE, autor_id)

    def cancelar(self, order_id: int, motivo: str | None, autor_id: int) -> Order:
        order = self.get_full(order_id)
        self._exige_status(order, {OrderStatus.PAGO, OrderStatus.EM_SEPARACAO})
        self._estornar(order, autor_id)
        order.status = OrderStatus.CANCELADO
        self._evento(order, OrderStatus.CANCELADO, autor_id, motivo or "Pedido cancelado")
        self.db.commit()
        return self.get_full(order_id)

    def devolver(self, order_id: int, motivo: str | None, autor_id: int) -> Order:
        order = self.get_full(order_id)
        self._exige_status(order, {OrderStatus.ENTREGUE})
        self._estornar(order, autor_id)
        order.status = OrderStatus.DEVOLVIDO
        self._evento(order, OrderStatus.DEVOLVIDO, autor_id, motivo or "Devolução/reembolso")
        self.db.commit()
        return self.get_full(order_id)

    def list_all(self) -> list[Order]:
        return list(
            self.db.scalars(
                select(Order)
                .options(
                    selectinload(Order.itens),
                    selectinload(Order.pagamento),
                    selectinload(Order.eventos),
                )
                .order_by(Order.created_at.desc(), Order.id.desc())
            )
        )

    # ---------- helpers de transição ----------

    def _transicao(
        self, order_id: int, permitidos: set, novo: OrderStatus, autor_id: int
    ) -> Order:
        order = self.get_full(order_id)
        self._exige_status(order, permitidos)
        order.status = novo
        self._evento(order, novo, autor_id)
        self.db.commit()
        return self.get_full(order_id)

    def _exige_status(self, order: Order, permitidos: set) -> None:
        if order.status not in permitidos:
            raise OrderError(
                f"Transição inválida a partir de '{order.status.value}'", status_code=409
            )

    def _estornar(self, order: Order, autor_id: int) -> None:
        """Reverte um pedido pago: devolve estoque, estorna pagamento e cashback."""
        for item in order.itens:
            if item.variante_id is not None:
                self.stock.restaurar_variante(item.variante_id, item.quantidade, autor_id)
        if order.pagamento:
            self.payments.estornar(order.pagamento)
        cashback = order.subtotal_centavos * CASHBACK_BASIS_POINTS // 10000
        if cashback > 0:
            CustomerService(self.db).estornar_cashback(
                order.user_id, cashback, f"Estorno do pedido #{order.id}"
            )

    def _evento(
        self, order: Order, status: OrderStatus, autor_id: int | None, nota: str | None = None
    ) -> None:
        self.db.add(OrderEvent(pedido_id=order.id, status=status, autor_id=autor_id, nota=nota))

    # ---------- consultas ----------

    def get_full(self, order_id: int) -> Order:
        order = self.db.scalar(
            select(Order)
            .options(
                selectinload(Order.itens),
                selectinload(Order.pagamento),
                selectinload(Order.eventos),
            )
            .where(Order.id == order_id)
        )
        if not order:
            raise OrderError("Pedido não encontrado", status_code=404)
        return order

    def cancelar_como_cliente(self, user: User, order_id: int, motivo: str | None) -> Order:
        order = self.get_for_user(user, order_id)
        return self.cancelar(order_id, motivo or "Cancelado pelo cliente", user.id)

    def get_for_user(self, user: User, order_id: int) -> Order:
        order = self.get_full(order_id)
        if order.user_id != user.id and user.tipo.value not in ("admin", "funcionario"):
            raise OrderError("Pedido não encontrado", status_code=404)
        return order

    def list_for_user(self, user: User) -> list[Order]:
        return list(
            self.db.scalars(
                select(Order)
                .options(
                    selectinload(Order.itens),
                    selectinload(Order.pagamento),
                    selectinload(Order.eventos),
                )
                .where(Order.user_id == user.id)
                .order_by(Order.created_at.desc(), Order.id.desc())
            )
        )
