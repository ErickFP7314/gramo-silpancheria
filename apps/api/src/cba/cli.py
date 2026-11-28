"""CLI de Gramo. `seed` es real (F01); el resto son stubs hasta su feature."""
import argparse
import sys
from pathlib import Path

from sqlalchemy.orm import Session

from cba.archivos import carpeta_oficial
from cba.importacion import (
    ArchivoFaltante,
    EsquemaSinMigrar,
    ImportacionInvalida,
    importar_oficial,
    validar_carpeta,
)
from cba.shared.db import get_engine

COMANDOS = {
    "sintetico": "F07",
    "eval": "F10",
    "demo-reset": "F11",
    "demo-run": "F11",
}


def _seed(carpeta: Path, solo_validar: bool) -> int:
    try:
        if solo_validar:
            _, informe = validar_carpeta(carpeta)
            sys.stdout.write(informe.texto() + "\n")
            return 0 if informe.ok else 1
        with Session(get_engine()) as session:
            resultado = importar_oficial(session, carpeta)
            session.commit()
        sys.stdout.write(resultado.texto() + "\n")
        return 0
    except ImportacionInvalida as exc:
        sys.stderr.write(exc.informe.texto() + "\n")
        return 1
    except (ArchivoFaltante, EsquemaSinMigrar) as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cba")
    sub = parser.add_subparsers(dest="comando", required=True)
    seed = sub.add_parser("seed", help="importa data/oficial de forma idempotente")
    seed.add_argument("--datos", type=Path, default=carpeta_oficial(), help="carpeta con los CSV")
    seed.add_argument("--solo-validar", action="store_true", help="solo imprime el informe")
    for nombre in COMANDOS:
        sub.add_parser(nombre)
    args = parser.parse_args(argv)
    if args.comando == "seed":
        return _seed(args.datos, args.solo_validar)
    sys.stdout.write(f"{args.comando}: pendiente {COMANDOS[args.comando]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
