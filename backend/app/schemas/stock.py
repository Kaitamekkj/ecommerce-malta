from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.stock import OrigemEstoque, TipoMovimento


class StockItemCreate(BaseModel):
    variante_id: int
    origem: OrigemEstoque = OrigemEstoque.FISICO
    fornecedor_id: int | None = None
    estoque_minimo: int = Field(default=0, ge=0)


class StockItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    variante_id: int
    origem: OrigemEstoque
    fornecedor_id: int | None
    quantidade: int
    reservado: int
    disponivel: int
    estoque_minimo: int
    abaixo_do_minimo: bool


class MovementIn(BaseModel):
    quantidade: int = Field(gt=0)
    motivo: str | None = Field(default=None, max_length=200)


class AdjustIn(BaseModel):
    quantidade: int = Field(ge=0, description="quantidade absoluta após o inventário")
    motivo: str | None = Field(default=None, max_length=200)


class MinimumIn(BaseModel):
    estoque_minimo: int = Field(ge=0)


class MovementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    tipo: TipoMovimento
    quantidade: int
    quantidade_resultante: int
    motivo: str | None
    autor_id: int | None
    created_at: datetime


class VariantAvailability(BaseModel):
    variante_id: int
    disponivel: int
    por_origem: dict[str, int]
