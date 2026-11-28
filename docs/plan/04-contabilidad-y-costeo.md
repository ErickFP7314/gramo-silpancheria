# 04 · Contabilidad avanzada y costeo para una silpanchería

Reglas operativas para agentes: `docs/agents/dominio-y-contabilidad.md`. Este documento explica el porqué y las fuentes.

## 1. Tres "costos" distintos que el sistema no debe confundir
| Costo | Qué es | Para qué sirve | En el sistema |
|---|---|---|---|
| **Estándar / de receta** | Gramaje de receta × precio unitario | Fijar precio, medir margen por plato | `costeo` (F02) |
| **De reposición** | Lo que costaría comprar hoy (precio vigente del proveedor) | Decidir precio y compras cuando hay inflación | Precio vigente en `compras` |
| **Contable (histórico)** | Lo que realmente se pagó por el stock que hay | Libros, impuestos, resultado del periodo | Kardex con promedio ponderado (F18) |

El caso del jurado recalcula con **reposición**: la carne del almacén se compró a 48 Bs/kg, pero el dueño necesita saber que reponerla cuesta 56. Ejemplo del caso: los 2 060 g consumidos cuestan 98,88 Bs a precio histórico y 115,36 Bs a reposición; la diferencia de 16,48 Bs es **resultado por tenencia**, no ganancia operativa. Explicar esto en la ronda de preguntas muestra dominio contable.

