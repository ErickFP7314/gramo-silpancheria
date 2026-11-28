import { useTranslation } from 'react-i18next'
import type { Idioma } from '../i18n'
import { conUnidad, formatearFechaHora, formatearHora, formatearNumero, formatearPorcentaje } from './format'

/** Formateadores ligados al idioma activo. Todo viene de format.ts: nunca number para dinero. */
export function useFormato() {
  const { i18n } = useTranslation()
  const idioma = i18n.language as Idioma
  return {
    idioma,
    num: (v: string, dec = 2) => formatearNumero(v, idioma, dec),
    bs: (v: string) => conUnidad(formatearNumero(v, idioma), 'Bs'),
    cant: (v: string, unidad: string) => conUnidad(formatearNumero(v, idioma, 0), unidad),
    pct: (v: string) => formatearPorcentaje(v, idioma, 1),
    fecha: (iso: string) => formatearFechaHora(iso, idioma),
    hora: (iso: string) => formatearHora(iso, idioma),
  }
}
