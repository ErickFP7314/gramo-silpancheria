"""Recomendaciones de la IA y su historial de decisiones (sin FK a otros módulos: regla 6)."""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from cba.shared.db import Base


class Recomendacion(Base):
    __tablename__ = "recomendacion"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tipo: Mapped[str] = mapped_column(String(10))  # compra | precio
    insumo_id: Mapped[str | None] = mapped_column(String(20), nullable=True)
    producto_id: Mapped[str | None] = mapped_column(String(20), nullable=True)
    payload: Mapped[dict] = mapped_column(JSONB)  # números deterministas
    explicacion: Mapped[str] = mapped_column(Text)
    explicacion_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    explicacion_fuente: Mapped[str] = mapped_column(String(10))  # llm | local | plantilla
    prompt_version: Mapped[str | None] = mapped_column(String(40), nullable=True)
    idioma: Mapped[str] = mapped_column(String(2))
    estado: Mapped[str] = mapped_column(String(10), default="propuesta")
    origen: Mapped[str] = mapped_column(String(10), default="sintetico")
    creada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    decidida_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decidida_por: Mapped[str | None] = mapped_column(String(60), nullable=True)
    cambios: Mapped[dict | None] = mapped_column(JSONB, nullable=True)


class RecomendacionAuditoria(Base):
    __tablename__ = "recomendacion_auditoria"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    recomendacion_id: Mapped[int] = mapped_column(ForeignKey("recomendacion.id"))
    accion: Mapped[str] = mapped_column(String(10))  # crear | aprobar | editar | rechazar
    quien: Mapped[str] = mapped_column(String(60))
    cuando: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    cambios: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
