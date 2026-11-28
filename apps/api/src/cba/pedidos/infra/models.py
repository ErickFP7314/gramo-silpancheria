"""Pedidos e ítems (aquí por ahora solo la historia importada; F04/F03 los hacen crecer)."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base


class Pedido(Base):
    __tablename__ = "pedido"
    __table_args__ = (
        CheckConstraint("modalidad IN ('mesa','para_llevar')", name="ck_pedido_modalidad"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True)
    modalidad: Mapped[str] = mapped_column(String(12))
    mesa: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    estado: Mapped[str] = mapped_column(String(20))
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    idempotency_key: Mapped[str | None] = mapped_column(String(80), unique=True, nullable=True)
    origen: Mapped[str] = mapped_column(String(10), default="oficial")
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PedidoItem(Base):
    __tablename__ = "pedido_item"
    __table_args__ = (CheckConstraint("cantidad > 0", name="ck_item_cantidad"),)

    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedido.id"), primary_key=True)
    producto_id: Mapped[str] = mapped_column(ForeignKey("producto.id"), primary_key=True)
    cantidad: Mapped[int] = mapped_column(Integer)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))  # congelado al vender
