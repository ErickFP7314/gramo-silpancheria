// Cliente de API tipado. Contrato: docs/agents/api-y-contratos.md
// Montos y cantidades decimales viajan como string ("12.52"), nunca como number.
// Con VITE_API_MOCK=1 las llamadas van a un simulador del mismo contrato (src/api/mock.ts);
// sin esa variable, la API real es el valor por defecto.
// La URL base se lee en cada llamada (ajuste «Servidor», localStorage 'gramo-api'): dentro del APK no hay
// backend del mismo origen y la IP de la laptop cambia en cada sitio, así que se escribe en el ajuste.
// Por defecto: VITE_API_URL; si no, vacío = mismo origen (`/api/...`).
export const CLAVE_API = 'gramo-api'
export const API_POR_DEFECTO: string = import.meta.env.VITE_API_URL ?? ''

export function normalizarUrlApi(v: string): string {
  return v.trim().replace(/\/+$/, '')
}

export function apiUrl(): string {
  try {
    const v = localStorage.getItem(CLAVE_API)
    if (v && v.trim()) return normalizarUrlApi(v)
  } catch {
    /* sin almacenamiento */
  }
  return API_POR_DEFECTO
}

export function guardarApiUrl(v: string): void {
  try {
    const limpio = normalizarUrlApi(v)
    if (limpio && limpio !== API_POR_DEFECTO) localStorage.setItem(CLAVE_API, limpio)
    else localStorage.removeItem(CLAVE_API)
  } catch {
    /* sin persistencia */
  }
}

export const MODO_MOCK: boolean = import.meta.env.VITE_API_MOCK === '1' || import.meta.env.VITE_API_MOCK === 'true'

export type Decimal = string
export type Area = 'cocina' | 'barra'
export type EstadoComanda = 'pendiente' | 'en_preparacion' | 'listo' | 'entregado'
export type Modalidad = 'mesa' | 'llevar'

export interface ErrorApi {
  error: { codigo: string; mensaje: string; detalle?: unknown }
}

export interface Salud {
  estado: string
  base: string
}

export interface Producto {
  id: string // "PROD-01" (id del menú oficial)
  nombre: string // nombre del menú: nunca se traduce
  precio: Decimal
  area: Area
}

export interface ItemPedido {
  producto_id: string
  cantidad: number
}

export interface NuevoPedido {
  modalidad: Modalidad
  mesa?: number
  items: ItemPedido[]
}

export interface LineaPedido {
  producto_id: string
  nombre: string
  cantidad: number
  precio_unitario: Decimal
  subtotal: Decimal
}

export interface Pedido {
  id: number // número visible del pedido (101, 102, ...)
  modalidad: Modalidad
  mesa: number | null
  estado: EstadoComanda // el menos avanzado de sus comandas
  total: Decimal
  envases: number // 1 por plato si es para llevar; 0 en mesa
  creado_en: string // ISO-8601 con zona
  items: LineaPedido[]
}

export interface LineaComanda {
  producto_id: string
  nombre: string
  cantidad: number
}

export interface Comanda {
  id: number
  pedido_id: number
  area: Area
  estado: EstadoComanda
  modalidad: Modalidad
  mesa: number | null
  envases: number // solo la comanda de cocina de un pedido para llevar lo trae > 0
  creado_en: string
  items: LineaComanda[]
}

// ---- Administrador (F06) y recomendaciones (F09) ----

export interface InsumoCosto {
  insumo_id: string
  nombre: string
  cantidad: Decimal
  unidad: string
  costo: Decimal
}

export interface CostoProducto {
  producto_id: string
  nombre: string
  precio: Decimal
  costo: Decimal
  margen: Decimal // porcentaje, 1 decimal ("55.3")
  costo_antes?: Decimal
  margen_antes?: Decimal
  insumos?: InsumoCosto[]
}

export interface NuevoPrecio {
  proveedor_id: string
  insumo_id: string
  precio: Decimal
  unidad_precio: 'Bs/kg'
}

