import enum
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OrigemEstoque(str, enum.Enum):
    FISICO = "fisico"
    DROPSHIPPING = "dropshipping"


class TipoMovimento(str, enum.Enum):
    ENTRADA = "entrada"
    SAIDA = "saida"
    AJUSTE = "ajuste"  # inventário: define quantidade absoluta
    RESERVA = "reserva"
    LIBERACAO = "liberacao"


class StockItem(Base):
    """Estoque de uma variante numa origem específica (físico ou um fornecedor dropship).

    Disponível = quantidade - reservado. A soma entre origens dá a disponibilidade
    total da variante; a prioridade físico > dropship é aplicada no StockService.
    """

    __tablename__ = "estoque_itens"
    __table_args__ = (
        UniqueConstraint(
            "variante_id", "origem", "fornecedor_id", name="uq_estoque_variante_origem_fornecedor"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    variante_id: Mapped[int] = mapped_column(
        ForeignKey("produto_variantes.id", ondelete="CASCADE"), index=True
    )
    origem: Mapped[OrigemEstoque] = mapped_column(
        Enum(OrigemEstoque, values_callable=lambda e: [m.value for m in e]),
        default=OrigemEstoque.FISICO,
    )
    fornecedor_id: Mapped[int | None] = mapped_column(
        ForeignKey("fornecedores.id", ondelete="SET NULL"), default=None
    )
    quantidade: Mapped[int] = mapped_column(Integer, default=0)
    reservado: Mapped[int] = mapped_column(Integer, default=0)
    estoque_minimo: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    variante = relationship("ProductVariant")
    fornecedor = relationship("Supplier")
    movimentos: Mapped[list["StockMovement"]] = relationship(
        back_populates="item", cascade="all, delete-orphan", order_by="StockMovement.id.desc()"
    )

    @property
    def disponivel(self) -> int:
        return self.quantidade - self.reservado

    @property
    def abaixo_do_minimo(self) -> bool:
        return self.disponivel <= self.estoque_minimo


class StockMovement(Base):
    """Histórico imutável de cada alteração de estoque."""

    __tablename__ = "estoque_movimentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(
        ForeignKey("estoque_itens.id", ondelete="CASCADE"), index=True
    )
    tipo: Mapped[TipoMovimento] = mapped_column(
        Enum(TipoMovimento, values_callable=lambda e: [m.value for m in e])
    )
    quantidade: Mapped[int] = mapped_column(Integer)  # variação assinada aplicada à quantidade/reserva
    quantidade_resultante: Mapped[int] = mapped_column(Integer)  # snapshot pós-movimento
    motivo: Mapped[str | None] = mapped_column(String(200), default=None)
    autor_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL"), default=None
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    item: Mapped[StockItem] = relationship(back_populates="movimentos")
