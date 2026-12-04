import path from 'node:path'
import { type Readable } from 'node:stream'

import { checkedBackend, type leaseElnoxDesktopState } from './elnox-startup'

const MAX_FRAME = 16384
const TIMEOUT = Symbol('timeout')
const GATEWAY_READINESS_REFUSAL = /^elnox bootstrap refused: (owned gateway (?:rendezvous timed out|closed its readiness channel before publishing|published an invalid readiness marker)(?: \(last startup phase: (?:admitted|storage-ready|loading-gateway|initializing-authority|authority-ready|listener-ready)\))?)$/m

async function within<T>(operation: Promise<T>, milliseconds: number): Promise<T | typeof TIMEOUT> {
  let timer: NodeJS.Timeout | undefined

  try {
    return await Promise.race([operation, new Promise<typeof TIMEOUT>(resolve => {
      timer = setTimeout(() => resolve(TIMEOUT), milliseconds)
    })])
  } finally {
    clearTimeout(timer)
  }
}

async function * frames(output: Readable) {
  output.setEncoding('utf8')
  let frame = ''

  for await (const chunk of output) {
    frame += chunk

    if (Buffer.byteLength(frame) > MAX_FRAME) {
      throw new Error('owned desktop backend response exceeded its limit')
    }

    if (frame.includes('\n')) {
      if (frame.indexOf('\n') !== frame.length - 1) {
        throw new Error('owned desktop backend sent an unexpected frame')
      }

      yield frame
      frame = ''
    }
  }
}

/** Controls only the broker child held by this main process. */
export function startElnoxWindowBackend(lease: ReturnType<typeof leaseElnoxDesktopState>) {
  const { child, sourcePipe, source } = lease.spawnBroker()
  const { stdin, stdout, stderr } = child

  if (!stdin || !stdout || !stderr) {
    child.kill()
    throw new Error('could not open owned desktop backend pipes')
  }

  const exited = new Promise<number | null>(resolve => child.once('close', resolve))
  const responses = frames(stdout)
  let failure: Error | undefined
  let diagnostics = ''
  let instance: string | undefined
  let stopping: Promise<void> | undefined
  let pending = false

  const failed = (error: Error) => { failure = error }
  child.on('error', failed)
  stdin.on('error', failed)
  stdout.on('error', failed)
  sourcePipe.on('error', failed)
  stderr.setEncoding('utf8')
  stderr.on('data', (chunk: string) => { diagnostics = (diagnostics + chunk).slice(-MAX_FRAME) })
  sourcePipe.end(source)

  async function exchange<T>(command: string | undefined, decode: (response: string) => T): Promise<T> {
    if (pending || stopping || failure) {
      throw new Error('owned desktop backend cannot accept another status read')
    }

    pending = true

    try {
      lease.checkState()

      if (command) { stdin.write(command + '\n') }
      const frame = await within(responses.next(), instance ? 10000 : 45000)

      if (frame === TIMEOUT) {
        throw new Error(instance ? 'owned desktop backend status timed out' : 'owned desktop backend readiness timed out')
      }

      if (frame.done || typeof frame.value !== 'string' || child.exitCode !== null || child.signalCode !== null || failure) {
        // The bounded diagnostics may arrive after stdout closes. Pass only the known, data-free
        // rendezvous refusal through to native main, even when the child logs more about its failure.
        await within(exited, 500)
        const refusal = GATEWAY_READINESS_REFUSAL.exec(diagnostics)?.[1]
        const stage = instance ? 'during a status read' : 'before readiness'
        const exit = child.signalCode ?? child.exitCode

        throw new Error(`owned desktop backend stopped ${stage}${exit === null ? '' : ` (${exit})`}${refusal ? `: ${refusal}` : ''}`)
      }

      lease.checkState()

      return decode(frame.value)
    } catch (error) {
      // One request owns the pending stdout read. After a failure a late
      // response must never be mistaken for the answer to another command.
      failure = error instanceof Error ? error : new Error('owned desktop backend exchange failed')
      throw failure
    } finally {
      pending = false
    }
  }

  function readStatus() {
    return exchange(instance ? 'status' : undefined, frame => {
      const checked = checkedBackend(frame, lease.context)

      if (instance && instance !== checked.instance) {
        throw new Error('owned desktop backend generation changed during the window lifetime')
      }

      instance = checked.instance

      return checked
    })
  }

  function chatGrant() {
    if (!instance) {
      return Promise.reject(new Error('the owned backend status must be verified before opening chat'))
    }

    return exchange('chat-grant', frame => {
      const grant = JSON.parse(frame) as { url?: unknown; protocols?: unknown; profile_id?: unknown;
        instance_id?: unknown; authority_epoch?: unknown } | null

      const listener = typeof grant?.url === 'string' && /^ws:\/\/127\.0\.0\.1:([1-9][0-9]{0,4})\/api\/ws$/.exec(grant.url)
      const profile = grant?.profile_id
      const protocols = grant?.protocols
      const epoch = grant?.authority_epoch

      if (!listener || Number(listener[1]) > 65535 || typeof profile !== 'string'
          || path.dirname(profile) !== lease.context.runtime_root || !/^elnox-session-[a-f0-9]{32}$/.test(path.basename(profile))
          || !Array.isArray(protocols) || protocols.length !== 2 || protocols[0] !== 'hermes-gateway-v1'
          || typeof protocols[1] !== 'string' || !/^hermes-gateway-ticket\.[A-Za-z0-9_-]{43}$/.test(protocols[1])
          || grant?.instance_id !== instance || typeof epoch !== 'number' || !Number.isSafeInteger(epoch) || epoch < 1) {
        throw new Error('the chat grant does not match the verified desktop gateway')
      }

      return { url: listener[0], protocols: [protocols[0], protocols[1]], profile, instance, epoch,
        enrolledProfile: lease.context.profile }
    })
  }

  function stop() {
    stopping ??= (async () => {
      stdin.end()
      const result = await within(exited, 20000)

      if (result === TIMEOUT) {
        child.kill('SIGTERM')

        if (await within(exited, 3000) === TIMEOUT) {
          child.kill('SIGKILL')
          await within(exited, 3000)
        }

        throw new Error('owned desktop backend exceeded its shutdown deadline')
      }

      if (result !== 0) {
        throw new Error('owned desktop backend did not shut down cleanly')
      }
    })()

    return stopping
  }

  return { readStatus, chatGrant, stop }
}
