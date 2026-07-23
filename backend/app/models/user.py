import enum
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class UserTipo(str, enum.Enum):
    ADMIN = "admin"
    CLIENTE = "cliente"
    FUNCIONARIO = "funcionario"


class User(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    telefone: Mapped[str | None] = mapped_column(String(20), default=None)
    tipo: Mapped[UserTipo] = mapped_column(
        Enum(UserTipo, values_callable=lambda e: [m.value for m in e]),
        default=UserTipo.CLIENTE,
    )
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
