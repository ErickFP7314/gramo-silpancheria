# Seguridad, datos y uso responsable (rúbrica E: 10 pts)

## Lista de verificación ética (la del reglamento) y cómo la cumplimos
| Punto | Cómo |
|---|---|
| Fuentes transparentes y autorizadas | `data/README.md` y `data/externa/README.md` con origen, fecha y licencia. Datos oficiales del paquete; WFP/HDX públicos |
| Privacidad | No guardamos datos personales de clientes (pedidos por mesa). Usuarios internos solo con nombre y rol. NIT/razón social solo si se factura (fuera del MVP) |
| Datos sintéticos identificados | `origen='sintetico'` en cada fila y etiqueta visible "SINTÉTICO" en gráficos que los usen |
| Sesgos y alucinaciones | El LLM no calcula: explica números deterministas; guardia numérica; JSON validado; fallback determinista |
| Supervisión humana | Toda recomendación queda en `propuesta` hasta que el admin decide; auditoría de quién y cuándo |
| Errores del modelo | Intervalos de pronóstico visibles; advertencia cuando la historia es corta o sintética |

## Seguridad mínima del prototipo
- Login por PIN por rol (hash argon2), cookie httpOnly + SameSite=Lax; rutas protegidas por rol en la API (no solo en la UI).
- CORS solo para el origen de la web. Validación Pydantic en toda entrada. Límite de tamaño de requests.
- Secretos solo en `.env`. `check_arch.py` busca claves en el repo. Si una clave se filtra: revocar primero, borrar después.
- El texto del LLM se renderiza como texto plano (sin HTML).
- OWASP ASVS 5.0 nivel 1 como referencia para lo que entra en el MVP.

## Declaración de uso de IA (entregable)
Plantilla en `docs/declaracion-uso-ia.md`. Se completa durante el evento, no al final.
