# DECISIONS — registro de decisiones (lo edita el líder técnico)

Formato: Dxx · decisión · por qué · cómo escala · revisar cuando. Detalle y alternativas: `docs/plan/03-arquitectura.md`.

- **D01** · Python 3.12 + FastAPI en backend, React + Vite + TS (PWA) en frontend · IA y Decimal nativos, un solo lenguaje en backend · workers horizontales · revisar si el equipo elige TS (pregunta 1).
- **D02** · Monolito modular hexagonal · transacción única pedido+inventario, modularidad visible · extraer `ia`/`iot` · cuando un módulo tenga carga propia.
- **D03** · PostgreSQL 17 · transacciones, FOR UPDATE, JSONB · tenant_id + RLS, réplicas · al pasar de 1 local.
- **D04** · Decimal + ROUND_HALF_UP; unidades base g/ml/unid · exactitud al centavo (9.545 → 9.55) · igual · nunca.
- **D05** · Kardex append-only + saldo materializado + bloqueo ordenado · auditable y concurrente · particionar por mes · >10 M movimientos.
- **D06** · Descontar al confirmar; reverso al cancelar · visibilidad en hora pico · igual · si el dueño prefiere al "Listo".
- **D07** · Stock negativo permitido con alerta · no bloquear ventas por saldo teórico · configurable por insumo · tras conteos IoT confiables.
- **D08** · Márgenes a costo de reposición; contable a CPP (F18) · lo pide el jurado, DS 24051 art. 9 · PEPS con lotes · cuando haya vencimientos.
- **D09** · SSE para tiempo real · simple, reconecta, pasa proxies · broker de eventos con varias instancias · >1 instancia de API.
- **D10** · IA propone, humano aprueba; LLM solo explica con guardia numérica · rúbrica E, evita alucinaciones · autoaprobación por umbral auditada · tras 3 meses de aciertos medidos.
- **D11** · statsforecast + baselines; Chronos-Bolt opcional · CPU, intervalos, explicable · modelo global multi-local · con datos reales.
- **D12** · LLM híbrido (actualizado 28/11): GLM-4.7-Flash en Cloudflare Workers AI en línea, Ollama + Qwen3.5 4B en la laptop sin internet, plantilla como último recurso · USD 0 y bono Edge · router por costo/latencia · si GLM responde mal en español (alternativa: Claude Haiku 5.5).
- **D13** · Historia sintética etiquetada (`origen='sintetico'`) · 4 pedidos no alcanzan · reemplazar por datos reales · apenas existan.
- **D14** · IoT por MQTT → conteos físicos, nunca kardex directo · sensores derivan; el kardex es contable · EMQX/HiveMQ · >50 dispositivos. **Descartado del MVP el 28/11** (no está en la rúbrica); queda como futuro.
- **D15** · Local-first (actualizado 28/11): la demo corre en la laptop en el CBA; el servidor de casa publica la URL con un túnel de Cloudflare con nombre; SSE con plan B por consulta cada 2 s · no depender del Wi-Fi del CBA ni de la casa · mismo compose en VPS o SaaS · post-evento.
- **D16** · i18n ES/EN desde F00 · bono barato · más idiomas · nunca.
- **D17** · Montos como string decimal en la API · JS pierde precisión · igual · nunca.
- **D18** · Diseño B «Peltre» (plato enlozado del mercado; el borde del plato es el margen) con tema oscuro (peltre azul marino) y ES/EN en toda la interfaz · lo eligió el equipo el 28/11 (corrigió una primera respuesta que decía A) · tokens claro/oscuro desde F00 · nunca mezclar con las otras propuestas.
- **D19** · No mostrar imágenes de facturas simuladas; si sobra tiempo, pre-cuenta «SIN VALOR FISCAL» (F21) · el reglamento sanciona falsear el funcionamiento · facturación real con proveedor certificado · post-evento.
- **D20** · Volumen sintético base coherente con el stock del paquete (12/3/8 platos por día hábil, ×1,6 fin de semana) y sensibilidad con 40/12/25 · el impacto se presenta como rango 25-86 Bs/día · reemplazar por ventas reales · apenas existan.
- **D21** · Paleta del logo nuevo (carbón, brasa naranja, yema, colores de comida) sobre la estructura del diseño B; tipografía Baloo 2 + Nunito; foto de cada plato e insumo (Wikimedia Commons, licencias libres con créditos) · el equipo adoptó el logo el 28/11 y pidió una interfaz más asociada a la comida e intuitiva · se conservan los nombres de los tokens (`cobalto` = brasa) para no tocar componentes a horas del cierre · fotos propias del local · cuando haya fotos del local.
