# 02 · Producto: qué entra al MVP, qué queda fuera, cómo se ve la demo

> Actualización 28/11: diseño A «Afiche» con tema oscuro y ES/EN; demo en la laptop sin internet; LLM GLM-4.7-Flash (Workers AI) + Ollama local; IoT fuera del MVP. Guion nuevo por persona en `13-informe-decisiones-pitch-y-jurado.md`.

Nombre de trabajo: **Gramo** ("tu silpanchería, al gramo y al centavo"). El nombre final es decisión del equipo.

## Perfiles y pantallas
| Perfil | Pantalla | Dispositivo | Qué hace |
|---|---|---|---|
| Mesero/Caja | `/mesero` | celular | Mesa N o Para llevar, toca productos, ve total, confirma; ve estado de su pedido |
| Cocina | `/cocina` | tablet o laptop | Tarjetas de platos por pedido: Pendiente → En preparación → Listo |
| Barra | `/barra` | tablet o laptop | Igual, solo bebidas |
| Administrador | `/admin` | laptop/proyector | Ventas, alertas, márgenes antes/después, precios, kardex, recomendaciones IA (aprobar/editar/rechazar), evaluación IA vs tradicional |

## MVP (Must: F00-F12)
Importación de datos oficiales · costeo y márgenes · pedidos · descuento transaccional + alertas · comandas en tiempo real · panel admin · historia sintética + regla tradicional · pronóstico + compra sugerida · recomendación explicada con aprobación humana · evaluación medida · modo demo · despliegue y respaldo.

## Should / Could (si sobra tiempo, en este orden)
F13 inglés y F20 tema oscuro pasan a Must (28/11) → F14 margen real con IVA/IT → F16 anomalías → F21 pre-cuenta SIN VALOR FISCAL (IoT descartado) → F17 pedidos offline → F18 costo promedio ponderado → F19 asientos contables.

## Futuro (no se construye en la hackathon, se menciona en el pitch)
Facturación electrónica SIAT · impresión térmica de comandas · multi-sucursal · compras a proveedores por WhatsApp · lotes y vencimientos (PEPS real) · costos indirectos (gas, luz, sueldos) y punto de equilibrio · menú engineering (estrellas/perros) · app nativa · integración con delivery · conciliación bancaria y QR de cobro.

## La demo de 3 minutos (guion)
| Tiempo | Qué se ve | Qué se dice |
|---|---|---|
| 0:00-0:20 | Portada + dato | "En Cochabamba la carne subió de 29 a 57 Bs/kg en dos años (WFP). La silpanchería que no recalcula pierde plata en cada plato sin saberlo." |
| 0:20-0:45 | Admin: proveedor PROV-01 sube carne 48 → 56 | Márgenes cambian al instante: Silpancho 59,3 % → 55,3 %, Especial 56,0 → 51,4, Trancapecho 56,6 → 52,6 |
| 0:45-1:30 | Dos celulares: mesero carga #101, #102 (para llevar), #103 casi a la vez | Cocina recibe solo platos, Barra solo bebidas, en tiempo real; se descuentan 8 envases |
| 1:30-1:50 | Admin: alertas | Carne 440 g y naranja 500 g bajo mínimo; kardex muestra cada gramo |
| 1:50-2:40 | Recomendación IA vs regla tradicional, lado a lado | La regla compra "hasta 2x el mínimo"; la IA compra lo que pide el pronóstico del sábado, respeta 3 días de vida útil de la carne y propone 2-3 opciones de precio. El admin aprueba. Métricas del backtest en una línea |
| 2:40-3:00 | Cierre | Cuánto cuesta (casi nada, corre en un servidor del local, incluso sin internet), quién lo usa y qué sigue |

## Lo que NO estará (y qué decir si preguntan)
| No estará | Frase para el jurado |
|---|---|
| Factura SIAT | "La arquitectura tiene el puerto de facturación; integrarlo es certificación con el SIN, no un problema técnico de 9 horas." |
| Cobro/QR | "Fuera del alcance del reto: el reto pide total a cobrar." |
| Datos reales de ventas | "Usamos el paquete oficial y una historia sintética etiquetada; con datos reales se repite `make eval`." |
| Elasticidad de demanda | "No inventamos cuánto cae la venta si sube el precio: mostramos escenarios y decide el dueño." |
| IoT en producción | "Mostramos el contrato y el simulador (o el dispositivo si llegó); las lecturas no tocan el kardex sin aprobación." |
