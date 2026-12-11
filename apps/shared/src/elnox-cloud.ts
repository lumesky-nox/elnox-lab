/**
 * Hermes Cloud agents: their public host is `<label>.agents.nousresearch.com`
 * (staging `<label>.agents.staging-nousresearch.com`), the URL the portal gives
 * each agent. Cloud updates an agent by replacing its image, so nothing may run
 * `elnox update` against one.
 */

const ELNOX_CLOUD_HOST_SUFFIXES = ['.agents.nousresearch.com', '.agents.staging-nousresearch.com']

/** Why an update target is skipped: the platform updates it. */
export const ELNOX_CLOUD_MANAGED = 'cloud-managed'

export function isElnoxCloudUrl(url: null | string | undefined): boolean {
  if (!url) {
    return false
  }

  try {
    const host = new URL(url).hostname.toLowerCase().replace(/\.+$/, '')

    return ELNOX_CLOUD_HOST_SUFFIXES.some(suffix => host.endsWith(suffix))
  } catch {
    return false
  }
}

/** Kept for refusal only: never convert one of these saved rows into a generic remote dial. */
export const LEGACY_CLOUD_CONNECTION_ERROR = 'Hermes Cloud connections are no longer supported.'

export function isLegacyCloudConnection(row: {
  kind?: string
  mode?: string
  url?: null | string
  cloudAccountId?: string
  cloudMachineId?: string
}): boolean {
  return row.kind === 'cloud' || row.mode === 'cloud' ||
    Boolean(row.cloudAccountId && row.cloudMachineId) || isElnoxCloudUrl(row.url)
}
