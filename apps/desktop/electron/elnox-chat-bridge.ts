import type { GatewayEvent } from '@hermes/shared/gateway-events'
import type { IpcRenderer, IpcRendererEvent } from 'electron'

export const chatChannels = {
  request: 'elnox:owned-chat:request',
  event: 'elnox:owned-chat:event',
  closed: 'elnox:owned-chat:closed'
} as const

/** Renderer-facing shape for a future owned preload. It exposes no transport or grant. */
export function createElnoxChatBridge(ipc: Pick<IpcRenderer, 'invoke' | 'on' | 'removeListener'>) {
  return {
    request: (method: string, params?: Record<string, unknown>) => ipc.invoke(chatChannels.request, method, params),
    onEvent: (callback: (event: GatewayEvent) => void) => {
      const listener = (_ipcEvent: IpcRendererEvent, event: GatewayEvent) => callback(event)

      ipc.on(chatChannels.event, listener)

      return () => ipc.removeListener(chatChannels.event, listener)
    },
    onClosed: (callback: () => void) => {
      const listener = () => callback()

      ipc.on(chatChannels.closed, listener)

      return () => ipc.removeListener(chatChannels.closed, listener)
    }
  }
}
