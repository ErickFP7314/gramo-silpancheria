"""POST /pedidos (Idempotency-Key), GET /pedidos, GET /pedidos/{id}, POST /pedidos/{id}/cancelar.

Montos como string decimal con 2 decimales (HALF_UP solo aquí). Modalidad pública:
'mesa' | 'llevar' (también se acepta 'para_llevar' al crear).
"""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from cba.pedidos.application.ventas import (
    PedidoVista,
    cancelar_pedido,
    crear_pedido,
    listar_pedidos,
    obtener_pedido,
)
from cba.shared.db import get_session
from cba.shared.dinero import q2
from cba.shared.tiempo import iso_bolivia

# scope="function": la transacción se confirma ANTES de enviar la respuesta (sin carrera con la lectura siguiente).
SesionDep = Annotated[Session, Depends(get_session, scope="function")]

router = APIRouter(tags=["pedidos"])


class ItemIn(BaseModel):
    producto_id: str = Field(examples=["PROD-01"])
    cantidad: int = Field(examples=[6])


class PedidoIn(BaseModel):
    modalidad: str = Field(examples=["mesa", "llevar"])
    mesa: int | None = None
    items: list[ItemIn]


def serializar(p: PedidoVista) -> dict[str, Any]:
    return {
        "id": p.id,
        "codigo": p.codigo,
        "modalidad": "llevar" if p.modalidad == "para_llevar" else p.modalidad,
        "mesa": p.mesa,
        "estado": p.estado,
        "total": str(q2(p.total)),
        "envases": p.envases,
        "creado_en": iso_bolivia(p.creado_en),
        "items": [
            {
                "producto_id": i.producto_id,
                "nombre": i.nombre,
                "cantidad": i.cantidad,
                "precio_unitario": str(q2(i.precio_unitario)),
                "subtotal": str(q2(i.subtotal)),
            }
            for i in p.items
        ],
    }


@router.post("/pedidos", status_code=201)
def post_pedidos(
    body: PedidoIn,
    session: SesionDep,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> JSONResponse:
    pedido, creado = crear_pedido(
        session,
        idempotency_key=idempotency_key,
        modalidad=body.modalidad,
        mesa=body.mesa,
        items=[(i.producto_id, i.cantidad) for i in body.items],
    )
    return JSONResponse(serializar(pedido), status_code=201 if creado else 200)


@router.get("/pedidos")
def get_pedidos(
    session: SesionDep, limite: Annotated[int, Query(ge=1, le=200)] = 20
) -> list[dict[str, Any]]:
    return [serializar(p) for p in listar_pedidos(session, limite)]


@router.get("/pedidos/{pedido_id}")
def get_pedido(pedido_id: int, session: SesionDep) -> dict[str, Any]:
    return serializar(obtener_pedido(session, pedido_id))


@router.post("/pedidos/{pedido_id}/cancelar")
def post_cancelar(pedido_id: int, session: SesionDep) -> dict[str, Any]:
    return serializar(cancelar_pedido(session, pedido_id))
