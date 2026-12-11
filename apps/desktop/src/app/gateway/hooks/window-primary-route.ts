import { LOCAL_CONNECTION_ID } from '@elnox/shared'

import type { DesktopConnectionsRegistry } from '@/global'
import type { PrimaryGatewayRoute } from '@/store/gateway-primary-route'
import { windowProfileOverride } from '@/store/windows'

/** The saved row this window's primary is: its live route, else the machine the window was opened
 *  onto (a pop-out's own, before its first dial answers), else the app's primary. A pop-out never
 *  takes the app's primary for its own: that is another window's machine. */
export function windowPrimaryRowId(
  registry: DesktopConnectionsRegistry | null,
  route: PrimaryGatewayRoute
): null | string {
  return route.connectionId ?? openedOnMachine() ?? registry?.primary ?? null
}

/** The remote machine a window the user opened onto it (a session pop-out pinned to that machine)
 *  boots on, by its saved row id. The registry may not be published yet at startup. */
export function openedOnMachine(): null | string {
  const connectionId = windowProfileOverride() ? new URLSearchParams(window.location.search).get('connectionId') : null

  return connectionId && connectionId !== LOCAL_CONNECTION_ID ? connectionId : null
}

