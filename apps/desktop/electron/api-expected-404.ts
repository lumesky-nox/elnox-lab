import type { ApiIpcResult } from '../../shared/src/api-ipc'

export class ExpectedApiNotFound extends Error {
  readonly expectedApiNotFound = true
}

export function isExpectedApiNotFound(error: unknown): error is ExpectedApiNotFound {
  return error instanceof ExpectedApiNotFound
}

export function withExpectedApiNotFound<A extends unknown[], R>(
  handler: (...args: A) => Promise<R>
): (...args: A) => Promise<ApiIpcResult<R>> {
  return async (...args) => {
    try {
      return { elnoxIpc: 'ok', value: await handler(...args) }
    } catch (error) {
      if (isExpectedApiNotFound(error)) {
        return { elnoxIpc: 'not-found', message: error.message }
      }
      throw error
    }
  }
}
