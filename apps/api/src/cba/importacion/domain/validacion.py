"""Validación pura del paquete oficial: de filas crudas de CSV a un plan tipado + informe.

Sin I/O ni base de datos. Los errores bloquean la importación; las advertencias y notas
documentan las rarezas conocidas del paquete (12 vs 13 insumos, PH-04, PED-101..103).
"""
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

UNIDADES = {"g", "ml", "unid"}
CATEGORIAS = {"Platos", "Bebidas"}
AREAS = {"Cocina", "Barra"}
MODALIDADES = {"Mesa": "mesa", "Para llevar": "para_llevar"}
ESTADOS = {
    "Pendiente": "pendiente",
    "En preparación": "en_preparacion",
    "Listo": "listo",
    "Entregado": "entregado",
}
TZ_BOLIVIA = timezone(timedelta(hours=-4))
# El saldo de data/oficial/05_inventario.csv es el de apertura del 2026-11-28 00:00.
FECHA_APERTURA = datetime(2026, 11, 28, 0, 0, tzinfo=TZ_BOLIVIA)

ARCHIVOS = {
    "menu": "01_menu.csv",
    "recetas": "02_recetas.csv",
    "insumos": "03_proveedores_insumos.csv",
    "precios": "04_precios_historicos.csv",
    "inventario": "05_inventario.csv",
    "pedidos": "06_pedidos_ventas.csv",
    "mermas": "07_mermas.csv",
}

Fila = dict[str, str]  # una fila de CSV; la clave "_linea" trae el número de línea


@dataclass(frozen=True)
class ProveedorD:
    id: str
    nombre: str


@dataclass(frozen=True)
class InsumoD:
    id: str
    nombre: str
    unidad: str
    proveedor_id: str
    costo_inicial: Decimal
    stock_inicial: Decimal
    stock_minimo: Decimal


@dataclass(frozen=True)
class ProductoD:
    id: str
    nombre: str
    categoria: str
    area: str
    precio: Decimal


@dataclass(frozen=True)
class PrecioD:
    codigo: str
    insumo_id: str
    proveedor_id: str
    vigente_desde: datetime
    precio: Decimal  # por unidad base
    observacion: str
    como_referencia: bool  # True: se guarda sin volverse vigente (PH-04)


@dataclass(frozen=True)
class PedidoD:
    codigo: str
    creado_en: datetime
    modalidad: str
    mesa: int | None
    estado: str
    items: dict[str, tuple[int, Decimal]]


@dataclass(frozen=True)
class MermaD:
    codigo: str
    fecha: date
    insumo_id: str
    cantidad: Decimal
    motivo: str


@dataclass(frozen=True)
class Plan:
    proveedores: list[ProveedorD]
    insumos: list[InsumoD]
    productos: list[ProductoD]
    recetas: dict[str, list[tuple[str, Decimal]]]
    precios: list[PrecioD]
    pedidos_historicos: list[PedidoD]
    mermas: list[MermaD]
    fecha_apertura: datetime = FECHA_APERTURA


@dataclass
class Informe:
    errores: list[str] = field(default_factory=list)
    advertencias: list[str] = field(default_factory=list)
    notas: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errores

    def texto(self) -> str:
        partes = ["Informe de validación del paquete oficial"]
        for titulo, items in (
            ("ERRORES (bloquean la importación)", self.errores),
            ("ADVERTENCIAS", self.advertencias),
            ("NOTAS", self.notas),
        ):
            if items:
                partes.append(f"\n{titulo}")
                partes.extend(f"  - {i}" for i in items)
        partes.append("\nResultado: " + ("VÁLIDO" if self.ok else "INVÁLIDO, no se importó nada"))
        return "\n".join(partes)


class _Lector:
    """Acumula errores con archivo:línea para que el mensaje diga dónde arreglar."""

    def __init__(self, informe: Informe):
        self.informe = informe

    def _err(self, archivo: str, fila: Fila, msg: str) -> None:
        self.informe.errores.append(f"{archivo}:{fila.get('_linea', '?')}: {msg}")

    def texto(self, archivo: str, fila: Fila, col: str) -> str | None:
        v = (fila.get(col) or "").strip()
        if not v:
            self._err(archivo, fila, f"falta el valor de '{col}'")
            return None
        return v

    def decimal(
        self, archivo: str, fila: Fila, col: str, *, positivo: bool = False
    ) -> Decimal | None:
        v = self.texto(archivo, fila, col)
        if v is None:
            return None
        try:
            d = Decimal(v)
        except InvalidOperation:
            self._err(archivo, fila, f"'{col}'={v!r} no es un número")
            return None
        if not d.is_finite() or d < 0 or (positivo and d == 0):
            self._err(archivo, fila, f"'{col}'={v} debe ser {'> 0' if positivo else '>= 0'}")
            return None
        return d

    def fecha(self, archivo: str, fila: Fila, col: str) -> datetime | None:
        v = self.texto(archivo, fila, col)
        if v is None:
            return None
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
            try:
                return datetime.strptime(v, fmt).replace(tzinfo=TZ_BOLIVIA)
            except ValueError:
                continue
        self._err(archivo, fila, f"'{col}'={v!r} no es una fecha (AAAA-MM-DD o AAAA-MM-DD HH:MM)")
        return None


