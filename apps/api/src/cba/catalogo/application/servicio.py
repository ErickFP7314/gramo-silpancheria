"""Casos de uso del catálogo. Las funciones reciben la Session: la transacción es del llamador."""
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from cba.catalogo.infra.models import Insumo, Producto, RecetaLinea


@dataclass(frozen=True)
class ProductoVista:
    id: str
    nombre: str
    categoria: str
    area: str
    precio_venta: Decimal
    activo: bool


@dataclass(frozen=True)
class InsumoVista:
    id: str
    nombre: str
    unidad: str
    stock_minimo: Decimal
    proveedor_preferido_id: str | None


@dataclass(frozen=True)
class LineaRecetaVista:
    insumo_id: str
    cantidad: Decimal


def _producto(p: Producto) -> ProductoVista:
    return ProductoVista(p.id, p.nombre, p.categoria, p.area, p.precio_venta, p.activo)


def _insumo(i: Insumo) -> InsumoVista:
    return InsumoVista(i.id, i.nombre, i.unidad, i.stock_minimo, i.proveedor_preferido_id)


def listar_menu(session: Session, solo_activos: bool = True) -> list[ProductoVista]:
    q = select(Producto).order_by(Producto.id)
    if solo_activos:
        q = q.where(Producto.activo.is_(True))
    return [_producto(p) for p in session.scalars(q)]


def obtener_producto(session: Session, producto_id: str) -> ProductoVista | None:
    p = session.get(Producto, producto_id)
    return _producto(p) if p else None


def listar_insumos(session: Session) -> list[InsumoVista]:
    return [_insumo(i) for i in session.scalars(select(Insumo).order_by(Insumo.id))]


def obtener_insumo(session: Session, insumo_id: str) -> InsumoVista | None:
    i = session.get(Insumo, insumo_id)
    return _insumo(i) if i else None


def obtener_receta(session: Session, producto_id: str) -> list[LineaRecetaVista]:
    q = (
        select(RecetaLinea)
        .where(RecetaLinea.producto_id == producto_id)
        .order_by(RecetaLinea.insumo_id)
    )
    return [LineaRecetaVista(r.insumo_id, r.cantidad) for r in session.scalars(q)]


def recetas_por_producto(session: Session) -> dict[str, list[LineaRecetaVista]]:
    """Todas las recetas en una consulta (para la tabla de costos)."""
    out: dict[str, list[LineaRecetaVista]] = {}
    q = select(RecetaLinea).order_by(RecetaLinea.producto_id, RecetaLinea.insumo_id)
    for r in session.scalars(q):
        out.setdefault(r.producto_id, []).append(LineaRecetaVista(r.insumo_id, r.cantidad))
    return out


def proveedores_preferidos(session: Session) -> dict[str, str]:
    q = select(Insumo.id, Insumo.proveedor_preferido_id).where(
        Insumo.proveedor_preferido_id.is_not(None)
    )
    return {i: p for i, p in session.execute(q)}


def productos_que_usan(session: Session, insumo_id: str) -> list[str]:
    q = select(RecetaLinea.producto_id).where(RecetaLinea.insumo_id == insumo_id)
    return sorted(session.scalars(q))


# --- Escritura idempotente (importación) -------------------------------------------------


def upsert_insumo(
    session: Session,
    *,
    id: str,
    nombre: str,
    unidad: str,
    stock_minimo: Decimal,
    proveedor_preferido_id: str | None,
    origen: str = "oficial",
) -> bool:
    """Crea o actualiza. Devuelve True si creó."""
    fila = session.get(Insumo, id)
    creado = fila is None
    if fila is None:
        fila = Insumo(id=id)
        session.add(fila)
    fila.nombre = nombre
    fila.unidad = unidad
    fila.stock_minimo = stock_minimo
    fila.proveedor_preferido_id = proveedor_preferido_id
    fila.origen = origen
    session.flush()
    return creado


def upsert_producto(
    session: Session,
    *,
    id: str,
    nombre: str,
    categoria: str,
    area: str,
    precio_venta: Decimal,
    origen: str = "oficial",
) -> bool:
    fila = session.get(Producto, id)
    creado = fila is None
    if fila is None:
        fila = Producto(id=id, activo=True)
        session.add(fila)
    fila.nombre = nombre
    fila.categoria = categoria
    fila.area = area
    fila.precio_venta = precio_venta
    fila.origen = origen
    session.flush()
    return creado


def reemplazar_receta(
    session: Session, producto_id: str, lineas: Iterable[tuple[str, Decimal]] | Mapping
) -> int:
    """Deja la receta exactamente como `lineas` [(insumo_id, cantidad)]. Devuelve nº de líneas."""
    pares = list(lineas.items()) if isinstance(lineas, Mapping) else list(lineas)
    session.execute(delete(RecetaLinea).where(RecetaLinea.producto_id == producto_id))
    for insumo_id, cantidad in pares:
        session.add(RecetaLinea(producto_id=producto_id, insumo_id=insumo_id, cantidad=cantidad))
    session.flush()
    return len(pares)
