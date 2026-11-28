import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import es from '../locales/es.json'
import en from '../locales/en.json'

export type Idioma = 'es' | 'en'
export const CLAVE_IDIOMA = 'gramo-idioma'

function idiomaInicial(): Idioma {
  try {
    const v = localStorage.getItem(CLAVE_IDIOMA)
    if (v === 'es' || v === 'en') return v
  } catch {
    /* almacenamiento no disponible: español por defecto */
  }
  return 'es'
}

export function guardarIdioma(l: Idioma): void {
  try {
    localStorage.setItem(CLAVE_IDIOMA, l)
  } catch {
    /* sin persistencia */
  }
  document.documentElement.lang = l
}

void i18n.use(initReactI18next).init({
  resources: { es: { translation: es }, en: { translation: en } },
  lng: idiomaInicial(),
  fallbackLng: 'es',
  interpolation: { escapeValue: false },
})
document.documentElement.lang = i18n.language

export default i18n
