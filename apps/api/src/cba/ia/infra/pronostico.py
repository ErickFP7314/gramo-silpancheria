"""Pronóstico con statsforecast (AutoETS, SeasonalNaive s=7) y promedio móvil tradicional.

Aquí vive el cálculo numérico con floats; hacia afuera salen Decimal (platos por día).
"""
import logging
import os
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

import numpy as np
import pandas as pd

os.environ.setdefault("NIXTLA_ID_AS_COL", "1")

from statsforecast import StatsForecast  # noqa: E402
from statsforecast.models import AutoETS, SeasonalNaive  # noqa: E402

logger = logging.getLogger(__name__)

TEMPORADA = 7
NIVEL = 80
MODELOS = ("AutoETS", "SeasonalNaive")


@dataclass(frozen=True)
class Punto:
    fecha: date
    valor: Decimal
    bajo: Decimal
    alto: Decimal


def _dec(x: np.floating | float) -> Decimal:
    return Decimal(str(max(0.0, float(x))))


def serie_a_df(ventas: list[dict], hasta: date | None = None) -> pd.DataFrame:
    """Ventas (filas CSV) -> DataFrame unique_id, ds, y. Una fila por producto y día."""
    df = pd.DataFrame(ventas)
    df["ds"] = pd.to_datetime(df["fecha"])
    df["y"] = df["cantidad"].astype(float)
    df = df.rename(columns={"id_producto": "unique_id"})[["unique_id", "ds", "y"]]
    if hasta is not None:
        df = df[df["ds"] <= pd.Timestamp(hasta)]
    return df.sort_values(["unique_id", "ds"]).reset_index(drop=True)


def _sf() -> StatsForecast:
    return StatsForecast(
        models=[AutoETS(season_length=TEMPORADA), SeasonalNaive(season_length=TEMPORADA)],
        freq="D",
        n_jobs=1,
    )


def pronosticar(
    df: pd.DataFrame, horizonte: int, modelo: str = "AutoETS"
) -> dict[str, list[Punto]]:
    """Pronóstico por producto para los próximos `horizonte` días con intervalo al 80 %."""
    if modelo not in MODELOS:
        raise ValueError(f"modelo desconocido: {modelo}")
    fc = _sf().forecast(df=df, h=horizonte, level=[NIVEL]).reset_index(drop=True)
    out: dict[str, list[Punto]] = {}
    for uid, g in fc.groupby("unique_id"):
        out[str(uid)] = [
            Punto(
                r["ds"].date(),
                _dec(r[modelo]),
                _dec(r[f"{modelo}-lo-{NIVEL}"]),
                _dec(r[f"{modelo}-hi-{NIVEL}"]),
            )
            for _, r in g.sort_values("ds").iterrows()
        ]
    return out


def promedio_movil_mismo_dia(df: pd.DataFrame, horizonte: int, semanas: int = 4) -> dict[str, list[Punto]]:
    """Método tradicional: media de las últimas `semanas` ocurrencias del mismo día de la semana."""
    out: dict[str, list[Punto]] = {}
    for uid, g in df.groupby("unique_id"):
        s = g.set_index("ds")["y"]
        ultimo = s.index.max()
        pts = []
        for k in range(1, horizonte + 1):
            dia = ultimo + pd.Timedelta(days=k)
            lags = [dia - pd.Timedelta(days=7 * j) for j in range(1, semanas + 1)]
            vals = [s[d] for d in lags if d in s.index]
            v = _dec(np.mean(vals)) if vals else Decimal("0")
            pts.append(Punto(dia.date(), v, v, v))
        out[str(uid)] = pts
    return out


def backtest_origen_movil(
    df: pd.DataFrame, horizonte: int, ventanas: int, paso: int
) -> pd.DataFrame:
    """Validación cruzada de origen móvil: columnas unique_id, ds, cutoff, y, AutoETS,
    SeasonalNaive, PromedioMovil. Mismos casos para los tres métodos."""
    cv = _sf().cross_validation(
        df=df, h=horizonte, step_size=paso, n_windows=ventanas
    ).reset_index(drop=True)
    pm = []
    idx = {uid: g.set_index("ds")["y"] for uid, g in df.groupby("unique_id")}
    for _, r in cv.iterrows():
        s = idx[r["unique_id"]]
        vals = [s[d] for d in (r["ds"] - pd.Timedelta(days=7 * j) for j in range(1, 5)) if d in s.index and d <= r["cutoff"]]
        pm.append(float(np.mean(vals)))
    cv["PromedioMovil"] = pm
    return cv


def tabla_por_corte(
    cv: pd.DataFrame, modelo: str
) -> dict[tuple[date, str], list[Decimal]]:
    """(fecha de corte, producto) -> pronóstico de los días siguientes, en orden."""
    out: dict[tuple[date, str], list[Decimal]] = {}
    for (corte, uid), g in cv.groupby(["cutoff", "unique_id"]):
        out[(corte.date(), str(uid))] = [_dec(v) for v in g.sort_values("ds")[modelo]]
    return out


def solo_horizonte_1(cv: pd.DataFrame) -> pd.DataFrame:
    return cv[cv["ds"] == cv["cutoff"] + pd.Timedelta(days=1)].reset_index(drop=True)


def fin_historia(df: pd.DataFrame) -> date:
    return df["ds"].max().date()


def dia_siguiente(d: date, k: int = 1) -> date:
    return d + timedelta(days=k)
