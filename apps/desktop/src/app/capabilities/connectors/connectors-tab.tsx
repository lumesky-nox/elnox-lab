import { useState } from 'react'

import { Button } from '@/components/ui/button'
import type { ElnoxGateway, ProfileScope } from '@/elnox'
import { useI18n } from '@/i18n'

import { useMcpServers } from '../mcp/use-mcp-servers'

import { AddServerDialog } from './add-dialog'
import { ConnectorsDirectory } from './connectors-directory'
import { joinLocalServers } from './data/join'
import { usePluginServers } from './data/queries'
import { cardKey, deriveCards, EMPTY_CONNECTORS_FILTER, localServerName } from './derive'
import { LocalConnectorDialog } from './local-dialog'
import { RemoveServerConfirm } from './local-slots'
import type { ConnectorCardModel } from './types'

export interface ConnectorsTabProps {
  gateway: ElnoxGateway | null
  profile: ProfileScope
  agentControls?: boolean
  /** The agent whose connectors these are, where the page can show more than one agent's. */
  ownerLabel?: string
  agentLayout?: boolean
  /** The portal shell's redesigned Connections page rather than the classic directory. */
  redesignLayout?: boolean
  /** The redesigned page entered a category See-All or an app's Tools page. */
  onSubviewChange?: (inSubview: boolean) => void
}

export function ConnectorsTab({ gateway, profile, agentControls = true, agentLayout = false, ownerLabel }: ConnectorsTabProps) {
  const { t } = useI18n()
  const pluginServers = usePluginServers(profile)
  const mcp = useMcpServers({ gateway, profile, pluginServers })
  const [filter, setFilter] = useState(EMPTY_CONNECTORS_FILTER)
  const [openKey, setOpenKey] = useState<null | string>(null)
  const [addOpen, setAddOpen] = useState(false)
  const [removeServer, setRemoveServer] = useState<null | ConnectorCardModel>(null)
  const local = joinLocalServers({ servers: mcp.servers, status: mcp.statuses,
    toolCounts: mcp.toolCounts, usage: mcp.usageByServer })
  const cards = deriveCards({ hosted: [], local: [...local, ...pluginServers] })
  const openCard = cards.find(card => cardKey(card) === openKey) ?? null
  const open = (card: ConnectorCardModel) => setOpenKey(cardKey(card))

  return (
    <div className={agentLayout ? 'agent-capability-list' : 'capabilities-page flex h-full min-h-0 flex-col gap-3 pt-5 pb-2'}>
      <ConnectorsDirectory
        addYourOwn={
          <Button disabled={mcp.profilePending} onClick={() => setAddOpen(true)} size="xs" variant="outline">
            {t.connectorsPage.add.action}
          </Button>
        }
        cards={cards}
        filter={filter}
        loading={mcp.configLoading && cards.length === 0}
        onFilterChange={setFilter}
        onOpen={open}
        onServerToggle={agentControls ? (card, next) => {
          if (!card.plugin) void mcp.setServerEnabled(localServerName(card), next)
        } : undefined}
        onVerb={card => {
          if (card.verb === 'authenticate') void mcp.authenticate(localServerName(card))
          else open(card)
        }}
        owner={ownerLabel ? t.skills.plugins.halfAgentIn(ownerLabel) : undefined}
        selectedKey={openKey}
      />
      {openCard && <LocalConnectorDialog agentControls={agentControls} card={openCard} controller={mcp}
        onClose={() => setOpenKey(null)} onRemoveServer={() => setRemoveServer(openCard)} profile={profile} />}
      <AddServerDialog controller={mcp} onOpenChange={setAddOpen} open={addOpen} profile={profile} />
      <RemoveServerConfirm card={removeServer} controller={mcp} onClose={() => setRemoveServer(null)}
        onRemoved={() => setOpenKey(null)} />
    </div>
  )
}
