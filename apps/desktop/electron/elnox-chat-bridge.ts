import type { GatewayEvent } from '@hermes/shared/gateway-events'
import type { IpcRenderer, IpcRendererEvent } from 'electron'

export const chatChannels = {
  request: 'elnox:owned-chat:request',
  event: 'elnox:owned-chat:event',
  ready: 'elnox:owned-chat:ready',
  closed: 'elnox:owned-chat:closed'
} as const

// A broker exchange, WebSocket handshake and gateway attestation can each
// take up to ten seconds once main has verified backend readiness.
const READINESS_TIMEOUT_MS = 35000

const text = (max: number) => (value: unknown) => typeof value === 'string'
  && value.length <= 2 * max && value.trim().length > 0 && [...value].length <= max

const integer = (min: number, max = Number.MAX_SAFE_INTEGER) => (value: unknown) =>
  typeof value === 'number' && Number.isSafeInteger(value) && value >= min && value <= max

const identifier = text(256)

const chatMethods = {
  'connection.status': { required: {}, optional: {} },
  'session.create': { required: {}, optional: { request_id: identifier } },
  'session.list': { required: {}, optional: { cursor: text(1024), limit: integer(1, 200), query: text(200) } },
  'session.resume': { required: { session_id: identifier }, optional: {} },
  'session.detach': { required: { session_id: identifier, subscription_id: identifier }, optional: {} },
  'session.events.since': { required: { session_id: identifier }, optional: { last_sequence: integer(0), replay_epoch: identifier } },
  'prompt.submit': { required: { session_id: identifier, text: text(32768) }, optional: { input_id: identifier } },
  'session.interrupt': { required: { session_id: identifier }, optional: { execution_generation: integer(0) } }
} as const

export type ElnoxChatMethod = keyof typeof chatMethods
export interface ElnoxChatStatus {
  profile: string
  authorityEpoch: number
}

export function validateElnoxChatRequest(method: unknown, value: unknown): asserts method is ElnoxChatMethod {
  const fail = () => { throw new Error('unsupported owned desktop chat request') }

  if (typeof method !== 'string' || !Object.hasOwn(chatMethods, method) || !value || typeof value !== 'object') {
    return fail()
  }

  const prototype = Object.getPrototypeOf(value)

  if (prototype !== Object.prototype && prototype !== null) { return fail() }

  const { required, optional } = chatMethods[method as ElnoxChatMethod]
  const validators: Record<string, (field: unknown) => boolean> = { ...required, ...optional }

  if (Object.keys(required).some(key => !Object.hasOwn(value, key))) { return fail() }

  for (const key of Reflect.ownKeys(value)) {
    const field = Object.getOwnPropertyDescriptor(value, key)

    if (typeof key !== 'string' || !Object.hasOwn(validators, key) || !field?.enumerable
        || !Object.hasOwn(field, 'value') || !validators[key](field.value)) { return fail() }
  }
}

export function createElnoxChatBridge(ipc: Pick<IpcRenderer, 'invoke' | 'on' | 'removeListener'>) {
  const readiness = Promise.withResolvers<boolean>()

  function settleReady(ready: boolean) {
    ipc.removeListener(chatChannels.ready, onReady)
    ipc.removeListener(chatChannels.closed, onClosed)
    readiness.resolve(ready)
  }

  const onReady = () => settleReady(true)
  const onClosed = () => settleReady(false)

  ipc.on(chatChannels.ready, onReady)
  ipc.on(chatChannels.closed, onClosed)

  async function awaitReadiness() {
    const timer = setTimeout(() => settleReady(false), READINESS_TIMEOUT_MS)

    try {
      if (!(await readiness.promise)) { throw new Error('the owned desktop gateway is unavailable') }
    } finally {
      clearTimeout(timer)
    }
  }

  return {
    async request<T = unknown>(method: ElnoxChatMethod, params: Record<string, unknown> = {}): Promise<T> {
      validateElnoxChatRequest(method, params)

      if (method === 'connection.status') { await awaitReadiness() }

      return ipc.invoke(chatChannels.request, method, params)
    },
    onEvent: (callback: (event: GatewayEvent) => void) => {
      const listener = (_ipcEvent: IpcRendererEvent, event: GatewayEvent) => callback(event)

      ipc.on(chatChannels.event, listener)

      return () => { ipc.removeListener(chatChannels.event, listener) }
    },
    onClosed: (callback: () => void) => {
      const listener = () => callback()

      ipc.on(chatChannels.closed, listener)

      return () => { ipc.removeListener(chatChannels.closed, listener) }
    }
  }
}
