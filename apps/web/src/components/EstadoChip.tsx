import { useTranslation } from 'react-i18next'
import { Check, CircleDashed, Flame, PackageCheck } from 'lucide-react'
import type { EstadoComanda } from '../api/client'

const ESTILO = {
  pendiente: { clase: 'bg-cobalto-cl text-cobalto-texto', Icono: CircleDashed },
  en_preparacion: { clase: 'bg-yema-cl text-yema-texto', Icono: Flame },
  listo: { clase: 'bg-verde-cl text-verde-texto', Icono: Check },
  entregado: { clase: 'bg-esmalte-2 text-tinta-2', Icono: PackageCheck },
} as const

/** Estado por color, ícono y texto (nunca solo color). */
export function EstadoChip({ estado, grande = false }: { estado: EstadoComanda; grande?: boolean }) {
  const { t } = useTranslation()
  const { clase, Icono } = ESTILO[estado]
  return (
    <span
      data-testid="estado-chip"
      data-estado={estado}
      className={`inline-flex items-center gap-1.5 rounded-full font-bold ${clase} ${grande ? 'px-3.5 py-2 text-[15px]' : 'px-2.5 py-1.5 text-[12.5px]'}`}
    >
      <Icono size={grande ? 18 : 14} strokeWidth={2.2} aria-hidden="true" />
      {t(`estado.${estado}`)}
    </span>
  )
}
