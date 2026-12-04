import { randomUUID } from 'node:crypto'
import { once } from 'node:events'

import { type GatewayEvent } from '@hermes/shared/gateway-events'
import { jsonRpcErrorReason, JsonRpcRequestChannel } from '@hermes/shared/json-rpc-channel'
import type { IpcMain, IpcMainInvokeEvent, WebContents, WebContentsDidStartNavigationEventParams } from 'electron'
import WebSocket from 'ws'

import { chatChannels, type ElnoxChatMethod, type ElnoxChatStatus, validateElnoxChatRequest } from './elnox-chat-bridge'
import { type startElnoxWindowBackend } from './elnox-window-backend'

type SessionMethod = Exclude<ElnoxChatMethod, 'connection.status'>

function sessionParams(method: SessionMethod, params: Record<string, unknown>): Record<string, unknown> {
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

async function connectChat(broker: WindowBroker, signal: AbortSignal, onEvent: (event: GatewayEvent) => void, onClose: () => void) {
  const grant = await broker.chatGrant()
  signal.throwIfAborted()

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
    onEvent: event => {
      if (!verified || closed) { return }

      if (event.authority_epoch !== undefined && event.authority_epoch !== grant.epoch) { close() }
      else { onEvent(event) }
    },
    unrefTimers: true
  })

  socket.once('close', close)
  socket.once('error', close)
  socket.on('message', (message, binary) => {
    if (!closed && (binary || !channel.handleFrame(message.toString()))) { close() }
  })

  try {
    await once(socket, 'open', { signal: AbortSignal.any([signal, AbortSignal.timeout(10000)]) })

    if (closed || socket.protocol !== grant.protocols[0]) { throw new Error('the owned chat protocol was refused') }
    channel.attach({ send: frame => socket.send(frame) })

    const described = await channel.request<{ profile_id: string; instance_id: string; authority_epoch: number }>(
      'runtime.describe', {}, 10000, signal
    )

    if (described?.profile_id !== grant.profile || described.instance_id !== grant.instance
        || described.authority_epoch !== grant.epoch || closed) {
      throw new Error('the chat socket does not match the verified desktop gateway')
    }

    signal.throwIfAborted()
    verified = true
    channel.startHeartbeat()
  } catch (error) {
    close()
    throw new Error('the verified desktop chat connection could not be opened', { cause: error })
  }

  return {
    request: (method: SessionMethod, params: Record<string, unknown>, timeout?: number) => channel.request(method, params, timeout),
    status: (): ElnoxChatStatus => ({ profile: grant.enrolledProfile, authorityEpoch: grant.epoch }),
    close
  }
}

/** Isolated IPC seam. The caller must bind a verified and sandboxed renderer. */
export async function bindElnoxOwnedChat(
  ipc: Pick<IpcMain, 'handle' | 'removeHandler'>,
  owner: WebContents,
  rendererUrl: string,
  broker: WindowBroker
) {
  const frame = owner.mainFrame
  const lifetime = new AbortController()
  const ownsFrame = () => !lifetime.signal.aborted && !owner.isDestroyed() && owner.mainFrame === frame && frame.url === rendererUrl
  const location = new URL(rendererUrl)

  if (!ownsFrame() || location.protocol !== 'file:' || location.host) {
    throw new Error('the renderer does not own this desktop chat connection')
  }

  let chat: Awaited<ReturnType<typeof connectChat>> | undefined
  let registered = false
  let gracefulClose: Promise<void> | undefined
  const subscriptions = new Map<string, string>()

  function finish(notify: boolean) {
    if (lifetime.signal.aborted) { return }
    const sendClosed = notify && ownsFrame()

    lifetime.abort()

    if (registered) { ipc.removeHandler(chatChannels.request) }
    owner.removeListener('did-start-navigation', onNavigation)
    owner.removeListener('render-process-gone', dispose)
    owner.removeListener('destroyed', dispose)
    chat?.close()

    if (sendClosed) { frame.send(chatChannels.closed) }
  }

  function dispose() { finish(false) }

  function rememberSubscription(method: SessionMethod, value: unknown) {
    if (method !== 'session.create' && method !== 'session.resume' && method !== 'session.detach') { return }

    const result = value as { session_id?: unknown; subscription_id?: unknown; detached?: unknown } | undefined

    if (typeof result?.session_id !== 'string' || typeof result.subscription_id !== 'string') { return }

    if (method !== 'session.detach') { subscriptions.set(result.session_id, result.subscription_id) }
    else if (result.detached === true && subscriptions.get(result.session_id) === result.subscription_id) {
      subscriptions.delete(result.session_id)
    }
  }

  function closeGracefully() {
    gracefulClose ??= (async () => {
      try {
        if (!chat || lifetime.signal.aborted) { return }

        const connection = chat

        const completed = await Promise.allSettled([...subscriptions].map(async ([session_id, subscription_id]) => {
          const result = await connection.request('session.detach', { session_id, subscription_id, end_reason: 'desktop_close' }, 3000)

          if ((result as { detached?: unknown } | undefined)?.detached !== true) {
            throw new Error('the gateway did not acknowledge desktop session closure')
          }
        }))

        if (completed.some(result => result.status === 'rejected')) {
          throw new Error('the gateway did not finish closing desktop sessions')
        }
      } finally {
        dispose()
      }
    })()

    return gracefulClose
  }

  function onNavigation(details: WebContentsDidStartNavigationEventParams) {
    if (details.isMainFrame && (!details.isSameDocument || details.url !== rendererUrl)) { dispose() }
  }

  owner.on('did-start-navigation', onNavigation)
  owner.once('render-process-gone', dispose)
  owner.once('destroyed', dispose)

  try {
    chat = await connectChat(broker, lifetime.signal,
      event => { if (ownsFrame()) { frame.send(chatChannels.event, event) } },
      () => finish(true))

    if (!ownsFrame()) { throw new Error('the desktop renderer changed while opening chat') }

    const connection = chat

    ipc.handle(chatChannels.request, async (event: IpcMainInvokeEvent, method: unknown, value: Record<string, unknown> = {}) => {
      if (gracefulClose || !ownsFrame() || event.sender !== owner || event.senderFrame !== frame) {
        throw new Error('the renderer does not own this desktop chat connection')
      }

      validateElnoxChatRequest(method, value)

      if (method === 'connection.status') { return connection.status() }

      const params = sessionParams(method, value)

      try {
        const result = await connection.request(method, params)

        if (!ownsFrame()) { throw new Error('the renderer changed while the request was pending') }

        rememberSubscription(method, result)

        return result
      } catch (error) {
        if (!ownsFrame()) { throw new Error('the owned desktop chat connection closed') }

        if (jsonRpcErrorReason(error) === 'not_found') {
          throw new Error('the owned desktop session was not found')
        }

        throw new Error(`the owned desktop gateway refused ${method}`)
      }
    })
    registered = true
    frame.send(chatChannels.ready)
  } catch (error) {
    dispose()
    chat?.close()
    throw error
  }

  return Object.assign(dispose, { closeGracefully })
}
