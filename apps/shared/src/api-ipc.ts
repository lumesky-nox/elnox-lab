/** Main wraps REST success and expected 404s so a normal miss does not log an Electron stack. */
export type ApiIpcResult<T> = { elnoxIpc: 'ok'; value: T } | { elnoxIpc: 'not-found'; message: string }

export function unwrapApiIpc<T>(result: ApiIpcResult<T>): T {
  if (result.elnoxIpc === 'not-found') {
    throw new Error(result.message)
  }
  return result.value
}
