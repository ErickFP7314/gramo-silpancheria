#!/usr/bin/env python3
"""Reglas de arquitectura ejecutables (harness).

Uso: python3 harness/check_arch.py      # sale con 1 si hay violaciones

Cada regla existe porque un agente la rompería sin darse cuenta. Los mensajes dicen
QUÉ está mal, POR QUÉ importa y CÓMO arreglarlo. Si una regla deja de aportar, se
borra (ver docs/agents/flujo-de-trabajo.md, "mantenimiento del harness").
Solo usa la biblioteca estándar. Si apps/ está vacío, no hace nada.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", ".venv", "dist", "build", "coverage", ".pytest_cache", "__pycache__", ".git", "worktrees"}  # worktrees: copias de trabajo de agentes en .claude/worktrees
API = "apps/api/src/cba"
MONEY_MODULES = "(costeo|inventario|pedidos|compras|contabilidad|ia)"

RULES = [
    {
        "name": "dinero-sin-float",
        "glob": f"{API}/**/*.py",
        "path_re": re.compile(rf"apps/api/src/cba/{MONEY_MODULES}/(domain|application)/"),
        "pattern": re.compile(r"\bfloat\b"),
        "why": "Con float, 9.545 se redondea a 9.54 y el jurado espera 9.55; los centavos y gramos deben ser exactos.",
        "fix": "Usa decimal.Decimal y cba.shared.dinero.q2()/q4() (ROUND_HALF_UP).",
    },
    {
        "name": "sin-round-nativo",
        "glob": f"{API}/**/*.py",
        "pattern": re.compile(r"(?<![\w.])round\("),
        "why": "round() de Python usa redondeo bancario y binario: no coincide con el redondeo comercial.",
        "fix": "Usa cba.shared.dinero.q2() (Decimal.quantize con ROUND_HALF_UP).",
    },
    {
        "name": "dominio-sin-infraestructura",
        "glob": f"{API}/*/domain/**/*.py",
        "pattern": re.compile(r"^\s*(from|import)\s+(sqlalchemy|fastapi|starlette|httpx|requests|anthropic|ollama|openai|paho|aiomqtt|psycopg)\b"),
        "why": "El dominio no depende de frameworks ni proveedores: así se prueba sin base de datos y se cambia de proveedor tocando un adaptador.",
        "fix": "Define un puerto (Protocol) en domain/ o application/ e implementa el adaptador en infra/.",
    },
    {
        "name": "modulos-por-api-publica",
        "glob": f"{API}/*/**/*.py",
        "pattern": re.compile(r"^\s*from\s+cba\.([a-z_]+)\.(domain|application|infra|http)\b"),
        "cross_module": True,
        "why": "Si un módulo importa internos de otro, el monolito deja de ser modular y no se puede separar después.",
        "fix": "Importa desde 'cba.<modulo>' (lo que exporta su __init__.py) o reacciona a su evento. 'cba.shared' es libre.",
    },
    {
        "name": "stock-solo-en-inventario",
        "glob": f"{API}/**/*.py",
        "pattern": re.compile(r"\b(inventario_saldo|movimiento_inventario)\b"),
        "allow_prefix": (f"{API}/inventario/", "apps/api/src/cba/shared/db/", "apps/api/migrations/"),
        "why": "Si otro módulo escribe saldos o movimientos, el kardex deja de cuadrar y el escenario del jurado falla.",
        "fix": "Llama al servicio público de cba.inventario (registrar_consumo, registrar_compra, registrar_merma, ajustar_por_conteo).",
    },
    {
        "name": "ia-no-ejecuta",
        "glob": f"{API}/ia/**/*.py",
        "pattern": re.compile(r"\b(registrar_compra|registrar_consumo|ajustar_por_conteo|registrar_precio|cambiar_precio_venta)\("),
        "why": "La IA propone y una persona aprueba (rúbrica E, reglamento). Si la IA ejecuta, no hay human-in-the-loop.",
        "fix": "Guarda una Recomendacion en estado 'propuesta'; la aplicación ocurre en el caso de uso de aprobación del admin.",
    },
    {
        "name": "sin-print",
        "glob": "apps/api/src/**/*.py",
        "pattern": re.compile(r"(?<![\w.])print\("),
        "why": "Los logs van estructurados (logging/structlog) y sin datos personales.",
        "fix": "Usa logger = logging.getLogger(__name__) o borra el print de depuración.",
    },
    {
        "name": "sin-console-log",
        "glob": "apps/web/src/**/*",
        "pattern": re.compile(r"\bconsole\.log\("),
        "why": "Ruido en la demo y riesgo de filtrar datos.",
        "fix": "Bórralo o usa un logger condicionado a import.meta.env.DEV.",
    },
    {
        "name": "sin-html-crudo",
        "glob": "apps/web/src/**/*",
        "pattern": re.compile(r"dangerouslySetInnerHTML"),
        "why": "El texto del LLM podría traer HTML: insertarlo abre XSS.",
        "fix": "Renderiza texto plano o markdown sanitizado (react-markdown sin rehype-raw).",
    },
]

SECRET_RE = re.compile(r"(sk-ant-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{32,}|\bATTA[A-Za-z0-9]{40,}|\b\d{8,10}:AA[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16})")
TEXT_EXT = {".py", ".ts", ".tsx", ".js", ".json", ".md", ".yml", ".yaml", ".toml", ".env", ".txt", ".sh", ".cfg", ".ini"}
CODE_EXT = {".py", ".ts", ".tsx", ".js", ".mjs"}


def skip(p):
    # Partes relativas a ROOT: así una copia de trabajo de agente (ruta con "worktrees") sí se revisa a sí misma.
    try:
        partes = p.relative_to(ROOT).parts
    except ValueError:
        partes = p.parts
    return bool(set(partes) & SKIP_DIRS)


def files_for(glob):
    for p in ROOT.glob(glob):
        if p.is_file() and p.suffix in CODE_EXT and not skip(p):
            yield p


def module_of(path):
    parts = path.relative_to(ROOT).parts
    return parts[4] if len(parts) > 4 and parts[:4] == ("apps", "api", "src", "cba") else None


def report(rule, rel, n, line):
    print(f"ERROR [{rule}]: {rel}:{n}: {line.strip()[:160]}")


def main():
    violations = 0
    for rule in RULES:
        for f in files_for(rule["glob"]):
            rel = f.relative_to(ROOT).as_posix()
            if "path_re" in rule and not rule["path_re"].search(rel):
                continue
            if rel.startswith(rule.get("allow_prefix", ())):
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if line.lstrip().startswith("#"):
                    continue
                m = rule["pattern"].search(line)
                if not m:
                    continue
                if rule.get("cross_module") and m.group(1) in (module_of(f), "shared"):
                    continue
                violations += 1
                report(rule["name"], rel, n, line)
                print(f"  POR QUÉ: {rule['why']}")
                print(f"  CÓMO ARREGLAR: {rule['fix']}")

    for p in ROOT.rglob("*"):
        if not p.is_file() or skip(p) or p.name == ".env" or "data/private" in p.as_posix():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix == ".csv" and not rel.startswith(("data/", "evals/")):
            violations += 1
            print(f"ERROR [csv-fuera-de-lugar]: {rel}")
            print("  POR QUÉ: los CSV pueden traer datos personales o exportaciones que no deben versionarse.")
            print("  CÓMO ARREGLAR: muévelo a data/<oficial|sintetico|externa>/ o a data/private/ (ignorado).")
        if p.suffix in TEXT_EXT and p.stat().st_size < 2_000_000:
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if SECRET_RE.search(line):
                    violations += 1
                    print(f"ERROR [secreto-en-repo]: {rel}:{n}")
                    print("  POR QUÉ: el repositorio es visible para el jurado; una clave filtrada se usa en minutos.")
                    print("  CÓMO ARREGLAR: bórrala, revócala en el proveedor y léela desde .env.")

    if violations:
        print(f"\n{violations} violación(es) de arquitectura.")
        sys.exit(1)
    print("OK: reglas de arquitectura cumplidas.")


if __name__ == "__main__":
    main()
