import { NavLink, Link, Outlet } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Logo } from './Logo'
import { LanguageToggle, ThemeToggle } from './Toggles'

const RUTAS = ['mesero', 'cocina', 'barra', 'admin'] as const

export function Controles() {
  return (
    <div className="flex items-center gap-2">
      <ThemeToggle />
      <LanguageToggle />
    </div>
  )
}

/** Inicio: marca + 4 enlaces. */
export function HomeShell() {
  const { t } = useTranslation()
  return (
    <div className="mx-auto flex min-h-dvh max-w-3xl flex-col gap-6 px-4 py-6 pb-[max(1.5rem,env(safe-area-inset-bottom))]">
      <header className="flex items-center justify-between gap-3">
        <Link to="/" className="flex items-center gap-3 rounded-full">
          <Logo size={36} />
          <span className="letrero text-lg">{t('app.nombre')}</span>
        </Link>
        <Controles />
      </header>
      <Outlet />
    </div>
  )
}

/** Admin: barra cobalto de 60 px con pestañas (DESIGN.md, Navigation). */
export function AdminShell() {
  const { t } = useTranslation()
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex min-h-[60px] flex-wrap items-center gap-x-4 gap-y-1 bg-cobalto px-4 text-sobre-cobalto-2 lg:px-[22px]">
        <Link to="/" className="flex items-center gap-2.5 rounded-full text-sobre-relleno">
          <Logo />
          <span className="letrero text-lg">{t('app.nombre')}</span>
        </Link>
        <nav aria-label={t('nav.principal')} className="flex flex-1 self-stretch">
          {RUTAS.map((r) => (
            <NavLink
              key={r}
              to={`/${r}`}
              className={({ isActive }) =>
                `relative flex min-h-11 items-center px-3.5 text-sm font-semibold ${
                  isActive
                    ? "text-sobre-relleno after:absolute after:inset-x-3 after:bottom-0 after:h-1 after:rounded-t-sm after:bg-yema after:content-['']"
                    : 'text-sobre-cobalto-2'
                }`
              }
            >
              {t(`nav.${r}`)}
            </NavLink>
          ))}
        </nav>
        <span className="hidden text-[13px] lg:inline">{t('app.lema')}</span>
        <Controles />
      </header>
      <main className="flex-1 p-4 lg:p-[22px]">
        <Outlet />
      </main>
    </div>
  )
}
