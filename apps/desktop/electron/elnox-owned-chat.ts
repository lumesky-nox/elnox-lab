import { randomUUID } from 'node:crypto'
import { once } from 'node:events'

import { type GatewayEvent } from '@hermes/shared/gateway-events'
import { JsonRpcRequestChannel } from '@hermes/shared/json-rpc-channel'
import type { IpcMain, IpcMainInvokeEvent, WebContents } from 'electron'
import WebSocket from 'ws'

import { chatChannels } from './elnox-chat-bridge'
import { type startElnoxWindowBackend } from './elnox-window-backend'

const fields = new Map<string, readonly string[]>([
  ['session.create', ['request_id']],
  ['session.list', ['cursor', 'limit', 'query']],
  ['session.resume', ['session_id']],
  ['session.detach', ['session_id', 'subscription_id']],
  ['session.events.since', ['session_id', 'last_sequence', 'replay_epoch']],
  ['prompt.submit', ['session_id', 'text', 'input_id']],
  ['session.interrupt', ['session_id', 'execution_generation']]
])

function sessionParams(method: string, value: unknown): Record<string, unknown> {
  const allowed = fields.get(method)

  if (!allowed || !value || typeof value !== 'object' || Array.isArray(value)
      || Object.keys(value).some(key => !allowed.includes(key))) {
    throw new Error('unsupported owned desktop chat request')
  }

  const params = value as Record<string, unknown>

  if (method === 'session.create') {
    // Use the existing disposable text-only policy. The renderer cannot
    // select a provider, workspace, toolset or privileged client posture.
    return { source: 'cli', request_id: params.request_id ?? randomUUID() }
  }

  if (method === 'session.list') { return { ...params, scope: 'stored' } }

  if (method === 'session.resume') { return { ...params, display_projection: true } }

  if (method === 'session.detach') { return { ...params, end_reason: 'desktop_close' } }

  if (method === 'prompt.submit') { return { ...params, input_id: params.input_id ?? randomUUID() } }

  return params
}

type WindowBroker = Pick<ReturnType<typeof startElnoxWindowBackend>, 'chatGrant'>

async function connectChat(broker: WindowBroker, onEvent: (event: GatewayEvent) => void, onClose: () => void) {
  const grant = await broker.chatGrant()

  // Native grants go directly to the checked listener. Redirects and an
  // ambient HTTP agent could put the one-use grant on a different transport.
  const socket = new WebSocket(grant.url, grant.protocols, {
    agent: false, followRedirects: false, handshakeTimeout: 10000, perMessageDeflate: false
  })

  let verified = false
  let closed = false

  function close() {
    if (closed) { return }
    closed = true
    channel.detach(new Error('the owned desktop chat connection closed'))
    socket.close()

    if (verified) { onClose() }
  }

  const channel = new JsonRpcRequestChannel({
    heartbeatLiveness: 'any-inbound',
    onHeartbeatFailure: close,
    onEvent: event => { if (verified && !closed) { onEvent(event) } },
    unrefTimers: true
  })

  socket.once('close', close)
  socket.once('error', close)
  socket.on('message', (message, binary) => {
    if (!closed && (binary || !channel.handleFrame(message.toString()))) { close() }
  })

  try {
    await once(socket, 'open', { signal: AbortSignal.timeout(10000) })

    if (closed || socket.protocol !== grant.protocols[0]) { throw new Error('the owned chat protocol was refused') }
    channel.attach({ send: frame => socket.send(frame) })

    const described = await channel.request<{ profile_id: string; instance_id: string; authority_epoch: number }>(
      'runtime.describe', {}, 10000
    )

    if (described?.profile_id !== grant.profile || described.instance_id !== grant.instance
        || described.authority_epoch !== grant.epoch || closed) {
      throw new Error('the chat socket does not match the verified desktop gateway')
    }

    verified = true
    channel.startHeartbeat()
  } catch (error) {
    close()
    throw new Error('the verified desktop chat connection could not be opened', { cause: error })
  }

  return { request: (method: string, params: Record<string, unknown>) => channel.request(method, params), close }
}

/** Isolated IPC seam. The caller must bind a verified and sandboxed renderer. */
export async function bindElnoxOwnedChat(
  ipc: Pick<IpcMain, 'handle' | 'removeHandler'>,
  owner: WebContents,
  rendererUrl: string,
  broker: WindowBroker
) {
  const frame = owner.mainFrame
  const ownsFrame = () => !owner.isDestroyed() && owner.mainFrame === frame && frame.url === rendererUrl
  const location = new URL(rendererUrl)

  if (!ownsFrame() || location.protocol !== 'file:' || location.host) {
    throw new Error('the renderer does not own this desktop chat connection')
  }

  const chat = await connectChat(broker,
    event => { if (ownsFrame()) { frame.send(chatChannels.event, event) } },
    () => { if (ownsFrame()) { frame.send(chatChannels.closed) } })

  try {
    if (!ownsFrame()) { throw new Error('the desktop renderer changed while opening chat') }
    ipc.handle(chatChannels.request, async (event: IpcMainInvokeEvent, method: unknown, value: unknown = {}) => {
      if (!ownsFrame() || event.sender !== owner || event.senderFrame !== frame || typeof method !== 'string') {
        throw new Error('the renderer does not own this desktop chat connection')
      }

      const params = sessionParams(method, value)

      try {
        const result = await chat.request(method, params)

        if (!ownsFrame()) { throw new Error('the renderer changed while the request was pending') }

        return result
      } catch {
        throw new Error(`the owned desktop gateway refused ${method}`)
      }
    })
  } catch (error) {
    chat.close()
    throw error
  }

  let disposed = false

  const dispose = () => {
    if (disposed) { return }
    disposed = true
    ipc.removeHandler(chatChannels.request)
    chat.close()
    owner.removeListener('destroyed', dispose)
  }

  owner.once('destroyed', dispose)

  return dispose
}
