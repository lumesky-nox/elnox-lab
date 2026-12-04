import { type ChildProcess, spawn } from 'node:child_process'
import { PassThrough } from 'node:stream'

import { expect, test, vi } from 'vitest'

import { startElnoxWindowBackend } from './elnox-window-backend'

const INITIAL_INSTANCE = 'a'.repeat(32)
const RUNTIME = '/owned/runtime'

const CHAT_GRANT = {
  url: 'ws://127.0.0.1:48110/api/ws',
  protocols: ['hermes-gateway-v1', 'hermes-gateway-ticket.' + 'T'.repeat(43)],
  profile_id: RUNTIME + '/elnox-session-' + 'a'.repeat(32),
  instance_id: INITIAL_INSTANCE,
  authority_epoch: 1
}

function checkedBroker(nextInstance = INITIAL_INSTANCE, grant = CHAT_GRANT) {
  const snapshot = (instance: string) => ({
    health: { ok: true, auth_required: true, version: 'fixture' },
    active_profile: { active: 'fenko', current: 'fenko', instance_id: instance },
    status: {
      install_id: 'fixture', profile: 'fenko', instance_id: instance, gateway_running: true, gateway_state: 'running',
      auth_required: true, version: 'fixture'
    }
  })

  const child = spawn(process.execPath, ['-e', `
    const readline = require('node:readline')
    process.stdout.write(process.argv[1] + '\\n')
    readline.createInterface({ input: process.stdin }).on('line', command => {
      if (command !== 'status' && command !== 'chat-grant') process.exit(1)
      process.stdout.write(process.argv[command === 'status' ? 2 : 3] + '\\n')
    })
  `, JSON.stringify(snapshot(INITIAL_INSTANCE)), JSON.stringify(snapshot(nextInstance)), JSON.stringify(grant)])

  return controller(child)
}

function controller(child: ChildProcess) {
  const checkState = vi.fn()

  const backend = startElnoxWindowBackend({
    checkState,
    context: {
      identity: { product: 'elnox', installation_id: 'fixture', principal: 'fixture' },
      code_root: '', data_root: '', runtime_root: RUNTIME, desktop_user_data: '', profile_home: '', shared_auth_dir: '',
      profile: 'fenko'
    },
    spawnBroker: () => ({ child, sourcePipe: new PassThrough().resume(), source: Buffer.from('fixture') })
  })

  return { backend, checkState }
}

test('keeps the initial broker generation and closes its control on shutdown', async () => {
  const { backend, checkState } = checkedBroker()

  try {
    await expect(backend.readStatus()).resolves.toMatchObject({ instance: INITIAL_INSTANCE })
    await expect(backend.readStatus()).resolves.toMatchObject({ instance: INITIAL_INSTANCE })
    expect(checkState).toHaveBeenCalledTimes(4)
  } finally {
    await backend.stop()
  }

  await expect(backend.readStatus()).rejects.toThrow('cannot accept')
})

test('rejects replacement by another otherwise valid gateway generation', async () => {
  const { backend } = checkedBroker('b'.repeat(32))

  try {
    await backend.readStatus()
    await expect(backend.readStatus()).rejects.toThrow('generation changed')
  } finally {
    await backend.stop()
  }
})

test('reports an early broker exit with only the known gateway startup diagnostics', async () => {
  const child = spawn(process.execPath, ['-e', `
    process.exitCode = 1
    console.error('elnox bootstrap refused: owned gateway rendezvous timed out (last startup phase: loading-gateway)')
    console.error('unrelated private diagnostic')
  `])

  const { backend } = controller(child)

  await expect(backend.readStatus()).rejects.toThrow(
    /^owned desktop backend stopped before readiness \(1\): owned gateway rendezvous timed out \(last startup phase: loading-gateway\)$/
  )
  await expect(backend.stop()).rejects.toThrow('did not shut down cleanly')
})

test('reports a readiness deadline separately from an early exit', async () => {
  const { backend } = controller(spawn(process.execPath, ['-e', 'process.stdin.resume()']))
  vi.useFakeTimers()

  try {
    const read = expect(backend.readStatus()).rejects.toThrow('owned desktop backend readiness timed out')
    await vi.advanceTimersByTimeAsync(45000)
    await read
  } finally {
    vi.useRealTimers()
    await backend.stop()
  }
})

test('opens chat after verifying broker status for the admitted instance', async () => {
  const { backend } = checkedBroker()

  try {
    await expect(backend.chatGrant()).rejects.toThrow('status must be verified')
    await backend.readStatus()
    await expect(backend.chatGrant()).resolves.toMatchObject({
      instance: INITIAL_INSTANCE, profile: CHAT_GRANT.profile_id, epoch: 1, url: CHAT_GRANT.url
    })
  } finally {
    await backend.stop()
  }
})

test.each([
  { url: 'ws://example.invalid:48110/api/ws' },
  { url: CHAT_GRANT.url + '?ticket=raw' },
  { profile_id: '/foreign/elnox-session-' + 'a'.repeat(32) },
  { instance_id: 'b'.repeat(32) },
  { authority_epoch: 0 }
])('refuses a chat grant outside the pinned authority', async (wrong) => {
  const { backend } = checkedBroker(INITIAL_INSTANCE, { ...CHAT_GRANT, ...wrong })

  try {
    await backend.readStatus()
    await expect(backend.chatGrant()).rejects.toThrow('does not match the verified desktop gateway')
    await expect(backend.chatGrant()).rejects.toThrow('cannot accept')
  } finally {
    await backend.stop()
  }
})
