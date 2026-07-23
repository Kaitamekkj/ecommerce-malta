from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.dropship import SupplierOrderStatus


class SupplierOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pedido_id: int
    fornecedor_id: int | None
    external_id: str
    status: SupplierOrderStatus
    codigo_rastreio: str | None
    custo_centavos: int
    created_at: datetime


class SyncResult(BaseModel):
    atualizados: int
    mensagem: str
