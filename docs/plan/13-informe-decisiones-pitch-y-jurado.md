---
title: "Gramo · Informe de decisiones, plan, pitch y preguntas del jurado"
subtitle: "Silpanchería El Valle · Hackathon Cochabamba 2026 · sábado 28 de noviembre, 02:00"
lang: es
---

# 0. Resumen

- **Diseño elegido:** propuesta B, «Peltre» (el plato enlozado del mercado: el borde del plato es el margen), con tema oscuro y toda la interfaz en español e inglés.
- **Stack:** backend en Python 3.12 con FastAPI; frontend en React con Vite y TypeScript; base PostgreSQL 17.
- **Dónde corre la demo:** en la laptop de 8 GB, dentro del CBA, sin depender de internet. El servidor de casa publica una URL con un túnel de Cloudflare con nombre. Es un respaldo y la dirección que se deja para después del evento.
- **LLM en línea:** GLM-4.7-Flash en Cloudflare Workers AI, con plan gratuito.
- **LLM sin internet:** Qwen3.5 4B en Ollama, en la laptop. Si ambos fallan, una explicación de plantilla.
- **Bono:** inglés y funcionamiento sin internet. El bono vale como máximo +5; llevamos dos razones para obtenerlo, por si una falla.
- **IoT:** no está en la rúbrica. Queda fuera del MVP; el Arduino Uno no se usa.
- **Reglas de negocio:**
  - El inventario se descuenta al confirmar el pedido.
  - Se permite stock negativo, con alerta.
  - La historia sintética va etiquetada.
  - La regla tradicional es min-max: reponer hasta 2 veces el mínimo.
- **Nada del documento anterior contradice el plan.** La rúbrica actual pesa igual; solo cambian detalles de formato (sección 1).
- **Lo más urgente:** crear el repositorio público y hacer el primer commit ahora. El reglamento exige historial continuo durante el evento.
- **Factura como imagen:** no. Simular una factura del SIN puede leerse como «falsear información». Si sobra tiempo: una pre-cuenta «SIN VALOR FISCAL», real y generada desde el pedido.

# 1. Documento anterior frente a la rúbrica actual

Se compararon «Evaluación Hackathon Regional 2026» (anterior) con el Reglamento y el Desafío de Cochabamba (actuales). **Manda el actual.**

| Tema | Documento anterior | Reglamento y Desafío actuales | Qué hacemos |
|--------------|-------------------------|-------------------------------|------------------------|
| Problema | Banco de problemáticas por formulario; el jurado revela 2 retos por sede y cada equipo elige uno | Caso único «Silpanchería El Valle», con el mismo escenario en vivo para todos | Seguimos el caso único |
| Duración | «Historial continuo durante las 12 horas» | Viernes 20:15 en remoto; sábado de 08:00 a 12:00 en el CBA; congelamiento 30 min antes de los pitches | Commits cada 20-40 min desde ya |
| Pitch | Preguntas de 3 a 5 min (la tabla dice 3-5; el texto dice 3) | 3 min de demo y 2 min de preguntas (5 min en total) | Ensayar 3 + 2 |
| Desempate | B (evidencia de funcionamiento), luego A (demo de flujo completo), luego votación y luego el jurado técnico de mayor experiencia | B (IA pertinente y evidenciada), luego A, luego C, luego votación secreta y luego el jurado técnico designado | La IA medida es lo que desempata |
| Jurado | Perfiles técnicos y expertos del sector | Desarrolladores, arquitectos, especialistas en IA y personas del sector gastronómico, turístico y empresarial de Cochabamba | Hablar el idioma del dueño y defender lo técnico |
| Premio | Los mejores de cada sede van a la Nacional | El ganador representa a Cochabamba en la Nacional, en Santa Cruz | Sin cambio |
| Rúbrica | A 25, B 25 (8/12/5), C 20, D 10, E 10, F 10 y bono +5 | Igual | Sin cambio |
| IoT | No aparece | No aparece | Fuera del MVP |

