"""Kardex append-only, saldos materializados e historia de mermas."""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base

TIPOS = ("saldo_inicial", "compra", "consumo_venta", "reverso_venta", "merma", "ajuste_conteo")
ORIGENES = ("oficial", "sintetico", "demo", "iot", "manual")


class InventarioSaldo(Base):
    __tablename__ = "inventario_saldo"

    insumo_id: Mapped[str] = mapped_column(ForeignKey("insumo.id"), primary_key=True)
    cantidad: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class MovimientoInventario(Base):
    """Append-only: un trigger de Postgres impide UPDATE y DELETE."""

    __tablename__ = "movimiento_inventario"
    __table_args__ = (
        CheckConstraint(
            "tipo IN ('" + "','".join(TIPOS) + "')", name="ck_movimiento_tipo"
        ),
        CheckConstraint(
            "origen IN ('" + "','".join(ORIGENES) + "')", name="ck_movimiento_origen"
        ),
        Index("ix_movimiento_insumo", "insumo_id", "id"),
        Index(
            "uq_movimiento_saldo_inicial",
            "insumo_id",
            unique=True,
            postgresql_where=text("tipo = 'saldo_inicial'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    insumo_id: Mapped[str] = mapped_column(ForeignKey("insumo.id"))
    tipo: Mapped[str] = mapped_column(String(20))
    cantidad: Mapped[Decimal] = mapped_column(Numeric(14, 3))  # con signo
    costo_unitario: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    referencia_tipo: Mapped[str | None] = mapped_column(String(20), nullable=True)
    referencia_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    origen: Mapped[str] = mapped_column(String(10), default="manual")
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    creado_por: Mapped[str | None] = mapped_column(String(60), nullable=True)


class Merma(Base):
    """Historia de mermas del paquete oficial. NO descuenta stock (es anterior a la apertura)."""

    __tablename__ = "merma"
    __table_args__ = (CheckConstraint("cantidad > 0", name="ck_merma_cantidad"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True)
    fecha: Mapped[date] = mapped_column(Date)
    insumo_id: Mapped[str] = mapped_column(ForeignKey("insumo.id"))
    cantidad: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    motivo: Mapped[str] = mapped_column(String(200))
    origen: Mapped[str] = mapped_column(String(10), default="oficial")
