import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Logo } from '../components/Logo'
import { Controles } from '../components/Shells'
import { EmptyState } from '../components/EmptyState'

/** Cocina y barra comparten diseño de estación; cambia el área. */
export default function Estacion({ area }: { area: 'cocina' | 'barra' }) {
  const { t } = useTranslation()
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b border-linea bg-blanco px-4 py-3">
        <Link to="/" aria-label={t('nav.inicio')} className="rounded-full">
          <Logo />
        </Link>
        <h1 className="letrero m-0 text-[22px] leading-none">{t(area === 'cocina' ? 'estacion.tituloCocina' : 'estacion.tituloBarra')}</h1>
        <span className="pastilla min-h-11 bg-cobalto px-3.5 text-sm text-sobre-relleno">{t('estacion.activos')} 0</span>
        <div className="ml-auto">
          <Controles />
        </div>
      </header>
      <main className="flex-1 p-4">
        <EmptyState mensaje={t(`vacio.${area}`)} />
      </main>
    </div>
  )
}
