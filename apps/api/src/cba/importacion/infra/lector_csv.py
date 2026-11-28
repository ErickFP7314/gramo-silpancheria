"""Lectura de los CSV oficiales a filas crudas (con número de línea)."""
import csv
from pathlib import Path

from cba.importacion.domain.validacion import ARCHIVOS, Fila


class ArchivoFaltante(Exception):
    pass


def leer_paquete(carpeta: Path) -> dict[str, list[Fila]]:
    datos: dict[str, list[Fila]] = {}
    for clave, nombre in ARCHIVOS.items():
        ruta = carpeta / nombre
        if not ruta.is_file():
            raise ArchivoFaltante(f"No existe {ruta}. Carpeta esperada: data/oficial/")
        with ruta.open(newline="", encoding="utf-8-sig") as fh:
            lector = csv.DictReader(fh)
            filas = []
            for fila in lector:
                d = {(k or "").strip(): (v or "") for k, v in fila.items()}
                d["_linea"] = str(lector.line_num)
                filas.append(d)
            datos[clave] = filas
    return datos
