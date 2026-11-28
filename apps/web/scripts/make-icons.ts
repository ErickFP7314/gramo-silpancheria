// Genera los PNG de la PWA desde public/icon.svg:  npx tsx scripts/make-icons.ts  (o node --experimental-strip-types)
import sharp from 'sharp'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const svg = readFileSync(new URL('../public/icon.svg', import.meta.url))
const out = (n: string) => fileURLToPath(new URL(`../public/${n}`, import.meta.url))

await sharp(svg).resize(192, 192).png().toFile(out('icon-192.png'))
await sharp(svg).resize(512, 512).png().toFile(out('icon-512.png'))
// Maskable: el plato ocupa la zona segura (80 %) sobre fondo cobalto.
await sharp(svg).resize(410, 410).extend({ top: 51, bottom: 51, left: 51, right: 51, background: '#1c4fa3' }).png().toFile(out('icon-maskable-512.png'))
console.log('iconos generados')
