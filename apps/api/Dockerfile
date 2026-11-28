# API Gramo. Contexto de build = raíz del repo (necesita data/ para el seed).
#   docker build -f apps/api/Dockerfile -t gramo-api .
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never
WORKDIR /app/apps/api
# Capa de dependencias: solo cambia si cambia uv.lock (ruedas oficiales, nada se compila).
COPY apps/api/pyproject.toml apps/api/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY apps/api/alembic.ini ./
COPY apps/api/migrations ./migrations
COPY apps/api/src ./src
RUN uv sync --frozen --no-dev

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/apps/api/.venv/bin:$PATH"
# El seed lee data/ relativo al repo (apps/api/src/cba -> /app/data).
RUN useradd --system --uid 10001 --home-dir /app gramo
COPY --from=build --chown=gramo /app/apps/api /app/apps/api
COPY --chown=gramo data /app/data
COPY --chown=gramo evals /app/evals
COPY --chmod=0755 apps/api/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
WORKDIR /app/apps/api
USER gramo
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=40s --retries=5 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=4)"
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["uvicorn", "cba.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--no-access-log"]
