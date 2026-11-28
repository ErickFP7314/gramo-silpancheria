import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { ChefHat, ClipboardList, GlassWater, LayoutDashboard } from 'lucide-react'

const ENLACES = [
  { r: 'mesero', Icono: ClipboardList },
  { r: 'cocina', Icono: ChefHat },
  { r: 'barra', Icono: GlassWater },
  { r: 'admin', Icono: LayoutDashboard },
] as const

export default function Home() {
  const { t } = useTranslation()
  return (
    <main className="flex flex-col gap-5">
      <div>
        <h1 className="letrero m-0 text-[22px] leading-none">{t('home.titulo')}</h1>
        <p className="mt-2 text-tinta-2">{t('home.descripcion')}</p>
      </div>
      <ul className="m-0 grid list-none gap-3 p-0 sm:grid-cols-2">
        {ENLACES.map(({ r, Icono }) => (
          <li key={r}>
            <Link
              to={`/${r}`}
              className="flex min-h-[72px] items-center gap-4 rounded-[18px] bg-blanco p-4 transition-colors hover:bg-cobalto-cl"
            >
              <span
                aria-hidden="true"
                className="flex size-11 shrink-0 items-center justify-center rounded-full bg-esmalte text-acento-texto shadow-[inset_0_0_0_4px_var(--cobalto)]"
              >
                <Icono size={18} strokeWidth={2} />
              </span>
              <span className="flex flex-col">
                <span className="text-[15px] font-bold">{t(`nav.${r}`)}</span>
                <span className="text-[12.5px] font-semibold text-tinta-2">{t(`home.${r}`)}</span>
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  )
}
