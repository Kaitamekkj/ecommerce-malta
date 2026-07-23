from datetime import datetime

from pydantic import BaseModel


class PedidoRecente(BaseModel):
    id: int
    status: str
    total_centavos: int
    created_at: datetime


class DashboardOut(BaseModel):
    pedidos_por_status: dict[str, int]
    total_pedidos: int
    receita_centavos: int
    total_produtos: int
    produtos_ativos: int
    alertas_estoque: int
    pedidos_recentes: list[PedidoRecente]