Dos frases del documento anterior siguen valiendo y conviene tenerlas presentes:

- «Demo en vivo de flujo completo (no maqueta)». Los mockups sirven de guía visual; lo que se muestra es la app real.
- «Cualquier integrante debe responder». Por eso todos estudian la sección 10.

# 2. Decisiones del equipo

| # | Pregunta | Decisión | Consecuencia |
|---|------------------|--------------------------|--------------------------------|
| 1 | Backend | **Python 3.12 + FastAPI** | Decimal nativo; la IA en el mismo lenguaje |
| 2 | Dónde corre la demo | **En la laptop, local, dentro del CBA.** El servidor de casa publica la URL con el túnel de Cloudflare | La demo no depende del Wi-Fi del CBA ni de la luz de la casa (sección 2.1) |
| 3 | LLM | **En línea:** GLM-4.7-Flash en Workers AI, gratis. **Sin internet:** Ollama con Qwen3.5 4B en la laptop. **Último recurso:** plantilla | Ollama no corre «en Cloudflare». GLM-4.7-Flash es un modelo de 30B y no cabe en 8 GB (sección 2.2) |
| 4 | Bono | **Inglés en toda la interfaz + funcionamiento sin internet** | Se demuestra en vivo: cambiar a EN y apagar el Wi-Fi |
| 5 | Descuento y stock negativo | **Al confirmar el pedido, con reverso al cancelar. Stock negativo permitido con alerta** | Nunca se bloquea una venta |
| 6 | Historia sintética y regla tradicional | **Sí, 12 semanas etiquetadas. Regla min-max (hasta 2 veces el mínimo) y precio fijo hasta la revisión mensual** | Volúmenes en la sección 5 |
| 7 | IoT | **Descartado del MVP** | No suma puntos. El Arduino Uno no tiene red: habría que comprar celda de carga y HX711 y hacer un puente serial, 2-3 h por 0 puntos |
| 8 | Quién presenta | **Todos.** Cada uno tiene un tramo del guion y todos responden | Guion por persona en la sección 9 |
| — | Diseño | **Propuesta B «Peltre», con tema oscuro y ES/EN** | Tokens claro y oscuro desde F00; ningún texto escrito directo en el código |

## 2.1 ¿La demo puede correr en Cloudflare?

**Respuesta corta:** sí, como URL pública. No como lugar donde corre la demo.

Un túnel de Cloudflare publica el servidor de tu casa en internet sin abrir puertos, así que funciona aunque ustedes estén en el CBA. Para la demo en vivo, sin embargo, depende de cuatro cosas que no controlan:

- la luz de tu casa;
- el internet de tu casa;
- el Wi-Fi del CBA;
- el propio túnel.

**Qué hacemos:**

- **Demo en vivo:** la laptop corre todo. Se levanta con `docker compose`: Postgres, la API, la web compilada y Ollama. Los celulares y la tablet se conectan a la laptop por un hotspot o un router propio. No hace falta internet, y eso además demuestra el bono offline.
- **URL pública:** un túnel con nombre desde el servidor de casa, para el README, el formulario de entrega y el «después del evento» (rúbrica F). Si el Wi-Fi del CBA funciona, la laptop también puede publicar su propio túnel.
- **Cuidado con el túnel rápido** (`trycloudflare.com`, sin cuenta): no soporta Server-Sent Events, que es como llegan las comandas en tiempo real. El túnel con nombre sí los soporta, pero necesita una cuenta de Cloudflare y un dominio en Cloudflare.
- **Plan B en el código:** si los SSE fallan, el cliente pasa solo a consultar cada 2 segundos. Así la app funciona incluso sobre un túnel rápido.

Fuentes: [Cloudflare, túneles rápidos](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/), [límites de los túneles rápidos](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/).

## 2.2 ¿Ollama en Cloudflare? ¿GLM? ¿Llevo la laptop?

