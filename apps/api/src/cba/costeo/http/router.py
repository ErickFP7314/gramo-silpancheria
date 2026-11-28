"""GET /costos y POST /precios. Montos como string decimal; redondeo HALF_UP solo aquí."""
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from cba.costeo.application.servicio import (
    FilaCosto,
    registrar_precio_y_recalcular,
    tabla_margenes,
)
from cba.shared.db import get_session
from cba.shared.dinero import q1, q2

# scope="function": la transacción se confirma ANTES de enviar la respuesta (sin carrera con la lectura siguiente).
SesionDep = Annotated[Session, Depends(get_session, scope="function")]

router = APIRouter(tags=["costeo"])


class CostoOut(BaseModel):
    producto_id: str
    nombre: str
    categoria: str
    area: str
    precio: str
    costo: str
    costo_exacto: str
    margen: str  # porcentaje con 1 decimal


class PrecioIn(BaseModel):
    insumo_id: str
    proveedor_id: str
    precio: Decimal = Field(gt=0, description="Acepta string ('56.00') o número")
    unidad_precio: str = Field(examples=["Bs/kg", "Bs/g", "Bs/L", "Bs/ml", "Bs/u"])
    vigente_desde: datetime | None = None
    registrado_por: str | None = None


class AfectadoOut(BaseModel):
    producto_id: str
    nombre: str
    precio: str
    costo_antes: str
    costo_despues: str
    costo_antes_exacto: str
    costo_despues_exacto: str
    margen_antes: str
    margen_despues: str


class PrecioOut(BaseModel):
    precio_id: int
    insumo_id: str
    proveedor_id: str
    precio_unitario: str  # Bs por unidad base
    vigente_desde: datetime
    afectados: list[AfectadoOut]


def _exacto(x: Decimal) -> str:
    """Decimal exacto en notación fija, sin ceros de cola ni exponente."""
    s = format(x.normalize(), "f")
    return s


def _costo_out(f: FilaCosto) -> CostoOut:
    return CostoOut(
        producto_id=f.producto_id,
        nombre=f.nombre,
        categoria=f.categoria,
        area=f.area,
        precio=str(q2(f.precio_venta)),
        costo=str(q2(f.costo)),
        costo_exacto=_exacto(f.costo),
        margen=str(q1(f.margen_pct)),
    )


@router.get("/costos", response_model=list[CostoOut])
def get_costos(session: SesionDep) -> list[CostoOut]:
    return [_costo_out(f) for f in tabla_margenes(session)]


@router.post("/precios", response_model=PrecioOut, status_code=201)
def post_precios(body: PrecioIn, session: SesionDep) -> PrecioOut:
    r = registrar_precio_y_recalcular(
        session,
        insumo_id=body.insumo_id,
        proveedor_id=body.proveedor_id,
        precio=body.precio,
        unidad_precio=body.unidad_precio,
        vigente_desde=body.vigente_desde,
        registrado_por=body.registrado_por,
    )
    return PrecioOut(
        precio_id=r.precio_id,
        insumo_id=r.insumo_id,
        proveedor_id=r.proveedor_id,
        precio_unitario=_exacto(r.precio_unitario),
        vigente_desde=r.vigente_desde,
        afectados=[
            AfectadoOut(
                producto_id=a.antes.producto_id,
                nombre=a.antes.nombre,
                precio=str(q2(a.antes.precio_venta)),
                costo_antes=str(q2(a.antes.costo)),
                costo_despues=str(q2(a.despues.costo)),
                costo_antes_exacto=_exacto(a.antes.costo),
                costo_despues_exacto=_exacto(a.despues.costo),
                margen_antes=str(q1(a.antes.margen_pct)),
                margen_despues=str(q1(a.despues.margen_pct)),
            )
            for a in r.afectados
        ],
    )
