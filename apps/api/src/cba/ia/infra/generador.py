"""Generador determinista de la historia sintética (numpy, semilla fija).

Todo lo que sale de aquí es SINTÉTICO y lleva origen='sintetico' (regla 4).
"""
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import holidays
import numpy as np

from cba.ia.domain import supuestos as S


@dataclass(frozen=True)
class Historia:
    semilla: int
    ventas: list[dict]  # fecha, id_producto, cantidad, es_feriado, origen
    mermas: list[dict]  # fecha, id_insumo, cantidad_perdida, unidad, motivo, origen
    precios: list[dict]  # fecha, id_insumo, id_proveedor, precio_unitario_bs, unidad, origen


def feriados_bolivia(anios: set[int]) -> set[date]:
    """Feriados nacionales (librería `holidays`, BO) + 14 de septiembre de Cochabamba."""
    out = set(holidays.country_holidays("BO", years=sorted(anios)).keys())
    out |= {date(a, 9, 14) for a in anios}
    return out


def dias_historia(fin: date = S.FIN_HISTORIA, semanas: int = S.SEMANAS) -> list[date]:
    n = semanas * 7
    return [fin - timedelta(days=n - 1 - i) for i in range(n)]


def media_diaria(producto_id: str, dia: date, feriados: set[date]) -> Decimal:
    mu = S.BASE_DIARIA[producto_id] * S.PATRON_SEMANAL[dia.weekday()]
    return mu * S.FACTOR_FERIADO if dia in feriados else mu


def _binomial_negativa(rng: np.random.Generator, mu: Decimal) -> int:
    m = np.float64(str(mu))
    n = S.DISPERSION
    p = n / (n + m)
    return int(rng.negative_binomial(n, p))


def generar_historia(
    semilla: int = S.SEMILLA,
    fin: date = S.FIN_HISTORIA,
    semanas: int = S.SEMANAS,
    mermas_oficiales: list[dict] | None = None,
) -> Historia:
    rng = np.random.default_rng(semilla)
    dias = dias_historia(fin, semanas)
    feriados = feriados_bolivia({d.year for d in dias})
    ventas = []
    for d in dias:
        for pid in S.BASE_DIARIA:
            ventas.append(
                {
                    "fecha": d.isoformat(),
                    "id_producto": pid,
                    "cantidad": _binomial_negativa(rng, media_diaria(pid, d, feriados)),
                    "es_feriado": int(d in feriados),
                    "origen": S.ORIGEN,
                }
            )
    # Mermas: cada merma del paquete oficial ocurre con probabilidad 1/6 por día
    # (6 mermas en 6 días) y una cantidad entre 50% y 150% de la oficial.
    mermas = []
    for base in mermas_oficiales or []:
        for d in dias:
            if rng.random() < 1 / 6:
                factor = 0.5 + rng.random()
                cant = max(1, int(np.float64(base["cantidad_perdida"]) * factor))
                mermas.append(
                    {
                        "fecha": d.isoformat(),
                        "id_insumo": base["id_insumo"],
                        "cantidad_perdida": cant,
                        "unidad": base["unidad"],
                        "motivo": base["motivo"],
                        "origen": S.ORIGEN,
                    }
                )
    precios = [
        {
            "fecha": dias[0].isoformat(),
            "id_insumo": S.CARNE_ID,
            "id_proveedor": S.CARNE_PROVEEDOR,
            "precio_unitario_bs": str(S.CARNE_PRECIO_INICIAL),
            "unidad": "g",
            "origen": S.ORIGEN,
        },
        {
            "fecha": S.CARNE_FECHA_AJUSTE.isoformat(),
            "id_insumo": S.CARNE_ID,
            "id_proveedor": S.CARNE_PROVEEDOR,
            "precio_unitario_bs": str(S.CARNE_PRECIO_AJUSTE),
            "unidad": "g",
            "origen": S.ORIGEN,
        },
    ]
    return Historia(semilla, ventas, mermas, precios)


ARCHIVOS = {
    "ventas": "ventas_sinteticas.csv",
    "mermas": "mermas_sinteticas.csv",
    "precios": "precios_sinteticos.csv",
}


def carpeta_sintetico() -> Path:
    # apps/api/src/cba/ia/infra/generador.py -> raíz del repo = parents[6]
    return Path(__file__).resolve().parents[6] / "data" / "sintetico"


def carpeta_oficial_datos() -> Path:
    return carpeta_sintetico().parent / "oficial"


def leer_csv(ruta: Path) -> list[dict]:
    with ruta.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def escribir_historia(h: Historia, carpeta: Path | None = None) -> list[Path]:
    carpeta = carpeta or carpeta_sintetico()
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for clave, filas in (("ventas", h.ventas), ("mermas", h.mermas), ("precios", h.precios)):
        ruta = carpeta / ARCHIVOS[clave]
        with ruta.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0]) if filas else ["origen"])
            w.writeheader()
            w.writerows(filas)
        rutas.append(ruta)
    return rutas


def generar_desde_oficial(semilla: int = S.SEMILLA) -> Historia:
    mermas = leer_csv(carpeta_oficial_datos() / "07_mermas.csv")
    return generar_historia(semilla, mermas_oficiales=mermas)


def leer_ventas(carpeta: Path | None = None) -> list[dict]:
    ruta = (carpeta or carpeta_sintetico()) / ARCHIVOS["ventas"]
    filas = leer_csv(ruta)
    for r in filas:
        if r.get("origen") != S.ORIGEN:
            raise ValueError(f"{ruta.name}: fila sin origen='sintetico' (regla 4)")
    return filas
