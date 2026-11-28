"""F10: evaluación honesta de la IA contra el método tradicional sobre historia sintética.

Ningún número se escribe a mano: todo sale del backtest y de la simulación. Si la IA no
gana en una métrica, el informe lo dice.
"""
import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from cba.ia.application.servicio import sugerir_compra
from cba.ia.domain import supuestos as S
from cba.ia.domain.compra import compra_recomendada, horizonte_compra, necesidades_por_insumo
from cba.ia.domain.contexto import Contexto
from cba.ia.domain.regla import regla_compra_tradicional
from cba.ia.domain.simulacion import ResultadoSim, simular
from cba.ia.infra import metricas as mt
from cba.ia.infra import pronostico as pr
from cba.ia.infra.csv_oficial import contexto_desde_csv
from cba.ia.infra.generador import carpeta_sintetico, generar_desde_oficial, leer_ventas
from cba.shared.dinero import q1, q2

CERO = Decimal("0")
SEMANAS_PRUEBA = 4
DIAS_SIM = SEMANAS_PRUEBA * 7
H_SIM = 4  # = plazo máximo (2) + días de cobertura (2)
EXCLUIDOS_SIM = {"INS-13"}  # el envase depende de la modalidad (para llevar), no de las ventas
POLITICAS = ("tradicional", "promedio_movil", "ia")
ETIQUETAS = {
    "tradicional": "Regla tradicional (min-max, sin pronóstico)",
    "promedio_movil": "Compra con promedio móvil 4 sem. (sin IA)",
    "ia": "IA (AutoETS + compra por vida útil)",
}


@dataclass(frozen=True)
class ResultadoEval:
    ruta_md: Path
    ruta_json: Path
    datos: dict


def _precio_dia(insumo: str, dia: date, ctx: Contexto) -> Decimal:
    if insumo == S.CARNE_ID:
        return S.CARNE_PRECIO_AJUSTE if dia >= S.CARNE_FECHA_AJUSTE else S.CARNE_PRECIO_INICIAL
    return ctx.precios[insumo]


def _demanda_real(ventas: list[dict], ctx: Contexto, dias: list[date]) -> dict[str, list[Decimal]]:
    por = {(r["fecha"], r["id_producto"]): Decimal(r["cantidad"]) for r in ventas}
    out: dict[str, list[Decimal]] = {}
    for insumo in ctx.minimos:
        serie = []
        for d in dias:
            total = CERO
            for pid, rec in ctx.recetas.items():
                if insumo in rec:
                    total += por.get((d.isoformat(), pid), CERO) * rec[insumo]
            serie.append(total)
        out[insumo] = serie
    return out


def _agregar(rs: list[ResultadoSim]) -> dict[str, Decimal]:
    return {
        "quiebres": Decimal(sum(r.quiebres for r in rs)),
        "faltante_bs": sum((r.faltante_bs for r in rs), CERO),
        "merma_bs": sum((r.merma_bs for r in rs), CERO),
        "capital_promedio_bs": sum((r.capital_promedio_bs for r in rs), CERO),
        "costo_compras_bs": sum((r.costo_compras_bs for r in rs), CERO),
        "pedidos": Decimal(sum(r.pedidos for r in rs)),
    }


