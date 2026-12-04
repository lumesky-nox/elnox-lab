import { type Readable } from 'node:stream'

import { checkedBackend, type leaseElnoxDesktopState } from './elnox-startup'

const MAX_FRAME = 16384
const TIMEOUT = Symbol('timeout')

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
  let instance: string | undefined
  let stopping: Promise<void> | undefined
  let pending = false

  const failed = (error: Error) => { failure = error }
  child.on('error', failed)
  stdin.on('error', failed)
  stdout.on('error', failed)
  sourcePipe.on('error', failed)
  stderr.resume() // Broker diagnostics must not become renderer or probe output.
  sourcePipe.end(source)

  async function readStatus() {
    if (pending || stopping || failure) {
      throw new Error('owned desktop backend cannot accept another status read')
    }

    pending = true

    try {
      lease.checkState()

      if (instance) { stdin.write('status\n') }
      const frame = await within(responses.next(), instance ? 10000 : 45000)

      if (frame === TIMEOUT || frame.done || typeof frame.value !== 'string' || child.exitCode !== null || failure) {
        throw new Error('owned desktop backend exited or failed to report readiness')
      }

      lease.checkState()
      const checked = checkedBackend(frame.value, lease.context)

      if (instance && instance !== checked.instance) {
        throw new Error('owned desktop backend generation changed during the window lifetime')
      }

      instance = checked.instance

      return checked
    } finally {
      pending = false
    }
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

  return { readStatus, stop }
}
