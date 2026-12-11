import { useQuery } from '@tanstack/react-query'
import { useEffect } from 'react'

import { GATEWAY_NOT_CONNECTED_MESSAGE } from '@/api/client'
import type { ProfileScope } from '@/elnox'
import { queryClient } from '@/lib/query-client'
import { $gatewayState } from '@/store/session'

import type { LocalServerInput } from '../types'
import { pluginServerRows } from './join'
import { CONNECTOR_GC_TIME, PLUGIN_SERVERS_STALE_TIME, pluginServersQueryKey } from './keys'
import { listMcpServers, mcpServerStatus } from './rpc'

const NO_PLUGIN_SERVERS: LocalServerInput[] = []

export function usePluginServers(scope: ProfileScope, enabled = true): LocalServerInput[] {
  const plugins = useQuery({
    enabled,
    gcTime: CONNECTOR_GC_TIME,
    queryFn: async () => {
      const [list, runtime] = await Promise.all([listMcpServers(scope), mcpServerStatus(scope)])

      return pluginServerRows({ runtime: runtime.servers, servers: list.servers })
    },
    queryKey: pluginServersQueryKey(scope),
    retry: (count, error) =>
      count < 3 && error instanceof Error && error.message.includes(GATEWAY_NOT_CONNECTED_MESSAGE),
    retryDelay: 800,
    staleTime: PLUGIN_SERVERS_STALE_TIME
  })

  useEffect(() => {
    if (!enabled) {
      return
    }

    const queryKey = pluginServersQueryKey(scope)

    return $gatewayState.listen((next, prev) => {
      if (prev !== 'open' && next === 'open' && queryClient.getQueryState(queryKey)?.status === 'error') {
        void queryClient.invalidateQueries({ queryKey })
      }
    })
  }, [enabled, scope])

  return plugins.data ?? NO_PLUGIN_SERVERS
}
