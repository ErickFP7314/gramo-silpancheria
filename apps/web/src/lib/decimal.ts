// Aritmética decimal exacta sobre strings ("28.00"), sin number (regla 1 de AGENTS.md).
// Solo para vistas previas en pantalla; el total oficial lo calcula el servidor.

interface Escalado {
  n: bigint
  k: number
}

function leer(valor: string): Escalado {
  const m = /^(-?)(\d+)(?:\.(\d+))?$/.exec(valor.trim())
  if (!m) return { n: 0n, k: 0 }
  const frac = m[3] ?? ''
  const n = BigInt(m[2] + frac)
  return { n: m[1] ? -n : n, k: frac.length }
}

function escribir(n: bigint, k: number): string {
  const negativo = n < 0n
  const s = (negativo ? -n : n).toString().padStart(k + 1, '0')
  const entero = s.slice(0, s.length - k)
  const frac = k > 0 ? '.' + s.slice(-k) : ''
  return `${negativo ? '-' : ''}${entero}${frac}`
}

/** precio × cantidad entera, con al menos 2 decimales. */
export function multiplicar(precio: string, cantidad: number): string {
  const { n, k } = leer(precio)
  const kk = Math.max(k, 2)
  return escribir(n * 10n ** BigInt(kk - k) * BigInt(cantidad), kk)
}

export function sumar(a: string, b: string): string {
  const x = leer(a)
  const y = leer(b)
  const k = Math.max(x.k, y.k, 2)
  return escribir(x.n * 10n ** BigInt(k - x.k) + y.n * 10n ** BigInt(k - y.k), k)
}

/** a × b exactos (ambos decimales en string). */
export function multiplicarDec(a: string, b: string): string {
  const x = leer(a)
  const y = leer(b)
  return escribir(x.n * y.n, x.k + y.k)
}

export function restar(a: string, b: string): string {
  const y = leer(b)
  return sumar(a, escribir(-y.n, y.k))
}

/** Compara dos decimales: -1, 0 o 1. */
export function comparar(a: string, b: string): -1 | 0 | 1 {
  const x = leer(a)
  const y = leer(b)
  const k = Math.max(x.k, y.k)
  const p = x.n * 10n ** BigInt(k - x.k)
  const q = y.n * 10n ** BigInt(k - y.k)
  return p < q ? -1 : p > q ? 1 : 0
}

export const esNegativo = (a: string): boolean => comparar(a, '0') < 0

/** Redondea HALF_UP a `decimales`. */
export function redondear(a: string, decimales: number): string {
  const { n, k } = leer(a)
  if (k <= decimales) return escribir(n * 10n ** BigInt(decimales - k), decimales)
  const f = 10n ** BigInt(k - decimales)
  const abs = n < 0n ? -n : n
  let q = abs / f
  if (abs % f >= f / 2n) q += 1n
  return escribir(n < 0n ? -q : q, decimales)
}

/** parte / total × 100, HALF_UP a `decimales` (por defecto 1). Con total 0 devuelve 0. */
export function porcentaje(parte: string, total: string, decimales = 1): string {
  const x = leer(parte)
  const y = leer(total)
  if (y.n === 0n) return redondear('0', decimales)
  const k = Math.max(x.k, y.k)
  const num = x.n * 10n ** BigInt(k - x.k) * 100n * 10n ** BigInt(decimales + 1)
  const den = y.n * 10n ** BigInt(k - y.k)
  const neg = num < 0n !== den < 0n
  const a = num < 0n ? -num : num
  const d = den < 0n ? -den : den
  const q = (a / d + 5n) / 10n // un dígito de guarda y HALF_UP
  return escribir(neg ? -q : q, decimales)
}
