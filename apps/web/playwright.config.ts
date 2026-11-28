import { defineConfig, devices } from '@playwright/test'

// E2E_PORT permite correr varias copias de trabajo a la vez sin compartir servidor.
const puerto = process.env.E2E_PORT ?? '4173'

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  reporter: 'list',
  use: { baseURL: `http://localhost:${puerto}`, trace: 'off' },
  projects: [
    { name: 'mobile', use: { ...devices['Pixel 7'] } },
    { name: 'desktop', use: { ...devices['Desktop Chrome'], viewport: { width: 1280, height: 800 } } },
  ],
  webServer: {
    // Las pruebas e2e corren contra el simulador del contrato (VITE_API_MOCK=1); E2E_API_MOCK=0 usa la API real.
    command: `VITE_API_MOCK=${process.env.E2E_API_MOCK ?? '1'} npm run build && npm run preview -- --port ${puerto}`,
    url: `http://localhost:${puerto}`,
    reuseExistingServer: !process.env.CI,
    timeout: 180_000,
  },
})
