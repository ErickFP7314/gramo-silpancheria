"""GET /ia/compra-sugerida: propuesta de la IA y regla tradicional lado a lado.

Montos y cantidades como string decimal; el redondeo HALF_UP ocurre solo aquí.
"""
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from cba.ia.application.evaluacion import cargar_evaluacion_tabla
from cba.ia.application.servicio import AVISO, Sugerencia, compra_sugerida
from cba.shared.db import get_session
from cba.shared.dinero import q1, q2

SesionDep = Annotated[Session, Depends(get_session)]

router = APIRouter(tags=["ia"])


class PuntoOut(BaseModel):
    fecha: date
    platos: str
    bajo: str
    alto: str


class DiaOut(BaseModel):
    fecha: date
    cantidad: str


class IaOut(BaseModel):
    estado: str
    cantidad: str
    costo_bs: str
    horizonte_dias: int
    demanda_horizonte: str
    stock_objetivo: str
    tope_vida_util: str | None
    limitada_por_vida_util: bool
    vida_util_dias: int | None
    plazo_entrega_dias: int
    fecha_pedido: date
    modelo: str
    necesidad_diaria: list[DiaOut]


class TradicionalOut(BaseModel):
    regla: str
    cantidad: str
    costo_bs: str


class OpcionOut(BaseModel):
    opcion: str
    precio: str
    costo: str
    margen_pct: str


class PlatoPrecioOut(BaseModel):
    producto_id: str
    nombre: str
    opciones: list[OpcionOut]


class CompraSugeridaOut(BaseModel):
    insumo_id: str
    nombre: str
    unidad: str
    stock_actual: str
    stock_minimo: str
    costo_reposicion: str  # Bs por unidad base
    origen_datos: str
    aviso: str
    ia: IaOut
    tradicional: TradicionalOut
    diferencia_cantidad: str  # IA - tradicional
    pronostico_platos: dict[str, list[PuntoOut]]
    opciones_precio: list[PlatoPrecioOut]


def compra_a_dict(s: Sugerencia) -> dict:
    return _salida(s).model_dump(mode="json")


def _salida(s: Sugerencia) -> CompraSugeridaOut:
    return CompraSugeridaOut(
        insumo_id=s.insumo_id,
        nombre=s.nombre,
        unidad=s.unidad,
        stock_actual=str(q1(s.stock)),
        stock_minimo=str(q1(s.stock_minimo)),
        costo_reposicion=str(s.precio_unitario.normalize()),
        origen_datos="sintetico",
        aviso=AVISO,
        ia=IaOut(
            estado="propuesta",
            cantidad=str(q1(s.ia_cantidad)),
            costo_bs=str(q2(s.ia_costo)),
            horizonte_dias=s.horizonte_dias,
            demanda_horizonte=str(q1(s.demanda_horizonte)),
            stock_objetivo=str(q1(s.stock_objetivo)),
            tope_vida_util=None if s.tope_vida_util is None else str(q1(s.tope_vida_util)),
            limitada_por_vida_util=s.limitada_por_vida_util,
            vida_util_dias=s.vida_util,
            plazo_entrega_dias=s.plazo_entrega,
            fecha_pedido=s.fecha_base,
            modelo=s.modelo,
            necesidad_diaria=[DiaOut(fecha=f, cantidad=str(q1(c))) for f, c in s.demanda_diaria],
        ),
        tradicional=TradicionalOut(
            regla="min-max: si stock < mínimo, reponer hasta 2x el mínimo; precio fijo hasta revisión mensual",
            cantidad=str(q1(s.trad_cantidad)),
            costo_bs=str(q2(s.trad_costo)),
        ),
        diferencia_cantidad=str(q1(s.ia_cantidad - s.trad_cantidad)),
        pronostico_platos={
            pid: [
                PuntoOut(fecha=p.fecha, platos=str(q1(p.valor)), bajo=str(q1(p.bajo)), alto=str(q1(p.alto)))
                for p in pts
            ]
            for pid, pts in s.pronostico_platos.items()
        },
        opciones_precio=[
            PlatoPrecioOut(
                producto_id=pid,
                nombre=s.nombres_productos.get(pid, pid),
                opciones=[
                    OpcionOut(
                        opcion=o.clave,
                        precio=str(q2(o.precio)),
                        costo=str(q2(o.costo)),
                        margen_pct=str(q1(o.margen_pct)),
                    )
                    for o in ops
                ],
            )
            for pid, ops in s.opciones_precio.items()
        ],
    )


@router.get("/ia/compra-sugerida", response_model=CompraSugeridaOut)
def get_compra_sugerida(
    session: SesionDep,
    insumo: Annotated[str, Query(description="Id del insumo, p. ej. INS-01")],
    stock: Annotated[Decimal | None, Query(ge=0, description="Stock explícito (g, ml, unid)")] = None,
    fecha: Annotated[date | None, Query(description="Cierre desde el que se compra")] = None,
    precio_nuevo: Annotated[Decimal | None, Query(gt=0, description="Alza hipotética")] = None,
    unidad_precio: str = "Bs/kg",
) -> CompraSugeridaOut:
    s = compra_sugerida(
        session, insumo, stock, fecha_base=fecha, precio_nuevo=precio_nuevo,
        unidad_precio=unidad_precio,
    )
    return _salida(s)


class ColumnaEvalOut(BaseModel):
    clave: str
    etiqueta: str


class EvaluacionOut(BaseModel):
    generado_en: str
    origen: str
    columnas: list[ColumnaEvalOut]
    filas: list[dict[str, str]]


@router.get("/ia/evaluacion", response_model=EvaluacionOut)
def get_evaluacion() -> EvaluacionOut:
    return EvaluacionOut(**cargar_evaluacion_tabla())
