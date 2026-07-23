import enum
from datetime import datetime, timezone

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SupplierOrderStatus(str, enum.Enum):
    CRIADO = "criado"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGUE = "entregue"
    ERRO = "erro"


class SupplierOrder(Base):
    """Pedido feito automaticamente a um fornecedor dropship para atender um
    pedido do cliente. Um pedido do cliente pode gerar vários (um por fornecedor)."""

    __tablename__ = "pedidos_fornecedor"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id", ondelete="CASCADE"), index=True)
    fornecedor_id: Mapped[int] = mapped_column(
        ForeignKey("fornecedores.id", ondelete="SET NULL"), nullable=True
    )
    external_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    status: Mapped[SupplierOrderStatus] = mapped_column(
        Enum(SupplierOrderStatus, values_callable=lambda e: [m.value for m in e]),
        default=SupplierOrderStatus.CRIADO,
    )
    codigo_rastreio: Mapped[str | None] = mapped_column(String(60), default=None)
    custo_centavos: Mapped[int] = mapped_column(BigInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    fornecedor = relationship("Supplier")
    pedido = relationship("Order")
