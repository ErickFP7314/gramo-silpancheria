"""Proveedores y precios. Precio vigente = último precio aplicado con vigente_desde <= ahora."""
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from cba.compras.infra.models import PrecioInsumo, Proveedor
from cba.shared.dinero import a_decimal
from cba.shared.errores import ErrorDeDominio


@dataclass(frozen=True)
class PrecioVista:
    id: int
    insumo_id: str
    proveedor_id: str
    precio_unitario: Decimal  # Bs por unidad base (g, ml, unid)
    vigente_desde: datetime
    estado: str
    origen: str


def _vista(p: PrecioInsumo) -> PrecioVista:
    return PrecioVista(
        p.id, p.insumo_id, p.proveedor_id, p.precio_unitario, p.vigente_desde, p.estado, p.origen
    )


def upsert_proveedor(session: Session, *, id: str, nombre: str, origen: str = "oficial") -> bool:
    fila = session.get(Proveedor, id)
    creado = fila is None
    if fila is None:
        fila = Proveedor(id=id)
        session.add(fila)
    fila.nombre = nombre
    fila.origen = origen
    session.flush()
    return creado


def existe_proveedor(session: Session, proveedor_id: str) -> bool:
    return session.get(Proveedor, proveedor_id) is not None


def registrar_precio(
    session: Session,
    *,
    insumo_id: str,
    proveedor_id: str,
    precio_unitario: Decimal | int | str,
    vigente_desde: datetime | None = None,
    origen: str = "manual",
    registrado_por: str | None = None,
    estado: str = "aplicado",
    referencia_externa: str | None = None,
    observacion: str | None = None,
) -> tuple[PrecioVista, bool]:
    """Registra un precio por unidad base. Con `estado='aplicado'` pasa a ser el vigente.

    Idempotente por `referencia_externa` (importación): devuelve (precio, creado).
    """
    precio = a_decimal(precio_unitario)
    if precio <= 0:
        raise ErrorDeDominio("precio_invalido", "El precio debe ser mayor que cero.")
    if referencia_externa:
        previo = session.scalar(
            select(PrecioInsumo).where(PrecioInsumo.referencia_externa == referencia_externa)
        )
        if previo is not None:
            return _vista(previo), False
    fila = PrecioInsumo(
        insumo_id=insumo_id,
        proveedor_id=proveedor_id,
        precio_unitario=precio,
        vigente_desde=vigente_desde or datetime.now(UTC),
        estado=estado,
        origen=origen,
        registrado_por=registrado_por,
        referencia_externa=referencia_externa,
        observacion=observacion,
    )
    session.add(fila)
    session.flush()
    return _vista(fila), True


def precios_vigentes(
    session: Session,
    ahora: datetime | None = None,
    preferidos: Mapping[str, str] | None = None,
) -> dict[str, Decimal]:
    """Costo de reposición por insumo (Bs por unidad base).

    Si hay varios proveedores se usa el preferido del insumo; si este no tiene precio,
    el más reciente de cualquiera.
    """
    ahora = ahora or datetime.now(UTC)
    q = (
        select(PrecioInsumo)
        .where(PrecioInsumo.estado == "aplicado", PrecioInsumo.vigente_desde <= ahora)
        .order_by(PrecioInsumo.vigente_desde.desc(), PrecioInsumo.id.desc())
    )
    por_insumo: dict[str, list[PrecioInsumo]] = {}
    for fila in session.scalars(q):
        por_insumo.setdefault(fila.insumo_id, []).append(fila)
    out: dict[str, Decimal] = {}
    for insumo_id, filas in por_insumo.items():
        pref = (preferidos or {}).get(insumo_id)
        elegido = next((f for f in filas if f.proveedor_id == pref), filas[0])
        out[insumo_id] = elegido.precio_unitario
    return out


def precio_vigente(
    session: Session,
    insumo_id: str,
    ahora: datetime | None = None,
    preferidos: Mapping[str, str] | None = None,
) -> Decimal | None:
    return precios_vigentes(session, ahora, preferidos).get(insumo_id)


def historial_precios(session: Session, insumo_id: str) -> list[PrecioVista]:
    q = (
        select(PrecioInsumo)
        .where(PrecioInsumo.insumo_id == insumo_id)
        .order_by(PrecioInsumo.vigente_desde, PrecioInsumo.id)
    )
    return [_vista(p) for p in session.scalars(q)]
