import { createHash } from 'node:crypto'
import { readFileSync, realpathSync } from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'

// Run with the locked Desktop toolchain from a trusted detached checkout.
const [repo, compiled, comparison] = process.argv.slice(2)
if (!repo || !compiled || (comparison && comparison !== '--without-typography')) {
  throw new Error('Usage: node trace-first-release-stylesheets.mjs SOURCE ORIGINAL_DIST [--without-typography]')
}
const root = realpathSync(repo)
const originalDist = realpathSync(compiled)
const desktop = path.join(root, 'apps/desktop')
const relative = filename => filename ? path.relative(root, filename) : null
process.chdir(desktop)
const require = createRequire(path.join(desktop, 'package.json'))
const { build } = await import(pathToFileURL(require.resolve('vite')).href)
const digest = value => createHash('sha256').update(value).digest('hex')
const sources = new Set()
const dependencies = {}
const chunks = []
const outputs = {}
function wrap(plugin, hook, handler) {
  const value = plugin[hook]
  if (!value) throw new Error(`Missing ${plugin.name}.${hook}`)
  const original = typeof value === 'function' ? value : value.handler
  const wrapped = function (...args) {
    return handler.call(this, original, ...args)
  }
  if (typeof value === 'function') plugin[hook] = wrapped
  else value.handler = wrapped
}
const result = await build({
  root: desktop,
  configFile: path.join(desktop, 'vite.config.ts'),
  configLoader: 'runner',
  build: { write: false, emptyOutDir: false, reportCompressedSize: false },
  logLevel: 'warn',
  plugins: [{
    name: 'elnox:record-stylesheet-evidence',
    configResolved(config) {
      const post = config.plugins.find(plugin => plugin.name === 'vite:css-post')
      wrap(post, 'transform', async function (hook, code, id, ...rest) {
        sources.add(id)
        return hook.call(this, code, id, ...rest)
      })
      wrap(post, 'renderChunk', async function (hook, code, chunk, ...rest) {
        const observed = []
        const original = this.emitFile
        const context = Object.create(this)
        context.emitFile = file => {
          if (file.type === 'asset' && file.name?.endsWith('.css')) {
            observed.push(file.name)
          }
          return original.call(this, file)
        }
        const answer = await hook.call(context, code, chunk, ...rest)
        if (observed.length) chunks.push({
          outputs: observed,
          modules: Object.keys(chunk.modules).filter(id => sources.has(id) && !/[?&](inline|raw)([=&]|$)/.test(id)).map(relative),
          entry: relative(chunk.facadeModuleId),
        })
        return answer
      })
      for (const name of ['vite:css', '@tailwindcss/vite:generate:build']) {
        const plugin = config.plugins.find(item => item.name === name)
        wrap(plugin, 'transform', async function (hook, code, id, ...rest) {
          if (!id.endsWith('.css')) return hook.call(this, code, id, ...rest)
          if (comparison && name === '@tailwindcss/vite:generate:build' && id === path.join(desktop, 'src/styles.css')) {
            const directive = "@plugin '@tailwindcss/typography';"
            if (!code.includes(directive)) throw new Error('Missing typography directive')
            code = code.replace(directive, '')
          }
          const watched = []
          const context = Object.create(this)
          context.addWatchFile = value => {
            if (value.endsWith('.css') || value.includes('/@tailwindcss/typography/')) watched.push(value)
            return this.addWatchFile(value)
          }
          const transformed = await hook.call(context, code, id, ...rest)
          if (watched.length) (dependencies[relative(id)] ??= {})[name] = [...new Set(watched)].map(relative).sort()
          return transformed
        })
      }
    },
  }],
})
for (const build of Array.isArray(result) ? result : [result]) {
  for (const item of build.output) {
    if (item.type === 'asset' && item.fileName.endsWith('.css')) {
      const sha256 = digest(item.source)
      if (!comparison && sha256 !== digest(readFileSync(path.join(originalDist, item.fileName)))) {
        throw new Error(`Replay differs from the original stylesheet at ${item.fileName}`)
      }
      outputs[item.fileName] = { sha256, size: Buffer.byteLength(item.source) }
    }
  }
}
chunks.sort((left, right) => left.outputs[0].localeCompare(right.outputs[0]))
process.stdout.write(JSON.stringify({ chunks, dependencies, outputs }, null, 2) + '\n')
