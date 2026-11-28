"""Casos de uso de costeo: tabla de márgenes y registro de precios con recálculo."""
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from cba import catalogo, compras
from cba.costeo.domain.calculo import PrecioFaltante, costo_receta, margen_pct
from cba.costeo.infra.models import CambioCosto
from cba.shared.errores import ErrorDeDominio
from cba.shared.unidades import precio_a_unidad_base


@dataclass(frozen=True)
class FilaCosto:
    """Valores EXACTOS; redondear solo al presentar (ver http/esquemas)."""

    producto_id: str
    nombre: str
    categoria: str
    area: str
    precio_venta: Decimal
    costo: Decimal
    margen_pct: Decimal


@dataclass(frozen=True)
class ProductoAfectado:
    antes: FilaCosto
    despues: FilaCosto


@dataclass(frozen=True)
class ResultadoPrecio:
    precio_id: int
    insumo_id: str
    proveedor_id: str
    precio_unitario: Decimal  # Bs por unidad base
    vigente_desde: datetime
    afectados: list[ProductoAfectado]


def _tabla(session: Session, precios: dict[str, Decimal]) -> list[FilaCosto]:
    recetas = catalogo.recetas_por_producto(session)
    filas = []
    for p in catalogo.listar_menu(session):
        lineas = [(r.insumo_id, r.cantidad) for r in recetas.get(p.id, [])]
        try:
            costo = costo_receta(lineas, precios)
        except PrecioFaltante as exc:
            raise ErrorDeDominio(
                "precio_faltante",
                f"No se puede costear {p.id}: {exc}.",
                {"producto_id": p.id, "insumo_id": exc.insumo_id},
                status=409,
            ) from exc
        filas.append(
            FilaCosto(
                p.id, p.nombre, p.categoria, p.area, p.precio_venta, costo,
                margen_pct(p.precio_venta, costo),
            )
        )
    return filas


def tabla_margenes(session: Session, ahora: datetime | None = None) -> list[FilaCosto]:
    """Costo y margen de cada producto activo con el costo de reposición vigente."""
    ahora = ahora or datetime.now(UTC)
    precios = compras.precios_vigentes(session, ahora, catalogo.proveedores_preferidos(session))
    return _tabla(session, precios)


def costo_producto(
    session: Session, producto_id: str, ahora: datetime | None = None
) -> FilaCosto:
    for fila in tabla_margenes(session, ahora):
        if fila.producto_id == producto_id:
            return fila
    raise ErrorDeDominio(
        "producto_no_encontrado", f"Producto {producto_id} no existe o está inactivo.",
        {"producto_id": producto_id}, status=404,
    )


def registrar_precio_y_recalcular(
    session: Session,
    *,
    insumo_id: str,
    proveedor_id: str,
    precio: Decimal,
    unidad_precio: str,
    vigente_desde: datetime | None = None,
    registrado_por: str | None = None,
    origen: str = "manual",
) -> ResultadoPrecio:
    """Registra el precio (lo vuelve vigente), recalcula los productos afectados y guarda
    el antes y el después en `costeo_cambio`. Todo en la transacción del llamador."""
    insumo = catalogo.obtener_insumo(session, insumo_id)
    if insumo is None:
        raise ErrorDeDominio(
            "insumo_no_encontrado", f"Insumo {insumo_id} no existe.",
            {"insumo_id": insumo_id}, status=404,
        )
    if not compras.existe_proveedor(session, proveedor_id):
        raise ErrorDeDominio(
            "proveedor_no_encontrado", f"Proveedor {proveedor_id} no existe.",
            {"proveedor_id": proveedor_id}, status=404,
        )
    unitario = precio_a_unidad_base(precio, unidad_precio, insumo.unidad)
    vigente_desde = vigente_desde or datetime.now(UTC)
    # "ahora" del cálculo = el instante en que el precio nuevo empieza a regir
    corte = max(vigente_desde, datetime.now(UTC))
    antes_precios = compras.precios_vigentes(
        session, corte, catalogo.proveedores_preferidos(session)
    )
    antes = {f.producto_id: f for f in _tabla(session, antes_precios)}

    registro, _ = compras.registrar_precio(
        session,
        insumo_id=insumo_id,
        proveedor_id=proveedor_id,
        precio_unitario=unitario,
        vigente_desde=vigente_desde,
        origen=origen,
        registrado_por=registrado_por,
    )
    despues = {f.producto_id: f for f in tabla_margenes(session, corte)}

    afectados = []
    for producto_id in catalogo.productos_que_usan(session, insumo_id):
        if producto_id not in antes:
            continue
        a, d = antes[producto_id], despues[producto_id]
        afectados.append(ProductoAfectado(a, d))
        session.add(
            CambioCosto(
                precio_insumo_id=registro.id,
                producto_id=producto_id,
                precio_venta=a.precio_venta,
                costo_antes=a.costo,
                costo_despues=d.costo,
                origen=origen,
            )
        )
    session.flush()
    return ResultadoPrecio(
        registro.id, insumo_id, proveedor_id, registro.precio_unitario,
        registro.vigente_desde, afectados,
    )
