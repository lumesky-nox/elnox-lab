import { readFileSync, writeSync } from 'node:fs'
import path from 'node:path'

import { app, BrowserWindow, type Session, session } from 'electron'

import { type ElnoxDesktopBuild, leaseElnoxDesktopState } from './elnox-startup'
import { startElnoxWindowBackend } from './elnox-window-backend'

function verifySandboxedRenderer(window: BrowserWindow, browserSession: Session): void {
  const pid = window.webContents.getOSProcessId()

  if (window.webContents.session !== browserSession || window.webContents.getTitle() !== 'elnox desktop'
      || !Number.isSafeInteger(pid) || pid <= 0 || pid === process.pid) {
    throw new Error('the owned native renderer did not initialize')
  }

  const kernel = readFileSync(`/proc/${pid}/status`, 'utf8')

  if (!/^NoNewPrivs:\s*1$/m.test(kernel) || !/^Seccomp:\s*2$/m.test(kernel)) {
    throw new Error('native renderer sandbox protections are missing')
  }
}

/** A controlled native checkpoint that enters no inherited main or renderer code. */
export async function probeElnoxNativeWindow(build: ElnoxDesktopBuild, withBackend = false): Promise<void> {
  let broker: ReturnType<typeof startElnoxWindowBackend> | undefined
  let quitRequested = false

  const watchdog = setTimeout(() => {
    writeSync(2, 'elnox native desktop refused: initialization timed out\n')
    app.exit(1)
  }, withBackend ? 85000 : 30000)

  let window: BrowserWindow | undefined

  async function stopBroker() {
    try {
      await broker?.stop()
    } finally {
      broker = undefined
    }
  }

  const beforeQuit = (event: Electron.Event) => {
    if (!broker) { return }
    event.preventDefault()

    if (quitRequested) { return }
    quitRequested = true
    void stopBroker().then(() => app.quit(), error => {
      writeSync(2, `elnox native desktop refused: ${error.message}\n`)
      app.exit(1)
    })
  }

  try {
    if (app.isReady() || ['no-sandbox', 'disable-setuid-sandbox', 'user-data-dir'].some(flag => app.commandLine.hasSwitch(flag))) {
      throw new Error('native desktop initialization requires pre-ready sandboxed startup')
    }

    const lease = leaseElnoxDesktopState(build)
    const { context, checkState } = lease
    const userData = context.desktop_user_data
    const partition = `elnox-${context.identity.installation_id}`
    app.setName('elnox desktop')
    app.setPath('userData', userData)
    app.setPath('sessionData', userData)

    if (!app.requestSingleInstanceLock()) {
      throw new Error('Electron refused the verified desktop singleton scope')
    }

    await app.whenReady()
    checkState()

    if (app.getPath('userData') !== userData || app.getPath('sessionData') !== userData) {
      throw new Error('Electron desktop storage paths differ from admission')
    }

    const browserSession = session.fromPartition(`persist:${partition}`)
    const storage = browserSession.getStoragePath()

    if (storage !== path.join(userData, 'Partitions', partition)) {
      throw new Error('Electron persistent partition differs from admission')
    }

    if (withBackend) {
      broker = startElnoxWindowBackend(lease)
      app.on('before-quit', beforeQuit)
      await broker.readStatus()
    }

    window = new BrowserWindow({
      show: false,
      webPreferences: { session: browserSession, sandbox: true, contextIsolation: true, nodeIntegration: false }
    })
    window.once('closed', () => { if (broker) { app.quit() } })
    await window.loadURL('data:text/html,<title>elnox desktop</title>')
    verifySandboxedRenderer(window, browserSession)

    checkState()
    const live = await broker?.readStatus()
    await stopBroker()
    writeSync(1, `${JSON.stringify({ profile: context.profile, user_data: userData, partition_storage: storage,
      installation_id: context.identity.installation_id, sandboxed: true, backend_instance_id: live?.instance })}\n`)
    window.destroy()
    app.quit()
  } catch (error) {
    if (quitRequested) { return }
    await stopBroker().catch(() => undefined)

    if (window && !window.isDestroyed()) { window.destroy() }
    writeSync(2, `elnox native desktop refused: ${error instanceof Error ? error.message : String(error)}\n`)
    app.exit(1)
  } finally {
    app.removeListener('before-quit', beforeQuit)
    clearTimeout(watchdog)
  }
}
