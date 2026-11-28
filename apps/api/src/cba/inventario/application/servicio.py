"""Kardex: único punto donde cambia el stock. F04 agrega consumo, reverso, compra y conteo."""
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from cba.inventario.infra.models import InventarioSaldo, Merma, MovimientoInventario
from cba.shared.dinero import a_decimal
from cba.shared.errores import ErrorDeDominio


@dataclass(frozen=True)
class MovimientoVista:
    id: int
    insumo_id: str
    tipo: str
    cantidad: Decimal
    costo_unitario: Decimal | None
    origen: str


def _aplicar_movimiento(
    session: Session,
    *,
    insumo_id: str,
    tipo: str,
    cantidad: Decimal,
    costo_unitario: Decimal | None,
    referencia_tipo: str | None,
    referencia_id: str | None,
    origen: str,
    creado_por: str | None,
) -> MovimientoInventario:
    """Inserta el movimiento y actualiza el saldo en la misma transacción del llamador."""
    saldo = session.scalar(
        select(InventarioSaldo)
        .where(InventarioSaldo.insumo_id == insumo_id)
        .with_for_update()
        .execution_options(populate_existing=True)  # valor fresco tras esperar el candado
    )
    if saldo is None:
        saldo = InventarioSaldo(insumo_id=insumo_id, cantidad=Decimal("0"))
        session.add(saldo)
    mov = MovimientoInventario(
        insumo_id=insumo_id,
        tipo=tipo,
        cantidad=cantidad,
        costo_unitario=costo_unitario,
        referencia_tipo=referencia_tipo,
        referencia_id=referencia_id,
        origen=origen,
        creado_por=creado_por,
    )
    session.add(mov)
    saldo.cantidad = saldo.cantidad + cantidad
    saldo.actualizado_en = datetime.now(UTC)
    session.flush()
    return mov


def registrar_saldo_inicial(
    session: Session,
    *,
    insumo_id: str,
    cantidad: Decimal | int | str,
    costo_unitario: Decimal | None = None,
    origen: str = "oficial",
    creado_por: str | None = "seed",
    referencia_id: str = "apertura",
) -> bool:
    """Registra el saldo de APERTURA de un insumo (movimiento `saldo_inicial`).

    Idempotente: si el insumo ya tiene su saldo inicial no hace nada y devuelve False.
    La historia previa (pedidos, mermas) no se descuenta: ya está reflejada en este saldo.
    """
    qty = a_decimal(cantidad)
    if qty < 0:
        raise ErrorDeDominio(
            "saldo_inicial_negativo", f"Saldo inicial negativo para {insumo_id}: {qty}."
        )
    ya = session.scalar(
        select(MovimientoInventario.id).where(
            MovimientoInventario.insumo_id == insumo_id,
            MovimientoInventario.tipo == "saldo_inicial",
        )
    )
    if ya is not None:
        return False
    _aplicar_movimiento(
        session,
        insumo_id=insumo_id,
        tipo="saldo_inicial",
        cantidad=qty,
        costo_unitario=costo_unitario,
        referencia_tipo="apertura",
        referencia_id=referencia_id,
        origen=origen,
        creado_por=creado_por,
    )
    return True


def saldo(session: Session, insumo_id: str) -> Decimal:
    """Saldo actual del insumo (0 si nunca tuvo movimientos)."""
    fila = session.get(InventarioSaldo, insumo_id)
    return fila.cantidad if fila else Decimal("0")


def saldos(session: Session) -> dict[str, Decimal]:
    return {
        r.insumo_id: r.cantidad
        for r in session.scalars(select(InventarioSaldo).order_by(InventarioSaldo.insumo_id))
    }


def saldo_por_kardex(session: Session, insumo_id: str) -> Decimal:
    """Suma de movimientos: debe coincidir siempre con `saldo` (invariante de F04)."""
    total = sum(
        session.scalars(
            select(MovimientoInventario.cantidad).where(MovimientoInventario.insumo_id == insumo_id)
        ),
        Decimal("0"),
    )
    return Decimal(total)


def listar_movimientos(session: Session, insumo_id: str) -> list[MovimientoVista]:
    q = (
        select(MovimientoInventario)
        .where(MovimientoInventario.insumo_id == insumo_id)
        .order_by(MovimientoInventario.id)
    )
    return [
        MovimientoVista(m.id, m.insumo_id, m.tipo, m.cantidad, m.costo_unitario, m.origen)
        for m in session.scalars(q)
    ]


def importar_merma_historica(
    session: Session,
    *,
    codigo: str,
    fecha: date,
    insumo_id: str,
    cantidad: Decimal,
    motivo: str,
    origen: str = "oficial",
) -> bool:
    """Guarda una merma anterior a la apertura SOLO como historia (sin movimiento de kardex)."""
    if session.scalar(select(Merma.id).where(Merma.codigo == codigo)) is not None:
        return False
    session.add(
        Merma(
            codigo=codigo,
            fecha=fecha,
            insumo_id=insumo_id,
            cantidad=cantidad,
            motivo=motivo,
            origen=origen,
        )
    )
    session.flush()
    return True


def contar_mermas_historicas(session: Session) -> int:
    return len(list(session.scalars(select(Merma.id))))
