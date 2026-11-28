import { useEffect, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { abrirFlujoComandas, api, type Area, type Comanda } from '../api/client'

export type ModoConexion = 'conectando' | 'vivo' | 'sondeo'

export const INTERVALO_SONDEO_MS = 2000
const ESPERA_APERTURA_MS = 4000 // un túnel que retiene el flujo nunca dispara "open"
const REINTENTO_SSE_MS = 15000

/** Aplica un evento a la lista: inserta o reemplaza; una comanda entregada sale de las abiertas. */
function aplicar(lista: Comanda[] | undefined, c: Comanda): Comanda[] {
  const resto = (lista ?? []).filter((x) => x.id !== c.id)
  return c.estado === 'entregado' ? resto : [...resto, c]
}

/**
 * Comandas abiertas de un área. SSE como camino principal; si falla, se cierra o no abre en 4 s,
 * pasa solo a consultar cada 2 s. Si el flujo se recupera, deja de sondear.
 */
export function useComandas(area: Area) {
  const qc = useQueryClient()
  const [modo, setModo] = useState<ModoConexion>('conectando')
  const clave = ['comandas', area] as const

  const consulta = useQuery({
    queryKey: clave,
    queryFn: () => api.comandas(area),
    refetchInterval: modo === 'sondeo' ? INTERVALO_SONDEO_MS : false,
    retry: false,
  })

  useEffect(() => {
    let cancelado = false
    let cerrar: () => void = () => {}
    let aviso: ReturnType<typeof setTimeout> | undefined
    let reintento: ReturnType<typeof setTimeout> | undefined

    const arrancar = () => {
      if (cancelado) return
      setModo((m) => (m === 'sondeo' ? m : 'conectando'))
      aviso = setTimeout(() => setModo('sondeo'), ESPERA_APERTURA_MS)
      cerrar = abrirFlujoComandas(area, {
        alAbrir: () => {
          clearTimeout(aviso)
          setModo('vivo')
          void qc.invalidateQueries({ queryKey: ['comandas', area] }) // recupera lo ocurrido sin flujo
        },
        alFallar: (cerrado) => {
          clearTimeout(aviso)
          setModo('sondeo')
          if (cerrado) {
            cerrar()
            reintento = setTimeout(arrancar, REINTENTO_SSE_MS) // intenta volver al SSE más tarde
          }
        },
        alComanda: (c) => qc.setQueryData<Comanda[]>(['comandas', area], (l) => aplicar(l, c)),
      })
    }
    arrancar()
    return () => {
      cancelado = true
      clearTimeout(aviso)
      clearTimeout(reintento)
      cerrar()
    }
  }, [area, qc])

  return { ...consulta, modo, clave }
}

/** Reloj para los "hace N min": se refresca cada 15 s. */
export function useAhora(intervaloMs = 15000): number {
  const [ahora, setAhora] = useState(() => Date.now())
  useEffect(() => {
    const t = setInterval(() => setAhora(Date.now()), intervaloMs)
    return () => clearInterval(t)
  }, [intervaloMs])
  return ahora
}

export function minutosDesde(iso: string, ahora: number): number {
  return Math.max(0, Math.floor((ahora - new Date(iso).getTime()) / 60000))
}
