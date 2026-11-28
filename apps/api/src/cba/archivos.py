"""Rutas del repositorio (data/oficial) calculadas desde el código fuente."""
from pathlib import Path


def carpeta_oficial() -> Path:
    # apps/api/src/cba/archivos.py -> raíz del repo = parents[4]
    return Path(__file__).resolve().parents[4] / "data" / "oficial"
