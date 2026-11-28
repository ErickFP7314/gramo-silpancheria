import { useTranslation } from 'react-i18next'

/** Plato vacío con aro cobalto + mensaje (cada ruta muestra uno hasta que haya datos). */
export function EmptyState({ mensaje, proximamente = false }: { mensaje: string; proximamente?: boolean }) {
  const { t } = useTranslation()
  return (
    <div
      role="status"
      data-testid="estado-vacio"
      className="flex flex-col items-center gap-4 rounded-[20px] bg-blanco px-6 py-12 text-center"
    >
      <span
        aria-hidden="true"
        className="relative size-16 rounded-full bg-esmalte shadow-[inset_0_0_0_4px_var(--cobalto)]"
      />
      <p className="m-0 max-w-sm text-[15px] font-semibold text-tinta">{mensaje}</p>
      {proximamente && <p className="m-0 text-[12.5px] font-semibold text-tinta-2">{t('vacio.proximamente')}</p>}
    </div>
  )
}
