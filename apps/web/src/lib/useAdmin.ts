import { useEffect, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { abrirFlujoAlertas, api, type Alerta } from '../api/client'

export type ModoAlertas = 'conectando' | 'vivo' | 'sondeo'

export const INTERVALO_ALERTAS_MS = 3000
const ESPERA_APERTURA_MS = 4000
const REINTENTO_SSE_MS = 15000

export const useCostos = () => useQuery({ queryKey: ['costos'], queryFn: api.costos })
export const useSaldos = () => useQuery({ queryKey: ['saldos'], queryFn: api.saldos, refetchInterval: INTERVALO_ALERTAS_MS })
export const useRecomendaciones = () => useQuery({ queryKey: ['recomendaciones'], queryFn: api.recomendaciones })
export const useAlertas = () =>
  useQuery({ queryKey: ['alertas'], queryFn: api.alertasAbiertas, refetchInterval: INTERVALO_ALERTAS_MS }) // el saldo de una alerta abierta sigue bajando

/** Pedidos recientes (hasta 100) para ventas del día y últimos pedidos. */
export const usePedidos = () => useQuery({ queryKey: ['pedidos-admin'], queryFn: () => api.pedidosRecientes(100), refetchInterval: INTERVALO_ALERTAS_MS })

/**
 * Alertas abiertas en vivo: SSE como camino principal y, si falla, se cierra o no abre en 4 s,
 * consulta cada 3 s (igual que /cocina pero a 3 s). Saldos y pedidos se consultan cada 3 s siempre.
 * Se monta una sola vez, en el armazón del administrador.
 */
export function useAlertasEnVivo(): ModoAlertas {
  const qc = useQueryClient()
  const [modo, setModo] = useState<ModoAlertas>('conectando')

  useQuery({
    queryKey: ['alertas'],
    queryFn: api.alertasAbiertas,
    refetchInterval: modo === 'sondeo' ? INTERVALO_ALERTAS_MS : false,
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
      cerrar = abrirFlujoAlertas({
        alAbrir: () => {
          clearTimeout(aviso)
          setModo('vivo')
          void qc.invalidateQueries({ queryKey: ['alertas'] })
        },
        alFallar: (cerrado) => {
          clearTimeout(aviso)
          setModo('sondeo')
          if (cerrado) {
            cerrar()
            reintento = setTimeout(arrancar, REINTENTO_SSE_MS)
          }
        },
        alAlerta: (a) => {
          qc.setQueryData<Alerta[]>(['alertas'], (l) => (l ?? []).some((x) => x.id === a.id) ? l : [...(l ?? []), a])
          void qc.invalidateQueries({ queryKey: ['saldos'] })
          void qc.invalidateQueries({ queryKey: ['pedidos-admin'] })
          void qc.invalidateQueries({ queryKey: ['recomendaciones'] })
        },
      })
    }
    arrancar()
    return () => {
      cancelado = true
      clearTimeout(aviso)
      clearTimeout(reintento)
      cerrar()
    }
  }, [qc])

  return modo
}
