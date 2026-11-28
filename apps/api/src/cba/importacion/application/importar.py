"""Importación idempotente de data/oficial. Todo en una sola transacción: o entra todo o nada."""
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import inspect
from sqlalchemy.orm import Session

from cba import catalogo, compras, inventario, pedidos
from cba.importacion.domain.validacion import Informe, Plan, validar
from cba.importacion.infra.lector_csv import ArchivoFaltante, leer_paquete  # noqa: F401

ORIGEN = "oficial"


class ImportacionInvalida(Exception):
    def __init__(self, informe: Informe):
        super().__init__("El paquete oficial no pasa la validación")
        self.informe = informe


class EsquemaSinMigrar(Exception):
    pass


@dataclass
class Resultado:
    informe: Informe
    creados: Counter = field(default_factory=Counter)
    existentes: Counter = field(default_factory=Counter)

    def texto(self) -> str:
        lineas = [self.informe.texto(), "\nImportación (creados / ya existían)"]
        for clave in sorted(set(self.creados) | set(self.existentes)):
            lineas.append(f"  {clave}: {self.creados[clave]} / {self.existentes[clave]}")
        return "\n".join(lineas)


def validar_carpeta(carpeta: Path) -> tuple[Plan | None, Informe]:
    return validar(leer_paquete(carpeta))


def importar_plan(session: Session, plan: Plan, informe: Informe) -> Resultado:
    res = Resultado(informe)

    def anotar(clave: str, creado: bool) -> None:
        (res.creados if creado else res.existentes)[clave] += 1

    for p in plan.proveedores:
        anotar("proveedores", compras.upsert_proveedor(session, id=p.id, nombre=p.nombre,
                                                       origen=ORIGEN))
    preferido = {i.id: i.proveedor_id for i in plan.insumos}
    for i in plan.insumos:
        anotar("insumos", catalogo.upsert_insumo(
            session, id=i.id, nombre=i.nombre, unidad=i.unidad, stock_minimo=i.stock_minimo,
            proveedor_preferido_id=preferido[i.id], origen=ORIGEN))
    for p in plan.productos:
        anotar("productos", catalogo.upsert_producto(
            session, id=p.id, nombre=p.nombre, categoria=p.categoria, area=p.area,
            precio_venta=p.precio, origen=ORIGEN))
    for producto_id, lineas in plan.recetas.items():
        catalogo.reemplazar_receta(session, producto_id, lineas)
        res.existentes["recetas_reescritas"] += 1

    # Precios: historia del paquete + costo inicial de cada insumo vigente a la apertura.
    for p in plan.precios:
        _, creado = compras.registrar_precio(
            session, insumo_id=p.insumo_id, proveedor_id=p.proveedor_id,
            precio_unitario=p.precio, vigente_desde=p.vigente_desde, origen=ORIGEN,
            registrado_por="seed", estado="referencia" if p.como_referencia else "aplicado",
            referencia_externa=p.codigo, observacion=p.observacion[:200])
        anotar("precios_historicos", creado)
    for i in plan.insumos:
        _, creado = compras.registrar_precio(
            session, insumo_id=i.id, proveedor_id=i.proveedor_id, precio_unitario=i.costo_inicial,
            vigente_desde=plan.fecha_apertura, origen=ORIGEN, registrado_por="seed",
            referencia_externa=f"INI-{i.id}", observacion="costo unitario inicial (03)")
        anotar("precios_iniciales", creado)

    # Saldo de apertura (NO se descuentan pedidos ni mermas históricos).
    vigentes = compras.precios_vigentes(session, plan.fecha_apertura, preferido)
    for i in plan.insumos:
        anotar("saldos_iniciales", inventario.registrar_saldo_inicial(
            session, insumo_id=i.id, cantidad=i.stock_inicial,
            costo_unitario=vigentes.get(i.id), origen=ORIGEN))

    for p in plan.pedidos_historicos:
        anotar("pedidos_historicos", pedidos.importar_pedido_historico(
            session, codigo=p.codigo, creado_en=p.creado_en, modalidad=p.modalidad, mesa=p.mesa,
            estado=p.estado, items=p.items, origen=ORIGEN))
    for m in plan.mermas:
        anotar("mermas_historicas", inventario.importar_merma_historica(
            session, codigo=m.codigo, fecha=m.fecha, insumo_id=m.insumo_id, cantidad=m.cantidad,
            motivo=m.motivo, origen=ORIGEN))
    return res


def importar_oficial(session: Session, carpeta: Path) -> Resultado:
    """Valida el paquete y lo importa. Si hay errores lanza ImportacionInvalida sin escribir."""
    tablas = inspect(session.get_bind()).get_table_names()
    # Solo verifica que las migraciones corrieron (no escribe stock): usa tablas de catálogo.
    if "producto" not in tablas or "insumo" not in tablas:
        raise EsquemaSinMigrar("Faltan tablas. Ejecuta primero: make migrate")
    plan, informe = validar_carpeta(carpeta)
    if plan is None:
        raise ImportacionInvalida(informe)
    return importar_plan(session, plan, informe)
