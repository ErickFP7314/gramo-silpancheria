import sharp from 'sharp'
const pub = process.argv[2]
const src = `${pub}/logo-fuente.png`
await sharp(src).resize(256, 256).png().toFile(`${pub}/logo.png`)
for (const n of [192, 512]) await sharp(src).resize(n, n).png().toFile(`${pub}/icon-${n}.png`)
// maskable: logo al 80 % sobre carbón (zona segura)
const interno = Math.round(512 * 0.8), m = Math.round((512 - interno) / 2)
await sharp(src).resize(interno, interno).extend({ top: m, bottom: 512 - interno - m, left: m, right: 512 - interno - m, background: '#1e1a21' }).png().toFile(`${pub}/icon-maskable-512.png`)
console.log('iconos PWA listos')
