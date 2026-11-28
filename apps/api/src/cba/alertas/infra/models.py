"""Alertas (stock mínimo; margen bajo queda previsto). Una sola abierta por (tipo, insumo)."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base

TIPOS = ("stock_minimo", "margen_bajo")


class Alerta(Base):
    __tablename__ = "alerta"
    __table_args__ = (
        CheckConstraint("tipo IN ('" + "','".join(TIPOS) + "')", name="ck_alerta_tipo"),
        Index(
            "uq_alerta_abierta",
            "tipo",
            "insumo_id",
            unique=True,
            postgresql_where=text("abierta"),
        ),
        Index("ix_alerta_abierta", "abierta", "id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tipo: Mapped[str] = mapped_column(String(20))
    insumo_id: Mapped[str | None] = mapped_column(ForeignKey("insumo.id"), nullable=True)
    producto_id: Mapped[str | None] = mapped_column(ForeignKey("producto.id"), nullable=True)
    abierta: Mapped[bool] = mapped_column(Boolean, default=True)
    valor: Mapped[Decimal] = mapped_column(Numeric(14, 3))  # saldo al abrir / último saldo
    umbral: Mapped[Decimal] = mapped_column(Numeric(14, 3))  # stock mínimo
    creada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    cerrada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
