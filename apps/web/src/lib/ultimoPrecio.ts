// El contrato no tiene una ruta para «el último cambio de precio»: la UI lo deduce de GET /costos
// (costo_antes distinto de costo). Si el cambio se registró desde este navegador, se recuerda el insumo
// y el precio para redactar el aviso; es solo una comodidad por visor (nunca se usa para calcular).
const CLAVE = 'gramo-ultimo-precio'

export interface UltimoPrecio {
  insumo: string
  precio: string // Bs/kg, como lo escribió la persona
}

export function guardarUltimoPrecio(v: UltimoPrecio): void {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(v))
  } catch {
    /* sin almacenamiento: el aviso queda genérico */
  }
}

export function leerUltimoPrecio(): UltimoPrecio | null {
  try {
    const v = localStorage.getItem(CLAVE)
    return v ? (JSON.parse(v) as UltimoPrecio) : null
  } catch {
    return null
  }
}
