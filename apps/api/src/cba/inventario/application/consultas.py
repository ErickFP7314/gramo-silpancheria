"""Lecturas de inventario para la API: saldos con mínimos y kardex con saldo acumulado."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from cba import catalogo
from cba.inventario.infra.models import InventarioSaldo, MovimientoInventario


@dataclass(frozen=True)
class SaldoDetalle:
    insumo_id: str
    nombre: str
    unidad: str
    cantidad: Decimal
    stock_minimo: Decimal
    bajo_minimo: bool
    actualizado_en: datetime | None


@dataclass(frozen=True)
class MovimientoKardex:
    id: int
    insumo_id: str
    tipo: str
    cantidad: Decimal
    saldo: Decimal  # saldo acumulado del insumo después de este movimiento
    costo_unitario: Decimal | None
    referencia_tipo: str | None
    referencia_id: str | None
    origen: str
    creado_en: datetime
    creado_por: str | None


def saldos_detalle(session: Session) -> list[SaldoDetalle]:
    """Un renglón por insumo del catálogo (en orden de id), con su mínimo."""
    filas = {s.insumo_id: s for s in session.scalars(select(InventarioSaldo))}
    out = []
    for ins in catalogo.listar_insumos(session):
        fila = filas.get(ins.id)
        cantidad = fila.cantidad if fila else Decimal("0")
        out.append(
            SaldoDetalle(
                ins.id, ins.nombre, ins.unidad, cantidad, ins.stock_minimo,
                cantidad < ins.stock_minimo, fila.actualizado_en if fila else None,
            )
        )
    return out


def kardex(
    session: Session, insumo_id: str | None = None, antes_de: int | None = None,
    limite: int = 200,
) -> list[MovimientoKardex]:
    """Movimientos del más nuevo al más viejo, paginados por cursor (`antes_de` = id más
    viejo ya visto). El saldo acumulado se calcula en orden cronológico."""
    m = MovimientoInventario
    acumulado = func.sum(m.cantidad).over(partition_by=m.insumo_id, order_by=m.id)
    base = select(
        m.id, m.insumo_id, m.tipo, m.cantidad, acumulado.label("saldo"), m.costo_unitario,
        m.referencia_tipo, m.referencia_id, m.origen, m.creado_en, m.creado_por,
    )
    if insumo_id:
        base = base.where(m.insumo_id == insumo_id)
    sub = base.subquery()
    q = select(sub).order_by(sub.c.id.desc()).limit(limite)
    if antes_de is not None:
        q = q.where(sub.c.id < antes_de)
    return [MovimientoKardex(*fila) for fila in session.execute(q)]
