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

// ---- Normalización de la compra sugerida (F09) ----
// La API real entrega la compra en dos formas: en la recomendación, con la forma de la web en el nivel
// superior (regla, ia, precios) y la cruda en `compra`; y en /ia/compra-sugerida, solo la cruda
// (tradicional, stock_actual, opciones_precio). El simulador ya usa la forma de la web. Todo pasa por
// aquí para que la pantalla reciba siempre CompraSugerida (sin esto, Compras e IA se caía con la API real).
interface OpcionPrecioCruda {
  producto_id?: string
  precio: Decimal
  margen?: Decimal
  margen_pct?: Decimal
  etiqueta?: string
  opcion?: string
}
interface CompraCruda {
  insumo?: string | { id: string; nombre?: string; unidad?: string }
  insumo_id?: string
  nombre?: string
  unidad?: string
  stock?: Decimal
  stock_actual?: Decimal
  minimo?: Decimal
  stock_minimo?: Decimal
  regla?: { cantidad: Decimal; costo: Decimal; explicacion_corta: string }
  tradicional?: { cantidad: Decimal; costo_bs: Decimal; regla: string }
  ia?: {
    cantidad: Decimal
    costo?: Decimal
    costo_bs?: Decimal
    pronostico?: Decimal | { fecha: string; cantidad: Decimal }[]
    demanda_horizonte?: Decimal
    vida_util_dias?: number
  }
  precios?: OpcionPrecioCruda[]
  opciones_precio?: { producto_id: string; opciones: OpcionPrecioCruda[] }[]
  origen?: string
  origen_datos?: string
}
type RecomendacionCruda = Omit<Recomendacion, 'compra'> & CompraCruda & { compra?: CompraCruda }

const ETIQUETA_OPCION: Record<string, string> = { mantener: 'actual', intermedio: 'intermedio', recuperar_margen: 'recupera_margen' }

export function aCompra(x: CompraCruda | null | undefined): CompraSugerida | undefined {
  if (!x?.ia) return undefined
  const regla =
    x.regla ?? (x.tradicional ? { cantidad: x.tradicional.cantidad, costo: x.tradicional.costo_bs, explicacion_corta: x.tradicional.regla } : undefined)
  if (!regla) return undefined
  const insumo = typeof x.insumo === 'object' ? x.insumo : undefined
  const crudas = x.precios ?? x.opciones_precio?.[0]?.opciones.map((o) => ({ ...o, producto_id: x.opciones_precio?.[0]?.producto_id })) ?? []
  // Las opciones vienen por plato; la pantalla muestra las del primer plato (el que más pesa en el insumo).
  const primero = crudas[0]?.producto_id
  const precios = crudas
    .filter((o) => !primero || o.producto_id === primero)
    .map((o) => ({
      precio: o.precio,
      margen: o.margen ?? o.margen_pct ?? '0',
      etiqueta: o.etiqueta ?? ETIQUETA_OPCION[o.opcion ?? ''] ?? o.opcion ?? '',
    }))
  const pron = x.ia.pronostico
  return {
    insumo: typeof x.insumo === 'string' ? x.insumo : (insumo?.id ?? x.insumo_id ?? ''),
    nombre: x.nombre ?? insumo?.nombre,
    unidad: x.unidad ?? insumo?.unidad,
    stock: x.stock ?? x.stock_actual ?? '0',
    minimo: x.minimo ?? x.stock_minimo ?? '0',
    regla,
    ia: {
      cantidad: x.ia.cantidad,
      costo: x.ia.costo ?? x.ia.costo_bs ?? '0',
      pronostico: (Array.isArray(pron) || pron === undefined ? x.ia.demanda_horizonte : pron) ?? '0',
      vida_util_dias: x.ia.vida_util_dias ?? 0,
    },
    precios,
    origen: x.origen ?? x.origen_datos ?? 'sintetico',
  }
}

function aRecomendacion(r: RecomendacionCruda): Recomendacion {
  // Primero la forma de la web del nivel superior; si no está, la cruda de `compra`.
  const compra = aCompra(r.regla ? r : r.compra) ?? aCompra(r.compra)
  return { ...(r as unknown as Recomendacion), compra }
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
  compraSugerida: (insumo: string) =>
    pedir<CompraCruda>('GET', `/ia/compra-sugerida?insumo=${encodeURIComponent(insumo)}`).then((c) => aCompra(c) as CompraSugerida),
  recomendaciones: () => pedir<RecomendacionCruda[]>('GET', '/recomendaciones').then((l) => l.map(aRecomendacion)),
  recomendar: (motivo: 'cambio_precio' | 'alerta' | 'manual') =>
    pedir<RecomendacionCruda>('POST', '/ia/recomendar', { motivo }).then(aRecomendacion),
  decidir: (id: number, accion: AccionDecision, cambios?: { cantidad: Decimal }) =>
    pedir<RecomendacionCruda>('POST', `/recomendaciones/${id}/decision`, { accion, ...(cambios ? { cambios } : {}) }).then(aRecomendacion),
  evaluacion: () => pedir<Evaluacion>('GET', '/ia/evaluacion'),
}