- **Ollama no se instala en Cloudflare.** Cloudflare tiene su propio servicio de modelos, Workers AI, con un plan gratuito de 10 000 «neuronas» por día. Si se acaban, las llamadas fallan hasta el día siguiente; el plan pago cuesta USD 0,011 por cada 1 000 neuronas adicionales.
- **GLM sí está.** Workers AI publica `@cf/zai-org/glm-4.7-flash` desde febrero de 2026: multilingüe, con 131 072 tokens de contexto y llamadas a herramientas. Se usa desde FastAPI por la API REST. **Es nuestro LLM en línea.**
- **GLM-4.7-Flash no cabe en la laptop.** Es un modelo de unos 30B parámetros (mezcla de expertos); con 8 GB de RAM no entra. Para el modo sin internet usamos Qwen3.5 4B en Ollama, que ocupa unos 3-4 GB cuantizado.
- **Sí, lleven la laptop de 8 GB.** Es la máquina de la demo. Antes de salir de casa:
  1. Descargar el modelo de Ollama (no en el Wi-Fi del CBA).
  2. Probar `make demo-reset` y `make demo-run`.
  3. Cerrar el resto de aplicaciones.
  4. Servir la web compilada, no el servidor de desarrollo.
  5. Pre-generar la explicación al crear la recomendación.
- **Memoria de la laptop:** sistema y Docker ~2 GB, Postgres ~0,5 GB, API ~0,4 GB, Ollama ~3,5 GB, navegador ~1 GB; entra justo. Si se pone lenta, se usa un modelo de 1,5-2B o solo la plantilla, y se menciona en el pitch.
- **Claude Haiku** deja de ser necesario. Solo queda como alternativa si GLM responde mal en español.

