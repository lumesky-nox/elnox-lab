import { type ChildProcess, spawn } from 'node:child_process'
import { PassThrough } from 'node:stream'

import { expect, test, vi } from 'vitest'

import { startElnoxWindowBackend } from './elnox-window-backend'

const INITIAL_INSTANCE = 'a'.repeat(32)

function checkedBroker(nextInstance = INITIAL_INSTANCE) {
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
      if (command !== 'status') process.exit(1)
      process.stdout.write(process.argv[2] + '\\n')
    })
  `, JSON.stringify(snapshot(INITIAL_INSTANCE)), JSON.stringify(snapshot(nextInstance))])

  return controller(child)
}

function controller(child: ChildProcess) {
  const checkState = vi.fn()

  const backend = startElnoxWindowBackend({
    checkState,
    context: {
      identity: { product: 'elnox', installation_id: 'fixture', principal: 'fixture' },
      code_root: '', data_root: '', runtime_root: '', desktop_user_data: '', profile_home: '', shared_auth_dir: '',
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
