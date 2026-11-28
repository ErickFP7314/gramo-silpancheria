# Dominio y contabilidad: invariantes que no se negocian

Explicación completa y fuentes: `docs/plan/04-contabilidad-y-costeo.md`.

## Números
- Cantidades en unidades base (`g`, `ml`, `unid`) como `Decimal` (NUMERIC(14,3)). Precios unitarios en Bs por unidad base como NUMERIC(14,6) (0.0480 Bs/g). Montos NUMERIC(14,4) internos.
- Redondeo comercial `ROUND_HALF_UP` a 2 decimales **solo al presentar o al persistir un total de documento**. Nunca en pasos intermedios. PROD-03 vale 9.545 exacto → se muestra 9.55.
- Margen bruto % = (precio − costo) / precio × 100, presentado con 1 decimal HALF_UP.

## Costeo
- **Costo de reposición** (precio vigente del proveedor) para costos de receta y márgenes: es lo que pide el jurado y lo que usa el DS 24051 art. 9 para bienes de cambio ("costo de reposición o valor de mercado, el que sea menor").
- Precio vigente de un insumo = último registro en `precio_insumo` con `vigente_desde <= ahora` (si hay varios proveedores, el del proveedor preferido del insumo).
- Registrar un precio nuevo NO cambia el valor contable del stock que ya está en almacén (se compró al precio anterior). La diferencia es resultado por tenencia (F18).
- Envase: +1 INS-13 por cada **plato** (categoría Platos) en modalidad Para llevar. Las bebidas no llevan envase. El costo del plato para llevar incluye 0.80 Bs.

## Kardex (inventario)
- `movimiento_inventario` es append-only: `tipo ∈ {saldo_inicial, compra, consumo_venta, reverso_venta, merma, ajuste_conteo}`, `cantidad` con signo, `costo_unitario`, `referencia` (pedido, merma, conteo), `origen ∈ {oficial, sintetico, demo, iot}`, `creado_por`.
- `inventario_saldo` = suma de movimientos por insumo; se actualiza en la misma transacción. Prueba de propiedad: siempre cuadra.
- Descuento al **confirmar** el pedido (decisión D06). Cancelar = movimientos `reverso_venta`, nunca borrar.
- Stock negativo permitido con alerta (D07): el sistema no bloquea una venta por un saldo teórico que puede estar mal.
- Concurrencia: `SELECT ... FOR UPDATE` sobre los saldos implicados **ordenados por id_insumo** (evita deadlocks). Tres pedidos en paralelo = mismo resultado que en serie.
- Saldo inicial oficial = apertura. Pedidos PED-098..100 y mermas MER-01..06 son historia previa: se importan para análisis y NO se descuentan.

## Alertas
- Stock mínimo: al cruzar de ≥ mínimo a < mínimo se abre UNA alerta por insumo; se cierra cuando vuelve a ≥ mínimo. Escenario oficial: exactamente INS-01 (440 g) e INS-11 (500 g).
- Margen bajo (opcional): margen de un producto < umbral configurable tras un cambio de precio.

## Mermas
- Normal (inherente: recorte de nervios de la carne, cáscara): forma parte del costo de lo vendido; se registra como `merma` con motivo.
- Anormal (rotura, vencimiento, robo): se registra aparte. Para efectos del IUE, la baja de mercancías y las pérdidas por caso fortuito exigen aviso al SIN (DS 24051 arts. 23 y 30). El sistema guarda evidencia (fecha, cantidad, motivo, foto opcional, quién).

## Impuestos (F14, solo para mostrar margen real)
- Precio de venta incluye IVA 13 % (débito fiscal = 13 % del precio facturado). IT 3 % sobre ingresos brutos.
- Crédito fiscal = 13 % de compras **con factura**. Compras en mercado sin factura no generan crédito, y si el comprador es agente de retención debe retener 5 % IUE + 3 % IT (bienes).
- Supuestos visibles y configurables (% de compras con factura, régimen). No genera declaraciones.