Fuentes: [GLM-4.7-Flash en Workers AI](https://developers.cloudflare.com/workers-ai/models/glm-4.7-flash/), [anuncio del 13-feb-2026](https://developers.cloudflare.com/changelog/post/2026-02-13-glm-4.7-flash-workers-ai/), [precios de Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/).

# 3. Plan previsto: MVP en orden de prioridad

| Prioridad | Qué | Quién | Por qué ese orden |
|-----------|--------------------------------------|------|-----------------------------|
| **P0 · sin esto no hay demo** | Repositorio público y primer commit; F00 esqueleto con tokens del diseño B «Peltre» (claro y oscuro) e i18n base; F01 datos oficiales; F02 costeo; F04 descuento y alertas; F03 pedidos; F05 comandas (SSE con plan B por consulta); F06 panel admin; F11 modo demo con la prueba del escenario oficial | A: dominio e infraestructura. B: pantallas | Prototipo A (25) y demo D (10). El caso del jurado tiene que dar exacto |
| **P1 · IA, 25 pts y desempate** | F07 historia sintética y regla tradicional; F08 pronóstico y compra; F09 recomendación explicada con aprobar, editar y rechazar; F10 evaluación IA contra regla; checklist ético E | A: modelos. B: pantalla y LLM | B desempata. E (10) se cumple con lo mismo |
| **P2 · bono y entrega** | F13 inglés completo; F20 tema oscuro; F12 laptop sin internet, túnel y video de respaldo; README; declaración de uso de IA; 5 diapositivas; ensayos | Todos | Bono +5, entregables obligatorios y pitch |
| **P3 · solo si sobra tiempo** | Lista de la sección 8 | — | No mueve puntos tanto como lo anterior |

**Calendario sugerido.** Supone que todavía no hay código; si ya avanzaron, se corre hacia adelante.

| Hora | Persona A | Persona B |
|-------------|-------------------------------------------|-------------------------------------------|
| 02:00-03:00 | Crear repo, F00, F01 y F02 con prueba de costos | F00 web: tokens B «Peltre» claro y oscuro, i18n, rutas |
| 03:00-07:00 | Dormir | Dormir |
| 07:00-08:00 | F04 y prueba completa del escenario | F03 pedidos |
| 08:00-09:30 | F07 y F08 | F05 comandas y F06 panel |
| 09:30 | Integración 1: escenario de punta a punta | Integración 1 |
| 09:30-10:30 | F10 evaluación y resultados | F09 recomendación y aprobación |
| 10:30 | Integración 2: se congelan las features | Integración 2 |
| 10:30-11:30 | F12 laptop sin internet, túnel, video de respaldo | F13 inglés, F20 tema oscuro, README, declaración de IA |
| 11:30-12:00 | Dos ensayos completos, congelamiento y formulario | Dos ensayos completos, congelamiento y formulario |

# 4. Supuestos establecidos

| Supuesto | Valor | Origen |
|-----------------------------------|--------------------------------------------|------------------------------|
| Saldo inicial | Es la apertura; la historia de pedidos y mermas no se descuenta | Único modo de llegar a 440 g y 500 g |
| Precio de la carne | PH-04 (56 Bs/kg) se registra en vivo, no se precarga | Escenario oficial |
| Envases | Uno por plato para llevar; las bebidas no llevan envase | 4 + 4 platos = 8 envases |
| Redondeo | Decimal con HALF_UP, solo al mostrar | 9,545 se muestra 9,55, como espera el jurado |
| Margen en pantalla | Bruto, sobre el precio con IVA incluido, a costo de reposición | Lo pide el jurado; DS 24051 art. 9 |
| Margen real (extra) | Restando IVA 13 % e IT 3 %: 45,1 % con compras facturadas y 39,3 % sin factura (Silpancho Clásico, frente al 55,3 % bruto) | Doc. 04 |
| Vida útil de la carne | 3 días | Supuesto operativo |
| Regla tradicional | Reponer hasta 2 veces el mínimo; precio fijo hasta la revisión mensual | Decisión 6 |
| Volumen sintético (base) | 12 Clásicos, 3 Especiales, 8 Trancapechos, 10 jugos y 6 sodas por día hábil; sábado y domingo 1,6 veces | Coherente con el stock y los mínimos del paquete |
| Volumen alternativo | 40, 12 y 25 platos por día, como silpanchería grande | Para el análisis de sensibilidad |
| Pérdida diaria por el alza | 25,28 Bs/día con el volumen base y 86 Bs/día con el alternativo, si no se reajusta el precio | Diferencias de costo (1,12 + 1,60 + 0,88) por volumen |
| Tiempo ahorrado | 1 a 1,5 h/día de costeo e inventario a mano | A validar con 3 dueños |
| Costo de operación | USD 0 en piloto: servidor del local, Workers AI gratis y Ollama local | Sección 2.2 |
| Datos externos | Precios de la carne en Cochabamba según WFP: 28,9 a 57,2 Bs/kg entre ene-2024 y oct-2026 (+97,6 %) | `data/externa/wfp/` |

# 5. Qué falta definir (y el valor por defecto si no responden)

1. **Crear el repositorio ahora.** Defecto: público, nombre `gramo-silpancheria`, primer commit con el harness y la documentación. Puedo hacerlo yo si me dan el visto bueno.
2. **Volumen sintético.** Defecto: el volumen base de la tabla anterior, con el alternativo como sensibilidad.
3. **¿Tienen un dominio en Cloudflare?** Sin dominio no hay túnel con nombre; defecto: túnel rápido con el plan B por consulta.
4. **Cuenta de Cloudflare:** el ID de cuenta y un token de Workers AI. Van al `.env`, nunca al repositorio.
5. **Laptop de la demo:** sistema operativo, Docker instalado y modelo de Ollama descargado en casa.
6. **Red de la demo:** el hotspot de un celular o un router de bolsillo.
7. **Quién maneja cada pantalla:** dos celulares de mesero, la tablet o laptop de cocina y barra, y la laptop proyectada con el panel.
8. **Horario de sueño.** Defecto: dormir de 03:00 a 07:00.
9. **Responsable de la declaración de uso de IA.** Defecto: la persona B, antes de las 11:00.
10. **Nombre del producto.** Defecto: «Gramo».
11. **Licencia del repositorio.** Defecto: MIT.

# 6. Términos legales: cómo los manejamos

Aviso: esto es investigación del equipo, no asesoría legal. Lo marcado «(verificar)» no tiene fuente primaria confirmada.

| Tema | Qué hace el sistema | Qué decimos si preguntan |
|---------------------|----------------------------------------|---------------------------------------------|
| Facturación (SIAT) | No emite facturas. Tiene un «puerto» de facturación y guarda los datos que pedirá la factura | «Facturar exige certificarse ante el SIN o usar un proveedor certificado. La arquitectura lo deja listo; no lo simulamos.» |
| IVA e IT | Los precios incluyen IVA. El margen bruto se muestra como lo pide el jurado; el margen real, aparte y con sus supuestos | «Con IVA 13 % e IT 3 %, el margen real del Clásico baja a 45,1 % con compras facturadas.» |
| Valuación | Costo de reposición para decidir precios | «El DS 24051, art. 9, valora los bienes de cambio a costo de reposición o valor de mercado, el que sea menor.» |
| Compras sin factura | Se registran con su retención: 5 % IUE + 3 % IT | «Muchas compras de mercado no tienen factura; el sistema lo hace visible.» |
| Datos personales | No guarda datos de clientes; los pedidos se registran por mesa | «Bolivia no tiene una ley general de datos personales vigente; aplicamos los arts. 21 y 130 de la Constitución y minimizamos los datos.» (verificar) |
| Consumidor | El precio mostrado es el que se cobra; un cambio de precio exige aprobación humana | «La Ley 453, art. 13, exige información veraz sobre precios.» |
| Fuentes de datos | Datos oficiales del reto; WFP con atribución; datos sintéticos etiquetados | «Cada dato muestra su origen.» Licencia de WFP en HDX: CC BY-IGO (verificar) |
| Uso de IA | La IA propone y una persona aprueba; existe la declaración de uso | «No hay ley de IA en Bolivia. Seguimos el reglamento del evento y los principios de la UNESCO.» |
| Lenguaje en pantalla | «Margen bruto (antes de impuestos)», «Costo de reposición», «Ejemplo sintético», «Pre-cuenta: no es factura» | Términos con su significado exacto, nada que confunda |

# 7. ¿Mostrar una factura como imagen para causar impacto?

**Recomendación: no.**

- El reglamento sanciona «falsear información sobre el funcionamiento de la solución». Una imagen con apariencia de factura del SIN (código QR, CUF, leyendas) que el sistema no emite es exactamente eso.
- El jurado técnico lo pregunta en segundos, y la pregunta de facturación ya tiene buena respuesta (sección 6).
- El impacto emocional sale mejor de los números reales:
  - la carne en Cochabamba se duplicó en dos años;
  - «cada Clásico que vendemos hoy deja 1,12 Bs menos»;
  - los márgenes caen 4 puntos en un minuto, frente al jurado.

**Alternativa honesta, si sobra tiempo:** una **pre-cuenta «SIN VALOR FISCAL»** generada desde el pedido real. Por ejemplo, la del pedido #102 con sus 8 envases. Se puede imprimir o compartir. En el pitch: «La facturación en línea es el siguiente paso; el sistema ya guarda lo que pide la factura».

# 8. Si sobra tiempo (en este orden)

1. Pre-cuenta «SIN VALOR FISCAL» desde el pedido (~45 min).
2. Pestaña de margen real con IVA e IT (F14).
3. Detección de anomalías de consumo frente a mermas (F16, opción de IA 3).
4. Chronos-Bolt frente a AutoETS, medido en el mismo backtest. Refuerza el bono de «técnica avanzada con mejora medida».
5. PIN por rol y modo kiosco para la tablet de cocina.
6. Pedidos sin conexión en el celular (F17).
7. Costo promedio ponderado y asientos contables (F18, F19).
8. IoT con el Arduino (lo último o nunca).

# 9. Pitch de 3 minutos: todos presentan

Personas: **P1** (problema e IA), **P2** (admin y números), **P3** (pedidos y bono). Si son dos, P3 se reparte entre P1 y P2. La demo corre en vivo; las diapositivas solo abren y quedan de fondo para las preguntas.

| Tiempo | Quién | Qué se ve | Qué se dice |
|----------|------|---------------------------------------------------|----------------------------------------------------|
| 0:00-0:15 | P1 | Diapositiva 1: la carne en Cochabamba | «En Cochabamba la carne pasó de 28,9 a 57,2 Bs/kg en dos años (WFP). Una silpanchería con cuaderno no sabe cuánto pierde por plato.» |
| 0:15-0:35 | P2 | Admin: PROV-01 sube la carne de 48 a 56 | «El proveedor sube la carne. Gramo recalcula al instante: el Clásico baja de 59,3 % a 55,3 %; el Especial, de 56,0 a 51,4; el Trancapecho, de 56,6 a 52,6.» |
| 0:35-1:15 | P3 | Dos celulares cargan #101, #102 y #103 casi a la vez | «Tres pedidos en hora pico. Cocina recibe solo platos y barra solo bebidas, en tiempo real. El pedido para llevar descuenta 8 envases.» |
| 1:15-1:35 | P2 | Alertas y kardex | «Quedan 440 g de carne y 500 g de naranja: dos alertas, ni una más. Cada gramo tiene su movimiento en el kardex.» |
| 1:35-2:25 | P1 | Recomendación frente a la regla tradicional; aprobar | «La regla de siempre compra 2,56 kg. Gramo mira el pronóstico y la vida útil, y propone 4,22 kg. La IA propone; el dueño decide. Con los mismos casos medimos [cifra de `evals/resultados.md`].» |
| 2:25-2:45 | P3 | Cambio a inglés, tema oscuro, se apaga el Wi-Fi | «Funciona en inglés y sin internet: el modelo corre en esta laptop.» |
| 2:45-3:00 | P1 | Diapositiva 5 | «Cuesta USD 0 por local en el piloto. Lo usan el dueño, la caja y la cocina. Siguiente paso: dos semanas de piloto en una silpanchería real.» |

**Las 5 diapositivas:**

1. Problema en Cochabamba.
2. Solución y arquitectura en una línea.
3. IA frente al método tradicional: tabla y qué módulos usan IA.
4. Uso responsable.
5. Viabilidad y costos.

**Datos de bolsillo:**

| Dato | Valor |
|------------------------------------------|----------------------------------------------|
| Carne en Cochabamba (WFP) | 28,9 a 57,2 Bs/kg, de ene-2024 a oct-2026 (+97,6 %) |
| Inflación en Bolivia | 20,4 % en 2025; 7,08 % interanual a oct-2026 (INE, ver `fuentes.md`) |
| Costo de insumos sobre precio (Clásico) | 40,7 % antes y 44,7 % después del alza |
| Costo adicional por plato | Clásico +1,12; Especial +1,60; Trancapecho +0,88 Bs |
| Pérdida si no se reajusta el precio | 25 a 86 Bs/día según volumen; 758 a 2 580 Bs/mes |
| Precio para recuperar el margen del Clásico | 31 Bs (59,6 %); a 30 Bs queda en 58,3 % |
| Costo del LLM | USD 0 en el plan gratuito de Workers AI, o local con Ollama |
| Trampa de redondeo | `round(9.545, 2)` da 9,54 en Python; nosotros mostramos 9,55 |

# 10. Preguntas probables del jurado y respuestas

## A · Prototipo e ingeniería (25)

1. **¿Cómo evitan que tres pedidos simultáneos descuadren el inventario?**
   - Cada pedido se descuenta en una sola transacción.
   - Se bloquean las filas de saldo con `SELECT … FOR UPDATE`, siempre ordenadas por id de insumo para no trabarse.
   - El kardex solo agrega movimientos, nunca los modifica.
   - Una prueba automática corre el escenario oficial con pedidos concurrentes y verifica los 13 saldos.
2. **¿Por qué 9,55 y no 9,54?** El costo exacto es 9,545. La aritmética de coma flotante redondea mal ese caso; usamos Decimal con redondeo HALF_UP y redondeamos solo al mostrar.
3. **¿Qué pasa si se cancela un pedido?** Se agrega un movimiento de reverso; no se borra nada.
4. **¿Por qué un monolito?** El pedido y el inventario tienen que ir en una sola transacción, y había 9 horas. Los módulos se hablan por su API pública, y `harness/check_arch.py` lo verifica en cada commit.
5. **¿Cómo llega la comanda en tiempo real?** Por Server-Sent Events. Si se cortan, el cliente consulta cada 2 s y nada se pierde.
6. **¿Qué pruebas tienen?**
   - El escenario oficial completo: costos, totales, enrutamiento, 13 saldos y exactamente 2 alertas.
   - Pruebas unitarias de costeo.
   - Pruebas de punta a punta de pedidos.
7. **¿Cómo se actualiza un precio?** Se registra en el historial de precios con fecha de vigencia. El costo de reposición es el último precio vigente, y los costos de los platos se recalculan con ese evento.

## B · IA: pertinencia, implementación y evidencia (25)

8. **¿Qué módulos usan IA y cuáles no?**
   - **Sin IA:** el descuento, el costeo y las alertas. El reto exige reglas deterministas.
   - **Con IA:** el pronóstico de demanda, la compra recomendada y la explicación en lenguaje natural.
   - **Precios:** se sugieren con escenarios de margen calculados, sin inventar la elasticidad.
9. **¿Cuál es el método tradicional?** Reponer hasta dos veces el mínimo y mantener el precio hasta la revisión mensual. Es lo que hace un dueño con cuaderno.
10. **¿Con qué datos entrenan, si hay 4 pedidos?**
    - Con 12 semanas sintéticas etiquetadas, calibradas al paquete oficial.
    - Usamos modelos estadísticos (AutoETS), que no necesitan mucha historia.
    - Con datos reales se repite `make eval`.
11. **¿Cómo evalúan?** Con un backtest de origen móvil y los mismos casos para la IA y para la regla:
    - **Pronóstico:** WAPE y MASE.
    - **Inventario:** quiebres, merma y capital inmovilizado.
    - Los resultados están en `evals/resultados.md`.
12. **¿El LLM decide algo?** No.
    - El código calcula todas las cifras; el LLM solo las explica.
    - Responde en JSON validado, y una guardia compara cada cifra con ±0,01 de tolerancia.
    - Si falla, aparece el texto de plantilla.
13. **¿Qué modelo usan y por qué?**
    - **En línea:** GLM-4.7-Flash en Workers AI. Es multilingüe, rápido y gratis hasta 10 000 neuronas por día.
    - **Sin internet:** Qwen3.5 4B en Ollama, porque cabe en 8 GB.
14. **¿Cómo evitan las alucinaciones?**
    - Los números se inyectan desde el código y se validan.
    - La temperatura es baja.
    - Las respuestas se prueban con casos fijos.
    - Hay una plantilla de respaldo.
15. **¿Por qué no deep learning?** Hay pocos datos y una CPU. Como extra probamos Chronos-Bolt sin entrenamiento, y solo lo usamos si mejora el WAPE medido.
16. **¿Cómo sugieren un precio sin conocer la elasticidad?** Mostramos el margen de cada opción (28, 30 y 31 Bs) y decide el dueño. No inventamos cuánto bajaría la venta.

## C · Problema, impacto y validación (20)

17. **¿Por qué es un problema en Cochabamba?**
    - La carne se duplicó en dos años (WFP).
    - La inflación de 2025 fue de 20,4 %.
    - El costeo sigue en cuaderno: el dueño no ve cuánto pierde hasta fin de mes.
18. **¿De dónde salen los 25 a 86 Bs/día?**
    - Es la diferencia de costo de cada plato (1,12 + 1,60 + 0,88) multiplicada por el volumen diario.
    - Damos un rango porque el volumen es un supuesto.
19. **¿Lo validaron con dueños?** Todavía no, y lo decimos así. Plan: 3 entrevistas y un piloto de 2 semanas, midiendo antes y después.
20. **¿Cuánto tiempo ahorra?** Suponemos entre 1 y 1,5 h/día de costeo e inventario a mano, a validar en el piloto.

## D · Demo y defensa técnica (10)

21. **¿Qué parte del código hizo la IA?**
    - Lo declaramos en `docs/declaracion-uso-ia.md`.
    - Las decisiones de arquitectura y de dominio son nuestras.
    - Cualquiera de nosotros explica cualquier archivo.
22. **Muestren dónde se calcula el costo.** Ir al módulo de costeo, abrir el cálculo de la receta y mostrar su prueba.

## E · Uso responsable (10)

23. **¿Qué datos personales manejan?** Ninguno de clientes: los pedidos se registran por mesa. Cada rol entra con un PIN.
24. **¿Qué sesgos tiene?**
    - El pronóstico refleja la historia sintética.
    - Por eso se etiqueta, se muestran intervalos y decide una persona.
    - Se recalibra con datos reales.
25. **¿Y si la IA se equivoca?** Solo propone; no ejecuta nada. Cada decisión queda registrada con quién la tomó.
26. **¿De dónde vienen los datos?** Del paquete oficial, de WFP (HDX) y de la historia sintética. Cada uno está etiquetado con su origen.

## F · Viabilidad y sostenibilidad (10)

27. **¿Cuánto cuesta operarlo?**
    - **Piloto:** USD 0. Corre en un servidor del local, con Workers AI gratis y Ollama local.
    - **Servicio para 100 locales:** cerca de USD 2 por local al mes en infraestructura.
28. **¿Quién lo mantiene?**
    - El equipo.
    - Todo se levanta con un solo `docker compose`, con migraciones versionadas y respaldos automáticos.
    - Las actualizaciones se hacen por el túnel.
    - Las pruebas del escenario evitan regresiones.
29. **¿Modelo de negocio?**
    - Suscripción mensual en bolivianos por local, con un plan gratuito sin IA.
    - Referencia de mercado: Fudo cobra USD 35/mes.
30. **¿Por qué no usar un POS existente?** Los POS no calculan el costo por gramo cuando cambia el precio de un insumo, no comparan la IA con la regla del dueño y no funcionan sin internet en el local.

## Bono y temas legales

31. **¿Funciona sin internet?** Se demuestra en vivo: se apaga el Wi-Fi y todo sigue funcionando, con el LLM local.
32. **¿En inglés?** Toda la interfaz cambia con un botón, y la explicación del LLM también sale en inglés.
33. **¿Emiten factura?** No. Ver la sección 6: hay un puerto de facturación listo y nada simulado.
34. **¿Por qué el margen no descuenta impuestos?** El jurado pide el margen bruto. El margen real con IVA e IT va en una pestaña aparte, con sus supuestos visibles.

# 11. Fuentes nuevas de esta actualización

- Cloudflare, túneles rápidos y sus límites (sin SSE): <https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/> · <https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/>
- Workers AI, GLM-4.7-Flash: <https://developers.cloudflare.com/workers-ai/models/glm-4.7-flash/> · <https://developers.cloudflare.com/changelog/post/2026-02-13-glm-4.7-flash-workers-ai/>
- Workers AI, precios y plan gratuito: <https://developers.cloudflare.com/workers-ai/platform/pricing/>
- El resto de las fuentes legales, contables y de datos está en `docs/plan/fuentes.md`.
