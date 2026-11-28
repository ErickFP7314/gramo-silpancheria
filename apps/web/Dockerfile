# Web Gramo: build de Vite servido por Caddy. Contexto de build = raíz del repo.
#   docker build -f apps/web/Dockerfile -t gramo-web .
FROM node:22-alpine AS build
WORKDIR /web
COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY apps/web/ ./
# Mismo origen: el cliente llama a `${VITE_API_URL}/api/...`; vacío = ruta relativa /api/...
ARG VITE_API_URL=
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

FROM caddy:2-alpine
COPY infra/caddy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /web/dist /srv
EXPOSE 80
