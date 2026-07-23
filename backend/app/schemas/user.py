from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models.user import UserTipo


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr
    telefone: str | None
    tipo: UserTipo
    ativo: bool
    created_at: datetime
