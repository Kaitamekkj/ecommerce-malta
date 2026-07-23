import enum
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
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


class Address(Base):
    __tablename__ = "enderecos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), index=True)
    apelido: Mapped[str] = mapped_column(String(40))  # ex.: "Casa", "Trabalho"
    cep: Mapped[str] = mapped_column(String(8))
    logradouro: Mapped[str] = mapped_column(String(160))
    numero: Mapped[str] = mapped_column(String(20))
    complemento: Mapped[str | None] = mapped_column(String(80), default=None)
    bairro: Mapped[str] = mapped_column(String(80))
    cidade: Mapped[str] = mapped_column(String(80))
    uf: Mapped[str] = mapped_column(String(2))
    padrao: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class Favorite(Base):
    __tablename__ = "favoritos"
    __table_args__ = (UniqueConstraint("user_id", "produto_id", name="uq_favorito_user_produto"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), index=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    produto = relationship("Product")


class TipoCupom(str, enum.Enum):
    # percentual: valor em basis points (1000 = 10%); fixo: valor em centavos
    PERCENTUAL = "percentual"
    FIXO = "fixo"


class Coupon(Base):
    __tablename__ = "cupons"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    tipo: Mapped[TipoCupom] = mapped_column(
        Enum(TipoCupom, values_callable=lambda e: [m.value for m in e])
    )
    valor: Mapped[int] = mapped_column(BigInteger)
    validade_inicio: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    validade_fim: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    valor_minimo_centavos: Mapped[int | None] = mapped_column(BigInteger, default=None)
    uso_maximo: Mapped[int | None] = mapped_column(Integer, default=None)
    usos: Mapped[int] = mapped_column(Integer, default=0)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    def vigente(self, agora: datetime | None = None) -> bool:
        agora = agora or _utcnow()
        inicio = self._aware(self.validade_inicio)
        fim = self._aware(self.validade_fim)
        if not self.ativo:
            return False
        if inicio and agora < inicio:
            return False
        if fim and agora > fim:
            return False
        if self.uso_maximo is not None and self.usos >= self.uso_maximo:
            return False
        return True

    @staticmethod
    def _aware(dt: datetime | None) -> datetime | None:
        if dt is not None and dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt


class CashbackEntry(Base):
    """Ledger de cashback: valor assinado em centavos (positivo credita, negativo debita)."""

    __tablename__ = "cashback_lancamentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), index=True)
    valor_centavos: Mapped[int] = mapped_column(BigInteger)
    descricao: Mapped[str] = mapped_column(String(160))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
