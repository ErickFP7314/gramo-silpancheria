# Base de datos (PostgreSQL 17)

Migraciones con Alembic (una por feature, nombre `fNN_descripcion`). Nunca editar una migración ya integrada: crear otra.

## Tablas mínimas (Must)
| Tabla | Claves y columnas clave |
|---|---|
| `producto` | id ('PROD-01'), nombre, categoria (Platos/Bebidas), area (Cocina/Barra), precio_venta NUMERIC(10,2), activo |
| `insumo` | id ('INS-01'), nombre, unidad CHECK (g/ml/unid), stock_minimo NUMERIC(14,3), vida_util_dias, proveedor_preferido_id |
| `receta_linea` | producto_id, insumo_id, cantidad NUMERIC(14,3) — PK(producto_id, insumo_id) |
| `proveedor` | id ('PROV-01'), nombre |
| `precio_insumo` | id, insumo_id, proveedor_id, precio_unitario NUMERIC(14,6), vigente_desde TIMESTAMPTZ, origen, registrado_por — índice (insumo_id, vigente_desde DESC) |
| `inventario_saldo` | insumo_id PK, cantidad NUMERIC(14,3), actualizado_en |
| `movimiento_inventario` | id BIGSERIAL, insumo_id, tipo, cantidad (con signo), costo_unitario, referencia_tipo, referencia_id, origen, creado_en, creado_por |
| `pedido` | id, codigo ('PED-101'), modalidad (mesa/para_llevar), mesa, estado, total NUMERIC(10,2), idempotency_key UNIQUE, origen, creado_en |
| `pedido_item` | pedido_id, producto_id, cantidad, precio_unitario (congelado al vender) |
| `comanda` / `comanda_item` | pedido_id, area, estado (pendiente/en_preparacion/listo/entregado), tiempos por estado |
| `alerta` | id, tipo, insumo_id/producto_id, abierta BOOL, valor, umbral, creada_en, cerrada_en — índice único parcial (tipo, insumo_id) WHERE abierta |
| `recomendacion` | id, tipo (compra/precio/anomalia), estado (propuesta/aprobada/editada/rechazada), entrada JSONB, salida_determinista JSONB, salida_llm JSONB, baseline JSONB, modelo, prompt_version, decidido_por, decidido_en |
| `evento_outbox` | id, tipo, payload JSONB, creado_en, publicado_en |
| `auditoria` | quién, qué, cuándo, antes/después |
| `usuario` | id, nombre, rol (mesero/cocina/barra/admin), pin_hash |

Should/Could: `lectura_iot` (device_id, seq, ts, valor, unidad, insumo_id — UNIQUE(device_id, seq)), `conteo_fisico`, `asiento`/`asiento_linea`.

## Reglas
- Todo lo importado o generado lleva `origen` (`oficial`, `sintetico`, `demo`, `iot`, `manual`).
- Transacción del pedido: insertar pedido e ítems → bloquear saldos ordenados → movimientos → saldos → alertas → outbox → commit. Todo o nada.
- Paginación por cursor en listados largos (kardex, lecturas IoT).
- Respaldo de la demo: `pg_dump` antes del congelamiento (`make demo-reset` debe reconstruir desde CSV en cualquier caso).
