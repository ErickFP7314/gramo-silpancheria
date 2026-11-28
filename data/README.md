# Datos

| Carpeta | Qué hay | Origen | ¿Se versiona? |
|---|---|---|---|
| `oficial/` | 7 CSV transcritos del Paquete de Datos de Referencia (5 productos, 13 insumos) | Organización de la hackathon | Sí, no editar |
| `sintetico/` | Historia generada con semilla fija (ventas, mermas, precios) | `make sintetico` | Sí, siempre etiquetada `origen='sintetico'` |
| `externa/` | Datasets públicos (precios WFP Cochabamba 2008-2026) | HDX / WFP | Sí (pequeños), con licencia y fecha |
| `private/` | Cualquier dato real o personal | — | **Nunca** |

Inconsistencias del paquete oficial y cómo se resolvieron: `docs/plan/01-reto-rubrica-y-datos.md`.
