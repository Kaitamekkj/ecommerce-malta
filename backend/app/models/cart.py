from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Cart(Base):
    __tablename__ = "carrinhos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), unique=True, index=True
    )
    cupom_id: Mapped[int | None] = mapped_column(
        ForeignKey("cupons.id", ondelete="SET NULL"), default=None
    )
    cep_frete: Mapped[str | None] = mapped_column(String(8), default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    itens: Mapped[list["CartItem"]] = relationship(
        back_populates="carrinho", cascade="all, delete-orphan", order_by="CartItem.id"
    )
    cupom = relationship("Coupon")


class CartItem(Base):
    __tablename__ = "carrinho_itens"
    __table_args__ = (
        UniqueConstraint("carrinho_id", "variante_id", name="uq_carrinho_variante"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    carrinho_id: Mapped[int] = mapped_column(
        ForeignKey("carrinhos.id", ondelete="CASCADE"), index=True
    )
    variante_id: Mapped[int] = mapped_column(
        ForeignKey("produto_variantes.id", ondelete="CASCADE"), index=True
    )
    quantidade: Mapped[int] = mapped_column(Integer, default=1)

    carrinho: Mapped[Cart] = relationship(back_populates="itens")
    variante = relationship("ProductVariant")
