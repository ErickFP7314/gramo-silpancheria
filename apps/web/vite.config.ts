import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { VitePWA } from 'vite-plugin-pwa'

// base './' para que el mismo build sirva dentro de Capacitor (APK) y en un servidor web.
export default defineConfig({
  base: './',
  // Vista previa de demo: un solo origen. /api va a la API (API_PROXY) y se aceptan los dominios del
  // túnel de Cloudflare. Así la web sirve igual en la LAN y por el enlace público.
  preview: {
    allowedHosts: true,
    proxy: { '/api': { target: process.env.API_PROXY ?? 'http://localhost:8001', changeOrigin: true } },
  },
  plugins: [
    react(),
    tailwindcss(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['logo.png'],
      manifest: {
        name: 'Gramo',
        short_name: 'Gramo',
        description: 'Silpanchería El Valle',
        lang: 'es',
        start_url: './',
        scope: './',
        display: 'standalone',
        background_color: '#1e1a21',
        theme_color: '#d24400',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: { globPatterns: ['**/*.{js,css,html,svg,png,woff2}'] },
    }),
  ],
})
