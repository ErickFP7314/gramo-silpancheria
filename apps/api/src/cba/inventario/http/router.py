"""GET /inventario/saldos y GET /inventario/kardex. Cantidades como string exacto."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from cba import catalogo
from cba.inventario.application.consultas import kardex, saldos_detalle
from cba.shared.db import get_session
from cba.shared.dinero import texto_exacto
from cba.shared.errores import ErrorDeDominio
from cba.shared.tiempo import iso_bolivia

SesionDep = Annotated[Session, Depends(get_session)]

router = APIRouter(tags=["inventario"])


@router.get("/inventario/saldos")
def get_saldos(session: SesionDep) -> list[dict[str, Any]]:
    return [
        {
            "insumo_id": s.insumo_id,
            "nombre": s.nombre,
            "unidad": s.unidad,
            "cantidad": texto_exacto(s.cantidad),
            "stock_minimo": texto_exacto(s.stock_minimo),
            "bajo_minimo": s.bajo_minimo,
            "actualizado_en": iso_bolivia(s.actualizado_en),
        }
        for s in saldos_detalle(session)
    ]


@router.get("/inventario/kardex")
def get_kardex(
    session: SesionDep,
    insumo: Annotated[str | None, Query(description="INS-01; sin él, todos")] = None,
    despues_de: Annotated[int, Query(ge=0, description="cursor: último id visto")] = 0,
    limite: Annotated[int, Query(ge=1, le=1000)] = 200,
) -> dict[str, Any]:
    if insumo and catalogo.obtener_insumo(session, insumo) is None:
        raise ErrorDeDominio(
            "insumo_no_encontrado", f"Insumo {insumo} no existe.", {"insumo_id": insumo}, 404
        )
    movs = kardex(session, insumo, despues_de, limite)
    return {
        "insumo_id": insumo,
        "movimientos": [
            {
                "id": m.id,
                "insumo_id": m.insumo_id,
                "tipo": m.tipo,
                "cantidad": texto_exacto(m.cantidad),
                "saldo": texto_exacto(m.saldo),
                "costo_unitario": texto_exacto(m.costo_unitario)
                if m.costo_unitario is not None
                else None,
                "referencia_tipo": m.referencia_tipo,
                "referencia_id": m.referencia_id,
                "origen": m.origen,
                "creado_en": iso_bolivia(m.creado_en),
                "creado_por": m.creado_por,
            }
            for m in movs
        ],
        "siguiente": movs[-1].id if len(movs) == limite else None,
    }
