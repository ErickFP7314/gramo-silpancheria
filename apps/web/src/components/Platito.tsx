import { useTranslation } from 'react-i18next'
import type { InsumoCosto } from '../api/client'
import { sumar } from '../lib/decimal'
import { useFormato } from '../lib/useFormato'

// Color de comida por ingrediente (DESIGN.md: carne, papa, arroz, huevo, sarza). El resto va en «cebolla».
const GRUPOS: { token: string; ids: string[] }[] = [
  { token: 'pan', ids: ['INS-01'] },
  { token: 'papa', ids: ['INS-03'] },
  { token: 'arroz', ids: ['INS-02'] },
  { token: 'yema', ids: ['INS-04'] },
  { token: 'tomate', ids: ['INS-07', 'INS-08', 'INS-09'] },
]
const OTROS = 'cebolla'

const R_BORDE = 24
const R_INTERIOR = 14
const C_BORDE = 2 * Math.PI * R_BORDE
const C_INTERIOR = 2 * Math.PI * R_INTERIOR

function segmentos(insumos: InsumoCosto[]): { token: string; fraccion: number; inicio: number }[] {
  const total = insumos.reduce((a, i) => sumar(a, i.costo), '0')
  const t = Number(total) // solo geometría del dibujo; las cifras impresas salen de strings
  if (!(t > 0)) return []
  const porToken = new Map<string, number>()
  for (const i of insumos) {
    const token = GRUPOS.find((g) => g.ids.includes(i.insumo_id))?.token ?? OTROS
    porToken.set(token, (porToken.get(token) ?? 0) + Number(i.costo))
  }
  const orden = [...GRUPOS.map((g) => g.token), OTROS]
  let inicio = 0
  return orden
    .filter((k) => porToken.has(k))
    .map((k) => {
      const fraccion = porToken.get(k)! / t
      const seg = { token: k, fraccion, inicio }
      inicio += fraccion
      return seg
    })
}

/**
 * El platito (DESIGN.md): arcos interiores = de qué se compone el costo; borde cobalto = margen.
 * `margen` es el porcentaje ("55.3"). Siempre va con la cifra impresa al lado.
 */
export function Platito({ margen, insumos, size = 54 }: { margen: string; insumos?: InsumoCosto[]; size?: number }) {
  const { t } = useTranslation()
  const f = useFormato()
  const fraccionMargen = Math.min(1, Math.max(0, Number(margen) / 100))
  return (
    <svg
      viewBox="0 0 54 54"
      width={size}
      height={size}
      role="img"
      data-testid="platito"
      className="shrink-0"
    >
      <title>{t('platito.titulo', { margen: f.pct(margen) })}</title>
      <g transform="rotate(-90 27 27)" fill="none">
        <circle cx="27" cy="27" r={R_BORDE} strokeWidth="5" style={{ stroke: 'var(--cobalto-cl)' }} />
        <circle
          cx="27"
          cy="27"
          r={R_BORDE}
          strokeWidth="5"
          strokeLinecap="butt"
          strokeDasharray={`${fraccionMargen * C_BORDE} ${C_BORDE}`}
          style={{ stroke: 'var(--cobalto)' }}
        />
        <circle cx="27" cy="27" r={R_INTERIOR} strokeWidth="10" style={{ stroke: 'var(--esmalte-2)' }} />
        {segmentos(insumos ?? []).map((s) => {
          const largo = s.fraccion * C_INTERIOR
          const desplazamiento = -s.inicio * C_INTERIOR
          return (
            <circle
              key={s.token}
              cx="27"
              cy="27"
              r={R_INTERIOR}
              strokeWidth="10"
              strokeDasharray={`${Math.max(0, largo - 0.6)} ${C_INTERIOR}`}
              strokeDashoffset={desplazamiento}
              style={{ stroke: `var(--${s.token})` }}
            />
          )
        })}
      </g>
    </svg>
  )
}
