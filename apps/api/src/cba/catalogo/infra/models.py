"""Tablas del catálogo: productos, insumos y recetas."""
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base


class Insumo(Base):
    __tablename__ = "insumo"
    __table_args__ = (
        CheckConstraint("unidad IN ('g','ml','unid')", name="ck_insumo_unidad"),
        CheckConstraint("stock_minimo >= 0", name="ck_insumo_minimo"),
    )

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    unidad: Mapped[str] = mapped_column(String(5))
    stock_minimo: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=Decimal("0"))
    vida_util_dias: Mapped[int | None] = mapped_column(Integer, nullable=True)
    proveedor_preferido_id: Mapped[str | None] = mapped_column(
        ForeignKey("proveedor.id"), nullable=True
    )
    origen: Mapped[str] = mapped_column(String(20), default="oficial")


class Producto(Base):
    __tablename__ = "producto"
    __table_args__ = (
        CheckConstraint("categoria IN ('Platos','Bebidas')", name="ck_producto_categoria"),
        CheckConstraint("area IN ('Cocina','Barra')", name="ck_producto_area"),
        CheckConstraint("precio_venta > 0", name="ck_producto_precio"),
    )

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160))
    categoria: Mapped[str] = mapped_column(String(10))
    area: Mapped[str] = mapped_column(String(10))
    precio_venta: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    origen: Mapped[str] = mapped_column(String(20), default="oficial")


class RecetaLinea(Base):
    __tablename__ = "receta_linea"
    __table_args__ = (CheckConstraint("cantidad > 0", name="ck_receta_cantidad"),)

    producto_id: Mapped[str] = mapped_column(ForeignKey("producto.id"), primary_key=True)
    insumo_id: Mapped[str] = mapped_column(ForeignKey("insumo.id"), primary_key=True)
    cantidad: Mapped[Decimal] = mapped_column(Numeric(14, 3))
