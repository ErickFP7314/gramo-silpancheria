// Icono y splash del APK desde public/icon.svg:  node --experimental-strip-types scripts/make-android-icons.ts
// Reescribe los PNG que Capacitor genera en android/app/src/main/res (plato de peltre con borde cobalto).
import sharp from 'sharp'
import { existsSync, readFileSync, readdirSync, renameSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const ESMALTE = '#f6f8fc'
const res = fileURLToPath(new URL('../android/app/src/main/res/', import.meta.url))
const svg = readFileSync(new URL('../public/icon.svg', import.meta.url), 'utf8')
const plato = Buffer.from(svg.replace(/<rect[^>]*\/>/, '')) // sin el fondo cobalto: solo el plato

const lanzador: Record<string, number> = { mdpi: 48, hdpi: 72, xhdpi: 96, xxhdpi: 144, xxxhdpi: 192 }
for (const [d, px] of Object.entries(lanzador)) {
  const dir = `${res}mipmap-${d}/`
  await sharp(Buffer.from(svg)).resize(px, px).png().toFile(`${dir}ic_launcher.png`)
  const mask = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${px}" height="${px}"><circle cx="${px / 2}" cy="${px / 2}" r="${px / 2}"/></svg>`)
  await sharp(Buffer.from(svg)).resize(px, px).composite([{ input: mask, blend: 'dest-in' }]).png().toFile(`${dir}ic_launcher_round.png`)
  // Adaptativo: lienzo de 108 dp, plato en la zona segura (~66 %).
  const lienzo = Math.round(px * 2.25)
  const interno = Math.round(lienzo * 0.66)
  const m1 = Math.round((lienzo - interno) / 2)
  const m2 = lienzo - interno - m1
  await sharp(plato)
    .resize(interno, interno)
    .extend({ top: m1, bottom: m2, left: m1, right: m2, background: { r: 0, g: 0, b: 0, alpha: 0 } })
    .png()
    .toFile(`${dir}ic_launcher_foreground.png`)
}

for (const dir of readdirSync(res).filter((n) => n.startsWith('drawable'))) {
  const f = `${res}${dir}/splash.png`
  if (!existsSync(f)) continue
  const { width = 480, height = 800 } = await sharp(f).metadata()
  const lado = Math.round(Math.min(width, height) * 0.32)
  const logo = await sharp(plato).resize(lado, lado).png().toBuffer()
  await sharp({ create: { width, height, channels: 4, background: ESMALTE } })
    .composite([{ input: logo, gravity: 'center' }])
    .png()
    .toFile(`${f}.tmp`)
  renameSync(`${f}.tmp`, f)
}
console.log('iconos y splash Android generados')
