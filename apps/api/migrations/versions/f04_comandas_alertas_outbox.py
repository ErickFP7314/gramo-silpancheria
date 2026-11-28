"""f04_comandas_alertas_outbox (F03 pedidos en vivo, F04 alertas, F05 comandas y outbox)

Revision ID: f04
Revises: f02
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f04"
down_revision: str | Sequence[str] | None = "f02"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "alerta",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("insumo_id", sa.String(length=20), nullable=True),
        sa.Column("producto_id", sa.String(length=20), nullable=True),
        sa.Column("abierta", sa.Boolean(), nullable=False),
        sa.Column("valor", sa.Numeric(precision=14, scale=3), nullable=False),
        sa.Column("umbral", sa.Numeric(precision=14, scale=3), nullable=False),
        sa.Column("creada_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizada_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("cerrada_en", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("tipo IN ('stock_minimo','margen_bajo')", name="ck_alerta_tipo"),
        sa.ForeignKeyConstraint(["insumo_id"], ["insumo.id"]),
        sa.ForeignKeyConstraint(["producto_id"], ["producto.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_alerta_abierta", "alerta", ["abierta", "id"], unique=False)
    op.create_index(
        "uq_alerta_abierta", "alerta", ["tipo", "insumo_id"], unique=True,
        postgresql_where=sa.text("abierta"),
    )

    op.create_table(
        "comanda",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("pedido_id", sa.Integer(), nullable=False),
        sa.Column("area", sa.String(length=10), nullable=False),
        sa.Column("estado", sa.String(length=16), nullable=False),
        sa.Column("modalidad", sa.String(length=12), nullable=False),
        sa.Column("mesa", sa.SmallInteger(), nullable=True),
        sa.Column("envases", sa.Integer(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("en_preparacion_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("listo_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("entregado_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancelada_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("area IN ('cocina','barra')", name="ck_comanda_area"),
        sa.CheckConstraint(
            "estado IN ('pendiente','en_preparacion','listo','entregado','cancelada')",
            name="ck_comanda_estado",
        ),
        sa.CheckConstraint("envases >= 0", name="ck_comanda_envases"),
        sa.ForeignKeyConstraint(["pedido_id"], ["pedido.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pedido_id", "area", name="uq_comanda_pedido_area"),
    )
    op.create_index("ix_comanda_area_estado", "comanda", ["area", "estado", "id"], unique=False)

    op.create_table(
        "comanda_item",
        sa.Column("comanda_id", sa.Integer(), nullable=False),
        sa.Column("producto_id", sa.String(length=20), nullable=False),
        sa.Column("nombre", sa.String(length=160), nullable=False),
        sa.Column("cantidad", sa.Integer(), nullable=False),
        sa.CheckConstraint("cantidad > 0", name="ck_comanda_item_cantidad"),
        sa.ForeignKeyConstraint(["comanda_id"], ["comanda.id"]),
        sa.ForeignKeyConstraint(["producto_id"], ["producto.id"]),
        sa.PrimaryKeyConstraint("comanda_id", "producto_id"),
    )

    op.create_table(
        "evento_outbox",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("tipo", sa.String(length=40), nullable=False),
        sa.Column("canal", sa.String(length=40), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("publicado_en", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_outbox_canal_id", "evento_outbox", ["canal", "id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_outbox_canal_id", table_name="evento_outbox")
    op.drop_table("evento_outbox")
    op.drop_table("comanda_item")
    op.drop_index("ix_comanda_area_estado", table_name="comanda")
    op.drop_table("comanda")
    op.drop_index("uq_alerta_abierta", table_name="alerta", postgresql_where=sa.text("abierta"))
    op.drop_index("ix_alerta_abierta", table_name="alerta")
    op.drop_table("alerta")