def validar(datos: dict[str, list[Fila]]) -> tuple[Plan | None, Informe]:
    """`datos`: clave de ARCHIVOS -> filas. Devuelve (plan, informe); plan None si hay errores."""
    inf = Informe()
    lec = _Lector(inf)
    A = ARCHIVOS

    # --- Proveedores e insumos (03) + inventario (05) ---
    proveedores: dict[str, ProveedorD] = {}
    insumos_03: dict[str, Fila] = {}
    for f in datos["insumos"]:
        a = A["insumos"]
        iid = lec.texto(a, f, "id_insumo")
        pid = lec.texto(a, f, "id_proveedor")
        pnom = lec.texto(a, f, "proveedor")
        if pid and pnom:
            if pid in proveedores and proveedores[pid].nombre != pnom:
                inf.errores.append(
                    f"{a}:{f['_linea']}: el proveedor {pid} aparece con dos nombres distintos"
                )
            proveedores.setdefault(pid, ProveedorD(pid, pnom))
        if iid:
            if iid in insumos_03:
                inf.errores.append(f"{a}:{f['_linea']}: insumo {iid} duplicado")
            insumos_03[iid] = f
    inv_05: dict[str, Fila] = {}
    for f in datos["inventario"]:
        iid = lec.texto(A["inventario"], f, "id_insumo")
        if iid:
            if iid in inv_05:
                inf.errores.append(f"{A['inventario']}:{f['_linea']}: insumo {iid} duplicado")
            inv_05[iid] = f

    insumos: dict[str, InsumoD] = {}
    for iid, f in insumos_03.items():
        a = A["insumos"]
        unidad = lec.texto(a, f, "unidad")
        if unidad and unidad not in UNIDADES:
            lec._err(a, f, f"unidad {unidad!r} inválida; usa g, ml o unid (convierte en el borde)")
            unidad = None
        costo = lec.decimal(a, f, "costo_unitario_inicial_bs", positivo=True)
        nombre = lec.texto(a, f, "nombre")
        i5 = inv_05.get(iid)
        if i5 is None:
            lec._err(a, f, f"el insumo {iid} no tiene saldo en {A['inventario']}")
            continue
        if unidad and (i5.get("unidad") or "").strip() != unidad:
            lec._err(
                A["inventario"], i5,
                f"unidad {i5.get('unidad')!r} de {iid} no coincide con {unidad!r} de {a}",
            )
        stock = lec.decimal(A["inventario"], i5, "stock_inicial")
        minimo = lec.decimal(A["inventario"], i5, "stock_minimo")
        pid = (f.get("id_proveedor") or "").strip()
        if None not in (unidad, costo, nombre, stock, minimo) and pid:
            insumos[iid] = InsumoD(iid, nombre, unidad, pid, costo, stock, minimo)  # type: ignore[arg-type]
    for iid in inv_05:
        if iid not in insumos_03:
            inf.errores.append(
                f"{A['inventario']}: saldo de {iid}, que no existe en {A['insumos']}"
            )

    # --- Menú (01) ---
    productos: dict[str, ProductoD] = {}
    base_menu: dict[str, tuple[Decimal | None, Decimal | None]] = {}
    for f in datos["menu"]:
        a = A["menu"]
        pid = lec.texto(a, f, "id_producto")
        nombre = lec.texto(a, f, "nombre")
        cat = lec.texto(a, f, "categoria")
        area = lec.texto(a, f, "area_destino")
        precio = lec.decimal(a, f, "precio_venta_bs", positivo=True)
        if cat and cat not in CATEGORIAS:
            lec._err(a, f, f"categoria {cat!r} inválida (Platos o Bebidas)")
            cat = None
        if area and area not in AREAS:
            lec._err(a, f, f"area_destino {area!r} inválida (Cocina o Barra)")
            area = None
        if pid in productos:
            lec._err(a, f, f"producto {pid} duplicado")
        if None not in (pid, nombre, cat, area, precio):
            productos[pid] = ProductoD(pid, nombre, cat, area, precio)  # type: ignore[arg-type]
            cb = (f.get("costo_base_bs") or "").strip()
            mb = (f.get("margen_bruto_pct") or "").strip()
            try:
                base_menu[pid] = (Decimal(cb) if cb else None, Decimal(mb) if mb else None)  # type: ignore[index]
            except InvalidOperation:
                inf.advertencias.append(f"{a}:{f['_linea']}: costo/margen base no numérico")

    # --- Recetas (02) ---
    recetas: dict[str, list[tuple[str, Decimal]]] = {}
    for f in datos["recetas"]:
        a = A["recetas"]
        pid = lec.texto(a, f, "id_producto")
        iid = lec.texto(a, f, "id_insumo")
        cant = lec.decimal(a, f, "cantidad", positivo=True)
        unidad = lec.texto(a, f, "unidad")
        if pid and pid not in productos:
            lec._err(a, f, f"receta de {pid}, que no existe en {A['menu']}")
            continue
        if iid and iid not in insumos:
            lec._err(a, f, f"receta sin insumo: {iid} no existe en {A['insumos']}")
            continue
        if iid and unidad and insumos[iid].unidad != unidad:
            lec._err(
                a, f,
                f"unidad {unidad!r} de {iid} en la receta no coincide con "
                f"{insumos[iid].unidad!r} del insumo",
            )
            continue
        if pid and iid and cant is not None:
            lineas = recetas.setdefault(pid, [])
            if any(i == iid for i, _ in lineas):
                lec._err(a, f, f"insumo {iid} repetido en la receta de {pid}")
            else:
                lineas.append((iid, cant))
    for pid in productos:
        if not recetas.get(pid):
            inf.errores.append(f"{A['menu']}: el producto {pid} no tiene receta en {A['recetas']}")

    # --- Precios históricos (04) ---
    precios: list[PrecioD] = []
    vistos: set[str] = set()
    for f in datos["precios"]:
        a = A["precios"]
        codigo = lec.texto(a, f, "id_registro")
        iid = lec.texto(a, f, "id_insumo")
        pid = lec.texto(a, f, "id_proveedor")
        fecha = lec.fecha(a, f, "fecha")
        precio = lec.decimal(a, f, "precio_unitario_bs", positivo=True)
        unidad = lec.texto(a, f, "unidad")
        obs = (f.get("observacion") or "").strip()
        if codigo in vistos:
            lec._err(a, f, f"registro {codigo} duplicado")
        if iid and iid not in insumos:
            lec._err(a, f, f"{codigo}: insumo {iid} no existe")
            continue
        if pid and pid not in proveedores:
            lec._err(a, f, f"{codigo}: proveedor {pid} no existe")
            continue
        if iid and unidad and insumos[iid].unidad != unidad:
            lec._err(
                a, f,
                f"{codigo}: precio en {unidad!r} pero {iid} se mide en {insumos[iid].unidad!r}",
            )
            continue
        if None not in (codigo, iid, pid, fecha, precio):
            vistos.add(codigo)  # type: ignore[arg-type]
            referencia = "caso práctico" in obs.lower()
            precios.append(
                PrecioD(codigo, iid, pid, fecha, precio, obs, referencia)  # type: ignore[arg-type]
            )
            if referencia:
                inf.notas.append(
                    f"{codigo} ({precio} Bs/unidad base, {fecha.date()}) se importa como "
                    "'referencia', SIN volverse precio vigente: el escenario lo registra en vivo."
                )

    # coherencia: costo inicial (03) vs último precio histórico aplicado
    for iid, ins in insumos.items():
        hist = sorted((p for p in precios if p.insumo_id == iid and not p.como_referencia),
                      key=lambda p: p.vigente_desde)
        if hist and hist[-1].precio != ins.costo_inicial:
            inf.advertencias.append(
                f"{iid}: costo inicial {ins.costo_inicial} (03) difiere del último precio "
                f"histórico {hist[-1].precio} ({hist[-1].codigo}); rige el costo inicial."
            )

    # costos base del menú contra el cálculo con precios iniciales
    for pid, p in productos.items():
        if pid not in recetas or any(i not in insumos for i, _ in recetas[pid]):
            continue
        costo = sum((c * insumos[i].costo_inicial for i, c in recetas[pid]), Decimal("0"))
        cb, mb = base_menu.get(pid, (None, None))
        cent = Decimal("0.01")
        if cb is not None and costo.quantize(cent, rounding=ROUND_HALF_UP) != cb:
            inf.advertencias.append(
                f"{pid}: costo base del menú {cb} no coincide con el calculado {costo}"
            )
        if mb is not None:
            m = ((p.precio - costo) * 100 / p.precio).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP
            )
            if m != mb:
                inf.advertencias.append(f"{pid}: margen del menú {mb}% difiere del calculado {m}%")

    # --- Pedidos (06): historia = anterior a la apertura ---
    por_pedido: dict[str, list[Fila]] = {}
    for f in datos["pedidos"]:
        cod = lec.texto(A["pedidos"], f, "id_pedido")
        if cod:
            por_pedido.setdefault(cod, []).append(f)
    historicos: list[PedidoD] = []
    omitidos: list[str] = []
    for cod, filas in por_pedido.items():
        a = A["pedidos"]
        primera = filas[0]
        creado = lec.fecha(a, primera, "fecha_hora")
        modalidad = MODALIDADES.get((primera.get("modalidad") or "").strip())
        estado = ESTADOS.get((primera.get("estado") or "").strip())
        if modalidad is None:
            lec._err(a, primera, f"{cod}: modalidad {primera.get('modalidad')!r} inválida")
        if estado is None:
            lec._err(a, primera, f"{cod}: estado {primera.get('estado')!r} inválido")
        mesa_txt = (primera.get("mesa") or "").strip()
        mesa = int(mesa_txt) if mesa_txt.isdigit() else None
        if modalidad == "mesa" and mesa is None:
            lec._err(a, primera, f"{cod}: pedido de mesa sin número de mesa")
        items: dict[str, tuple[int, Decimal]] = {}
        for f in filas:
            pid = lec.texto(a, f, "id_producto")
            cant = lec.decimal(a, f, "cantidad", positivo=True)
            precio = lec.decimal(a, f, "precio_unitario_bs", positivo=True)
            sub = lec.decimal(a, f, "subtotal_bs", positivo=True)
            if pid and pid not in productos:
                lec._err(a, f, f"{cod}: producto {pid} no existe en el menú")
                continue
            if None in (pid, cant, precio, sub):
                continue
            if cant != cant.to_integral_value():
                lec._err(a, f, f"{cod}: cantidad {cant} debe ser entera")
                continue
            if cant * precio != sub:
                lec._err(a, f, f"{cod}: subtotal {sub} != {cant} x {precio}")
            if productos[pid].precio != precio:  # type: ignore[index]
                inf.advertencias.append(
                    f"{a}:{f['_linea']}: {cod} cobra {precio} por {pid}, el menú dice "
                    f"{productos[pid].precio}"  # type: ignore[index]
                )
            if pid in items:
                lec._err(a, f, f"{cod}: producto {pid} repetido en el pedido")
            items[pid] = (int(cant), precio)  # type: ignore[index]
        if creado is None or modalidad is None or estado is None or not items:
            continue
        if creado < FECHA_APERTURA:
            historicos.append(PedidoD(cod, creado, modalidad, mesa, estado, items))
        else:
            omitidos.append(cod)
    if omitidos:
        inf.notas.append(
            f"{', '.join(omitidos)} son posteriores a la apertura ({FECHA_APERTURA:%Y-%m-%d}): "
            "son los pedidos del escenario, que la demo crea en vivo. No se importan."
        )
    if historicos:
        inf.notas.append(
            f"{len(historicos)} pedidos históricos ({historicos[0].codigo}.."
            f"{historicos[-1].codigo}) se importan como historia y NO se descuentan del saldo."
        )

    # --- Mermas (07): solo historia ---
    mermas: list[MermaD] = []
    for f in datos["mermas"]:
        a = A["mermas"]
        cod = lec.texto(a, f, "id_merma")
        iid = lec.texto(a, f, "id_insumo")
        fecha = lec.fecha(a, f, "fecha")
        cant = lec.decimal(a, f, "cantidad_perdida", positivo=True)
        unidad = lec.texto(a, f, "unidad")
        motivo = lec.texto(a, f, "motivo")
        if iid and iid not in insumos:
            lec._err(a, f, f"{cod}: insumo {iid} no existe")
            continue
        if iid and unidad and insumos[iid].unidad != unidad:
            lec._err(a, f, f"{cod}: unidad {unidad!r} no coincide con {insumos[iid].unidad!r}")
            continue
        if None not in (cod, iid, fecha, cant, motivo):
            mermas.append(MermaD(cod, fecha.date(), iid, cant, motivo))  # type: ignore[union-attr,arg-type]
    if mermas:
        inf.notas.append(
            f"{len(mermas)} mermas ({mermas[0].codigo}..) son historia: NO se descuentan."
        )

    inf.notas.append(
        f"{len(insumos)} insumos (INS-01..INS-13). El texto del paquete dice 12, la lista trae "
        f"{len(insumos)}: se usan los de la lista."
        if len(insumos) != 12
        else f"{len(insumos)} insumos."
    )
    inf.notas.append(
        f"Saldo de {A['inventario']} = apertura al {FECHA_APERTURA:%Y-%m-%d} "
        "(movimiento saldo_inicial)."
    )

    if inf.errores:
        return None, inf
    return (
        Plan(
            proveedores=list(proveedores.values()),
            insumos=list(insumos.values()),
            productos=list(productos.values()),
            recetas=recetas,
            precios=sorted(precios, key=lambda p: (p.vigente_desde, p.codigo)),
            pedidos_historicos=historicos,
            mermas=mermas,
        ),
        inf,
    )