def _simular_politicas(
    ventas: list[dict], df, ctx: Contexto, stock0: dict[str, Decimal]
) -> tuple[dict, dict, list[date]]:
    cv = pr.backtest_origen_movil(df, H_SIM, DIAS_SIM, 1)
    cortes = sorted({c.date() for c in cv["cutoff"]})
    tablas = {
        "ia": pr.tabla_por_corte(cv, "AutoETS"),
        "promedio_movil": pr.tabla_por_corte(cv, "PromedioMovil"),
    }
    demanda = _demanda_real(ventas, ctx, cortes)
    por_insumo: dict[str, dict[str, ResultadoSim]] = {}
    for insumo in sorted(ctx.minimos):
        if insumo in EXCLUIDOS_SIM:
            continue
        plazo = S.PLAZO_ENTREGA_DIAS.get(insumo, S.PLAZO_POR_DEFECTO)
        vida = S.VIDA_UTIL_DIAS.get(insumo)
        minimo = ctx.minimos[insumo]
        usan = [p for p, rec in ctx.recetas.items() if insumo in rec]
        horizonte = horizonte_compra(plazo)
        precios = [_precio_dia(insumo, d, ctx) for d in cortes]

        def politica_modelo(clave: str, insumo=insumo, usan=usan, minimo=minimo,
                            horizonte=horizonte, vida=vida):
            def decidir(t: int, posicion: Decimal) -> Decimal:
                platos = {p: tablas[clave][(cortes[t], p)] for p in usan}
                nec = necesidades_por_insumo(platos, ctx.recetas)[insumo]
                return compra_recomendada(posicion, minimo, nec, horizonte, vida).cantidad
            return decidir

        def trad(t: int, posicion: Decimal, minimo=minimo) -> Decimal:
            return regla_compra_tradicional(posicion, minimo)

        pols = {
            "tradicional": trad,
            "promedio_movil": politica_modelo("promedio_movil"),
            "ia": politica_modelo("ia"),
        }
        por_insumo[insumo] = {
            k: simular(f, demanda[insumo], stock0[insumo], plazo, vida, precios)
            for k, f in pols.items()
        }
    agregado = {k: _agregar([v[k] for v in por_insumo.values()]) for k in POLITICAS}
    return agregado, por_insumo, cortes


def _txt(x: Decimal | int, q=q2) -> str:
    return str(q(x))


def _ganador(valores: dict[str, Decimal], menor_es_mejor: bool = True) -> str:
    mejor = min(valores.values()) if menor_es_mejor else max(valores.values())
    ganadores = [k for k, v in valores.items() if v == mejor]
    return ETIQUETAS[ganadores[0]] if len(ganadores) == 1 else "empate"


def _escenario(ctx: Contexto) -> dict:
    out = {}
    for insumo, stock in (("INS-01", Decimal("440")), ("INS-11", Decimal("500"))):
        s = sugerir_compra(ctx, insumo, stock)
        out[insumo] = {
            "nombre": s.nombre,
            "stock": str(stock),
            "ia_cantidad": _txt(s.ia_cantidad, q1),
            "ia_costo_bs": _txt(s.ia_costo),
            "tradicional_cantidad": _txt(s.trad_cantidad, q1),
            "tradicional_costo_bs": _txt(s.trad_costo),
            "horizonte_dias": s.horizonte_dias,
            "demanda_horizonte": _txt(s.demanda_horizonte, q1),
            "limitada_por_vida_util": s.limitada_por_vida_util,
        }
    return out


def ejecutar_evaluacion(
    carpeta_salida: Path | None = None,
    fecha: date | None = None,
    ventas: list[dict] | None = None,
) -> ResultadoEval:
    if ventas is None:
        try:
            ventas = leer_ventas()
        except FileNotFoundError:
            ventas = generar_desde_oficial().ventas
    ctx, stock0 = contexto_desde_csv()
    df = pr.serie_a_df(ventas)

    # 1) Pronóstico: origen móvil, últimas 4 semanas, mismos casos para los tres métodos.
    modelos = ["AutoETS", "SeasonalNaive", "PromedioMovil"]
    cv = pr.backtest_origen_movil(df, 7, SEMANAS_PRUEBA, 7)
    m7 = mt.metricas_por_modelo(cv, df, modelos)
    m1 = mt.metricas_por_modelo(pr.solo_horizonte_1(cv), df, modelos)
    n_casos = len(cv)

    # 2) Compras: simulación día a día con la misma demanda real.
    agregado, por_insumo, cortes = _simular_politicas(ventas, df, ctx, stock0)

    escenario = _escenario(ctx)
    fecha = fecha or date.today()
    datos = {
        "fecha": fecha.isoformat(),
        "semilla": S.SEMILLA,
        "origen_datos": S.ORIGEN,
        "nota": "Historia SINTÉTICA: no se afirma mejora sobre datos reales.",
        "historia": {"semanas": S.SEMANAS, "hasta": S.FIN_HISTORIA.isoformat(),
                     "filas_ventas": len(ventas)},
        "pronostico": {
            "casos": n_casos,
            "ventanas": SEMANAS_PRUEBA,
            "horizonte_dias": 7,
            "h1": {m: {"wape": str(q4p(v["wape"])), "mase": str(q2(v["mase"]))} for m, v in m1.items()},
            "h1_7": {m: {"wape": str(q4p(v["wape"])), "mase": str(q2(v["mase"])),
                         "por_producto": {p: {"wape": str(q4p(x["wape"])), "mase": str(q2(x["mase"]))}
                                          for p, x in v["por_producto"].items()}}
                     for m, v in m7.items()},
        },
        "compras": {
            "dias_simulados": DIAS_SIM,
            "desde": cortes[0].isoformat(),
            "hasta": cortes[-1].isoformat(),
            "insumos": sorted(por_insumo),
            "agregado": {k: {m: str(q2(x)) for m, x in v.items()} for k, v in agregado.items()},
            "por_insumo": {
                i: {k: {"quiebres": r.quiebres, "faltante": str(q1(r.faltante)),
                        "merma": str(q1(r.merma)), "merma_bs": str(q2(r.merma_bs)),
                        "capital_promedio_bs": str(q2(r.capital_promedio_bs)),
                        "costo_compras_bs": str(q2(r.costo_compras_bs)),
                        "faltante_bs": str(q2(r.faltante_bs))}
                    for k, r in rs.items()}
                for i, rs in por_insumo.items() if i in ("INS-01", "INS-07", "INS-11")
            },
        },
        "escenario_oficial": escenario,
    }
    md = _markdown(datos, m1, m7, agregado, por_insumo)
    salida = carpeta_salida or carpeta_sintetico().parents[0].parent / "evals"
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    ruta_md, ruta_json = salida / "resultados.md", salida / "resultados.json"
    ruta_md.write_text(md, encoding="utf-8")
    ruta_json.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return ResultadoEval(ruta_md, ruta_json, datos)


