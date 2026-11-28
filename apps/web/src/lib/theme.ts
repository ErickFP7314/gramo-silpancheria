export type Tema = 'system' | 'light' | 'dark'
export const CLAVE_TEMA = 'gramo-tema'
export const CICLO_TEMA: Tema[] = ['system', 'light', 'dark']

export function temaGuardado(): Tema {
  try {
    const v = localStorage.getItem(CLAVE_TEMA)
    if (v === 'light' || v === 'dark') return v
  } catch {
    /* sin almacenamiento */
  }
  return 'system'
}

/** Sistema = atributo quitado (sigue prefers-color-scheme). */
export function aplicarTema(t: Tema): void {
  const el = document.documentElement
  if (t === 'system') el.removeAttribute('data-theme')
  else el.setAttribute('data-theme', t)
  try {
    if (t === 'system') localStorage.removeItem(CLAVE_TEMA)
    else localStorage.setItem(CLAVE_TEMA, t)
  } catch {
    /* sin persistencia */
  }
}

export const siguienteTema = (t: Tema): Tema => CICLO_TEMA[(CICLO_TEMA.indexOf(t) + 1) % CICLO_TEMA.length]
