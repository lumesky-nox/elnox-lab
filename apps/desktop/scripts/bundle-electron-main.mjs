#!/usr/bin/env node
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { closeSync, constants, fstatSync, mkdirSync, openSync, readFileSync, realpathSync, statSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { parseArgs } from 'node:util'
import { isMain, workspaceTool } from '../../../scripts/build/frontend-common.mjs'
import { environmentDefaultsBanner } from './bundle-env.mjs'

const repoRoot = resolve(import.meta.dirname, '../../..')

// Evaluate the one identity module in a fresh process. Its CJS cache and the
// caller's environment must not carry a previous variant into this artifact.
function productIdentity(source, stamp) {
  const variant = stamp.updateMechanism === 'microsoft-store' ? 'store'
    : stamp.payload === 'bootstrap' ? '' : stamp.payload
  if (!['', 'bundled', 'light', 'store'].includes(variant)) {
    throw new Error(`Invalid desktop stamp payload: ${stamp.payload}`)
  }
  return execFileSync(process.execPath, ['-e', 'console.log(JSON.stringify(require(process.argv[1])))',
    join(source, 'apps/desktop/product-identity.cjs')], {
    env: { ...process.env, HERMES_DESKTOP_VARIANT: variant, HERMES_PAYLOAD_TAG: stamp.tag || '',
      // Commit builds stamp source='commit-build'; the display name carries
      // the short SHA (see product-identity.cjs). Tagged builds pass ''.
      HERMES_BUILD_COMMIT: stamp.source === 'commit-build' ? (stamp.commit || '') : '' },
    encoding: 'utf8',
  }).trim()
}

/** Every file bundleElectronMain writes: the only outputs that bake the install stamp. */
export const electronOutputs = Object.freeze({
  main: 'electron-main.mjs', preload: 'electron-preload.js', previewGuestPreload: 'preview-guest-preload.js',
})
export const elnoxChatPreload = 'electron-elnox-chat-preload.cjs'
export const elnoxLinuxLauncher = 'electron-elnox-launch.mjs'

function installedDesktopReceipt(code, uid) {
  const codeStat = statSync(code)
  if (realpathSync(code) !== code || !codeStat.isDirectory() || codeStat.uid !== uid || (codeStat.mode & 0o022) !== 0) {
    throw new Error('The elnox installation code directory is redirected or unprotected')
  }
  const fd = openSync(join(code, '.elnox-install.json'), constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK)
  try {
    const info = fstatSync(fd)
    if (!info.isFile() || info.uid !== uid || info.nlink !== 1 || (info.mode & 0o077) !== 0 || info.size > 64 * 1024) {
      throw new Error('The elnox installation receipt must be a private regular file')
    }
    return readFileSync(fd)
  } finally {
    closeSync(fd)
  }
}

export function elnoxDesktopBuild(source, install, interpreter) {
  const uid = process.getuid?.()
  if (process.platform !== 'linux' || !uid || uid !== process.geteuid?.() || process.getgid?.() !== process.getegid?.()) {
    throw new Error('The elnox desktop admission build requires unprivileged Linux')
  }
  const prefix = realpathSync(install)
  const python = realpathSync(interpreter)
  const pythonStat = statSync(python, { bigint: true })
  const receipt = installedDesktopReceipt(join(prefix, 'code'), uid)
  const digest = bytes => createHash('sha256').update(bytes).digest('hex')
  const bootstrapDigest = digest(readFileSync(join(source, 'elnox_bootstrap.py')))
  const record = JSON.parse(receipt.toString('utf8'))
  if (![1, 2].includes(record.source_install_version)
      || record.product !== 'elnox' || record.principal !== `uid:${uid}`
      || !/^[a-f0-9]{32}$/.test(record.installation_id) || record.code_root !== join(prefix, 'code')
      || record.bootstrap_sha256 !== bootstrapDigest || record.launcher_interpreter !== python
      || !pythonStat.isFile() || (pythonStat.mode & 0o022n) !== 0n) {
    throw new Error('Installation receipt does not match the elnox desktop build')
  }

  return {
    prefix, python, pythonIdentity: [pythonStat.dev, pythonStat.ino, pythonStat.ctimeNs].join(':'),
    installationId: record.installation_id,
    receiptDigest: digest(receipt), bootstrapDigest,
  }
}

/** Bundle main/preload using only the prepared workspace's compiler. */
export async function bundleElectronMain({ source, out, stamp, dev = false, elnoxInstall, elnoxPython }) {
  source = resolve(source)
  out = resolve(out)
  if (Boolean(elnoxInstall) !== Boolean(elnoxPython) || (elnoxInstall && dev)) {
    throw new Error('The elnox desktop admission build requires an installation and its trusted Python interpreter')
  }
  const elnoxBuild = elnoxInstall ? elnoxDesktopBuild(source, elnoxInstall, elnoxPython) : null

  const { build } = await import(pathToFileURL(workspaceTool(source, 'apps/desktop', 'esbuild')).href)
  // Defaults must run before bundled modules resolve paths or onboarding flags.
  // Dev bundles leave the environment alone so source-tree resolution keeps working.
  const envBanner = dev || elnoxBuild ? '' : environmentDefaultsBanner(process.env.HERMES_BUNDLE_ENV_JSON || '{}')
  const define = {}
  let bakedStamp = null
  if (elnoxBuild) {
    define.__ELNOX_DESKTOP_BUILD__ = JSON.stringify(elnoxBuild)
  } else if (!dev) {
    if (!stamp) throw new Error('A prepared install stamp is required')
    const raw = readFileSync(stamp, 'utf8')
    const metadata = JSON.parse(raw)
    // The baked bytes, and the clock the caller must record: re-reading the stamp
    // after this point would report a restamp the output never saw.
    bakedStamp = metadata.builtAt ?? null
    define['process.env.HERMES_DESKTOP_IS_PACKAGED'] = JSON.stringify(true)
    define.__HERMES_INSTALL_STAMP__ = raw
    define.__HERMES_PRODUCT_IDENTITY__ = productIdentity(source, metadata)
  }
  mkdirSync(out, { recursive: true })
  const common = {
    absWorkingDir: join(source, 'apps/desktop'),
    bundle: true,
    platform: 'node',
    target: 'node20',
    external: ['electron', 'node-pty', 'get-windows', 'fs'],
    define,
    logLevel: 'info',
  }
  await build({
    ...common,
    // The standard entry picks Linux ozone before main loads. The admission
    // entry never reads that launch configuration or imports main.
    entryPoints: [join(source, 'apps/desktop/electron', elnoxBuild ? 'elnox-entry.ts' : 'entry.ts')],
    format: 'esm',
    outfile: join(out, electronOutputs.main),
    banner: { js: "import { createRequire } from 'module'; const require = createRequire(import.meta.url);" + envBanner },
  })
  if (elnoxBuild) {
    await build({
      ...common,
      entryPoints: [join(source, 'apps/desktop/electron/elnox-chat-preload.ts')],
      format: 'cjs',
      outfile: join(out, elnoxChatPreload),
    })
    await build({
      ...common,
      entryPoints: [join(source, 'apps/desktop/electron/elnox-linux-launch.ts')],
      format: 'esm',
      outfile: join(out, elnoxLinuxLauncher),
    })
    return { stampClock: bakedStamp }
  }

  await build({
    ...common,
    entryPoints: [join(source, 'apps/desktop/electron/preload.ts')],
    format: 'cjs',
    outfile: join(out, electronOutputs.preload),
  })
  // Preview-pane <webview> guest preload; main.ts hands this path to the
  // preview webview via will-attach-webview.
  await build({
    ...common,
    entryPoints: [join(source, 'apps/desktop/electron/preview-guest-preload-entry.ts')],
    format: 'cjs',
    outfile: join(out, electronOutputs.previewGuestPreload),
  })
  return { stampClock: bakedStamp }
}

if (isMain(import.meta.url)) {
  const { values } = parseArgs({ options: {
    source: { type: 'string', default: repoRoot },
    out: { type: 'string' }, stamp: { type: 'string' }, dev: { type: 'boolean' },
    'elnox-install': { type: 'string' }, 'elnox-python': { type: 'string' },
  } })
  if (values['elnox-install'] && !values.out) {
    throw new Error('An elnox desktop admission build requires a separate --out directory')
  }
  await bundleElectronMain({
    ...values,
    elnoxInstall: values['elnox-install'],
    elnoxPython: values['elnox-python'],
    out: values.out || join(values.source, 'apps/desktop/dist'),
    stamp: values.stamp || join(values.source, 'apps/desktop/build/install-stamp.json'),
  })
}