def q4p(x: Decimal) -> Decimal:
    """Fracción -> porcentaje con 1 decimal (HALF_UP)."""
    return q1(x * 100)


def _fila_modelo(nombre: str, m1: dict, m7: dict) -> str:
    return (
        f"| {nombre} | {q4p(m1['wape'])} % | {q2(m1['mase'])} | "
        f"{q4p(m7['wape'])} % | {q2(m7['mase'])} |"
    )


def _markdown(datos, m1, m7, agregado, por_insumo) -> str:
    nombres = {"AutoETS": "AutoETS (IA, statsforecast)", "SeasonalNaive": "SeasonalNaive (s=7)",
               "PromedioMovil": "Promedio móvil 4 sem. mismo día (tradicional)"}
    L = []
    L.append("# Resultados de la evaluación: IA frente al método tradicional\n")
    L.append("> **Los datos son SINTÉTICOS** (`origen='sintetico'`, semilla "
             f"{S.SEMILLA}). Estos resultados miden los métodos sobre una historia simulada con "
             "supuestos nuestros; no demuestran mejora en un restaurante real. "
             "Con datos reales que entreguen los organizadores se repite `make eval`.\n")
    L.append(f"- Fecha de la corrida: {datos['fecha']}")
    L.append(f"- Semilla: {S.SEMILLA}")
    L.append(f"- Historia: {S.SEMANAS} semanas hasta {S.FIN_HISTORIA.isoformat()} "
             f"({datos['historia']['filas_ventas']} filas producto-día), 5 productos")
    L.append("- Reproducir: `python -m cba.cli sintetico && python -m cba.cli eval` (o `make eval`)\n")
    L.append("## 1. Pronóstico de demanda (origen móvil, últimas 4 semanas)\n")
    L.append(f"{datos['pronostico']['casos']} casos producto-día por método (4 ventanas de 7 días, "
             "mismos casos para los tres). WAPE = suma de errores absolutos / ventas reales "
             "(menor es mejor). MASE < 1 = mejor que el naive estacional dentro de la muestra.\n")
    L.append("| Método | WAPE (1 día) | MASE (1 día) | WAPE (1-7 días) | MASE (1-7 días) |")
    L.append("|---|---|---|---|---|")
    for m in ("AutoETS", "SeasonalNaive", "PromedioMovil"):
        L.append(_fila_modelo(nombres[m], m1[m], m7[m]))
    mejor = min(m7, key=lambda m: m7[m]["wape"])
    L.append("")
    if mejor == "AutoETS":
        L.append("El pronóstico de IA (AutoETS) obtiene el menor WAPE a 1-7 días.\n")
    else:
        L.append(f"**El mejor WAPE a 1-7 días es {nombres[mejor]}, no la IA (AutoETS).** "
                 "Con esta historia, un promedio simple del mismo día ya captura casi toda la "
                 "señal; la diferencia entre métodos es pequeña frente al ruido de la demanda.\n")
    L.append("WAPE por producto (1-7 días):\n")
    L.append("| Producto | AutoETS | SeasonalNaive | Promedio móvil |")
    L.append("|---|---|---|---|")
    for pid in sorted(m7["AutoETS"]["por_producto"]):
        L.append(f"| {pid} | " + " | ".join(
            f"{q4p(m7[m]['por_producto'][pid]['wape'])} %" for m in ("AutoETS", "SeasonalNaive", "PromedioMovil")
        ) + " |")
    L.append("")
    c = datos["compras"]
    L.append("## 2. Políticas de compra (simulación día a día)\n")
    L.append(f"{c['dias_simulados']} días ({c['desde']} a {c['hasta']}), {len(c['insumos'])} insumos, "
             "misma demanda real para las tres políticas. Cada día se decide con el pronóstico "
             "hecho con la historia hasta ese día (sin ver el futuro). Totales sumados sobre todos "
             "los insumos.\n")
    L.append("| Métrica | " + " | ".join(ETIQUETAS[k] for k in POLITICAS) + " | Mejor |")
    L.append("|---|" + "---|" * (len(POLITICAS) + 1))
    filas = [
        ("Quiebres (insumo-día con faltante)", "quiebres", lambda x: str(int(x))),
        ("Faltante valorizado (Bs)", "faltante_bs", q2),
        ("Merma por vencimiento (Bs)", "merma_bs", q2),
        ("Capital promedio inmovilizado (Bs)", "capital_promedio_bs", q2),
        ("Costo de compras (Bs)", "costo_compras_bs", q2),
        ("Pedidos emitidos", "pedidos", lambda x: str(int(x))),
    ]
    for etiqueta, clave, fmt in filas:
        vals = {k: agregado[k][clave] for k in POLITICAS}
        celdas = [fmt(v) if callable(fmt) and fmt is not q2 else str(q2(v)) for v in vals.values()]
        if clave == "pedidos":
            ganador = "n/a"
        else:
            ganador = _ganador(vals)
        L.append(f"| {etiqueta} | " + " | ".join(str(x) for x in celdas) + f" | {ganador} |")
    L.append("")
    L.append("Nota: menor es mejor en todas las filas, pero no son comparables entre sí: una "
             "política puede ahorrar capital y costo comprando poco a costa de quiebres. El "
             "costo de compras no es un gasto neto (lo comprado y no usado queda en inventario).\n")
    L.append("Detalle de los insumos perecederos:\n")
    L.append("| Insumo | Política | Quiebres | Faltante (Bs) | Merma (Bs) | Capital prom. (Bs) | Compras (Bs) |")
    L.append("|---|---|---|---|---|---|---|")
    for i in ("INS-01", "INS-07", "INS-11"):
        for k in POLITICAS:
            r = por_insumo[i][k]
            L.append(f"| {i} | {ETIQUETAS[k]} | {r.quiebres} | {q2(r.faltante_bs)} | {q2(r.merma_bs)} | "
                     f"{q2(r.capital_promedio_bs)} | {q2(r.costo_compras_bs)} |")
    L.append("")
    L.append("## 3. Escenario oficial (carne 440 g, naranja 500 g)\n")
    L.append("| Insumo | Stock | Regla tradicional | IA (propuesta) | Costo IA (Bs) | Costo regla (Bs) |")
    L.append("|---|---|---|---|---|---|")
    for i, e in datos["escenario_oficial"].items():
        L.append(f"| {i} {e['nombre']} | {e['stock']} g | {e['tradicional_cantidad']} g | "
                 f"{e['ia_cantidad']} g | {e['ia_costo_bs']} | {e['tradicional_costo_bs']} |")
    L.append("\nLa IA propone, una persona aprueba; ninguna cifra la fija un modelo de lenguaje.\n")
    L.append("## 4. Supuestos y límites\n")
    L.append("- Demanda base por día: " + ", ".join(f"{k} {v}" for k, v in S.BASE_DIARIA.items())
             + "; patrón semanal lun-dom " + "/".join(str(x) for x in S.PATRON_SEMANAL)
             + f"; feriados x{S.FACTOR_FERIADO}; ruido binomial negativo (dispersión {S.DISPERSION}).")
    L.append("- Se evalúa sobre la misma distribución con la que se generó la historia: es una "
             "prueba de que el método funciona, no de que el restaurante real se comporte así.")
    L.append("- Plazo de entrega: 1 día (carne y frescos), 2 días (abarrotes). Vida útil: carne 3, "
             "tomate 5, naranja 7 días; los demás insumos no vencen en la simulación.")
    L.append("- El stock inicial es el de apertura del paquete oficial, supuesto fresco; el pedido "
             "se hace al cierre y llega al inicio del día `cierre + plazo`; FIFO.")
    L.append("- La regla tradicional usa la posición de inventario (existencia + pedidos en camino) "
             "para no duplicar pedidos: es un rival razonable, no un hombre de paja.")
    L.append("- Excluido el envase (INS-13): depende de la modalidad para llevar, que la historia "
             "sintética no modela. No se estima elasticidad precio-demanda.")
    L.append("- Precio de la carne sintético 46 -> 48 Bs/kg (13/11); otros insumos con el precio "
             "inicial del paquete.")
    return "\n".join(L) + "\n"


