import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { closeSync, constants, fstatSync, openSync, readSync, realpathSync, statSync, writeSync } from 'node:fs'
import path from 'node:path'
import process from 'node:process'

export interface ElnoxDesktopBuild {
  prefix: string
  python: string
  pythonIdentity: string
  installationId: string
  receiptDigest: string
  bootstrapDigest: string
}

interface DesktopContext {
  identity: { product: string; installation_id: string; principal: string }
  code_root: string
  data_root: string
  runtime_root: string
  desktop_user_data: string
  profile_home: string
  shared_auth_dir: string
  profile: string
}

// Compile the verified bytes sent by the parent, with Python's usual bootstrap script context.
const bootstrapCommand = [
  'import sys',
  'source = sys.stdin.buffer.read()',
  'sys.argv = [sys.argv[1], "desktop", *sys.argv[2:]]',
  '__file__ = sys.argv[0]',
  'exec(compile(source, __file__, "exec"))'
].join('\n')

function checkedBytes(file: string, uid: number, digest: string, maxBytes: number): Buffer {
  const fd = openSync(file, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK)

  try {
    const stat = fstatSync(fd)

    if (!stat.isFile() || stat.nlink !== 1 || stat.uid !== uid || (stat.mode & 0o077) !== 0 || stat.size > maxBytes) {
      throw new Error(`${path.basename(file)} is not a private installation file`)
    }

    const buffer = Buffer.alloc(maxBytes + 1)
    let length = 0

    while (length < buffer.length) {
      const read = readSync(fd, buffer, length, buffer.length - length, null)

      if (read === 0) {
        break
      }

      length += read
    }

    const bytes = buffer.subarray(0, length)

    if (length > maxBytes || createHash('sha256').update(bytes).digest('hex') !== digest) {
      throw new Error(`${path.basename(file)} differs from the desktop build`)
    }

    return bytes
  } finally {
    closeSync(fd)
  }
}

function validateContext(context: DesktopContext, build: ElnoxDesktopBuild, uid: number): void {
  const dataRoot = path.join(build.prefix, '.elnox')
  const profileHome = context.profile === 'default' ? dataRoot : path.join(dataRoot, 'profiles', context.profile)

  if (context.identity.product !== 'elnox' || context.identity.installation_id !== build.installationId
      || context.identity.principal !== `uid:${uid}` || context.code_root !== path.join(build.prefix, 'code')
      || context.data_root !== dataRoot || context.runtime_root !== path.join(build.prefix, 'runtime')
      || context.desktop_user_data !== path.join(build.prefix, 'desktop-state')
      || context.shared_auth_dir !== path.join(dataRoot, 'shared')
      || !/^[a-z0-9][a-z0-9_-]{0,63}$/.test(context.profile) || context.profile_home !== profileHome) {
    throw new Error('desktop context does not match its installation')
  }
}

function admitDesktop(build: ElnoxDesktopBuild, code: string, bootstrap: string, source: Buffer, profile?: string): string {
  const python = openSync(build.python, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK)

  try {
    const info = fstatSync(python, { bigint: true })

    if (!info.isFile() || (info.mode & 0o022n) !== 0n || [info.dev, info.ino, info.ctimeNs].join(':') !== build.pythonIdentity) {
      throw new Error('Python interpreter differs from the desktop build')
    }

    const result = spawnSync('/proc/self/fd/3', [
      '-I', '-S', '-B', '-c', bootstrapCommand, bootstrap, ...(profile ? ['--probe-session-backend', '--profile', profile] : [])
    ], {
      cwd: code,
      env: {},
      stdio: ['pipe', 'pipe', 'pipe', python],
      input: source,
      encoding: 'utf8',
      maxBuffer: 64 * 1024,
      timeout: profile ? 50000 : 10000
    })

    if (result.error || result.status !== 0) {
      throw new Error(result.stderr?.trim() || 'installation admission failed')
    }

    return result.stdout
  } finally {
    closeSync(python)
  }
}

function checkedBackend(raw: string, context: DesktopContext): unknown {
  const backend = JSON.parse(raw)
  const { health, active_profile: active, status } = backend ?? {}
  const { profile } = context

  if (health?.ok !== true || health.auth_required !== true || typeof health.version !== 'string'
      || active?.active !== profile || active.current !== profile || typeof active.instance_id !== 'string'
      || !/^[0-9a-f]{32}$/.test(active.instance_id)
      || status?.install_id !== context.identity.installation_id || status.profile !== profile
      || status.instance_id !== active.instance_id || status.auth_required !== true
      || status.gateway_running !== true || status.gateway_state !== 'running' || status.version !== health.version) {
    throw new Error('owned backend does not match the admitted desktop profile')
  }

  return backend
}

export function probeElnoxDesktop(build: ElnoxDesktopBuild, probeBackend = false): number {
  try {
    const uid = process.getuid?.()

    if (process.platform !== 'linux' || !uid || uid !== process.geteuid?.() || process.getgid?.() !== process.getegid?.()) {
      throw new Error('desktop admission requires an unprivileged Linux principal')
    }

    const code = path.join(build.prefix, 'code')
    const codeStat = statSync(code)

    if (realpathSync(code) !== code || !codeStat.isDirectory() || codeStat.uid !== uid || (codeStat.mode & 0o022) !== 0) {
      throw new Error('desktop code directory is redirected or unprotected')
    }

    const receipt = path.join(code, '.elnox-install.json')
    const bootstrap = path.join(code, 'elnox_bootstrap.py')
    checkedBytes(receipt, uid, build.receiptDigest, 64 * 1024)
    const source = checkedBytes(bootstrap, uid, build.bootstrapDigest, 128 * 1024)
    const admitted = admitDesktop(build, code, bootstrap, source)

    checkedBytes(receipt, uid, build.receiptDigest, 64 * 1024)
    const context = JSON.parse(admitted) as DesktopContext

    validateContext(context, build, uid)

    if (probeBackend) {
      const backend = checkedBackend(admitDesktop(build, code, bootstrap, source, context.profile), context)

      checkedBytes(receipt, uid, build.receiptDigest, 64 * 1024)
      writeSync(1, `${JSON.stringify({ ...context, backend })}\n`)
    } else {
      writeSync(1, admitted)
    }

    return 0
  } catch (error) {
    writeSync(2, `elnox desktop admission refused: ${error instanceof Error ? error.message : String(error)}\n`)

    return 1
  }
}
