"""Tablas de compras: proveedores y precios de insumos por unidad base."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base


class Proveedor(Base):
    __tablename__ = "proveedor"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    origen: Mapped[str] = mapped_column(String(20), default="oficial")


class PrecioInsumo(Base):
    """Historial de precios. `estado='referencia'` guarda el dato sin volverlo vigente."""

    __tablename__ = "precio_insumo"
    __table_args__ = (
        CheckConstraint("precio_unitario > 0", name="ck_precio_positivo"),
        CheckConstraint("estado IN ('aplicado','referencia')", name="ck_precio_estado"),
        Index("ix_precio_insumo_vigencia", "insumo_id", "vigente_desde"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    insumo_id: Mapped[str] = mapped_column(ForeignKey("insumo.id"))
    proveedor_id: Mapped[str] = mapped_column(ForeignKey("proveedor.id"))
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(14, 6))  # Bs por unidad base
    vigente_desde: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    estado: Mapped[str] = mapped_column(String(12), default="aplicado")
    origen: Mapped[str] = mapped_column(String(20), default="manual")
    registrado_por: Mapped[str | None] = mapped_column(String(60), nullable=True)
    referencia_externa: Mapped[str | None] = mapped_column(String(30), unique=True, nullable=True)
    observacion: Mapped[str | None] = mapped_column(String(200), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
