"""Endpoints de recomendaciones (F09). Montos como string decimal."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from cba.ia.application import recomendacion as svc
from cba.ia.domain.llm import LlmClient
from cba.ia.infra.llm import construir_cadena
from cba.shared.config import get_settings
from cba.shared.db import get_session

# scope="function": la transacción se confirma ANTES de enviar la respuesta (sin carrera con la lectura siguiente).
SesionDep = Annotated[Session, Depends(get_session, scope="function")]
router = APIRouter(tags=["recomendaciones"])


def get_cadena() -> list[LlmClient]:
    return construir_cadena(get_settings())


CadenaDep = Annotated[list[LlmClient], Depends(get_cadena)]


class RecomendarIn(BaseModel):
    motivo: Literal["cambio_precio", "alerta", "manual"]
    insumo_id: str | None = None
    idioma: Literal["es", "en"] = "es"


class DecisionIn(BaseModel):
    accion: Literal["aprobar", "editar", "rechazar"]
    cambios: dict | None = None
    quien: str | None = None


class InsumoOut(BaseModel):
    id: str
    nombre: str
    unidad: str


class ReglaOut(BaseModel):
    cantidad: str
    costo: str
    explicacion_corta: str


class IaOut(BaseModel):
    cantidad: str
    costo: str
    pronostico: list[dict]
    vida_util_dias: int | None
    horizonte_dias: int
    demanda_horizonte: str
    stock_objetivo: str
    plazo_entrega_dias: int
    limitada_por_vida_util: bool
    modelo: str


class PrecioOut(BaseModel):
    producto_id: str
    nombre: str
    opcion: str
    precio: str
    costo: str
    margen: str
    etiqueta: str  # actual | intermedio | recupera_margen
    etiqueta_texto: str


class AuditoriaOut(BaseModel):
    accion: str
    quien: str
    cuando: str
    cambios: dict | None


class RecomendacionOut(BaseModel):
    id: int
    tipo: str
    estado: str
    insumo_id: str
    nombre: str
    compra: dict | None
    resultado: dict | None
    insumo: InsumoOut
    stock: str
    minimo: str
    regla: ReglaOut
    ia: IaOut
    precios: list[PrecioOut]
    motivo: str | None
    explicacion: str
    explicacion_estructurada: dict | None
    explicacion_fuente: str
    aviso: str | None
    idioma: str
    origen_datos: str
    creada_en: str | None
    decidida_en: str | None
    decidida_por: str | None
    cambios: dict | None
    auditoria: list[AuditoriaOut]


@router.post("/ia/recomendar", response_model=RecomendacionOut, status_code=201)
def post_recomendar(body: RecomendarIn, session: SesionDep, cadena: CadenaDep):
    """Crea la(s) recomendación(es) y devuelve la del insumo pedido (INS-01 por defecto)."""
    return svc.recomendar(session, body.motivo, body.insumo_id, body.idioma, cadena)[0]


@router.get("/recomendaciones", response_model=list[RecomendacionOut])
def get_recomendaciones(session: SesionDep, estado: Annotated[str | None, Query()] = None):
    return svc.listar(session, estado)


@router.get("/recomendaciones/{rec_id}", response_model=RecomendacionOut)
def get_recomendacion(rec_id: int, session: SesionDep):
    return svc.obtener(session, rec_id)


@router.post("/recomendaciones/{rec_id}/decision", response_model=RecomendacionOut)
def post_decision(rec_id: int, body: DecisionIn, session: SesionDep):
    return svc.decidir(session, rec_id, body.accion, body.cambios, body.quien)
