import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AdminShell, HomeShell } from './components/Shells'
import Home from './routes/Home'
import Mesero from './routes/Mesero'
import Estacion from './routes/Estacion'
import Admin from './routes/admin/Pestana'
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
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
