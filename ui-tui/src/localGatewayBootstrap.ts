/** The Ink client's canonical gateway bootstrap. A checked elnox launch supplies its grant by
descriptor. Ordinary source launches use the existing `gateway_bootstrap.py` helper. */
import { execFile } from 'node:child_process'
import { closeSync, fstatSync, readSync } from 'node:fs'
import { resolve } from 'node:path'
import { promisify } from 'node:util'

import type { GatewayConnection } from '@hermes/shared/gateway-client'

import { pythonHelperPath } from './lib/pythonHelpers.js'

const ownedGrantFd = process.env.ELNOX_TUI_GRANT_FD
export const ownedGatewayLaunch = ownedGrantFd !== undefined
let ownedGrantConsumed = false

const OWNED_GRANT_MAX_BYTES = 4096

function validOwnedProtocols(protocols: unknown): boolean {
  if (!Array.isArray(protocols) || protocols.length !== 2 || protocols[0] !== 'hermes-gateway-v1') { return false }

  const ticket = protocols[1]

  return typeof ticket === 'string' && /^hermes-gateway-ticket\.[A-Za-z0-9_-]{43}$/.exec(ticket)?.[0] === ticket
}

function validOwnedGrant(value: unknown): value is GatewayConnection {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) { return false }

  const { url, protocols, profile_id, instance_id } = value as Partial<GatewayConnection>
  const origin = typeof url === 'string' ? /^ws:\/\/127\.0\.0\.1:([1-9][0-9]{0,4})\/api\/ws$/.exec(url) : null

  return Object.keys(value).length === 4 &&
    origin !== null && origin[0] === url && Number(origin[1]) <= 65535 &&
    validOwnedProtocols(protocols) &&
    typeof profile_id === 'string' && profile_id.startsWith('/') && !profile_id.includes('\0') &&
    profile_id !== '/' && resolve(profile_id) === profile_id &&
    typeof instance_id === 'string' && instance_id.length === 32 && /^[a-f0-9]{32}$/.test(instance_id)
}

function takeOwnedGrant(start: boolean, recover: boolean): GatewayConnection {
  if (ownedGrantConsumed) {
    throw new Error('gateway unavailable: the elnox launch grant cannot be reused. Start a new elnox session.')
  }

  ownedGrantConsumed = true
  delete process.env.ELNOX_TUI_GRANT_FD

  const fd = Number(ownedGrantFd)

  if (process.platform !== 'linux' || !Number.isSafeInteger(fd) || fd < 3 || String(fd) !== ownedGrantFd) {
    throw new Error('gateway unavailable: invalid elnox launch grant descriptor.')
  }

  try {
    try {
      if (!start || recover) { throw new Error('grant only valid for the initial attach') }

      const info = fstatSync(fd)

      if (!info.isFile() || info.nlink !== 0 || info.uid !== process.getuid?.() ||
          info.size < 1 || info.size > OWNED_GRANT_MAX_BYTES) {
        throw new Error('invalid grant file')
      }

      const bytes = Buffer.alloc(info.size + 1)
      const length = readSync(fd, bytes, 0, bytes.length, 0)
      const value: unknown = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes.subarray(0, length)))

      if (length !== info.size || !validOwnedGrant(value)) { throw new Error('invalid grant data') }

      return value
    } finally {
      closeSync(fd)
    }
  } catch {
    throw new Error('gateway unavailable: invalid elnox launch grant. Start a new elnox session.')
  }
}

const resolvePython = () => {
  // Trust HERMES_PYTHON only. The launcher guarantees it: hermes_cli/main.py
  // validates it and falls back to its own sys.executable, and the Nix
  // wrapper sets it too. So a TUI started the normal way already knows its
  // interpreter, and scanning VIRTUAL_ENV / .venv here can only find a
  // DIFFERENT python than the parent process runs on — with the pm store,
  // a stale venv path is actively dangerous (the interpreter a gateway
  // child gets must match the one that spawned it).
  const configured = process.env.HERMES_PYTHON?.trim()

  if (configured) {
    return configured
  }

  // The one case with no launcher above it: `pnpm run dev` / `pnpm start`
  // straight out of ui-tui/. A developer doing that runs inside their own
  // activated environment, so PATH is the right question there.
  return process.platform === 'win32' ? 'python' : 'python3'
}

/** gateway_bootstrap.py's verdict for an interpreter that cannot load Hermes or its dependencies. */
// execFile's error text is `Command failed: …` followed by the child's stderr, hence the line match.
export const isTerminalBootstrapFailure = (message: string) => /^gateway unavailable: /m.test(message)

// gateway_bootstrap.py answers within its start deadline (60 s, hermes_cli/gateway_runtime.py
// DEFAULT_ENSURE_TIMEOUT), cold boot included. The helper is killed only after that plus interpreter
// start, dependency activation and the ticket mint, so a slow start ends in its verdict, not a kill.
const BOOTSTRAP_ENSURE_DEADLINE_MS = 60_000
const BOOTSTRAP_HELPER_GRACE_MS = 15_000

export const bootstrapLocalGateway = async (start: boolean, recover = false): Promise<GatewayConnection> => {
  if (ownedGatewayLaunch) { return takeOwnedGrant(start, recover) }

  const root = process.env.HERMES_PYTHON_SRC_ROOT ?? resolve(import.meta.dirname, '../../')

  const { stdout } = await promisify(execFile)(resolvePython(),
    [pythonHelperPath('gateway_bootstrap.py', root), ...(start ? ['--start'] : recover ? ['--recover'] : [])],
    { cwd: root, env: { ...process.env, PYTHONPATH: root, HERMES_PYTHON_SRC_ROOT: root },
      timeout: BOOTSTRAP_ENSURE_DEADLINE_MS + BOOTSTRAP_HELPER_GRACE_MS, maxBuffer: 1024 * 1024 })

  return JSON.parse(stdout) as GatewayConnection
}
