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

COMANDOS: dict[str, str] = {}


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


def _sintetico(semilla: int) -> int:
    from cba.ia.infra.generador import escribir_historia, generar_desde_oficial

    h = generar_desde_oficial(semilla)
    rutas = escribir_historia(h)
    sys.stdout.write(
        f"Historia SINTÉTICA (origen='sintetico'), semilla {semilla}: "
        f"{len(h.ventas)} ventas, {len(h.mermas)} mermas, {len(h.precios)} precios.\n"
    )
    for r in rutas:
        sys.stdout.write(f"  {r}\n")
    return 0


def _eval() -> int:
    from cba.ia.application.evaluacion import ejecutar_evaluacion

    r = ejecutar_evaluacion()
    sys.stdout.write(f"Evaluación escrita en {r.ruta_md} y {r.ruta_json}\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cba")
    sub = parser.add_subparsers(dest="comando", required=True)
    seed = sub.add_parser("seed", help="importa data/oficial de forma idempotente")
    seed.add_argument("--datos", type=Path, default=carpeta_oficial(), help="carpeta con los CSV")
    seed.add_argument("--solo-validar", action="store_true", help="solo imprime el informe")
    sint = sub.add_parser("sintetico", help="genera data/sintetico (semilla fija, etiquetada)")
    sint.add_argument("--semilla", type=int, default=20261128)
    sub.add_parser("eval", help="backtest IA vs método tradicional -> evals/resultados.md")
    sub.add_parser(
        "demo-reset",
        help="vacía la base y reimporta el estado oficial de apertura (F11)",
    )
    dr = sub.add_parser("demo-run", help="ejecuta el escenario oficial por la API (F11)")
    dr.add_argument(
        "--url",
        default=None,
        help="URL de la API en marcha (sin esto usa la app en proceso)",
    )
    for nombre in COMANDOS:
        sub.add_parser(nombre)
    args = parser.parse_args(argv)
    if args.comando == "seed":
        return _seed(args.datos, args.solo_validar)
    if args.comando == "sintetico":
        return _sintetico(args.semilla)
    if args.comando == "eval":
        return _eval()
    if args.comando == "demo-reset":
        from cba.demo import reiniciar

        sys.stdout.write(reiniciar() + "\n")
        return 0
    if args.comando == "demo-run":
        from cba.demo import correr_escenario

        informe = correr_escenario(args.url)
        sys.stdout.write(informe.texto() + "\n")
        return 0 if informe.ok else 1
    sys.stdout.write(f"{args.comando}: pendiente {COMANDOS[args.comando]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
