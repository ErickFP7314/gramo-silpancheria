import { BrowserRouter, HashRouter, Route, Routes } from 'react-router-dom'
import { Capacitor } from '@capacitor/core'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AdminShell, HomeShell } from './components/Shells'
import Home from './routes/Home'
import Mesero from './routes/Mesero'
import Estacion from './routes/Estacion'
import Admin from './routes/admin/Pestana'
import NoEncontrada from './routes/NoEncontrada'

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } } })

// Web: BrowserRouter (rutas limpias /mesero). APK: HashRouter (#/mesero), que no depende de que el WebView
// sirva index.html como respaldo al recargar una ruta profunda.
const Router = Capacitor.isNativePlatform() ? HashRouter : BrowserRouter
export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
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
      </Router>
    </QueryClientProvider>
  )
}
