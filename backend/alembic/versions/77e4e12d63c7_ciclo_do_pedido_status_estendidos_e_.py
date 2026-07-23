"""ciclo do pedido: status estendidos e eventos

Revision ID: 77e4e12d63c7
Revises: 99910977b7a5
Create Date: 2026-07-23 19:33:43.340788

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '77e4e12d63c7'
down_revision: Union[str, None] = '99910977b7a5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# novos valores adicionados aos enums existentes
NOVOS_ORDER_STATUS = ["em_separacao", "enviado", "entregue", "devolvido"]
NOVOS_PAYMENT_STATUS = ["estornado"]


def upgrade() -> None:
    # adiciona valores aos enums (autogenerate não detecta isto)
    for valor in NOVOS_ORDER_STATUS:
        op.execute(f"ALTER TYPE orderstatus ADD VALUE IF NOT EXISTS '{valor}'")
    for valor in NOVOS_PAYMENT_STATUS:
        op.execute(f"ALTER TYPE paymentstatus ADD VALUE IF NOT EXISTS '{valor}'")

    # tipo já existe no banco — não recriar
    orderstatus = postgresql.ENUM(name="orderstatus", create_type=False)

    op.create_table(
        "pedido_eventos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("pedido_id", sa.Integer(), nullable=False),
        sa.Column("status", orderstatus, nullable=False),
        sa.Column("nota", sa.String(length=200), nullable=True),
        sa.Column("autor_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["autor_id"], ["usuarios.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["pedido_id"], ["pedidos.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_pedido_eventos_pedido_id"), "pedido_eventos", ["pedido_id"], unique=False
    )
    op.add_column("pedidos", sa.Column("codigo_rastreio", sa.String(length=60), nullable=True))
    op.add_column("pedidos", sa.Column("transportadora", sa.String(length=60), nullable=True))


def downgrade() -> None:
    # Postgres não remove valores de enum; deixamos os tipos como estão.
    op.drop_column("pedidos", "transportadora")
    op.drop_column("pedidos", "codigo_rastreio")
    op.drop_index(op.f("ix_pedido_eventos_pedido_id"), table_name="pedido_eventos")
    op.drop_table("pedido_eventos")
