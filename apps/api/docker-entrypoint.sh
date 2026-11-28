#!/bin/sh
# Migra la base al arrancar (idempotente) y luego ejecuta el comando del contenedor.
set -eu
alembic upgrade head
exec "$@"