export interface Saldo {
  insumo_id: string
  nombre: string
  unidad: string
  cantidad: Decimal
  minimo: Decimal
  bajo_minimo: boolean
}

export interface Movimiento {
  id: number
  insumo_id: string
  tipo: string // saldo_inicial | venta | envase | compra | merma | ajuste
  cantidad: Decimal // con signo
  saldo: Decimal
  referencia: string | null
  creado_en: string
}

export interface Alerta {
  id: number
  insumo_id: string
  nombre: string
  unidad: string
  cantidad: Decimal
  minimo: Decimal
  abierta: boolean
  creada_en: string
}

export interface CompraSugerida {
  insumo: string // "INS-01"
  nombre?: string
  unidad?: string
  stock: Decimal
  minimo: Decimal
  regla: { cantidad: Decimal; costo: Decimal; explicacion_corta: string }
  ia: { cantidad: Decimal; costo: Decimal; pronostico: Decimal; vida_util_dias: number }
  precios: { precio: Decimal; margen: Decimal; etiqueta: string }[]
  origen: 'sintetico' | string
}

export type EstadoRecomendacion = 'propuesta' | 'aprobada' | 'editada' | 'rechazada'
export type AccionDecision = 'aprobar' | 'editar' | 'rechazar'

export interface Recomendacion {
  id: number
  insumo_id: string
  nombre: string
  motivo: string
  estado: EstadoRecomendacion
  creada_en: string
  compra?: CompraSugerida
  explicacion: string
  explicacion_fuente: 'llm' | 'local' | 'plantilla'
  decidida_por?: string | null
  decidida_en?: string | null
  cambios?: { cantidad?: Decimal } | null
  resultado?: { cantidad: Decimal; costo: Decimal } | null
}

export interface Evaluacion {
  generado_en: string
  origen: string
  columnas: { clave: string; etiqueta: string }[]
  filas: Record<string, string>[]
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public cuerpo: ErrorApi | null,
  ) {
    super(cuerpo?.error?.mensaje ?? `HTTP ${status}`)
  }
}

interface Respuesta {
  status: number
  cuerpo: unknown
}

async function enviar(metodo: string, ruta: string, cuerpo: unknown, cabeceras: Record<string, string>): Promise<Respuesta> {
  if (MODO_MOCK) {
    const { solicitudMock } = await import('./mock')
    return solicitudMock(metodo, ruta, cuerpo, cabeceras)
  }
  const res = await fetch(`${apiUrl()}/api${ruta}`, {
    method: metodo,
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...cabeceras },
    body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
  })
  return { status: res.status, cuerpo: await res.json().catch(() => null) }
}

async function pedir<T>(metodo: string, ruta: string, cuerpo?: unknown, cabeceras: Record<string, string> = {}): Promise<T> {
  const r = await enviar(metodo, ruta, cuerpo, cabeceras)
  if (r.status < 200 || r.status >= 300) throw new ApiError(r.status, r.cuerpo as ErrorApi | null)
  return r.cuerpo as T
}

export interface ManejadoresFlujo {
  /** El flujo quedó abierto. */
  alAbrir: () => void
  /** Fallo; `cerrado` = el navegador ya no reintentará solo. */
  alFallar: (cerrado: boolean) => void
  /** Evento comanda.creada o comanda.estado (el dato es la comanda completa). */
  alComanda: (c: Comanda) => void
}

/** SSE de comandas del área. Devuelve la función que lo cierra. */
export function abrirFlujoComandas(area: Area, h: ManejadoresFlujo): () => void {
  if (MODO_MOCK) {
    let cerrar = () => {}
    let cancelado = false
    void import('./mock').then(({ flujoMock }) => {
      if (!cancelado) cerrar = flujoMock(area, h)
    })
    return () => {
      cancelado = true
      cerrar()
    }
  }
  const es = new EventSource(`${apiUrl()}/api/comandas/stream?area=${area}`, { withCredentials: true })
  es.onopen = () => h.alAbrir()
  es.onerror = () => h.alFallar(es.readyState === EventSource.CLOSED)
  const alMensaje = (e: Event) => {
    try {
      h.alComanda(JSON.parse((e as MessageEvent<string>).data) as Comanda)
    } catch {
      /* dato mal formado: se ignora, el sondeo o la próxima consulta lo corrige */
    }
  }
  es.addEventListener('comanda.creada', alMensaje)
  es.addEventListener('comanda.estado', alMensaje)
  return () => es.close()
}

