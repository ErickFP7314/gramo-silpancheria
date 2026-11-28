"""Comandas por área (cocina/barra) con sus ítems y el instante de cada estado."""
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base


class Comanda(Base):
    __tablename__ = "comanda"
    __table_args__ = (
        CheckConstraint("area IN ('cocina','barra')", name="ck_comanda_area"),
        CheckConstraint(
            "estado IN ('pendiente','en_preparacion','listo','entregado','cancelada')",
            name="ck_comanda_estado",
        ),
        CheckConstraint("envases >= 0", name="ck_comanda_envases"),
        UniqueConstraint("pedido_id", "area", name="uq_comanda_pedido_area"),
        Index("ix_comanda_area_estado", "area", "estado", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedido.id"))
    area: Mapped[str] = mapped_column(String(10))
    estado: Mapped[str] = mapped_column(String(16), default="pendiente")
    modalidad: Mapped[str] = mapped_column(String(12))  # copia del pedido (mesa/para_llevar)
    mesa: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    envases: Mapped[int] = mapped_column(Integer, default=0)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    en_preparacion_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    listo_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    entregado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ComandaItem(Base):
    __tablename__ = "comanda_item"
    __table_args__ = (CheckConstraint("cantidad > 0", name="ck_comanda_item_cantidad"),)

    comanda_id: Mapped[int] = mapped_column(ForeignKey("comanda.id"), primary_key=True)
    producto_id: Mapped[str] = mapped_column(ForeignKey("producto.id"), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160))  # congelado al pedir
    cantidad: Mapped[int] = mapped_column(Integer)