**Respaldo normativo:** el Reglamento del IUE (DS 24051, art. 9) valora los bienes de cambio "a costo de reposición o valor de mercado, el que sea menor" y exige un sistema de valuación uniforme ([texto compilado](https://boliviaimpuestos.com/normativa/ds-24051-completo/)). El art. 35 pide, para empresas que transforman insumos, registrar el movimiento de materias primas, productos en proceso y terminados con unidades de medida y costos: un kardex al gramo cumple ese espíritu.

## 2. Métodos de valuación de inventario
- **Promedio ponderado móvil (CPP):** recomendado para insumos fungibles (carne, arroz, aceite). Cada compra recalcula el costo promedio; cada consumo sale a ese promedio. Simple y estable.
- **PEPS (FIFO):** exige lotes. Útil cuando haya vencimientos (carne, naranja). Futuro.
- **UEPS:** no recomendable (NIIF no lo admite).
- Elegir uno y mantenerlo ("sistema uniforme", DS 24051 art. 9; art. 37 exige revelar los criterios de valuación).

## 3. Consumo teórico vs real y mermas
- **Consumo teórico** = Σ (ventas × gramaje de receta). Es lo que el sistema descuenta de forma determinista.
- **Consumo real** = saldo inicial + compras − saldo final contado (conteo o balanza IoT).
- **Varianza** = real − teórico − mermas registradas. Es la métrica que vigila la detección de anomalías (F16). En la industria se mide como "food cost real % − food cost ideal %" ([Toast](https://pos.toasttab.com/blog/on-the-line/how-to-calculate-food-cost-percentage)).
- Tipos de merma: **normal** (recorte de nervios de la carne, cáscara de naranja, cambio de aceite: MER-06, MER-05 y MER-03 del paquete) forma parte del costo; **anormal** (rotura en recepción MER-04, vencimiento, robo) es pérdida. Para el IUE, la baja de mercancías obsoletas o fuera de uso se comunica al SIN dentro de los 10 días hábiles previos a la baja (DS 24051 art. 30), y las pérdidas por caso fortuito, fuerza mayor o delitos de terceros son deducibles con aviso dentro de 15 días (art. 23). El sistema guarda fecha, cantidad, motivo y responsable para respaldar esos avisos.
- **Rendimiento (yield):** si mañana la receta se expresa en carne limpia y el proveedor entrega carne con nervio, el gramaje de compra = gramaje de receta ÷ rendimiento. Con MER-06 (180 g de recorte) el equipo puede estimar un rendimiento si sabe cuánto se limpió. Futuro.

## 4. Margen bruto vs margen real con impuestos (F14)
El paquete muestra margen bruto = (precio − costo de insumos) / precio. Pero en el Régimen General el precio **incluye IVA 13 %** y además se paga **IT 3 %** sobre ingresos brutos ([LookupTax IVA Bolivia](https://www.lookuptax.com/docs/es/guia-fiscal/guia-iva-bolivia), [Jefe](https://www.chejefe.com/blog/finanzas/iva-restaurantes-bolivia)). El crédito fiscal solo existe si los insumos se compran **con factura**.

Silpancho Clásico con carne a 56 Bs/kg (precio 28,00; costo 12,52):
| Concepto | Compras 100 % con factura | Compras 0 % con factura (mercado) |
|---|---|---|
| Débito IVA (13 % de 28) | −3,64 | −3,64 |
| IT (3 % de 28) | −0,84 | −0,84 |
| Costo insumos | −12,52 | −12,52 |
| Crédito fiscal (13 % de 12,52) | +1,63 | 0 |
| **Margen después de impuestos indirectos** | **12,63 Bs (45,1 %)** | **11,00 Bs (39,3 %)** |
| Margen bruto del paquete | 15,48 Bs (55,3 %) | 15,48 Bs (55,3 %) |

Lectura: comprar sin factura en el mercado sale "más barato" en apariencia, pero cuesta 1,63 Bs de crédito fiscal por plato. Además, una persona jurídica o unipersonal que compra bienes a vendedores sin NIT debe retener 5 % IUE + 3 % IT ([SIN, preguntas sobre retenciones](https://www.impuestos.gob.bo/wp-content/uploads/2025/10/PREGUNTAS-RETENCIONES-25.pdf); [ejemplo de cálculo](https://boliviaimpuestos.com/retenciones-tributarias-compras-sin-factura/)). Esto es una función diferenciadora real: "margen que sí te queda".

## 5. Precio sugerido y escenarios (opción 4 del reto)
- Precio para recuperar el margen anterior: `p = costo / (1 − margen_objetivo)`. Silpancho: 12,52 / (1 − 0,593) = 30,76 → redondeo comercial a 31,00 Bs.
- Escenarios mostrados, no impuestos: mantener 28 (margen 55,3 %), subir a 30 (58,3 %), subir a 31 (59,6 %), mantener precio y bajar 10 g de carne (no recomendado: calidad), promover Trancapecho o Jugo (64 %).
- Impacto diario (con volúmenes sintéticos declarados: 40 clásicos, 12 especiales, 25 trancapechos al día): +1,12×40 + 1,60×12 + 0,88×25 = **86,0 Bs/día** de costo extra si no se ajusta nada (~2 580 Bs/mes en 30 días). Con datos reales cambia el número; la fórmula queda.
- Ingeniería de menú (Kasavana y Smith, 1982): clasifica platos por popularidad y **margen de contribución** (no por % de costo) ([OpenTextBC](https://opentextbc.ca/basickitchenandfoodservicemanagement/chapter/describe-the-principles-of-menu-engineering/)). Futuro: "estrellas, caballos de batalla, enigmas y perros".

## 6. Compras: regla tradicional vs inteligente
- **Tradicional (baseline):** min-max. Si stock < mínimo, pedir hasta 2× el mínimo. No mira demanda futura, vida útil ni tendencia de precio.
- **Punto de reorden clásico:** ROP = demanda diaria × tiempo de entrega + stock de seguridad; SS = z · σ_demanda · √L.
- **Inteligente (F08):** demanda pronosticada (con intervalos) × receta → necesidad por insumo en el horizonte hasta la siguiente entrega + SS − stock − pedidos en tránsito; tope por vida útil (carne ≤ 3 días); si el precio viene subiendo y la vida útil lo permite, adelantar compra; si viene bajando, comprar lo justo.

## 7. Registros contables (Could, F19)
Asientos de partida doble generados por eventos:
- Compra con factura: Inventario insumos (D) + Crédito fiscal IVA (D) / Caja o Proveedores (H).
- Venta: Caja (D) / Ventas (H) + Débito fiscal IVA (H); IT (gasto D) / IT por pagar (H).
- Consumo: Costo de ventas (D) / Inventario insumos (H) al CPP.
- Merma normal: Costo de ventas (D) / Inventario (H). Merma anormal: Pérdida por merma (D) / Inventario (H).
El Código de Comercio exige llevar Diario, Mayor e Inventarios y Balances (art. 37) ([referencia](https://boliviaimpuestos.com/libros-iva-a-notariar/)); el sistema solo prepara datos para el contador.

## 8. Ajuste por inflación
La inflación de 2025 cerró en 20,4 % y a octubre de 2026 la interanual era 7,08 % ([eju.tv](https://eju.tv/?p=4659483); [Rio Times](https://www.riotimesonline.com/bolivia-inflation-jumps-2-07-percent-october-2026/)). El DS 24051 (art. 38) admite reexpresión solo por UFV para efectos tributarios. No encontramos confirmación de que la reexpresión contable (NC 3) se haya reactivado en 2025-2026: queda como pregunta para un contador. En el MVP no se reexpresa; se guarda la fecha de cada precio para poder hacerlo.
