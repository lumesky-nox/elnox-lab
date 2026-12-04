import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'
import os from 'node:os'
import { fileURLToPath } from 'node:url'
import icongen from 'icon-gen'
import sharp from 'sharp'

const root = fileURLToPath(new URL('../', import.meta.url))
const names = ['01-meridian', '02-circuit', '03-rake', '04-press', '05-facet']
const selected = process.argv[2] ?? names[0]
if (!names.includes(selected)) throw new Error(`Unknown logo candidate: ${selected}`)

const linuxSizes = [16, 24, 32, 48, 64, 128, 256, 512]
const windowsSizes = [16, 24, 32, 48, 64, 128, 256]
const macSizes = [16, 32, 64, 128, 256, 512, 1024]
const faviconSizes = [16, 32, 48, 180]
const webSizes = [192, 512]
const sizes = [...new Set([...linuxSizes, ...macSizes, ...webSizes, ...faviconSizes])]
const release = path.join(root, 'icons', 'candidate')
const pngs = path.join(release, 'png')
const dirs = ['windows', 'macos', 'linux', 'web'].map(name => path.join(release, name))
await Promise.all([...dirs, pngs].map(dir => mkdir(dir, { recursive: true })))

for (const name of names) {
  const dir = path.join(root, 'source', 'candidates')
  const svg = await readFile(path.join(dir, `${name}.svg`))
  const master = await sharp(svg).resize(1024, 1024).toColourspace('srgb').png().toBuffer()
  await writeFile(path.join(dir, `${name}-1024.png`), master)
  for (const size of [16, 24, 32]) {
    const samples = path.join(root, 'previews', 'icon-samples')
    await mkdir(samples, { recursive: true })
    await sharp(master).resize(size, size, { kernel: 'lanczos3' }).png().toFile(path.join(samples, `${name}-${size}.png`))
  }
  if (name === selected) {
    for (const size of sizes) {
      await sharp(master).resize(size, size, { kernel: 'lanczos3' }).png().toFile(path.join(pngs, `${size}.png`))
    }
  }
}
await icongen(pngs, dirs[0], { ico: { name: 'elnox-candidate', sizes: windowsSizes } })
const macInput = await mkdtemp(path.join(os.tmpdir(), 'elnox-macos-'))
try {
  const inset = 60
  const macMaster = await sharp(path.join(pngs, '1024.png')).resize(904, 904)
    .extend({ top: inset, bottom: inset, left: inset, right: inset, background: '#00000000' }).png().toBuffer()
  await writeFile(path.join(dirs[1], 'elnox-candidate-1024.png'), macMaster)
  for (const size of macSizes) {
    await sharp(macMaster).resize(size, size).png().toFile(path.join(macInput, `${size}.png`))
  }
  await icongen(macInput, dirs[1], { icns: { name: 'elnox-candidate', sizes: macSizes } })
} finally {
  await rm(macInput, { recursive: true, force: true })
}
await icongen(pngs, dirs[3], { favicon: { name: 'favicon-', pngSizes: faviconSizes, icoSizes: [16, 32, 48] } })
for (const [dir, dimensions] of [[dirs[2], linuxSizes], [dirs[3], webSizes]]) {
  for (const size of dimensions) {
    await writeFile(path.join(dir, `elnox-${size}.png`), await readFile(path.join(pngs, `${size}.png`)))
  }
}
await writeFile(path.join(release, 'candidate.json'), JSON.stringify({ candidate: selected, status: 'owner-review' }, null, 2) + '\n')

const icons = ['arrow-left', 'arrow-right', 'arrow-up', 'braces', 'check', 'chevron-down', 'chevron-right', 'compass', 'copy', 'ellipsis', 'eye', 'eye-off', 'git-branch', 'menu', 'message-square', 'moon', 'panel-left', 'plug', 'plus', 'scan-line', 'search', 'settings-2', 'square', 'sun', 'terminal', 'triangle-alert']
const symbols = await Promise.all(icons.map(async name => {
  const src = await readFile(new URL(`node_modules/lucide-static/icons/${name}.svg`, import.meta.url), 'utf8')
  return `<symbol id="${name}" viewBox="0 0 24 24">${src.slice(src.indexOf('>', src.indexOf('<svg')) + 1, src.lastIndexOf('</svg>')).trim()}</symbol>`
}))
await writeFile(path.join(root, 'design-system', 'icons', 'lucide.svg'), '<svg xmlns="http://www.w3.org/2000/svg">\n' + symbols.join('\n') + '\n</svg>\n')
