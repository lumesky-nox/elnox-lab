import { elnoxApi, profileScoped } from './client'

// The backend owns Webapp listener state and the native owner can stop or restart it.

export type WebAccessMode = 'lan' | 'public'

export interface WebAccessStatus {
  /** `webapp.enabled` in the serving gateway's config: what it serves from its next start. */
  enabled: boolean
  /** What the gateway serves now; `stopped` when none answers. */
  /** `multi_account_sign_in`: while serving behind the sign-in gate, the sign-in providers that can
   *  admit more than one account (each acts as the owner); absent when none can, or from an older gateway. */
  gateway: {
    multi_account_sign_in?: string[]
    reason: null | string
    state: 'off' | 'serving' | 'starting' | 'stopped' | 'unavailable'
    url: null | string
  }
  lan_address: null | string
  /** Who the configured web app serves; `local` is a loopback bind, reachable from this computer only. */
  mode: 'local' | null | WebAccessMode
  port: number
  public_url: string
  /** The newest restart of this gateway exited without replacing it; `pid` is the `restart_pid` that
   *  restart answered, `reason` the last line it wrote (or its exit code). */
  restart_failure?: null | { exit_code: number; pid: number; reason: string }
}

/** Stop saves the config; a refused restart keeps the config.
 *  `restart_busy`: a running chat refused it. `restart_error` is the CLI's text, for logs only. */
export interface WebAccessChange extends WebAccessStatus {
  restart_busy?: boolean
  restart_error?: string
  restart_pid?: number
  restart_started: boolean
}

export function getWebAccessStatus(): Promise<WebAccessStatus> {
  return elnoxApi<WebAccessStatus>({ ...profileScoped(), path: '/api/webapp-access/status' })
}

export function stopWebAccess(): Promise<WebAccessChange> {
  return elnoxApi<WebAccessChange>({ ...profileScoped(), method: 'POST', path: '/api/webapp-access/stop' })
}

/** Restart the gateway onto the saved config, and nothing else. */
export function restartWebAccess(): Promise<WebAccessChange> {
  return elnoxApi<WebAccessChange>({ ...profileScoped(), method: 'POST', path: '/api/webapp-access/restart' })
}
