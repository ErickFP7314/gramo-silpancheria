import { usePestana } from '../../components/Shells'
import Resumen from '../Admin'
import Compras from './Compras'
import Costos from './Costos'
import Evaluacion from './Evaluacion'
import Inventario from './Inventario'

/** Elige la pestaña del administrador según /admin?pestana=… */
export default function Pestana() {
  switch (usePestana()) {
    case 'costos':
      return <Costos />
    case 'inventario':
      return <Inventario />
    case 'compras':
      return <Compras />
    case 'evaluacion':
      return <Evaluacion />
    default:
      return <Resumen />
  }
}
