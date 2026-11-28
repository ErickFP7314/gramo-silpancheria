#!/usr/bin/env python3
"""Puerta de estado de las features (harness).

Uso:
  python3 harness/feature.py list [--owner A|B]     # tabla de features y estado
  python3 harness/feature.py next --owner A          # siguiente feature lista para empezar
  python3 harness/feature.py start F01 --wt wt-feed  # pasa a 'active' (WIP=1 por worktree)
  python3 harness/feature.py verify F01              # corre la verificación; 'passing' solo si sale 0
  python3 harness/feature.py block F01 "motivo"      # marca 'blocked' con motivo
  python3 harness/feature.py status                  # resumen y tasa de finalización verificada

Reglas: las definiciones viven en features.json (solo las edita el líder técnico).
El estado vive en harness/state/<ID>.json, un archivo por feature, para que dos
worktrees no choquen al integrar. Nadie edita esos archivos a mano.
Solo usa la biblioteca estándar de Python 3.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEATURES = Path(os.environ.get("FEATURES_FILE", ROOT / "features.json"))
STATE_DIR = Path(os.environ.get("STATE_DIR", ROOT / "harness" / "state"))
STATES = ("not_started", "active", "blocked", "passing")


def load_features():
    data = json.loads(FEATURES.read_text(encoding="utf-8"))
    return {f["id"]: f for f in data["features"]}


def read_state(fid):
    p = STATE_DIR / f"{fid}.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"id": fid, "state": "not_started"}


def write_state(fid, **fields):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    st = read_state(fid)
    st.update(fields)
    st["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    (STATE_DIR / f"{fid}.json").write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return st


def git_rev():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, timeout=5).stdout.strip() or None
    except Exception:
        return None


def deps_ok(f):
    return all(read_state(d)["state"] == "passing" for d in f.get("depends_on", []))


def fail(msg, why=None, fix=None, code=1):
    print(f"ERROR: {msg}")
    if why:
        print(f"POR QUÉ: {why}")
    if fix:
        print(f"CÓMO ARREGLAR: {fix}")
    sys.exit(code)


def get(fid):
    feats = load_features()
    if fid not in feats:
        fail(f"No existe la feature {fid}.", fix="Revisa los IDs con: python3 harness/feature.py list")
    return feats[fid]


def cmd_list(owner=None):
    print(f"{'ID':<4} {'Prio':<6} {'Dueño':<5} {'Estado':<12} Título")
    for fid, f in load_features().items():
        if owner and f["owner"] != owner:
            continue
        st = read_state(fid)
        mark = "" if deps_ok(f) else "  (dependencias pendientes)"
        print(f"{fid:<4} {f['priority']:<6} {f['owner']:<5} {st['state']:<12} {f['title']}{mark}")


def cmd_next(owner):
    order = {"must": 0, "should": 1, "could": 2}
    cands = [f for fid, f in load_features().items()
             if f["owner"] == owner and read_state(fid)["state"] == "not_started" and deps_ok(f)]
    cands.sort(key=lambda f: (order[f["priority"]], f["id"]))
    if not cands:
        print("No hay features listas para empezar (todas empezadas o con dependencias pendientes).")
        return
    f = cands[0]
    print(f"{f['id']} [{f['priority']}] {f['title']}\n\nComportamiento: {f['behavior']}\n"
          f"Verificación: {f['verification']}\nExclusiones: {f['exclusions']}")


def cmd_start(fid, wt):
    f = get(fid)
    if not wt:
        fail("Falta --wt.", why="WIP=1 se controla por worktree.", fix=f"python3 harness/feature.py start {fid} --wt <nombre-del-worktree>")
    if not deps_ok(f):
        pend = [d for d in f["depends_on"] if read_state(d)["state"] != "passing"]
        fail(f"{fid} depende de features que no están en 'passing': {', '.join(pend)}.",
             fix="Termina primero esas features o coordina con su dueño.")
    for other in load_features():
        st = read_state(other)
        if other != fid and st["state"] == "active" and st.get("worktree") == wt:
            fail(f"El worktree {wt} ya tiene {other} activa.", why="WIP=1: una feature por worktree a la vez.",
                 fix=f"Termina {other} (verify) o márcala blocked antes de empezar {fid}.")
    st = read_state(fid)
    if st["state"] == "passing":
        fail(f"{fid} ya está en 'passing'.", why="El estado 'passing' es irreversible.",
             fix="Si hay una regresión, crea una feature nueva o avisa al líder técnico.")
    write_state(fid, state="active", worktree=wt, started_at=time.strftime("%H:%M"))
    print(f"{fid} activa en {wt}.\nVerificación que debe pasar: {f['verification']}")


def cmd_verify(fid):
    f = get(fid)
    st = read_state(fid)
    if st["state"] == "passing":
        print(f"{fid} ya está en 'passing'.")
        return
    print(f"Verificando {fid}: {f['verification']}\n")
    t0 = time.time()
    proc = subprocess.run(f["verification"], shell=True, cwd=ROOT, capture_output=True, text=True)
    out = (proc.stdout + proc.stderr).strip().splitlines()
    tail = "\n".join(out[-15:])
    secs = round(time.time() - t0, 1)
    if proc.returncode == 0:
        write_state(fid, state="passing", evidence={"command": f["verification"], "exit_code": 0,
                    "seconds": secs, "git": git_rev(), "output_tail": out[-5:]})
        print(tail)
        print(f"\nOK: {fid} pasa a 'passing'. Actualiza progress/<tu-worktree>.md y haz commit.")
    else:
        write_state(fid, state="active", last_failure={"exit_code": proc.returncode, "output_tail": out[-10:]})
        print(tail)
        fail(f"La verificación de {fid} falló (código {proc.returncode}). Sigue en 'active'.",
             why="'Hecho' significa que el comando de verificación sale con 0, no que el código esté escrito.",
             fix="Lee la salida de arriba, corrige la causa y vuelve a correr verify. "
                 "Si el test no existe todavía, escríbelo primero (TDD). Si falta algo de otra feature, usa block.")


def cmd_block(fid, reason):
    get(fid)
    write_state(fid, state="blocked", reason=reason)
    print(f"{fid} bloqueada: {reason}. Anótalo en progress/<tu-worktree>.md y avisa a tu compañero.")


def cmd_status():
    feats = load_features()
    counts = {s: 0 for s in STATES}
    for fid in feats:
        counts[read_state(fid)["state"]] += 1
    must = [fid for fid, f in feats.items() if f["priority"] == "must"]
    must_ok = sum(read_state(fid)["state"] == "passing" for fid in must)
    activated = counts["active"] + counts["blocked"] + counts["passing"]
    vcr = (counts["passing"] / activated) if activated else 1.0
    print(f"Estados: {counts}")
    print(f"Must en passing: {must_ok}/{len(must)}")
    print(f"Tasa de finalización verificada (passing/activadas): {vcr:.2f}")
    if vcr < 1.0 and counts["active"] > 2:
        print("AVISO: hay varias features activas sin terminar. Cierra una antes de abrir otra.")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    cmd, args = argv[1], argv[2:]
    opt = lambda name: args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None
    if cmd == "list":
        cmd_list(opt("--owner"))
    elif cmd == "next":
        cmd_next(opt("--owner") or fail("Falta --owner A|B."))
    elif cmd == "start" and args:
        cmd_start(args[0], opt("--wt"))
    elif cmd == "verify" and args:
        cmd_verify(args[0])
    elif cmd == "block" and len(args) >= 2:
        cmd_block(args[0], " ".join(args[1:]))
    elif cmd == "status":
        cmd_status()
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
