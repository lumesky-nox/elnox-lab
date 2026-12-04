import { type GatewayEvent, GatewayEventHub, type GatewayEventName } from '@hermes/shared'
import { canonicalEvent, canonicalResult } from '@hermes/shared/gateway-canonical'

import type { createElnoxChatBridge, ElnoxChatMethod, ElnoxChatStatus } from '../../electron/elnox-chat-bridge'

export type OwnedChatPreload = ReturnType<typeof createElnoxChatBridge>
type SessionMethod = Exclude<ElnoxChatMethod, 'connection.status'>

/** One admitted document and gateway generation. A new admission needs a new connection. */
export class ElnoxChatConnection {
  private readonly events = new GatewayEventHub()
  private readonly removeListeners: Array<() => void> = []
  private status: Readonly<ElnoxChatStatus> | undefined
  private opening: Promise<Readonly<ElnoxChatStatus>> | undefined
  private closed = false

  constructor(private readonly preload: OwnedChatPreload, private readonly onClosed: () => void) {}

  connect(): Promise<Readonly<ElnoxChatStatus>> {
    if (this.closed) { return Promise.reject(new Error('Open elnox again to connect to its gateway')) }

    return this.opening ??= this.open()
  }

  private async open(): Promise<Readonly<ElnoxChatStatus>> {
    try {
      this.removeListeners.push(this.preload.onClosed(() => this.close()))
      this.removeListeners.push(this.preload.onEvent(event => {
        if (this.closed || !this.status) { return }

        if (event.authority_epoch !== undefined && event.authority_epoch !== this.status.authorityEpoch) {
          this.close()

          return
        }

        this.events.dispatch(canonicalEvent(event))
      }))

      const status = await this.preload.request<ElnoxChatStatus>('connection.status')

      if (this.closed || typeof status?.profile !== 'string' || !status.profile
          || !Number.isSafeInteger(status.authorityEpoch) || status.authorityEpoch < 1) {
        throw new Error('The elnox gateway is unavailable')
      }

      this.status = Object.freeze({ profile: status.profile, authorityEpoch: status.authorityEpoch })

      return this.status
    } catch {
      this.close()
      throw new Error('The elnox gateway is unavailable')
    }
  }

  on<K extends GatewayEventName>(type: K, handler: (event: GatewayEvent<K>) => void): () => void {
    return this.events.on(type, handler)
  }

  onAny(handler: (event: GatewayEvent) => void): () => void {
    return this.events.onAny(handler)
  }

  async request<T>(method: SessionMethod, params: Record<string, unknown> = {}): Promise<T> {
    if (!this.status || this.closed) { throw new Error('The elnox gateway is unavailable') }

    const result = await this.preload.request(method, params)

    if (this.closed) { throw new Error('The elnox gateway closed during the request') }

    return canonicalResult(method, result, params) as T
  }

  close(): void {
    if (this.closed) { return }

    this.closed = true

    for (const remove of this.removeListeners.splice(0)) { remove() }
    this.onClosed()
  }
}
