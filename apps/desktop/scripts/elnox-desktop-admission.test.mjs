import { execFileSync, spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { chmodSync, linkSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, realpathSync, renameSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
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
    const electronShim = `
      const paths = new Map()
      let ready = false
      let name
      export const app = {
        exit: code => process.exit(code),
        isReady: () => ready,
        commandLine: { hasSwitch: name => process.argv.includes('--' + name) },
        setName: value => { name = value },
        setPath: (key, value) => { paths.set(key, value) },
        getPath: key => paths.get(key),
        requestSingleInstanceLock() {
          if (ready || name !== 'elnox desktop' || paths.get('sessionData') !== paths.get('userData')) {
            throw new Error('shim observed unsafe singleton ordering')
          }
          return !process.argv.includes('--fixture-busy-native-singleton')
        },
        whenReady: async () => { ready = true }
      }
      let ownedSession
      export const session = {
        fromPartition(key) {
          if (!ready || !/^persist:elnox-[a-f0-9]{32}$/.test(key)) {
            throw new Error('shim observed unsafe partition ordering')
          }
          ownedSession = { getStoragePath: () => paths.get('sessionData') + '/Partitions/' + key.slice(8) }
          return ownedSession
        }
      }
      export class BrowserWindow {
        constructor({ show, webPreferences: options }) {
          if (show || options.session !== ownedSession || !options.sandbox
              || !options.contextIsolation || options.nodeIntegration) {
            throw new Error('shim observed unsafe window settings')
          }
          throw new Error('shim reached owned window constructor')
        }
      }
    `
    writeFileSync(shim, `
      import { registerHooks } from 'node:module'
      registerHooks({
        resolve: (name, context, next) => name === 'electron'
          ? { url: 'elnox-test:electron', shortCircuit: true } : next(name, context),
        load: (url, context, next) => url === 'elnox-test:electron'
          ? { format: 'module', source: ${JSON.stringify(electronShim)}, shortCircuit: true }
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

  function launch(...args) {
    return spawnSync(process.execPath, ['--import', pathToFileURL(shim).href, bundle, '--hermes-sandbox-probe', ...args], {
      cwd: peer,
      env: {
        HOME: peer,
        HERMES_HOME: peer,
        HERMES_PROFILE: 'echo',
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
      profile: 'fenko',
      profile_home: join(prefix, '.elnox/profiles/fenko'),
      shared_auth_dir: join(prefix, '.elnox/shared')
    })
    expect(inventory()).toEqual(before)

    writeFileSync(join(prefix, '.elnox/active_profile'), 'scout', { mode: 0o600 })
    const switched = launch()
    expect(switched.status, switched.stderr).toBe(0)
    expect(JSON.parse(switched.stdout)).toMatchObject({
      profile: 'fenko',
      profile_home: join(prefix, '.elnox/profiles/fenko')
    })
  })

  test('projects only the admitted profile display settings without enabling native startup', () => {
    const data = join(prefix, '.elnox')
    const config = join(data, 'profiles/fenko/config.yaml')
    const peerConfig = join(peer, 'config.yaml')
    const body = [
      'desktop:',
      '  electron_flags:',
      '    - --ozone-platform',
      '    - wayland',
      '    - --ozone-platform-hint=x11',
      '    - --disable-setuid-sandbox',
      '    - --user-data-dir=unsafe-profile-setting',
      '  ssh_path: unrelated-ssh-setting',
      'model: unrelated-model-setting',
      ''
    ].join('\r\n')
    writeFileSync(config, body)
    writeFileSync(join(data, 'active_profile'), 'scout', { mode: 0o600 })
    writeFileSync(join(data, 'profiles/scout/config.yaml'), 'desktop:\n  electron_flags: ["--ozone-platform=x11"]\n')
    // Blocking files prove that early admission ignores dotenv and shared authentication.
    execFileSync('mkfifo', [join(data, 'profiles/fenko/unread-dotenv'), join(data, 'profiles/fenko/auth.json')])
    renameSync(join(data, 'profiles/fenko/unread-dotenv'), join(data, 'profiles/fenko/.env'))
    const before = inventory()
    const stock = readFileSync(peerConfig, 'utf8')

    const projected = launch('--elnox-probe-launch-config', '--elnox-native-window-backend-probe', '--profile', 'echo')
    expect(projected.status, projected.stderr).toBe(0)
    expect(projected.stderr).toBe('')
    expect(JSON.parse(projected.stdout)).toEqual({ profile: 'fenko', launch_config: { platform: 'wayland', hint: 'x11' } })
    expect(inventory()).toEqual(before)
    expect(readFileSync(config, 'utf8')).toBe(body)
    expect(readFileSync(peerConfig, 'utf8')).toBe(stock)
  })

  test('uses built-in defaults when the admitted profile has no config file', () => {
    rmSync(join(prefix, '.elnox/profiles/fenko/config.yaml'))
    const result = launch('--elnox-probe-launch-config')

    expect(result.status, result.stderr).toBe(0)
    expect(JSON.parse(result.stdout)).toEqual({ profile: 'fenko', launch_config: { platform: null, hint: null } })
  })

  test.each(['symlink', 'hard link', 'peer-writable', 'oversized'])('refuses a %s configuration', kind => {
    const config = join(prefix, '.elnox/profiles/fenko/config.yaml')
    const source = join(peer, 'config.yaml')

    if (kind === 'symlink' || kind === 'hard link') {
      rmSync(config)
      if (kind === 'symlink') {
        symlinkSync(source, config)
      } else {
        linkSync(source, config)
      }
    } else if (kind === 'peer-writable') {
      chmodSync(config, 0o660)
    } else {
      writeFileSync(config, 'x'.repeat(128 * 1024 + 1))
    }

    const before = inventory()
    const result = launch('--elnox-probe-launch-config')

    expect(result.status, result.stderr).toBe(1)
    expect(result.stderr).toContain('config.yaml')
    expect(result.stdout).toBe('')
    expect(inventory()).toEqual(before)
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

  test('sets owned paths and partition before reaching the controlled window constructor', async () => {
    const blocked = launch('--elnox-native-window-probe')
    expect(blocked.status).toBe(1)
    expect(blocked.stderr).not.toContain('shim reached owned window constructor')
    execFileSync(python, [
      '-I', '-S', '-B', join(repo, 'scripts/install_elnox.py'),
      '--prefix', prefix, '--foreign-root', peer, '--enroll-desktop-state'
    ], { env: { HOME: peer }, cwd: root, timeout: 20000 })
    await bundleElectronMain({ source: repo, out: join(root, 'output'), elnoxInstall: prefix, elnoxPython: python })
    const before = inventory()
    const conflict = launch('--elnox-native-window-probe', '--fixture-busy-native-singleton')
    expect(conflict.status).toBe(1)
    expect(conflict.stderr).toContain('Electron refused the verified desktop singleton scope')
    for (let attempt = 0; attempt < 2; attempt++) {
      const initialized = launch('--elnox-native-window-probe')
      expect(initialized.status).toBe(1)
      expect(initialized.stderr).toContain('shim reached owned window constructor')
    }
    expect(inventory()).toEqual(before)
    expect(readFileSync(join(peer, 'config.yaml'), 'utf8')).toContain('--ozone-platform=x11')
  })

  // Model checked worker output for Electron's own response validation. The
  // installed integration test runs these same reads against the real child.
  test.each([
    ['matching authority', {}, true],
    ['foreign installation', { install_id: 'foreign' }, false],
    ['wrong selected profile', { profile: 'null' }, false],
    ['different gateway instance', { instance_id: 'f'.repeat(32) }, false],
    ['unready gateway', { gateway_running: false }, false]
  ])('validates backend status from %s', async (_label, change, accepted) => {
    const admitted = launch()
    expect(admitted.status, admitted.stderr).toBe(0)
    const context = JSON.parse(admitted.stdout)
    const instance = 'a'.repeat(32)
    const backend = {
      health: { ok: true, auth_required: true, version: 'fixture' },
      active_profile: { active: 'fenko', current: 'fenko', instance_id: instance },
      status: {
        install_id: context.identity.installation_id, profile: 'fenko', instance_id: instance,
        auth_required: true, gateway_running: true, gateway_state: 'running', version: 'fixture', ...change
      }
    }
    const code = join(prefix, 'code')
    const stub = [
      'import sys',
      'if "--probe-session-backend" in sys.argv:',
      `    print(${JSON.stringify(JSON.stringify(backend))})`,
      'else:',
      `    print(${JSON.stringify(JSON.stringify(context))})`
    ].join('\n')
    writeFileSync(join(code, 'elnox_bootstrap.py'), stub)
    const receipt = join(code, '.elnox-install.json')
    writeFileSync(receipt, JSON.stringify({
      ...JSON.parse(readFileSync(receipt, 'utf8')),
      bootstrap_sha256: createHash('sha256').update(stub).digest('hex')
    }))
    const fixtureSource = join(root, 'fixture-source')
    mkdirSync(fixtureSource)
    symlinkSync(join(repo, 'apps'), join(fixtureSource, 'apps'), 'dir')
    writeFileSync(join(fixtureSource, 'elnox_bootstrap.py'), stub)
    await bundleElectronMain({ source: fixtureSource, out: join(root, 'output'), elnoxInstall: prefix, elnoxPython: python })
    const result = launch('--elnox-probe-session-backend')
    expect(result.status, result.stderr).toBe(accepted ? 0 : 1)
    if (accepted) {
      expect(JSON.parse(result.stdout).backend).toEqual(backend)
    } else {
      expect(result.stdout).toBe('')
      expect(result.stderr).toContain('owned backend does not match the admitted desktop profile')
    }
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
    change({ prefix, peer, code, receipt: join(code, '.elnox-install.json'), profile: join(prefix, '.elnox/profiles/fenko') })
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