/** Alertas de stock por SSE (event: alerta.creada, dato = Alerta). Devuelve el cierre. */
export function abrirFlujoAlertas(h: { alAbrir: () => void; alFallar: (cerrado: boolean) => void; alAlerta: (a: Alerta) => void }): () => void {
  if (MODO_MOCK) {
    let cerrar = () => {}
    let cancelado = false
    void import('./mock').then(({ flujoAlertasMock }) => {
      if (!cancelado) cerrar = flujoAlertasMock(h)
    })
    return () => {
      cancelado = true
      cerrar()
    }
  }
  const es = new EventSource(`${apiUrl()}/api/alertas/stream`, { withCredentials: true })
  es.onopen = () => h.alAbrir()
  es.onerror = () => h.alFallar(es.readyState === EventSource.CLOSED)
  es.addEventListener('alerta.creada', (e) => {
    try {
      h.alAlerta(JSON.parse((e as MessageEvent<string>).data) as Alerta)
    } catch {
      /* dato mal formado: lo corrige el sondeo */
    }
  })
  return () => es.close()
}

/** Prueba GET /health contra `base` (la URL escrita, aún sin guardar). Lanza si no responde 2xx en 5 s. */
export async function probarConexion(base: string): Promise<Salud> {
  const res = await fetch(`${normalizarUrlApi(base)}/api/health`, { signal: AbortSignal.timeout(5000) })
  if (!res.ok) throw new ApiError(res.status, null)
  return (await res.json()) as Salud
}

export const api = {
  salud: () => pedir<Salud>('GET', '/health'),
  menu: () => pedir<Producto[]>('GET', '/menu'),
  crearPedido: (p: NuevoPedido, idempotencyKey: string) =>
    pedir<Pedido>('POST', '/pedidos', p, { 'Idempotency-Key': idempotencyKey }),
  /** Pedidos recientes (más nuevo primero). Ruta añadida al contrato: ver progress/F03-F05-web.md. */
  pedidosRecientes: (limite = 20) => pedir<Pedido[]>('GET', `/pedidos?limite=${limite}`),
  comandas: (area: Area) => pedir<Comanda[]>('GET', `/comandas?area=${area}`),
  cambiarEstado: (id: number, estado: EstadoComanda) => pedir<Comanda>('PATCH', `/comandas/${id}`, { estado }),
  costos: () => pedir<CostoProducto[]>('GET', '/costos'),
  registrarPrecio: (p: NuevoPrecio) => pedir<unknown>('POST', '/precios', p),
  saldos: () => pedir<Saldo[]>('GET', '/inventario/saldos'),
  kardex: (insumo: string) => pedir<Movimiento[]>('GET', `/inventario/kardex?insumo=${encodeURIComponent(insumo)}`),
  alertasAbiertas: () => pedir<Alerta[]>('GET', '/alertas?abiertas=true'),
  compraSugerida: (insumo: string) => pedir<CompraSugerida>('GET', `/ia/compra-sugerida?insumo=${encodeURIComponent(insumo)}`),
  recomendaciones: () => pedir<Recomendacion[]>('GET', '/recomendaciones'),
  recomendar: (motivo: 'cambio_precio' | 'alerta' | 'manual') => pedir<Recomendacion>('POST', '/ia/recomendar', { motivo }),
  decidir: (id: number, accion: AccionDecision, cambios?: { cantidad: Decimal }) =>
    pedir<Recomendacion>('POST', `/recomendaciones/${id}/decision`, { accion, ...(cambios ? { cambios } : {}) }),
  evaluacion: () => pedir<Evaluacion>('GET', '/ia/evaluacion'),
}
