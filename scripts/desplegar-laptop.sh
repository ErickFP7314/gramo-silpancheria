#!/usr/bin/env bash
# Despliega en la laptop de la demo por ssh: git pull + make deploy-up + make deploy-seed.
# Uso: LAPTOP=usuario@host scripts/desplegar-laptop.sh
# La autenticación (llave o contraseña) la resuelve ssh; este script no guarda ni imprime secretos.
# El .env con las variables ya debe existir en la laptop (ver docs/despliegue.md).
set -euo pipefail

: "${LAPTOP:?Define LAPTOP=usuario@host}"
DIR_REMOTO="${DIR_REMOTO:-gramo-silpancheria}"

ssh -t "$LAPTOP" "cd ~/$DIR_REMOTO && git pull --ff-only && make deploy-up && make deploy-seed && make demo-check"
