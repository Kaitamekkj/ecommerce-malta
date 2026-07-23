from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.catalog import Product
from app.models.order import Order, OrderStatus
from app.models.stock import StockItem


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def resumo(self) -> dict:
        pedidos_por_status = {
            status.value: 0 for status in OrderStatus
        }
        rows = self.db.execute(
            select(Order.status, func.count()).group_by(Order.status)
        ).all()
        for status, total in rows:
            pedidos_por_status[status.value] = total

        # receita = soma dos pedidos pagos ou já entregues/enviados/em separação
        faturados = [
            OrderStatus.PAGO,
            OrderStatus.EM_SEPARACAO,
            OrderStatus.ENVIADO,
            OrderStatus.ENTREGUE,
        ]
        receita = (
            self.db.scalar(
                select(func.coalesce(func.sum(Order.total_centavos), 0)).where(
                    Order.status.in_(faturados)
                )
            )
            or 0
        )

        total_produtos = self.db.scalar(select(func.count()).select_from(Product)) or 0
        produtos_ativos = (
            self.db.scalar(
                select(func.count()).select_from(Product).where(Product.ativo.is_(True))
            )
            or 0
        )

        alertas = [i for i in self.db.scalars(select(StockItem)).all() if i.abaixo_do_minimo]

        recentes = self.db.scalars(
            select(Order).order_by(Order.created_at.desc(), Order.id.desc()).limit(5)
        ).all()

        return {
            "pedidos_por_status": pedidos_por_status,
            "total_pedidos": sum(pedidos_por_status.values()),
            "receita_centavos": receita,
            "total_produtos": total_produtos,
            "produtos_ativos": produtos_ativos,
            "alertas_estoque": len(alertas),
            "pedidos_recentes": [
                {
                    "id": o.id,
                    "status": o.status.value,
                    "total_centavos": o.total_centavos,
                    "created_at": o.created_at,
                }
                for o in recentes
            ],
        }
