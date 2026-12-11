import { readStatusCode } from './api-transport'
import type { NativeAccessTokenCoordinatorDeps } from './native-access-token'
import type { NativeTokenSet } from './native-oauth'

interface DesktopNativeTokenDeps {
  loadTokens: (baseUrl: string) => NativeTokenSet | null
  storeTokens: (baseUrl: string, tokens: NativeTokenSet) => void
  clearTokens: (baseUrl: string) => void
  normalizeBaseUrl: (baseUrl: string) => string
  nowSeconds?: () => number
  tokenNeedsRefresh: (tokens: NativeTokenSet, nowSeconds: number) => boolean
  refreshGatewayTokens: (baseUrl: string, tokens: NativeTokenSet) => Promise<NativeTokenSet>
}

export function isNativeRefreshAuthRejection(error: unknown): boolean {
  return readStatusCode(error) === 401
}

export function createNativeTokenCoordinatorDeps(deps: DesktopNativeTokenDeps): NativeAccessTokenCoordinatorDeps {
  return {
    loadTokens: deps.loadTokens,
    storeTokens: deps.storeTokens,
    clearTokens: deps.clearTokens,
    normalizeBaseUrl: deps.normalizeBaseUrl,
    nowSeconds: deps.nowSeconds,
    tokenNeedsRefresh: deps.tokenNeedsRefresh,
    isRefreshAuthRejection: isNativeRefreshAuthRejection,
    canRefresh: tokens => Boolean(tokens.refreshToken),
    refreshTokens: deps.refreshGatewayTokens
  }
}
