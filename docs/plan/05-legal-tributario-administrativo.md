# 05 · Marco legal, tributario y administrativo (Bolivia, nov-2026)

Aviso: investigación de un equipo técnico, no asesoría legal. Lo marcado **(verificar)** no se pudo confirmar con fuente primaria vigente.

## 1. Régimen tributario de una silpanchería
| Régimen | Quién | Qué paga | Implicación para el software |
|---|---|---|---|
| **General** | Empresas y unipersonales por encima de los topes del RTS | IVA 13 % (incluido en el precio), IT 3 % sobre ingresos brutos, IUE 25 % sobre utilidades | Facturación en línea, libro de compras y ventas, contabilidad completa |
| **Simplificado (RTS)** | Personas naturales: artesanos, comerciantes minoristas y **vivanderos** (venta de comida en pequeña escala), con topes de capital, ventas anuales y precio unitario | Cuota bimestral fija | No emite factura con crédito fiscal; control interno igual de útil |

Topes del RTS: las fuentes secundarias no coinciden (capital de Bs 12 000 vs Bs 60 000 según DS 24484 y modificaciones; ventas anuales de Bs 184 000; precio unitario máximo de Bs 148 para vivanderos) **(verificar)** ([Bolivia Impuestos](https://boliviaimpuestos.com/regimen-simplificado-en-bolivia/), [yo-facturo](https://yo-facturo.com/blog/regimen-tributario-simplificado-bolivia/), [DS 24484](https://www.impuestos.gob.bo/wp-content/uploads/2025/09/D.S.-24484-de-29-01-1997-Regimen-Tributario-Simplificado-1.pdf)). Una silpanchería que vende ~100 platos al día a ~25 Bs (~900 000 Bs/año) supera cualquier tope: **Régimen General**. Supuesto declarado del producto.

Cambio 2026 relevante: la Ley 1717 (10-abr-2026) eliminó el **ITF** (impuesto a transacciones financieras), no el IT; y la Ley 1718 restituyó el 100 % del crédito fiscal en combustibles ([Pixilegal](https://www.pixilegal.com/normativa/ley-1717-2026-04-10), [ABI](https://abi.bo/paz-promulga-ley-que-elimina-el-itf-y-que-restituye-el-100-del-credito-fiscal-en-combustibles/)). El DS 5563 modificó aspectos del IUE para la gestión 2026 ([SIN](https://sac.impuestos.gob.bo/formularios/pdf/TEXTO%20SUPREMO%20N%205563.pdf)).

## 2. Facturación electrónica (SIAT)
- La RND 102100000011 define tres modalidades en línea: **Electrónica en Línea** (requiere firma digital de entidad autorizada), **Computarizada en Línea** y **Portal Web en Línea** (credenciales del SIN); el SIN asigna la modalidad a cada contribuyente ([RND 11](https://www.impuestos.gob.bo/wp-content/uploads/2025/10/RND11.pdf), [LookupTax](https://lookuptax.com/docs/einvoicing/sistema-de-facturacion-einvoicing-bolivia)).
- 2026: la RND 102600000025 (13-jul-2026) modificó la RND 11 ([PDF](https://www.impuestos.gob.bo/wp-content/uploads/2026/07/RND-102600000025.pdf)); el calendario por grupos habría sido reemplazado por asignación periódica **(verificar)**.
- Integrarse exige certificar el sistema ante el SIN o usar un proveedor ya certificado. **Fuera del MVP.** La arquitectura deja un puerto `Facturacion` con adaptadores `SiatDirecto` y `ProveedorCertificado`, y guarda los datos que la factura necesita (NIT/razón social solo cuando el cliente la pide).
- Libros de compras y ventas IVA: ya no se notarizan desde 2016; se registran por el SIN ([Bolivia Impuestos](https://boliviaimpuestos.com/libros-iva-a-notariar/)).

## 3. Retenciones en compras sin factura
Quien compra bienes a una persona natural no inscrita que no emite factura debe retener **5 % IUE + 3 % IT = 8 %** (servicios: 12,5 % + 3 %); la retención no genera crédito fiscal, solo respalda el gasto ([SIN](https://www.impuestos.gob.bo/wp-content/uploads/2025/10/PREGUNTAS-RETENCIONES-25.pdf)). Relevante porque muchas compras de verduras y carne en mercados no tienen factura. El sistema registra en cada compra `con_factura` y calcula la retención como dato informativo (F14).

## 4. Valuación de inventarios, bajas y registros
- Bienes de cambio a costo de reposición o valor de mercado, el que sea menor; sistema uniforme (DS 24051 art. 9). Revelar criterios de valuación (art. 37). Reexpresión solo por UFV (art. 38). Bajas por obsolescencia con aviso previo de 10 días hábiles (art. 30). Pérdidas por caso fortuito deducibles con aviso en 15 días (art. 23) ([texto compilado](https://boliviaimpuestos.com/normativa/ds-24051-completo/)).
- Código de Comercio art. 37: libros obligatorios Diario, Mayor e Inventarios y Balances; art. 40: encuadernación, foliación y legalización ([RA 05-0406-92 del SIN](https://www.impuestos.gob.bo/wp-content/uploads/2025/10/RA05-0406-92.pdf)). Un sistema contable computarizado debe poder producir Diario y Mayor mensualmente.

## 5. Datos personales
- Bolivia **no tiene** ley general de protección de datos vigente según las fuentes encontradas: hay un anteproyecto de AGETIC (2024) y una ley municipal en Coroico (2023) **(verificar si hubo aprobación en 2025-2026)** ([DLA Piper](https://www.dlapiperdataprotection.com/index.html?t=law&c=BO), [AGETIC](https://agetic.gob.bo/wp-content/uploads/2024/08/DATOS-PERSONALES-PRESENTACION-ANTEPROYECTO-DE-LEY-2024-firmado.pdf), [Ferrere](https://www.ferrere.com/en/news/se-promulga-la-primera-ley-municipal-sobre-el-gestion-de-datos-personales-en-bolivia/)).
- Aplican la Constitución (arts. 21 y 130, acción de protección de privacidad) y la Ley 164 de telecomunicaciones/TIC. Nuestra práctica: minimizar (pedidos por mesa, sin datos de clientes), roles, cifrado en tránsito, y buenas prácticas tipo GDPR para poder vender a futuro.

## 6. Consumidores y precios
- Ley 453 (derechos de usuarios y consumidores): derecho a información veraz, completa y oportuna sobre productos y precios (art. 13); reglamento DS 2130, con competencias municipales ([Lexivox Ley 453](https://www.lexivox.org/norms/BO-L-N453.html), [DS 2130](https://www.lexivox.org/norms/BO-RE-DSN2130.html)). Consecuencia: si el sistema sugiere subir un precio, el cambio debe reflejarse en la carta/menú exhibido antes de cobrarlo. La IA solo sugiere; el admin publica.

## 7. Funcionamiento e inocuidad
- Licencia de funcionamiento municipal (GAMC) y carnet sanitario de manipuladores (SEDES) son exigibles en restaurantes; no encontramos el listado vigente 2026 de la GAMC **(verificar en la Alcaldía)**. La fiscalización es activa (clausuras en inspecciones) ([Los Tiempos](https://www.lostiempos.com/node/488300)).
- Aporte del sistema: registro de temperaturas de refrigeración (IoT), trazabilidad de mermas por vencimiento y proveedor de cada insumo: evidencia útil en una inspección.

## 8. Balanzas (IoT)
- DS 5103 (17-ene-2024) faculta a IBMETRO a certificar el control de calidad de balanzas; RM MDPyEP 017/2024 aprobó el reglamento técnico de aprobación de modelo; exigible por Aduana para importaciones desde septiembre de 2024 ([Lexivox DS 5103](https://www.lexivox.org/norms/BO-DS-N5103.xhtml), [Los Tiempos](https://www.lostiempos.com/actualidad/cochabamba/20240826/caseritas-se-resisten-cambiar-romana-balanzas-electronicas)).
- Una balanza usada solo para control interno de inventario no es "de uso comercial" frente al cliente; aun así, conviene comprar modelos con aprobación de IBMETRO y no usar lecturas IoT como base de cobro.

## 9. Uso de IA
No hay ley de IA en Bolivia. Seguimos el reglamento del evento (declaración de uso, supervisión humana, datos identificados) y principios de UNESCO: transparencia, explicabilidad y responsabilidad humana.
