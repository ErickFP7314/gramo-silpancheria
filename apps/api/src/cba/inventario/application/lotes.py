"""Movimientos en lote (consumo de un pedido y su reverso) con bloqueo ordenado.

Receta para que N pedidos simultáneos den lo mismo que en serie (regla 2):
1. Bloquear TODOS los saldos implicados en UNA consulta `SELECT ... FOR UPDATE` ordenada
   por insumo_id. Dos transacciones siempre piden los candados en el mismo orden, así que
   ninguna espera a otra que la espera a ella (sin deadlocks).
2. Con los candados tomados, leer el saldo fresco (populate_existing), insertar el
   movimiento de kardex (append-only) y actualizar el saldo materializado.
3. Evaluar alertas de stock mínimo con los saldos nuevos, aún con los candados.
Todo ocurre en la transacción del llamador: o entra completo o no entra nada.
El stock negativo se permite (D07): se registra y la alerta lo hace visible.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from cba import alertas
from cba.inventario.infra.models import InventarioSaldo, MovimientoInventario
from cba.shared.dinero import a_decimal
from cba.shared.errores import ErrorDeDominio

CONSUMO = "consumo_venta"
REVERSO = "reverso_venta"


@dataclass(frozen=True)
class CambioSaldo:
    insumo_id: str
    antes: Decimal
    movimiento: Decimal  # con signo
    despues: Decimal


def _bloquear_saldos(session: Session, insumo_ids: list[str]) -> dict[str, InventarioSaldo]:
    """SELECT ... FOR UPDATE de los saldos, en orden de insumo_id (evita deadlocks)."""
    ids = sorted(set(insumo_ids))
    q = (
        select(InventarioSaldo)
        .where(InventarioSaldo.insumo_id.in_(ids))
        .order_by(InventarioSaldo.insumo_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    filas = {s.insumo_id: s for s in session.scalars(q)}
    faltan = [i for i in ids if i not in filas]
    if faltan:  # insumo sin saldo todavía: se crea en 0 y se vuelve a bloquear todo en orden
        session.execute(
            pg_insert(InventarioSaldo)
            .values([{"insumo_id": i, "cantidad": Decimal("0")} for i in faltan])
            .on_conflict_do_nothing()
        )
        filas = {s.insumo_id: s for s in session.scalars(q)}
    return filas


def _aplicar_lote(
    session: Session,
    *,
    tipo: str,
    deltas: Mapping[str, Decimal],
    costos: Mapping[str, Decimal | None],
    referencia_tipo: str,
    referencia_id: str,
    origen: str,
    creado_por: str | None,
) -> list[CambioSaldo]:
    deltas = {k: v for k, v in deltas.items() if v != 0}
    if not deltas:
        return []
    saldos = _bloquear_saldos(session, list(deltas))
    ahora = datetime.now(UTC)
    cambios = []
    for insumo_id in sorted(deltas):
        fila = saldos[insumo_id]
        antes = fila.cantidad
        delta = deltas[insumo_id]
        session.add(
            MovimientoInventario(
                insumo_id=insumo_id,
                tipo=tipo,
                cantidad=delta,
                costo_unitario=costos.get(insumo_id),
                referencia_tipo=referencia_tipo,
                referencia_id=referencia_id,
                origen=origen,
                creado_por=creado_por,
            )
        )
        fila.cantidad = antes + delta
        fila.actualizado_en = ahora
        cambios.append(CambioSaldo(insumo_id, antes, delta, fila.cantidad))
    session.flush()
    alertas.evaluar_stock_minimo(session, {c.insumo_id: c.despues for c in cambios})
    return cambios


def registrar_consumo(
    session: Session,
    *,
    cantidades: Mapping[str, Decimal | int | str],
    referencia_tipo: str,
    referencia_id: str,
    costos: Mapping[str, Decimal | None] | None = None,
    origen: str = "manual",
    creado_por: str | None = None,
) -> list[CambioSaldo]:
    """Descuenta `cantidades` (positivas, en unidad base) como movimientos `consumo_venta`."""
    deltas: dict[str, Decimal] = {}
    for insumo_id, cantidad in cantidades.items():
        valor = a_decimal(cantidad)
        if valor < 0:
            raise ErrorDeDominio(
                "consumo_negativo", f"Consumo negativo para {insumo_id}: {valor}.",
                {"insumo_id": insumo_id},
            )
        deltas[insumo_id] = -valor
    return _aplicar_lote(
        session, tipo=CONSUMO, deltas=deltas, costos=costos or {},
        referencia_tipo=referencia_tipo, referencia_id=referencia_id,
        origen=origen, creado_por=creado_por,
    )


def revertir_consumo(
    session: Session,
    *,
    referencia_tipo: str,
    referencia_id: str,
    origen: str = "manual",
    creado_por: str | None = None,
) -> list[CambioSaldo]:
    """Devuelve al stock lo consumido por la referencia con movimientos `reverso_venta`.

    Nunca borra: inserta el movimiento contrario. Es idempotente: suma consumo y reversos
    previos de la misma referencia y solo revierte lo que siga neto.
    """
    q = (
        select(
            MovimientoInventario.insumo_id,
            func.sum(MovimientoInventario.cantidad),
            func.max(MovimientoInventario.costo_unitario),
        )
        .where(
            MovimientoInventario.referencia_tipo == referencia_tipo,
            MovimientoInventario.referencia_id == referencia_id,
            MovimientoInventario.tipo.in_((CONSUMO, REVERSO)),
        )
        .group_by(MovimientoInventario.insumo_id)
    )
    deltas: dict[str, Decimal] = {}
    costos: dict[str, Decimal | None] = {}
    for insumo_id, neto, costo in session.execute(q):
        deltas[insumo_id] = -neto
        costos[insumo_id] = costo
    return _aplicar_lote(
        session, tipo=REVERSO, deltas=deltas, costos=costos,
        referencia_tipo=referencia_tipo, referencia_id=referencia_id,
        origen=origen, creado_por=creado_por,
    )
