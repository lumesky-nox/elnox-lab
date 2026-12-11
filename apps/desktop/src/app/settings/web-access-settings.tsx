import { useStore } from '@nanostores/react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { type ReactElement, type ReactNode, useEffect, useState } from 'react'

import { $apiRequestScope } from '@/api/client'
import { Button } from '@/components/ui/button'
import {
  getWebAccessStatus,
  restartWebAccess,
  stopWebAccess,
  type WebAccessChange,
  type WebAccessStatus
} from '@/elnox'
import { useI18n } from '@/i18n'
import type { WebAccessTranslations } from '@/i18n/types_gateway_host'
import { ExternalLink } from '@/lib/external-link'
import { hostHas } from '@/lib/host-capabilities'
import { AlertTriangle, Globe, Loader2, Network } from '@/lib/icons'
import { notify, notifyError } from '@/store/notifications'
import { $connection } from '@/store/session'
import { usePortalShell } from '@/store/shell-variant'

import { ListRow, Pill, SectionHeading, SettingsContent, SettingsSection, SettingsSkeleton } from './primitives'
import { SettingsCard, SettingsGroup, SettingsOverview, SettingsPageDescription } from './settings-card'

const RESTART_POLL_MS = 1500
const RESTART_TIMEOUT_MS = 90_000
// `elnox config set webapp.*` and a gateway restarted elsewhere change the status behind the pane's
// back: re-read it when the window regains focus or comes back into view, and on a slow poll while
// it is visible (react-query pauses the interval in the background).
const STATUS_POLL_MS = 10_000
// Elnox has one owner: why a sign-in that admits several accounts warrants a warning, and what to do instead.
const ONE_OWNER_DOCS_URL = 'https://github.com/lumesky-nox/elnox-docs/blob/main/docs/webapp-auth.md#one-owner-per-elnox'

/**
 * The config says what the gateway serves from its next start; the gateway says what it serves now.
 * `pendingOn`/`pendingOff`: they disagree until the gateway restarts (a refused restart, or one in flight).
 */
type Phase = 'off' | 'pendingOff' | 'pendingOn' | 'serving' | 'unavailable'

type Busy = 'restart' | 'stop' | null

/** The gateway serves the configured web app: it applied this config, not an earlier one's port. */
function servesConfig(status: WebAccessStatus): boolean {
  const { state, url } = status.gateway

  if (!status.enabled || state !== 'serving' || url === null) {
    return false
  }

  try {
    return new URL(url).port === String(status.port)
  } catch {
    // An address the pane cannot read is not one it can confirm.
    return false
  }
}

function phaseOf(status: WebAccessStatus): Phase {
  if (!status.enabled) {
    return status.gateway.state === 'serving' ? 'pendingOff' : 'off'
  }

  if (servesConfig(status)) {
    return 'serving'
  }

  return status.gateway.state === 'unavailable' ? 'unavailable' : 'pendingOn'
}

/** The gateway applied the saved config: it serves the web app the config turns on (or says why it
 *  can't), or serves none when the config turns it off. */
function appliesConfig(status: WebAccessStatus): boolean {
  const phase = phaseOf(status)

  return phase !== 'pendingOn' && phase !== 'pendingOff'
}

/** The restart the pane waits on exited without replacing the gateway; `reason` is its last line. */
class RestartFailed extends Error {
  constructor(readonly reason: string) {
    super(reason)
  }
}

/** Poll until the restarted gateway applies the saved config:
 *  until the old gateway exits it still answers with what it served before. A restart (`restartPid`)
 *  that exits first leaves the old gateway serving, so the wait ends there with its reason. */
async function waitForRestart(restartPid?: number): Promise<WebAccessStatus> {
  for (const deadline = Date.now() + RESTART_TIMEOUT_MS; Date.now() < deadline; ) {
    await new Promise(resolve => setTimeout(resolve, RESTART_POLL_MS))
    // The backend answering this may be the gateway being restarted.
    const status = await getWebAccessStatus().catch(() => null)

    // Before the config check: a Stop of a web app the gateway could not serve reads as applied
    // while the restart the user asked for failed.
    if (restartPid !== undefined && status?.restart_failure?.pid === restartPid) {
      throw new RestartFailed(status.restart_failure.reason)
    }

    if (status && appliesConfig(status)) {
      return status
    }
  }

  throw new Error('timeout')
}

