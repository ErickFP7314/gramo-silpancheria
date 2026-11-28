import { Link, Outlet, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAlertasEnVivo, useAlertas, useRecomendaciones, type ModoAlertas } from '../lib/useAdmin'
import { AjustesBoton } from './Ajustes'
import { Logo } from './Logo'
import { LanguageToggle, ThemeToggle } from './Toggles'

// Las pestañas viajan en la consulta (/admin?pestana=costos): el build usa base './' (Capacitor), y
// con rutas anidadas los recursos relativos dejarían de cargar.
export const PESTANAS = ['resumen', 'costos', 'inventario', 'compras', 'evaluacion'] as const
export type Pestana = (typeof PESTANAS)[number]

export function usePestana(): Pestana {
  const [q] = useSearchParams()
  const v = q.get('pestana')
  return (PESTANAS as readonly string[]).includes(v ?? '') ? (v as Pestana) : 'resumen'
}

export function Controles() {
  return (
    <div className="flex items-center gap-2">
      <ThemeToggle />
      <LanguageToggle />
      <AjustesBoton />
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
  const modoAlertas = useAlertasEnVivo()
  const pestana = usePestana()
  const alertas = useAlertas().data?.length ?? 0
  const propuestas = useRecomendaciones().data?.filter((r) => r.estado === 'propuesta').length ?? 0
  const insignias: Record<string, number> = { inventario: alertas, compras: propuestas }
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex min-h-[60px] flex-wrap items-center gap-x-4 gap-y-1 bg-cobalto px-4 text-sobre-cobalto-2 lg:px-[22px]">
        <Link to="/" className="flex min-h-11 items-center gap-2.5 rounded-full text-sobre-relleno">
          <Logo />
          <span className="letrero text-lg">{t('app.nombre')}</span>
        </Link>
        <nav aria-label={t('nav.principal')} className="order-last flex w-full self-stretch overflow-x-auto lg:order-none lg:w-auto lg:flex-1">
          {PESTANAS.map((clave) => {
            const activa = clave === pestana
            return (
              <Link
                key={clave}
                to={clave === 'resumen' ? '/admin' : `/admin?pestana=${clave}`}
                aria-current={activa ? 'page' : undefined}
                data-testid={`pestana-${clave}`}
                className={`relative flex min-h-11 shrink-0 items-center gap-1.5 whitespace-nowrap px-3.5 text-sm font-semibold ${
                  activa
                    ? "text-sobre-relleno after:absolute after:inset-x-3 after:bottom-0 after:h-1 after:rounded-t-sm after:bg-yema after:content-['']"
                    : 'text-sobre-cobalto-2'
                }`}
              >
                {t(`admin.pestanas.${clave}`)}
                {(insignias[clave] ?? 0) > 0 && (
                  <span data-testid={`insignia-${clave}`} className="rounded-full bg-yema px-[7px] py-1 text-[11px] leading-none font-extrabold text-sobre-yema">
                    {insignias[clave]}
                  </span>
                )}
              </Link>
            )
          })}
        </nav>
        <span className="hidden text-[13px] lg:inline">{t('app.lema')}</span>
        <Controles />
      </header>
      <main className="flex-1 p-4 lg:p-[22px]">
        <Outlet context={{ modoAlertas } satisfies ContextoAdmin} />
      </main>
    </div>
  )
}

export interface ContextoAdmin {
  modoAlertas: ModoAlertas
}
