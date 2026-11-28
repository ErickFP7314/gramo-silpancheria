"""Casos de uso de alertas. La transacción es del llamador.

`evaluar_stock_minimo` la llama inventario con los saldos nuevos MIENTRAS tiene bloqueadas
las filas de esos saldos: dos pedidos no pueden evaluar el mismo insumo a la vez, así que
no hay alertas duplicadas. El índice único parcial (tipo, insumo_id) WHERE abierta lo
garantiza además en la base.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from cba import catalogo
from cba.alertas.domain.regla import Accion, decidir
from cba.alertas.infra.models import Alerta
from cba.shared import eventos
from cba.shared.dinero import texto_exacto
from cba.shared.tiempo import iso_bolivia

STOCK_MINIMO = "stock_minimo"
CANAL = "alertas"


@dataclass(frozen=True)
class AlertaVista:
    id: int
    tipo: str
    insumo_id: str | None
    insumo_nombre: str | None
    unidad: str | None
    abierta: bool
    valor: Decimal
    umbral: Decimal
    creada_en: datetime
    actualizada_en: datetime
    cerrada_en: datetime | None


def _vista(a: Alerta, insumos: Mapping[str, catalogo.InsumoVista]) -> AlertaVista:
    ins = insumos.get(a.insumo_id or "")
    return AlertaVista(
        a.id, a.tipo, a.insumo_id, ins.nombre if ins else None, ins.unidad if ins else None,
        a.abierta, a.valor, a.umbral, a.creada_en, a.actualizada_en, a.cerrada_en,
    )


def serializar(v: AlertaVista) -> dict[str, Any]:
    """Forma JSON de una alerta (la misma en GET /alertas y en el SSE)."""
    return {
        "id": v.id,
        "tipo": v.tipo,
        "insumo_id": v.insumo_id,
        "nombre": v.insumo_nombre,
        "unidad": v.unidad,
        "cantidad": texto_exacto(v.valor),  # saldo actual mientras está abierta
        "minimo": texto_exacto(v.umbral),
        "abierta": v.abierta,
        "creada_en": iso_bolivia(v.creada_en),
        "actualizada_en": iso_bolivia(v.actualizada_en),
        "cerrada_en": iso_bolivia(v.cerrada_en),
    }


def evaluar_stock_minimo(session: Session, saldos: Mapping[str, Decimal]) -> list[AlertaVista]:
    """Abre, actualiza o cierra alertas de stock mínimo para los saldos dados.

    Devuelve las alertas que cambiaron y encola sus eventos (alerta.creada,
    alerta.actualizada, alerta.cerrada) en el outbox de la misma transacción.
    """
    if not saldos:
        return []
    insumos = {i.id: i for i in catalogo.listar_insumos(session)}
    ids = sorted(saldos)
    q = (
        select(Alerta)
        .where(Alerta.tipo == STOCK_MINIMO, Alerta.abierta.is_(True), Alerta.insumo_id.in_(ids))
        .execution_options(populate_existing=True)
    )
    abiertas = {a.insumo_id: a for a in session.scalars(q)}
    ahora = datetime.now(UTC)
    cambios: list[tuple[str, Alerta]] = []
    for insumo_id in ids:
        insumo = insumos.get(insumo_id)
        if insumo is None:
            continue
        saldo = saldos[insumo_id]
        actual = abiertas.get(insumo_id)
        accion = decidir(
            saldo, insumo.stock_minimo, actual is not None, actual.valor if actual else None
        )
        if accion is Accion.ABRIR:
            nueva = session.scalar(
                pg_insert(Alerta)
                .values(
                    tipo=STOCK_MINIMO, insumo_id=insumo_id, abierta=True, valor=saldo,
                    umbral=insumo.stock_minimo, creada_en=ahora, actualizada_en=ahora,
                )
                .on_conflict_do_nothing(
                    index_elements=["tipo", "insumo_id"], index_where=text("abierta")
                )
                .returning(Alerta.id)
            )
            if nueva is not None:  # None: ya estaba abierta (otra transacción la abrió)
                cambios.append(("alerta.creada", session.get_one(Alerta, nueva)))
        elif accion is Accion.ACTUALIZAR and actual is not None:
            actual.valor = saldo
            actual.actualizada_en = ahora
            cambios.append(("alerta.actualizada", actual))
        elif accion is Accion.CERRAR and actual is not None:
            actual.abierta = False
            actual.valor = saldo
            actual.actualizada_en = ahora
            actual.cerrada_en = ahora
            cambios.append(("alerta.cerrada", actual))
    session.flush()
    vistas = []
    for tipo, alerta in cambios:
        v = _vista(alerta, insumos)
        vistas.append(v)
        eventos.publicar(session, tipo=tipo, canal=CANAL, payload=serializar(v))
    return vistas


def listar_alertas(session: Session, abiertas: bool | None = None) -> list[AlertaVista]:
    """Más nuevas primero. `abiertas=True` solo abiertas, False solo cerradas, None todas."""
    q = select(Alerta).order_by(Alerta.id.desc())
    if abiertas is not None:
        q = q.where(Alerta.abierta.is_(abiertas))
    insumos = {i.id: i for i in catalogo.listar_insumos(session)}
    return [_vista(a, insumos) for a in session.scalars(q)]
