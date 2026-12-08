import { vi } from 'vitest'

import type { ElnoxApiRequest } from '@/global'

/** Install a fake `window.elnoxDesktop.api`, the preload bridge every REST helper sends through. */
export function installRestBridge(answer: (request: ElnoxApiRequest) => object) {
  const api = vi.fn(async (request: ElnoxApiRequest) => answer(request))

  Object.defineProperty(window, 'elnoxDesktop', { configurable: true, value: { api }, writable: true })

  return api
}
