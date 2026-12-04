import type * as ChildProcess from 'node:child_process'
import { fstatSync, mkdtempSync, openSync, rmdirSync, unlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const execFile = vi.hoisted(() => vi.fn())

vi.mock('node:child_process', async importOriginal => ({
  ...await importOriginal<typeof ChildProcess>(), execFile
}))

const grant = {
  url: 'ws://127.0.0.1:12345/api/ws',
  protocols: ['hermes-gateway-v1', `hermes-gateway-ticket.${'t'.repeat(43)}`],
  profile_id: '/disposable/elnox/profile',
  instance_id: '3'.repeat(32)
}

function inheritGrant(content: string | Buffer) {
  const folder = mkdtempSync(join(tmpdir(), 'elnox-tui-grant-'))
  const path = join(folder, 'grant')
  writeFileSync(path, content, { mode: 0o600 })
  const fd = openSync(path, 'r')
  // An anonymous regular file, like the launcher's sealed memfd.
  unlinkSync(path)
  rmdirSync(folder)
  vi.stubEnv('ELNOX_TUI_GRANT_FD', String(fd))

  return fd
}

describe.skipIf(process.platform !== 'linux')('receipt-checked Linux TUI grant', () => {
  beforeEach(() => {
    vi.resetModules()
    execFile.mockClear()
  })

  afterEach(() => {
    vi.unstubAllEnvs()
    vi.unstubAllGlobals()
  })

  it('closes the grant and refuses to discover or recover a second owner', async () => {
    const fd = inheritGrant(JSON.stringify(grant))
    const { bootstrapLocalGateway } = await import('../localGatewayBootstrap.js')

    await expect(bootstrapLocalGateway(true)).resolves.toEqual(grant)
    expect(() => fstatSync(fd)).toThrow(/EBADF/)
    await expect(bootstrapLocalGateway(false)).rejects.toThrow(/^gateway unavailable: /)
    await expect(bootstrapLocalGateway(false, true)).rejects.toThrow(/^gateway unavailable: /)
    await expect(bootstrapLocalGateway(true)).rejects.toThrow(/^gateway unavailable: /)
    expect(execFile).not.toHaveBeenCalled()
  })

  it.each([
    ['too large', ' '.repeat(4097)],
    ['invalid UTF-8', Buffer.from([0xff])],
    ['different loopback host', JSON.stringify({ ...grant, url: 'ws://localhost:12345/api/ws' })],
    ['bearer in query', JSON.stringify({ ...grant, url: `${grant.url}?ticket=token` })],
    ['wrong subprotocol', JSON.stringify({ ...grant, protocols: ['other', grant.protocols[1]] })],
    ['borrowed profile path', JSON.stringify({ ...grant, profile_id: '/owned/../foreign' })],
    ['missing generation', JSON.stringify({ ...grant, instance_id: '' })]
  ])('refuses %s from the launcher without using stock discovery', async (_label, content) => {
    const fd = inheritGrant(content)
    const { bootstrapLocalGateway } = await import('../localGatewayBootstrap.js')

    await expect(bootstrapLocalGateway(true)).rejects.toThrow(/^gateway unavailable: /)
    expect(() => fstatSync(fd)).toThrow(/EBADF/)
    await expect(bootstrapLocalGateway(false, true)).rejects.toThrow(/^gateway unavailable: /)
    expect(execFile).not.toHaveBeenCalled()
  })

  it('keeps the ambient gateway and mirror out of an owned launch', async () => {
    inheritGrant(JSON.stringify(grant))
    vi.stubEnv('HERMES_TUI_GATEWAY_URL', 'ws://foreign.test/api/ws')
    vi.stubEnv('HERMES_TUI_SIDECAR_URL', 'ws://foreign.test/api/pub')
    const dialed = vi.fn()
    const send = vi.fn()
    let open: (() => void) | undefined

    vi.stubGlobal('WebSocket', class {
      readyState = 0

      constructor(url: string, protocols: string[]) { dialed(url, protocols) }
      addEventListener(type: string, cb: () => void) {
        if (type === 'open') {
          open = () => {
            this.readyState = 1
            cb()
          }
        }
      }
      send(text: string) { send(text) }
      close() {}
    })

    const { GatewayClient } = await import('../gatewayClient.js')
    const gw = new GatewayClient()

    try {
      gw.start()
      gw.drain()
      await vi.waitFor(() => expect(dialed.mock.calls).toEqual([[grant.url, grant.protocols]]))
      expect(open).toBeTypeOf('function')
      open?.()
      await vi.waitFor(() => expect(send).toHaveBeenCalledWith(expect.stringContaining('"runtime.describe"')))
      expect(dialed.mock.calls).toEqual([[grant.url, grant.protocols]])
      expect(execFile).not.toHaveBeenCalled()
    } finally {
      gw.kill()
    }
  })
})
