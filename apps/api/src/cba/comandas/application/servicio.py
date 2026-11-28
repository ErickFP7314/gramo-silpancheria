"""Casos de uso de comandas. La transacción es del llamador.

Cada cambio encola un evento en el outbox (canal `comandas.<area>`) con la comanda completa:
`comanda.creada` al nacer y `comanda.estado` al avanzar o cancelarse. El SSE lo reparte.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from cba.comandas.domain.estados import (
    ABIERTOS,
    AREAS,
    CANCELADA,
    es_siguiente,
    normalizar,
)
from cba.comandas.infra.models import Comanda, ComandaItem
from cba.shared import eventos
from cba.shared.errores import ErrorDeDominio
from cba.shared.tiempo import iso_bolivia

_MARCA_DE_TIEMPO = {
    "en_preparacion": "en_preparacion_en",
    "listo": "listo_en",
    "entregado": "entregado_en",
    CANCELADA: "cancelada_en",
}


@dataclass(frozen=True)
class LineaNueva:
    producto_id: str
    nombre: str
    area: str  # cocina | barra
    cantidad: int


@dataclass(frozen=True)
class LineaComanda:
    producto_id: str
    nombre: str
    cantidad: int


@dataclass(frozen=True)
class ComandaVista:
    id: int
    pedido_id: int
    area: str
    estado: str
    modalidad: str  # mesa | para_llevar (dominio)
    mesa: int | None
    envases: int
    creado_en: datetime
    actualizado_en: datetime
    items: tuple[LineaComanda, ...]


def canal(area: str) -> str:
    return f"comandas.{area}"


def validar_area(area: str | None) -> str | None:
    if area is None:
        return None
    valor = area.strip().lower()
    if valor not in AREAS:
        raise ErrorDeDominio(
            "area_invalida", f"Área '{area}' no existe.", {"validas": list(AREAS)}
        )
    return valor


def serializar(v: ComandaVista) -> dict[str, Any]:
    """Forma JSON de la comanda: la misma en GET /comandas, PATCH y el SSE."""
    return {
        "id": v.id,
        "pedido_id": v.pedido_id,
        "area": v.area,
        "estado": v.estado,
        "modalidad": "llevar" if v.modalidad == "para_llevar" else v.modalidad,
        "mesa": v.mesa,
        "envases": v.envases,
        "creado_en": iso_bolivia(v.creado_en),
        "actualizado_en": iso_bolivia(v.actualizado_en),
        "items": [
            {"producto_id": i.producto_id, "nombre": i.nombre, "cantidad": i.cantidad}
            for i in v.items
        ],
    }


def _vistas(session: Session, comandas: Iterable[Comanda]) -> list[ComandaVista]:
    comandas = list(comandas)
    if not comandas:
        return []
    items: dict[int, list[LineaComanda]] = {}
    q = (
        select(ComandaItem)
        .where(ComandaItem.comanda_id.in_([c.id for c in comandas]))
        .order_by(ComandaItem.comanda_id, ComandaItem.producto_id)
    )
    for it in session.scalars(q):
        items.setdefault(it.comanda_id, []).append(
            LineaComanda(it.producto_id, it.nombre, it.cantidad)
        )
    return [
        ComandaVista(
            c.id, c.pedido_id, c.area, c.estado, c.modalidad, c.mesa, c.envases,
            c.creado_en, c.actualizado_en, tuple(items.get(c.id, [])),
        )
        for c in comandas
    ]


def _publicar(session: Session, tipo: str, vistas: list[ComandaVista]) -> None:
    for v in vistas:
        eventos.publicar(session, tipo=tipo, canal=canal(v.area), payload=serializar(v))


def crear_para_pedido(
    session: Session,
    *,
    pedido_id: int,
    modalidad: str,
    mesa: int | None,
    lineas: list[LineaNueva],
    envases: int,
) -> list[ComandaVista]:
    """Una comanda por área con sus líneas (platos a cocina, bebidas a barra).

    Los envases van en la comanda de cocina (quien arma el plato para llevar).
    """
    ahora = datetime.now(UTC)
    creadas = []
    for area in AREAS:
        del_area = [ln for ln in lineas if ln.area == area]
        if not del_area:
            continue
        c = Comanda(
            pedido_id=pedido_id, area=area, estado="pendiente", modalidad=modalidad, mesa=mesa,
            envases=envases if area == "cocina" else 0, creado_en=ahora, actualizado_en=ahora,
        )
        session.add(c)
        session.flush()
        for ln in del_area:
            session.add(
                ComandaItem(
                    comanda_id=c.id, producto_id=ln.producto_id, nombre=ln.nombre,
                    cantidad=ln.cantidad,
                )
            )
        creadas.append(c)
    session.flush()
    vistas = _vistas(session, creadas)
    _publicar(session, "comanda.creada", vistas)
    return vistas


def listar_abiertas(session: Session, area: str | None = None) -> list[ComandaVista]:
    """Pendientes, en preparación y listas (no entregadas ni canceladas), en orden de llegada."""
    q = select(Comanda).where(Comanda.estado.in_(ABIERTOS)).order_by(Comanda.id)
    area = validar_area(area)
    if area:
        q = q.where(Comanda.area == area)
    return _vistas(session, session.scalars(q))


def de_pedido(session: Session, pedido_id: int) -> list[ComandaVista]:
    q = select(Comanda).where(Comanda.pedido_id == pedido_id).order_by(Comanda.id)
    return _vistas(session, session.scalars(q))


def cambiar_estado(session: Session, comanda_id: int, estado: str) -> ComandaVista:
    """Avanza un paso. Repetir el estado actual es un no-op (reintento seguro); saltar o
    retroceder responde 409."""
    destino = normalizar(estado)
    if destino is None:
        raise ErrorDeDominio(
            "estado_invalido", f"Estado '{estado}' no existe.",
            {"validos": ["pendiente", "en_preparacion", "listo", "entregado"]},
        )
    c = session.scalar(
        select(Comanda)
        .where(Comanda.id == comanda_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if c is None:
        raise ErrorDeDominio(
            "comanda_no_encontrada", f"Comanda {comanda_id} no existe.",
            {"comanda_id": comanda_id}, status=404,
        )
    if c.estado == destino:
        return _vistas(session, [c])[0]
    if not es_siguiente(c.estado, destino):
        raise ErrorDeDominio(
            "transicion_invalida", f"No se puede pasar de '{c.estado}' a '{destino}'.",
            {"de": c.estado, "a": destino}, status=409,
        )
    ahora = datetime.now(UTC)
    c.estado = destino
    setattr(c, _MARCA_DE_TIEMPO[destino], ahora)
    c.actualizado_en = ahora
    session.flush()
    vista = _vistas(session, [c])[0]
    _publicar(session, "comanda.estado", [vista])
    return vista


def cancelar_de_pedido(session: Session, pedido_id: int) -> list[ComandaVista]:
    """Marca `cancelada` las comandas abiertas del pedido y lo anuncia (comanda.estado)."""
    q = (
        select(Comanda)
        .where(Comanda.pedido_id == pedido_id, Comanda.estado.in_(ABIERTOS))
        .order_by(Comanda.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    ahora = datetime.now(UTC)
    canceladas = list(session.scalars(q))
    for c in canceladas:
        c.estado = CANCELADA
        c.cancelada_en = ahora
        c.actualizado_en = ahora
    session.flush()
    vistas = _vistas(session, canceladas)
    _publicar(session, "comanda.estado", vistas)
    return vistas


def estados_por_pedido(session: Session, pedido_ids: Iterable[int]) -> dict[int, list[str]]:
    ids = list(pedido_ids)
    out: dict[int, list[str]] = {}
    if not ids:
        return out
    q = select(Comanda.pedido_id, Comanda.estado).where(Comanda.pedido_id.in_(ids))
    for pedido_id, estado in session.execute(q):
        out.setdefault(pedido_id, []).append(estado)
    return out
