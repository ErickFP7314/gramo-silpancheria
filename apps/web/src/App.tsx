import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AdminShell, HomeShell } from './components/Shells'
import Home from './routes/Home'
import Mesero from './routes/Mesero'
import Estacion from './routes/Estacion'
import Admin from './routes/Admin'
import Costos from './routes/admin/Costos'
import Inventario from './routes/admin/Inventario'
import Compras from './routes/admin/Compras'
import Evaluacion from './routes/admin/Evaluacion'
import NoEncontrada from './routes/NoEncontrada'

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } } })

// BrowserRouter: rutas limpias /mesero etc. (Capacitor sirve index.html como respaldo de rutas).
export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<HomeShell />}>
            <Route index element={<Home />} />
            <Route path="*" element={<NoEncontrada />} />
          </Route>
          <Route path="/mesero" element={<Mesero />} />
          <Route path="/cocina" element={<Estacion area="cocina" />} />
          <Route path="/barra" element={<Estacion area="barra" />} />
          <Route element={<AdminShell />}>
            <Route path="/admin" element={<Admin />} />
            <Route path="/admin/costos" element={<Costos />} />
            <Route path="/admin/inventario" element={<Inventario />} />
            <Route path="/admin/compras" element={<Compras />} />
            <Route path="/admin/evaluacion" element={<Evaluacion />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