/** Web access serves THIS machine: the native app on its local connection only. */
export function useWebAccessAvailable(): boolean {
  const connection = useStore($connection)

  return hostHas('webAccessHost') && connection?.mode !== 'remote'
}

export function WebAccessSettings(): ReactElement | null {
  const { t } = useI18n()
  const w = t.settings.gateway.webAccess
  const key = ['web-access', JSON.stringify(useStore($apiRequestScope))]
  // A `?tab=web-access` link can reach this pane where the nav hides it: there it neither asks the
  // backend nor shows anything.
  const available = useWebAccessAvailable()

  const { data: status, error, refetch } = useQuery({
    enabled: available,
    queryFn: getWebAccessStatus,
    queryKey: key,
    refetchInterval: STATUS_POLL_MS,
    refetchOnWindowFocus: true,
    retry: false,
    // Reopening the pane reads at once instead of showing the shared client's cached answer.
    staleTime: 0
  })

  // react-query's own focus refetch follows `visibilitychange` only, which a native window losing
  // focus to the terminal (where the config was edited) never fires.
  useEffect(() => {
    if (!available) {
      return
    }

    const onFocus = () => void refetch()
    window.addEventListener('focus', onFocus)

    return () => window.removeEventListener('focus', onFocus)
  }, [available, refetch])

  if (!available) {
    return null
  }

  if (!status) {
    return error ? <SettingsContent>{w.failed}</SettingsContent> : <SettingsSkeleton sections={[{ rows: 2 }]} />
  }

  return <WebAccessForm queryKey={key} status={status} w={w} />
}

type FormProps = { queryKey: readonly unknown[]; status: WebAccessStatus; w: WebAccessTranslations }

/** The address the pane shows for the configured web app. */
function addressOf(status: WebAccessStatus, lanUrl: null | string): string {
  if (status.mode === 'public') {
    return status.public_url
  }

  if (status.mode === 'local') {
    return status.gateway.url ?? `http://127.0.0.1:${status.port}`
  }

  return lanUrl ?? ''
}

/** A restart that exited says why; otherwise the wait timed out. */
function restartError(err: unknown, change: WebAccessChange, w: WebAccessTranslations): Error {
  if (err instanceof RestartFailed) {
    return new Error(w.restartFailedBecause(err.reason))
  }

  return new Error(change.enabled ? w.startTimedOut : w.stopTimedOut)
}

/** A change saved but not applied yet is not a failure: the pane shows it waiting for the restart,
 *  and the notice says why, without the CLI's refusal text. */
function notifyRestartHeld(result: WebAccessChange, w: WebAccessTranslations): void {
  notify({ kind: 'warning', message: result.restart_busy ? w.restartBusy : w.restartFailed, title: w.restartNeeded })
}

