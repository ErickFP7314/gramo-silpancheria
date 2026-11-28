"""CLI de Gramo. Subcomandos stub; se implementan en sus features."""
import argparse
import sys

COMANDOS = {
    "seed": "F01",
    "sintetico": "F07",
    "eval": "F10",
    "demo-reset": "F11",
    "demo-run": "F11",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cba")
    sub = parser.add_subparsers(dest="comando", required=True)
    for nombre in COMANDOS:
        sub.add_parser(nombre)
    args = parser.parse_args(argv)
    sys.stdout.write(f"{args.comando}: pendiente {COMANDOS[args.comando]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
