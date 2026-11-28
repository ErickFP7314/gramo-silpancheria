import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import type { Idioma } from '../i18n'
import { Logo } from '../components/Logo'
import { Controles } from '../components/Shells'
import { EmptyState } from '../components/EmptyState'
import { conUnidad, formatearNumero } from '../lib/format'

type Modalidad = 'mesa' | 'llevar'

export default function Mesero() {
  const { t, i18n } = useTranslation()
  const [modalidad, setModalidad] = useState<Modalidad>('mesa')
  const total = conUnidad(formatearNumero('0', i18n.language as Idioma), 'Bs')
  return (
    <div className="mx-auto flex min-h-dvh max-w-[430px] flex-col">
      <header className="border-b border-linea bg-blanco px-4 pt-3 pb-3">
        <div className="flex items-center justify-between gap-2">
          <Link to="/" aria-label={t('nav.inicio')} className="rounded-full">
            <Logo />
          </Link>
          <h1 className="letrero m-0 text-[19px] leading-none">{t('mesero.titulo')}</h1>
          <Controles />
        </div>
        <div role="group" aria-label={t('mesero.modalidad')} className="mt-3 flex gap-1 rounded-[14px] bg-esmalte-2 p-1">
          {(['mesa', 'llevar'] as const).map((m) => (
            <button
              key={m}
              type="button"
              aria-pressed={modalidad === m}
              onClick={() => setModalidad(m)}
              className={`min-h-11 flex-1 rounded-[11px] text-[13.5px] font-bold transition-colors ${
                modalidad === m ? 'bg-blanco text-tinta shadow-[0_1px_3px_rgba(19,35,63,.14)]' : 'text-tinta-2'
              }`}
            >
              {t(`mesero.${m}`)}
            </button>
          ))}
        </div>
      </header>
      <main className="flex-1 p-3">
        <EmptyState mensaje={t('vacio.mesero')} />
      </main>
      <footer className="sticky bottom-0 border-t border-linea bg-blanco px-4 pt-3 pb-[max(0.75rem,env(safe-area-inset-bottom))]">
        <div className="mb-3 flex items-baseline justify-between">
          <span className="text-[13px] font-semibold text-tinta-2">{t('mesero.total')}</span>
          <span className="letrero text-[26px] leading-none">{total}</span>
        </div>
        <button
          type="button"
          disabled
          className="pastilla h-[50px] w-full bg-cobalto text-sobre-relleno hover:bg-cobalto-osc disabled:opacity-60"
        >
          {t('mesero.enviar')}
        </button>
      </footer>
    </div>
  )
}
