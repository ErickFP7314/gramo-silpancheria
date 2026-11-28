import type { Idioma } from '../i18n'

const NNBSP = ' ' // espacio fino sin salto: miles en español
const NBSP = ' ' // antes de unidades

/**
 * Formatea un decimal que llega como string ("1500.5") sin pasar por number de punta a punta:
 * el redondeo HALF_UP se hace sobre dígitos (regla 1 de AGENTS.md).
 * es: "1 500,50"  ·  en: "1,500.50"
 */
export function formatearNumero(valor: string, idioma: Idioma, decimales = 2): string {
  const m = /^(-?)(\d+)(?:\.(\d+))?$/.exec(valor.trim())
  if (!m) return valor
  const [, signo, entero, frac = ''] = m
  const fracPad = frac.padEnd(decimales + 1, '0')
  let digitos = BigInt(entero + fracPad.slice(0, decimales))
  if (Number(fracPad[decimales]) >= 5) digitos += 1n // HALF_UP (valor absoluto)
  const s = digitos.toString().padStart(decimales + 1, '0')
  const parteEntera = s.slice(0, s.length - decimales)
  const parteFrac = decimales > 0 ? s.slice(-decimales) : ''
  const sepMiles = idioma === 'es' ? NNBSP : ','
  const sepDec = idioma === 'es' ? ',' : '.'
  const agrupada = parteEntera.replace(/\B(?=(\d{3})+(?!\d))/g, sepMiles)
  const negativo = signo && digitos !== 0n ? '-' : ''
  return `${negativo}${agrupada}${parteFrac ? sepDec + parteFrac : ''}`
}

export const conUnidad = (numero: string, unidad: string): string => `${numero}${NBSP}${unidad}`

export function formatearPorcentaje(valor: string, idioma: Idioma, decimales = 1): string {
  const n = formatearNumero(valor, idioma, decimales)
  return idioma === 'es' ? `${n}${NBSP}%` : `${n}%`
}

const zona = 'America/La_Paz'
const local = (idioma: Idioma) => (idioma === 'es' ? 'es-BO' : 'en-US')

/** Fecha y hora cortas en la zona de Bolivia ("28 nov, 12:15"). */
export function formatearFechaHora(iso: string, idioma: Idioma): string {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return iso
  return new Intl.DateTimeFormat(local(idioma), { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: zona }).format(d)
}

/** Hora corta ("12:05"). */
export function formatearHora(iso: string, idioma: Idioma): string {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return iso
  return new Intl.DateTimeFormat(local(idioma), { hour: '2-digit', minute: '2-digit', timeZone: zona }).format(d)
}
