"""WAPE y MASE sobre un backtest de origen móvil (columnas unique_id, ds, cutoff, y, <modelos>)."""
from decimal import Decimal

import numpy as np
import pandas as pd


def wape(y: np.ndarray, yhat: np.ndarray) -> Decimal:
    """Suma de errores absolutos / suma de ventas reales."""
    total = float(np.sum(np.abs(y)))
    return Decimal(str(float(np.sum(np.abs(y - yhat))) / total)) if total else Decimal("0")


def escala_naive_estacional(df: pd.DataFrame, hasta: pd.Timestamp, temporada: int = 7) -> dict[str, float]:
    """MAE del naive estacional dentro de la muestra de entrenamiento, por producto."""
    out: dict[str, float] = {}
    for uid, g in df[df["ds"] <= hasta].groupby("unique_id"):
        y = g.sort_values("ds")["y"].to_numpy()
        out[str(uid)] = float(np.mean(np.abs(y[temporada:] - y[:-temporada])))
    return out


def metricas_por_modelo(
    cv: pd.DataFrame, df: pd.DataFrame, modelos: list[str]
) -> dict[str, dict]:
    """WAPE y MASE por modelo: global y por producto. MASE global = media de los MASE por producto."""
    primer_corte = cv["cutoff"].min()
    escala = escala_naive_estacional(df, primer_corte)
    out: dict[str, dict] = {}
    for m in modelos:
        por_prod: dict[str, dict[str, Decimal]] = {}
        for uid, g in cv.groupby("unique_id"):
            y, yh = g["y"].to_numpy(), g[m].to_numpy()
            mae = float(np.mean(np.abs(y - yh)))
            por_prod[str(uid)] = {
                "wape": wape(y, yh),
                "mase": Decimal(str(mae / escala[str(uid)])),
            }
        mase_global = sum((v["mase"] for v in por_prod.values()), Decimal("0")) / len(por_prod)
        out[m] = {
            "wape": wape(cv["y"].to_numpy(), cv[m].to_numpy()),
            "mase": mase_global,
            "por_producto": por_prod,
        }
    return out