function WebAccessForm({ queryKey, status, w }: FormProps): ReactElement {
  const queryClient = useQueryClient()
  const [busy, setBusy] = useState<Busy>(null)

  const phase = phaseOf(status)
  const lanUrl = status.lan_address ? `http://${status.lan_address}:${status.port}` : null
  const url = addressOf(status, lanUrl)

  const apply = (next: WebAccessStatus): void => {
    queryClient.setQueryData(queryKey, next)
  }

  // Saved either way; a refused restart (a chat is running) applies when the gateway next restarts.
  const run = async (kind: NonNullable<Busy>, change: () => Promise<WebAccessChange>) => {
    setBusy(kind)

    try {
      const result = await change()
      apply(result)

      if (!result.restart_started) {
        notifyRestartHeld(result, w)

        return
      }

      apply(await waitForRestart(result.restart_pid).catch(err => Promise.reject(restartError(err, result, w))))
    } catch (err) {
      notifyError(err, w.failed)
    } finally {
      setBusy(null)
      void queryClient.invalidateQueries({ queryKey })
    }
  }

  const stop = () => void run('stop', stopWebAccess)
  // A saved change the gateway has not applied yet: restart it, and nothing else.
  const restart = () => void run('restart', restartWebAccess)

  const statusPill = <Pill tone={phase === 'serving' ? 'success' : 'muted'}>{pillLabel(phase, busy, w)}</Pill>

  const rows = (
    <>
      <ListRow
        action={
          phase === 'off' ? undefined : (
            <Button disabled={busy !== null} onClick={phase.startsWith('pending') ? restart : stop} size="sm" variant="outline">
              {busy && <Loader2 className="animate-spin" />}
              {phase.startsWith('pending') ? w.restartGateway : w.stop}
            </Button>
          )
        }
        description={describe(phase, status, w)}
        title={phase === 'serving' ? <ExternalLink href={url} native showExternalIcon>{url}</ExternalLink> : url || w.title}
      />
      <MultiAccountNotice status={status} w={w} />
    </>
  )

  return (
    <SettingsContent>
      <WebAccessSectionFrame intro={w.intro} statusPill={statusPill} title={w.title}>
        {rows}
      </WebAccessSectionFrame>
    </SettingsContent>
  )
}

function WebAccessSectionFrame({
  children,
  intro,
  statusPill,
  title
}: {
  children: ReactNode
  intro: string
  statusPill: ReactNode
  title: string
}) {
  const redesign = usePortalShell()

  if (redesign) {
    return (
      <>
        <SettingsPageDescription>{intro}</SettingsPageDescription>
        <SettingsOverview>
          <SettingsGroup meta={statusPill} title={title}>
            <SettingsCard>{children}</SettingsCard>
          </SettingsGroup>
        </SettingsOverview>
      </>
    )
  }

  return (
    <>
      <SectionHeading icon={Network} page title={title} />
      <p className="mb-4 text-[length:var(--conversation-caption-font-size)] text-(--ui-text-tertiary)">{intro}</p>
      <SettingsSection aside={statusPill} icon={Globe} title={title}>
        {children}
      </SettingsSection>
    </>
  )
}

type MultiAccountProps = { status: WebAccessStatus; w: WebAccessTranslations }

/** The served sign-in can let in more than one account, and every one of them acts as the owner. It
 *  follows what the gateway serves now, so a saved Stop a running chat held off keeps the warning. */
function MultiAccountNotice({ status, w }: MultiAccountProps): ReactElement | null {
  const providers = status.gateway.multi_account_sign_in ?? []

  if (status.gateway.state !== 'serving' || providers.length === 0) {
    return null
  }

  return (
    <ListRow
      description={
        <>
          {w.multiAccount(providers.join(', '))}{' '}
          <ExternalLink href={ONE_OWNER_DOCS_URL} showExternalIcon>
            {w.multiAccountDocs}
          </ExternalLink>
        </>
      }
      title={
        <Pill tone="warn">
          <AlertTriangle />
          {w.multiAccountDocs}
        </Pill>
      }
    />
  )
}

function pillLabel(phase: Phase, busy: Busy, w: WebAccessTranslations): string {
  const labels: Record<Phase, string> = {
    off: w.stopped,
    pendingOff: w.restartNeeded,
    pendingOn: w.restartNeeded,
    serving: w.running,
    unavailable: w.unavailable
  }

  if (busy === 'restart' && phase === 'pendingOn') {
    return w.starting
  }

  return busy === 'stop' || (busy === 'restart' && phase === 'pendingOff') ? w.stopping : labels[phase]
}

function describe(phase: Phase, status: WebAccessStatus, w: WebAccessTranslations): ReactNode {
  const descriptions: Record<Phase, ReactNode> = {
    off: w.notRunningDetail,
    pendingOff: w.pendingOff,
    pendingOn: w.pendingOn,
    serving: status.mode === 'public' ? w.runningPublic : status.mode === 'local' ? w.runningLocal : (
      <>{w.runningLan} <span className="block">{w.lanUnencrypted}</span></>
    ),
    unavailable: w.unavailableDetail(status.gateway.reason ?? '')
  }

  return descriptions[phase]
}
