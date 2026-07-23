import enum
from datetime import datetime, timezone

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OrderStatus(str, enum.Enum):
    AGUARDANDO_PAGAMENTO = "aguardando_pagamento"
    PAGO = "pago"
    EM_SEPARACAO = "em_separacao"
    ENVIADO = "enviado"
    ENTREGUE = "entregue"
    PAGAMENTO_RECUSADO = "pagamento_recusado"
    CANCELADO = "cancelado"
    DEVOLVIDO = "devolvido"


class MetodoPagamento(str, enum.Enum):
    PIX = "pix"
    CARTAO = "cartao"
    BOLETO = "boleto"


class Order(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="SET NULL"), index=True)
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, values_callable=lambda e: [m.value for m in e]),
        default=OrderStatus.AGUARDANDO_PAGAMENTO,
    )
    metodo_pagamento: Mapped[MetodoPagamento] = mapped_column(
        Enum(MetodoPagamento, values_callable=lambda e: [m.value for m in e])
    )

    subtotal_centavos: Mapped[int] = mapped_column(BigInteger)
    desconto_centavos: Mapped[int] = mapped_column(BigInteger, default=0)
    frete_centavos: Mapped[int] = mapped_column(BigInteger, default=0)
    total_centavos: Mapped[int] = mapped_column(BigInteger)
    cupom_codigo: Mapped[str | None] = mapped_column(String(30), default=None)

    # snapshot do endereço de entrega
    endereco_cep: Mapped[str] = mapped_column(String(8))
    endereco_logradouro: Mapped[str] = mapped_column(String(160))
    endereco_numero: Mapped[str] = mapped_column(String(20))
    endereco_complemento: Mapped[str | None] = mapped_column(String(80), default=None)
    endereco_bairro: Mapped[str] = mapped_column(String(80))
    endereco_cidade: Mapped[str] = mapped_column(String(80))
    endereco_uf: Mapped[str] = mapped_column(String(2))

    codigo_rastreio: Mapped[str | None] = mapped_column(String(60), default=None)
    transportadora: Mapped[str | None] = mapped_column(String(60), default=None)
    observacao: Mapped[str | None] = mapped_column(Text, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )
    pago_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    itens: Mapped[list["OrderItem"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", order_by="OrderItem.id"
    )
    pagamento: Mapped["Payment"] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", uselist=False
    )
    eventos: Mapped[list["OrderEvent"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", order_by="OrderEvent.id"
    )


class OrderItem(Base):
    __tablename__ = "pedido_itens"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id", ondelete="CASCADE"), index=True)
    variante_id: Mapped[int | None] = mapped_column(
        ForeignKey("produto_variantes.id", ondelete="SET NULL"), default=None
    )
    # snapshot no momento da compra
    produto_nome: Mapped[str] = mapped_column(String(160))
    variante_label: Mapped[str] = mapped_column(String(120))
    sku: Mapped[str] = mapped_column(String(60))
    preco_unitario_centavos: Mapped[int] = mapped_column(BigInteger)
    quantidade: Mapped[int] = mapped_column(Integer)
    subtotal_centavos: Mapped[int] = mapped_column(BigInteger)

    pedido: Mapped[Order] = relationship(back_populates="itens")


class OrderEvent(Base):
    """Linha do tempo do pedido: um registro por mudança de status."""

    __tablename__ = "pedido_eventos"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id", ondelete="CASCADE"), index=True)
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, values_callable=lambda e: [m.value for m in e])
    )
    nota: Mapped[str | None] = mapped_column(String(200), default=None)
    autor_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL"), default=None
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    pedido: Mapped[Order] = relationship(back_populates="eventos")


class PaymentStatus(str, enum.Enum):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    RECUSADO = "recusado"
    EXPIRADO = "expirado"
    ESTORNADO = "estornado"


class Payment(Base):
    __tablename__ = "pagamentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedidos.id", ondelete="CASCADE"), unique=True, index=True
    )
    metodo: Mapped[MetodoPagamento] = mapped_column(
        Enum(MetodoPagamento, values_callable=lambda e: [m.value for m in e])
    )
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, values_callable=lambda e: [m.value for m in e]),
        default=PaymentStatus.PENDENTE,
    )
    valor_centavos: Mapped[int] = mapped_column(BigInteger)
    external_ref: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    # dados específicos do método (fake)
    pix_copia_cola: Mapped[str | None] = mapped_column(String(400), default=None)
    boleto_linha_digitavel: Mapped[str | None] = mapped_column(String(60), default=None)
    expira_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )
    pago_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    pedido: Mapped[Order] = relationship(back_populates="pagamento")
