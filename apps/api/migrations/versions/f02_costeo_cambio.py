"""f02_costeo_cambio

Revision ID: f02
Revises: f01
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f02"
down_revision: str | Sequence[str] | None = "f01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table('costeo_cambio',
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('precio_insumo_id', sa.BigInteger(), nullable=False),
    sa.Column('producto_id', sa.String(length=20), nullable=False),
    sa.Column('precio_venta', sa.Numeric(precision=10, scale=2), nullable=False),
    sa.Column('costo_antes', sa.Numeric(precision=18, scale=9), nullable=False),
    sa.Column('costo_despues', sa.Numeric(precision=18, scale=9), nullable=False),
    sa.Column('creado_en', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('origen', sa.String(length=10), nullable=False),
    sa.ForeignKeyConstraint(['precio_insumo_id'], ['precio_insumo.id'], ),
    sa.ForeignKeyConstraint(['producto_id'], ['producto.id'], ),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table("costeo_cambio")