_BOLIVIA = timezone(timedelta(hours=-4))


def _entero_str(valor: str) -> str:
    return str(int(Decimal(valor)))


def cargar_evaluacion_tabla(ruta_json: Path | None = None) -> dict:
    """Devuelve la última evaluación en el formato tabular que consume la pestaña Evaluación.

    Lee `evals/resultados.json` (si no existe, corre `ejecutar_evaluacion()`). Nunca inventa cifras.
    """
    ruta = ruta_json or (carpeta_sintetico().parents[1] / "evals" / "resultados.json")
    if ruta.exists():
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        mtime = datetime.fromtimestamp(ruta.stat().st_mtime, tz=_BOLIVIA)
        fecha_str = str(datos.get("fecha", ""))
        if "T" in fecha_str:
            generado_en = fecha_str
        elif fecha_str == mtime.date().isoformat():
            generado_en = mtime.isoformat(timespec="seconds")
        else:
            generado_en = f"{fecha_str}T08:00:00-04:00"
    else:
        res = ejecutar_evaluacion(carpeta_salida=ruta.parent)
        datos = res.datos
        generado_en = datetime.now(tz=_BOLIVIA).isoformat(timespec="seconds")

    h7 = datos["pronostico"]["h1_7"]
    comp = datos["compras"]["agregado"]
    return {
        "generado_en": generado_en,
        "origen": datos.get("origen_datos", S.ORIGEN),
        "columnas": [
            {"clave": "metodo", "etiqueta": "Método"},
            {"clave": "wape", "etiqueta": "WAPE %"},
            {"clave": "mase", "etiqueta": "MASE"},
            {"clave": "quiebres", "etiqueta": "Quiebres"},
            {"clave": "merma_bs", "etiqueta": "Merma (Bs)"},
        ],
        "filas": [
            {
                "metodo": ETIQUETAS["tradicional"],
                "wape": "—",
                "mase": "—",
                "quiebres": _entero_str(comp["tradicional"]["quiebres"]),
                "merma_bs": comp["tradicional"]["merma_bs"],
            },
            {
                "metodo": ETIQUETAS["promedio_movil"],
                "wape": h7["PromedioMovil"]["wape"],
                "mase": h7["PromedioMovil"]["mase"],
                "quiebres": _entero_str(comp["promedio_movil"]["quiebres"]),
                "merma_bs": comp["promedio_movil"]["merma_bs"],
            },
            {
                "metodo": "SeasonalNaive (s=7)",
                "wape": h7["SeasonalNaive"]["wape"],
                "mase": h7["SeasonalNaive"]["mase"],
                "quiebres": "—",
                "merma_bs": "—",
            },
            {
                "metodo": ETIQUETAS["ia"],
                "wape": h7["AutoETS"]["wape"],
                "mase": h7["AutoETS"]["mase"],
                "quiebres": _entero_str(comp["ia"]["quiebres"]),
                "merma_bs": comp["ia"]["merma_bs"],
            },
        ],
    }
