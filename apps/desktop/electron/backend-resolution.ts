import { resolveSourceInstallationBackend, type SourceBackend } from './source-backend'
import { discoverUserLauncherInstall, type UserLauncherDiscovery } from './updater-process'

export type InstalledRuntimeGate = ReturnType<typeof createInstalledRuntimeGate>

interface PublishedLauncherRungOptions {
  activeRoot: string
  elnoxHome: string
  isWindows: boolean
  log: (message: string) => void
}

/**
 * A source install outside ACTIVE_ELNOX_ROOT (install.sh --dir, a setup-elnox.sh
 * clone), found through the launcher it published at a fixed user-bin location: a
 * Finder/Dock launch inherits a PATH without ~/.local/bin. The reported root is
 * resolved and probed like any installed runtime; a probe that times out anywhere
 * on this rung is refused (Retry), never returned as "no install" (#79087).
 */
export async function resolvePublishedLauncherInstall(
  gate: InstalledRuntimeGate,
  backendArgs: string[],
  { activeRoot, elnoxHome, isWindows, log }: PublishedLauncherRungOptions
): Promise<SourceBackend | null> {
  const discovery: UserLauncherDiscovery = discoverUserLauncherInstall(isWindows, elnoxHome)
  const userInstall: UserLauncherDiscovery['found'] = discovery.found

  if (!userInstall) {
    gate.refuseUnconfirmed(discovery.timedOut)
    log(`[bootstrap] no usable Elnox install at ${activeRoot} and no published user-bin launcher`)

    return null
  }

  const userBackend: SourceBackend | null = await gate.resolve(userInstall.root, () =>
    resolveSourceInstallationBackend(userInstall.root, backendArgs, { elnoxHome, onProbeTimeout: 'accept', log })
  )

  log(
    userBackend
      ? `[boot] Using Elnox install at ${userInstall.root} (published launcher ${userInstall.launcher})`
      : `[bootstrap] Elnox install at ${userInstall.root} (from ${userInstall.launcher}) is not usable`
  )

  return userBackend
}

/**
 * ELNOX_DESKTOP_IGNORE_EXISTING=1 (`elnox desktop --ignore-existing`) keeps
 * Desktop off installed runtimes (ACTIVE_ELNOX_ROOT, or the install a
 * published user-bin launcher reports). Backend resolution
 * then falls through to bootstrap-needed, which shows the first-run choice
 * (connect a remote, or install) instead of starting a local serve.
 *
 * The bundled payload, ELNOX_DESKTOP_ELNOX_ROOT, an unpackaged checkout and
 * ELNOX_DESKTOP_ELNOX resolve before this rung and are not affected.
 *
 * A runtime this launch installed is always used. Skipping it would send the
 * post-install re-resolve (and every later resolve) back to the installer.
 */
export function createInstalledRuntimeGate(env: NodeJS.ProcessEnv, log: (message: string) => void) {
  let installedThisLaunch = false
  const skipsInstalled = () => env.ELNOX_DESKTOP_IGNORE_EXISTING === '1' && !installedThisLaunch

  return {
    /** The ACTIVE_ELNOX_ROOT rung: probe the installed runtime unless the flag skips it. */
    async resolve<T>(root: string, probe: () => Promise<T | null>): Promise<T | null> {
      if (skipsInstalled()) {
        log(`[bootstrap] ELNOX_DESKTOP_IGNORE_EXISTING=1; skipping the installed runtime at ${root}`)

        return null
      }

      return probe()
    },

    /**
     * A published launcher that exists but did not report its install in time is
     * unknown, not absent: refuse to fall through to the first-run install card
     * (#79087). The flag still asks for that card on purpose.
     */
    refuseUnconfirmed(launcher: string | null): void {
      if (launcher && !skipsInstalled()) {
        throw new Error(`Elnox at ${launcher} did not answer in time. Retry the gateway connection.`)
      }
    },

    /** Re-resolve after a successful bootstrap; the new runtime is exempt from the flag. */
    afterInstall<T>(resolveBackend: () => Promise<T>): Promise<T> {
      installedThisLaunch = true

      return resolveBackend()
    }
  }
}
