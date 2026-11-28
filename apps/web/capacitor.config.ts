import type { CapacitorConfig } from '@capacitor/cli'

// Mismo build web (dist) dentro de un WebView Android. La API demo es HTTP plano en la LAN.
const config: CapacitorConfig = {
  appId: 'bo.gramo.silpancheria',
  appName: 'Gramo',
  webDir: 'dist',
  server: { cleartext: true, androidScheme: 'http' },
  android: { allowMixedContent: true },
  plugins: {
    SplashScreen: { launchShowDuration: 800, backgroundColor: '#1e1a21', showSpinner: false },
    StatusBar: { style: 'DARK', backgroundColor: '#1e1a21', overlaysWebView: false },
  },
}

export default config
