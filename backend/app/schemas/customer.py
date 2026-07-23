from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.customer import TipoCupom
from app.schemas.catalog import ProductListItem


class AddressIn(BaseModel):
    apelido: str = Field(min_length=1, max_length=40)
    cep: str = Field(pattern=r"^\d{8}$")
    logradouro: str = Field(min_length=2, max_length=160)
    numero: str = Field(min_length=1, max_length=20)
    complemento: str | None = Field(default=None, max_length=80)
    bairro: str = Field(min_length=1, max_length=80)
    cidade: str = Field(min_length=1, max_length=80)
    uf: str = Field(pattern=r"^[A-Z]{2}$")
    padrao: bool = False


class AddressOut(AddressIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProfileUpdate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    telefone: str | None = Field(default=None, max_length=20)


class PasswordChange(BaseModel):
    senha_atual: str
    senha_nova: str = Field(min_length=8, max_length=72)


class FavoriteToggle(BaseModel):
    produto_id: int


class FavoriteOut(BaseModel):
    produto: ProductListItem
    created_at: datetime


class CouponIn(BaseModel):
    codigo: str = Field(min_length=3, max_length=30, pattern=r"^[A-Z0-9_-]+$")
    tipo: TipoCupom
    valor: int = Field(gt=0)
    validade_inicio: datetime | None = None
    validade_fim: datetime | None = None
    valor_minimo_centavos: int | None = Field(default=None, gt=0)
    uso_maximo: int | None = Field(default=None, gt=0)
    ativo: bool = True

    @model_validator(mode="after")
    def percentual_maximo(self):
        if self.tipo == TipoCupom.PERCENTUAL and self.valor > 10000:
            raise ValueError("percentual máximo é 10000 basis points (100%)")
        return self


class CouponOut(CouponIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usos: int


class CouponValidation(BaseModel):
    codigo: str
    valido: bool
    tipo: TipoCupom | None = None
    valor: int | None = None
    valor_minimo_centavos: int | None = None
    motivo: str | None = None


class CashbackEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    valor_centavos: int
    descricao: str
    created_at: datetime


class CashbackSummary(BaseModel):
    saldo_centavos: int
    lancamentos: list[CashbackEntryOut]


class CashbackAdminIn(BaseModel):
    user_id: int
    valor_centavos: int = Field(description="positivo credita, negativo debita")
    descricao: str = Field(min_length=3, max_length=160)

    @model_validator(mode="after")
    def valor_nao_zero(self):
        if self.valor_centavos == 0:
            raise ValueError("valor não pode ser zero")
        return self
