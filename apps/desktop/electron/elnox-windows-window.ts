import { createHash } from 'node:crypto'
import { closeSync, openSync, readFileSync, readSync, writeSync } from 'node:fs'
import path from 'node:path'
import { setTimeout as delay } from 'node:timers/promises'

import { app, BrowserWindow, ipcMain, session } from 'electron'

import type { DesktopContext } from './elnox-startup'

const MAX_HANDOFF = 64 * 1024
const SANDBOX_CHECK = 'elnox-windows-window:sandbox'
const TITLE = 'elnox desktop'

function readExact(fd: number, length: number) {
  const bytes = Buffer.alloc(length)
  let offset = 0

  while (offset < length) {
    const count = readSync(fd, bytes, offset, length - offset, null)

    if (count === 0) { throw new Error('Windows launcher pipe closed before its handoff') }
    offset += count
  }

  return bytes
}

function readHandoff() {
  const name = app.commandLine.getSwitchValue('elnox-native-handoff')

  if (!/^[0-9a-f]{32}$/.test(name)) { throw new Error('missing Windows launcher pipe') }

  const fd = openSync(`\\\\.\\pipe\\elnox-window-${name}`, 'r')

  try {
    const size = readExact(fd, 4).readUInt32LE()

    if (!size || size > MAX_HANDOFF) { throw new Error('invalid Windows desktop handoff size') }

    return JSON.parse(readExact(fd, size).toString('utf8'))
  } finally {
    closeSync(fd)
  }
}

function admittedWindowsState() {
  if (process.platform !== 'win32' || app.isReady()) { throw new Error('Windows desktop entry ran after Electron ready') }

  if (['no-sandbox', 'disable-setuid-sandbox', 'user-data-dir'].some(flag => app.commandLine.hasSwitch(flag))) {
    throw new Error('unexpected Chromium sandbox or storage switch')
  }

  const handoff = readHandoff()
  const context: DesktopContext = handoff.context
  const code = path.resolve(__dirname, '../../..')
  const prefix = path.dirname(code)
  const receipt = readFileSync(path.join(code, '.elnox-install.json'))
  const record = JSON.parse(receipt.toString('utf8'))

  if (handoff.parent_pid <= 1 || handoff.parent_pid !== process.ppid || handoff.child_pid !== process.pid
      || createHash('sha256').update(receipt).digest('hex') !== handoff.receipt_sha256
      || context.identity.product !== 'elnox' || context.identity.installation_id !== record.installation_id
      || !/^[a-f0-9]{32}$/.test(context.identity.installation_id)
      || context.identity.principal !== record.principal || !/^S-1-(?:\d+-)*\d+$/.test(record.principal)
      || context.profile !== 'fenko' || context.code_root !== code
      || context.desktop_user_data !== path.join(prefix, 'desktop-state')
      || context.runtime_root !== path.join(prefix, 'runtime')
      || context.profile_home !== path.join(prefix, 'elnox', 'profiles', 'fenko')) {
    throw new Error('Windows desktop handoff differs from its enrolled installation')
  }

  return { context, hold: handoff.hold === true }
}

async function probeWindow() {
  const { context, hold } = admittedWindowsState()
  const userData = context.desktop_user_data
  const partition = `elnox-${context.identity.installation_id}`
  app.setName(TITLE)
  app.setAppUserModelId('elnox.desktop')
  app.setPath('userData', userData)
  app.setPath('sessionData', userData)

  if (!app.requestSingleInstanceLock()) { throw new Error('Electron refused its owned Windows singleton') }

  await app.whenReady()
  const browserSession = session.fromPartition(`persist:${partition}`)
  const storage = browserSession.getStoragePath()

  if (app.getPath('userData') !== userData || app.getPath('sessionData') !== userData
      || storage !== path.join(userData, 'Partitions', partition)) {
    throw new Error('Electron Windows storage differs from admission')
  }

  const window = new BrowserWindow({
    show: false,
    webPreferences: {
      session: browserSession, preload: path.join(__dirname, 'probe-preload.cjs'),
      sandbox: true, contextIsolation: true, nodeIntegration: false, devTools: false
    }
  })

  const checked = new Promise<void>((resolve, reject) => {
    ipcMain.once(SANDBOX_CHECK, (event, sandboxed: unknown) => {
      if (event.sender === window.webContents && event.senderFrame === window.webContents.mainFrame && sandboxed === true) {
        resolve()
      } else {
        reject(new Error('Windows renderer did not attest the Chromium sandbox'))
      }
    })
  })

  await Promise.all([checked, window.loadURL(`data:text/html,<title>${TITLE}</title><h1>${TITLE}</h1>`)])

  if (window.webContents.getTitle() !== TITLE || window.webContents.getOSProcessId() <= 0
      || window.webContents.getOSProcessId() === process.pid) {
    throw new Error('Windows renderer failed to load the local probe')
  }

  window.show()
  writeSync(1, `${JSON.stringify({ profile: context.profile, user_data: userData, partition_storage: storage,
    sandboxed: true, installation_id: context.identity.installation_id, pid: process.pid })}\n`)

  if (hold) { await delay(12000) }
  window.destroy()
  app.quit()
}

const watchdog = setTimeout(() => app.exit(1), 30000)
void probeWindow().catch(error => {
  writeSync(2, `elnox Windows desktop refused: ${error.message}\n`)
  app.exit(1)
}).finally(() => clearTimeout(watchdog))
