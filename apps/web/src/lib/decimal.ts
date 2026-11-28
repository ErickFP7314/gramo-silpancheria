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
