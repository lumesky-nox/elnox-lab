import { execFileSync, spawnSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, realpathSync, renameSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

import { afterEach, beforeEach, describe, expect, test } from 'vitest'

import { bundleElectronMain, electronOutputs } from './bundle-electron-main.mjs'

const repo = resolve(import.meta.dirname, '../../..')

describe.skipIf(process.platform !== 'linux' || process.getuid?.() === 0)('elnox desktop admission bundle', () => {
  let root
  let peer
  let prefix
  let bundle
  let shim
  let python

  beforeEach(async () => {
    root = mkdtempSync(join(tmpdir(), 'elnox-desktop-'))
    peer = join(root, 'hermes')
    prefix = join(root, 'elnox')
    const out = join(root, 'output')
    shim = join(root, 'electron-shim.mjs')
    bundle = join(out, electronOutputs.main)
    mkdirSync(peer)
    writeFileSync(join(peer, 'config.yaml'), 'desktop:\n  electron_flags: ["--ozone-platform=x11"]\n')
    writeFileSync(shim, `
      import { registerHooks } from 'node:module'
      registerHooks({
        resolve: (name, context, next) => name === 'electron'
          ? { url: 'elnox-test:electron', shortCircuit: true } : next(name, context),
        load: (url, context, next) => url === 'elnox-test:electron'
          ? { format: 'module', source: 'export const app = { exit: code => process.exit(code) }', shortCircuit: true }
          : next(url, context)
      })
    `)

    python = realpathSync(execFileSync(process.env.HERMES_PYTHON || 'python3', [
      '-I', '-S', '-B', '-c', 'import sys; print(sys.executable)'
    ], { encoding: 'utf8' }).trim())
    execFileSync(python, [
      '-I', '-S', '-B', join(repo, 'scripts/install_elnox.py'), '--prefix', prefix, '--foreign-root', peer
    ], { env: { HOME: peer }, cwd: root, timeout: 20000 })
    await bundleElectronMain({ source: repo, out, elnoxInstall: prefix, elnoxPython: python })
  })

  afterEach(() => rmSync(root, { recursive: true, force: true }))

  function launch() {
    return spawnSync(process.execPath, ['--import', pathToFileURL(shim).href, bundle, '--hermes-sandbox-probe'], {
      cwd: peer,
      env: {
        HOME: peer,
        HERMES_HOME: peer,
        HERMES_DESKTOP_USER_DATA_DIR: peer,
        HERMES_DESKTOP_PYTHON: join(peer, 'python'),
        HERMES_RUNTIME_DIR: peer,
        HERMES_SHARED_AUTH_DIR: peer,
        XDG_CONFIG_HOME: peer,
        XDG_SESSION_TYPE: 'wayland',
        WAYLAND_DISPLAY: 'wayland-0',
        DISPLAY: ':0'
      },
      encoding: 'utf8',
      timeout: 20000
    })
  }

  function inventory() {
    return readdirSync(root, { recursive: true }).sort()
  }

  test('rechecks the installed selection on every read-only launch', () => {
    const before = inventory()
    const first = launch()
    const second = launch()
    expect(first.status, first.stderr).toBe(0)
    expect(second.status, second.stderr).toBe(0)
    expect(second.stdout).toBe(first.stdout)
    expect(JSON.parse(first.stdout)).toMatchObject({
      identity: { product: 'elnox', principal: `uid:${process.getuid()}` },
      data_root: join(prefix, '.elnox'),
      runtime_root: join(prefix, 'runtime'),
      desktop_user_data: join(prefix, 'desktop-state'),
      profile: 'morphy',
      profile_home: join(prefix, '.elnox/profiles/morphy'),
      shared_auth_dir: join(prefix, '.elnox/shared')
    })
    expect(inventory()).toEqual(before)

    writeFileSync(join(prefix, '.elnox/active_profile'), 'scout', { mode: 0o600 })
    const switched = launch()
    expect(switched.status, switched.stderr).toBe(0)
    expect(JSON.parse(switched.stdout)).toMatchObject({
      profile: 'scout',
      profile_home: join(prefix, '.elnox/profiles/scout')
    })
  })

  test('refuses to build against a redirected receipt', async () => {
    const receipt = join(prefix, 'code/.elnox-install.json')
    const foreign = join(peer, '.elnox-install.json')
    renameSync(receipt, foreign)
    symlinkSync(foreign, receipt)
    const before = inventory()

    await expect(bundleElectronMain({
      source: repo, out: join(root, 'rebuild'), elnoxInstall: prefix, elnoxPython: python
    })).rejects.toThrow()
    expect(inventory()).toEqual(before)
  })

  const changes = {
    'missing receipt': ({ receipt }) => rmSync(receipt),
    'altered receipt': ({ receipt }) => writeFileSync(receipt, readFileSync(receipt, 'utf8') + '\n'),
    'foreign principal': ({ receipt }) => {
      const data = JSON.parse(readFileSync(receipt, 'utf8'))
      writeFileSync(receipt, JSON.stringify({ ...data, principal: 'uid:foreign' }))
    },
    'changed bootstrap': ({ code }) => writeFileSync(join(code, 'elnox_bootstrap.py'), 'raise AssertionError("unchecked bootstrap")\n'),
    'changed resolver': ({ code }) => writeFileSync(join(code, 'product_ownership.py'), 'raise AssertionError("unchecked resolver")\n'),
    'foreign profile': ({ profile, peer }) => {
      renameSync(profile, profile + '.saved')
      symlinkSync(peer, profile, 'dir')
    },
    'changed runtime directory': ({ prefix }) => {
      renameSync(join(prefix, 'runtime'), join(prefix, 'saved-runtime'))
      mkdirSync(join(prefix, 'runtime'), { mode: 0o700 })
    },
    'interrupted update': ({ code }) => writeFileSync(join(code, '.hermes-update-zip-swap'), ''),
    'unenrolled desktop state': ({ prefix }) => mkdirSync(join(prefix, 'desktop-state'), { mode: 0o700 }),
    'redirected desktop state': ({ prefix, peer }) => symlinkSync(peer, join(prefix, 'desktop-state'), 'dir')
  }

  test.each(Object.entries(changes))('refuses %s before opening desktop state', (_label, change) => {
    const code = join(prefix, 'code')
    change({ prefix, peer, code, receipt: join(code, '.elnox-install.json'), profile: join(prefix, '.elnox/profiles/morphy') })
    const before = inventory()
    const result = launch()
    expect(result.status, result.stderr).toBe(1)
    expect(result.stdout).toBe('')
    expect(result.stderr).toContain('elnox desktop admission refused')
    expect(result.stderr).not.toContain('unchecked')
    expect(inventory()).toEqual(before)
    expect(readFileSync(join(peer, 'config.yaml'), 'utf8')).toContain('--ozone-platform=x11')
  })
})
