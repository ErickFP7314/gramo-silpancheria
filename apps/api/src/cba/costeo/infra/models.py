"""Registro del antes y el después de cada cambio de precio de insumo."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base


class CambioCosto(Base):
    """Costos exactos (sin redondear): 9.545 y 10.425 se redondean solo al presentar."""

    __tablename__ = "costeo_cambio"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    precio_insumo_id: Mapped[int] = mapped_column(ForeignKey("precio_insumo.id"))
    producto_id: Mapped[str] = mapped_column(ForeignKey("producto.id"))
    precio_venta: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    costo_antes: Mapped[Decimal] = mapped_column(Numeric(18, 9))
    costo_despues: Mapped[Decimal] = mapped_column(Numeric(18, 9))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    origen: Mapped[str] = mapped_column(String(10), default="manual")
