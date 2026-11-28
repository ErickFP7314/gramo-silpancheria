"""f09_recomendacion

Revision ID: f09
Revises: f02
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f09"
down_revision: str | Sequence[str] | None = "f02"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "recomendacion",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("tipo", sa.String(length=10), nullable=False),
        sa.Column("insumo_id", sa.String(length=20), nullable=True),
        sa.Column("producto_id", sa.String(length=20), nullable=True),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("explicacion", sa.Text(), nullable=False),
        sa.Column("explicacion_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("explicacion_fuente", sa.String(length=10), nullable=False),
        sa.Column("prompt_version", sa.String(length=40), nullable=True),
        sa.Column("idioma", sa.String(length=2), nullable=False),
        sa.Column("estado", sa.String(length=10), nullable=False),
        sa.Column("origen", sa.String(length=10), nullable=False),
        sa.Column("creada_en", sa.DateTime(timezone=True), server_default=sa.text("now()"),
                  nullable=False),
        sa.Column("decidida_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("decidida_por", sa.String(length=60), nullable=True),
        sa.Column("cambios", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("tipo IN ('compra','precio')", name="ck_recomendacion_tipo"),
        sa.CheckConstraint(
            "estado IN ('propuesta','aprobada','editada','rechazada')", name="ck_recomendacion_estado"
        ),
        sa.CheckConstraint("idioma IN ('es','en')", name="ck_recomendacion_idioma"),
        sa.CheckConstraint(
            "explicacion_fuente IN ('llm','local','plantilla')", name="ck_recomendacion_fuente"
        ),
    )
    op.create_index("ix_recomendacion_estado", "recomendacion", ["estado"])
    op.create_table(
        "recomendacion_auditoria",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("recomendacion_id", sa.BigInteger(), nullable=False),
        sa.Column("accion", sa.String(length=10), nullable=False),
        sa.Column("quien", sa.String(length=60), nullable=False),
        sa.Column("cuando", sa.DateTime(timezone=True), server_default=sa.text("now()"),
                  nullable=False),
        sa.Column("cambios", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(["recomendacion_id"], ["recomendacion.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("recomendacion_auditoria")
    op.drop_index("ix_recomendacion_estado", table_name="recomendacion")
    op.drop_table("recomendacion")
