"""GET /inventario/saldos y GET /inventario/kardex. Cantidades como string exacto.

Forma pública del kardex (la que usa /admin): más nuevo primero, `tipo` en el vocabulario
de la pantalla (saldo_inicial, venta, envase, compra, merma, ajuste) y `tipo_kardex` con el
tipo contable exacto (consumo_venta, reverso_venta, ...). Un reverso es `venta` con
cantidad positiva.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from cba import catalogo
from cba.inventario.application.consultas import MovimientoKardex, kardex, saldos_detalle
from cba.shared.config import get_settings
from cba.shared.db import get_session
from cba.shared.dinero import texto_exacto
from cba.shared.errores import ErrorDeDominio
from cba.shared.tiempo import iso_bolivia

SesionDep = Annotated[Session, Depends(get_session)]

router = APIRouter(tags=["inventario"])

_TIPO_PUBLICO = {
    "saldo_inicial": "saldo_inicial",
    "consumo_venta": "venta",
    "reverso_venta": "venta",
    "compra": "compra",
    "merma": "merma",
    "ajuste_conteo": "ajuste",
}


def _tipo_publico(m: MovimientoKardex) -> str:
    venta = m.tipo in ("consumo_venta", "reverso_venta")
    if venta and m.insumo_id == get_settings().envase_insumo_id:
        return "envase"
    return _TIPO_PUBLICO.get(m.tipo, m.tipo)


@router.get("/inventario/saldos")
def get_saldos(session: SesionDep) -> list[dict[str, Any]]:
    return [
        {
            "insumo_id": s.insumo_id,
            "nombre": s.nombre,
            "unidad": s.unidad,
            "cantidad": texto_exacto(s.cantidad),
            "minimo": texto_exacto(s.stock_minimo),
            "bajo_minimo": s.bajo_minimo,
            "actualizado_en": iso_bolivia(s.actualizado_en),
        }
        for s in saldos_detalle(session)
    ]


@router.get("/inventario/kardex")
def get_kardex(
    session: SesionDep,
    insumo: Annotated[str | None, Query(description="INS-01; sin él, todos")] = None,
    antes_de: Annotated[int | None, Query(ge=1, description="cursor: id más viejo visto")] = None,
    limite: Annotated[int, Query(ge=1, le=1000)] = 200,
) -> list[dict[str, Any]]:
    if insumo and catalogo.obtener_insumo(session, insumo) is None:
        raise ErrorDeDominio(
            "insumo_no_encontrado", f"Insumo {insumo} no existe.", {"insumo_id": insumo}, 404
        )
    return [
        {
            "id": m.id,
            "insumo_id": m.insumo_id,
            "tipo": _tipo_publico(m),
            "tipo_kardex": m.tipo,
            "cantidad": texto_exacto(m.cantidad),
            "saldo": texto_exacto(m.saldo),
            "referencia": m.referencia_id if m.referencia_tipo == "pedido" else None,
            "referencia_tipo": m.referencia_tipo,
            "costo_unitario": texto_exacto(m.costo_unitario)
            if m.costo_unitario is not None
            else None,
            "origen": m.origen,
            "creado_en": iso_bolivia(m.creado_en),
        }
        for m in kardex(session, insumo, antes_de, limite)
    ]
