import { once } from 'node:events'
import { readFileSync, writeSync } from 'node:fs'
import path from 'node:path'

import { app, BrowserWindow, type Session, session } from 'electron'

import type { NativeChatMode } from './elnox-native-chat'
import { type ElnoxDesktopBuild, leaseElnoxDesktopState } from './elnox-startup'
import { startElnoxWindowBackend } from './elnox-window-backend'

function verifySandboxedRenderer(window: BrowserWindow, browserSession: Session, title: string): void {
  const pid = window.webContents.getOSProcessId()

  if (window.webContents.session !== browserSession || window.webContents.getTitle() !== title
      || !Number.isSafeInteger(pid) || pid <= 0 || pid === process.pid) {
    throw new Error('the owned native renderer did not initialize')
  }

  const kernel = readFileSync(`/proc/${pid}/status`, 'utf8')

  if (!/^NoNewPrivs:\s*1$/m.test(kernel) || !/^Seccomp:\s*2$/m.test(kernel)) {
    throw new Error('native renderer sandbox protections are missing')
  }
}

async function prepareWindow(browserSession: Session, mode?: NativeChatMode) {
  const chat = mode ? await import('./elnox-native-chat') : undefined
  const assets = chat?.ownedChatAssets(import.meta.dirname)

  const window = new BrowserWindow({
    show: false,
    webPreferences: { session: browserSession, sandbox: true, contextIsolation: true, nodeIntegration: false,
      ...(assets && { preload: assets.preload, devTools: false, spellcheck: false }) }
  })

  if (chat && assets) { chat.restrictChatWindow(window, browserSession, assets.root) }

  let closeChat: (() => Promise<void>) | undefined

  async function load() {
    await window.loadURL(assets?.url ?? 'data:text/html,<title>elnox desktop</title>')
    verifySandboxedRenderer(window, browserSession, assets ? 'elnox' : 'elnox desktop')
  }

  async function showChat(broker: ReturnType<typeof startElnoxWindowBackend>, watchdog: NodeJS.Timeout) {
    if (!chat || !assets || !mode) { return }

    const { ipcMain } = await import('electron')
    const { bindElnoxOwnedChat } = await import('./elnox-owned-chat')
    const binding = await bindElnoxOwnedChat(ipcMain, window.webContents, assets.url, broker)

    closeChat = binding.closeGracefully
    window.show()

    if (mode === 'open') {
      clearTimeout(watchdog)
      await once(window, 'closed')
    } else {
      await chat.captureChatProbe(window, import.meta.dirname, mode)
    }
  }

  return { window, load, showChat, closeChat: () => closeChat?.() }
}

/** Admit the owned Electron window without executing the inherited main process. */
export async function probeElnoxNativeWindow(build: ElnoxDesktopBuild, withBackend = false, chatMode?: NativeChatMode): Promise<void> {
  let broker: ReturnType<typeof startElnoxWindowBackend> | undefined
  let quitRequested = false

  const watchdog = setTimeout(() => {
    writeSync(2, 'elnox native desktop refused: initialization timed out\n')
    app.exit(1)
  }, withBackend ? 85000 : 30000)

  let window: BrowserWindow | undefined
  let closeChat: (() => Promise<void> | undefined) | undefined

  async function stopBroker() {
    try {
      try {
        await closeChat?.()
      } finally {
        await broker?.stop()
      }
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
    const conflictingSwitches = ['no-sandbox', 'disable-setuid-sandbox', 'user-data-dir', 'disable-web-security',
      'remote-debugging-port', 'remote-debugging-pipe']

    if (app.isReady() || conflictingSwitches.some(flag => app.commandLine.hasSwitch(flag))) {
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

    const prepared = await prepareWindow(browserSession, chatMode)

    window = prepared.window
    closeChat = prepared.closeChat

    if (chatMode === 'open') {
      window.on('close', event => {
        if (quitRequested || !broker) { return }

        event.preventDefault()
        app.quit()
      })
    }

    await prepared.load()

    checkState()
    const live = await broker?.readStatus()

    if (broker) { await prepared.showChat(broker, watchdog) }
    await stopBroker()
    writeSync(1, `${JSON.stringify({ profile: context.profile, user_data: userData, partition_storage: storage,
      installation_id: context.identity.installation_id, sandboxed: true, backend_instance_id: live?.instance,
      ozone_platform: app.commandLine.getSwitchValue?.('ozone-platform') || null, chat: chatMode })}\n`)

    if (!window.isDestroyed()) { window.destroy() }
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
