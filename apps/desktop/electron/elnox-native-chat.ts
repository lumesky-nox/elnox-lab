import { lstatSync, realpathSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

import { type BrowserWindow, type Session } from 'electron'

export type NativeChatMode = 'open' | 'first' | 'resume'

function isOwnedPath(file: string, directory: boolean): boolean {
  const info = lstatSync(file)

  return (directory ? info.isDirectory() : info.isFile() && info.nlink === 1)
    && info.uid === process.getuid?.() && (info.mode & 0o022) === 0 && realpathSync(file) === file
}

export function ownedChatAssets(bundle: string) {
  const root = path.join(bundle, 'renderer')
  const index = path.join(root, 'index.html')
  const preload = path.join(bundle, 'electron-elnox-chat-preload.cjs')

  if (!isOwnedPath(bundle, true) || !isOwnedPath(root, true) || !isOwnedPath(index, false) || !isOwnedPath(preload, false)) {
    throw new Error('the owned chat renderer or preload is missing or unprotected')
  }

  return { root, preload, url: pathToFileURL(index).href }
}

export function restrictChatWindow(window: BrowserWindow, browserSession: Session, root: string) {
  function allowsResource(url: string): boolean {
    try {
      const resource = new URL(url)

      if (resource.protocol === 'data:' || resource.protocol === 'blob:') { return true }

      if (resource.protocol !== 'file:' || resource.host) { return false }

      const file = fileURLToPath(resource)

      return file.startsWith(root + path.sep) && isOwnedPath(file, false)
    } catch {
      return false
    }
  }

  browserSession.webRequest.onBeforeRequest(({ url }, callback) => callback({ cancel: !allowsResource(url) }))
  browserSession.setPermissionRequestHandler((_contents, _permission, callback) => callback(false))
  browserSession.setPermissionCheckHandler(() => false)
  browserSession.on('will-download', event => event.preventDefault())
  window.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  window.webContents.on('will-frame-navigate', event => event.preventDefault())
  window.webContents.on('will-redirect', event => event.preventDefault())
  window.webContents.on('will-attach-webview', event => event.preventDefault())
}

// The probe uses the same visible window and clicks its public React controls.
// Its fixed data never supplies a script, IPC method, credential or endpoint.
async function verifyFenkoConversation(scene: 'first' | 'resume') {
  const exposed = Object.keys(Reflect.get(window, 'elnoxChat') ?? {}).sort().join(',')

  if (exposed !== 'onClosed,onEvent,request' || Reflect.get(window, 'hermesDesktop') !== undefined || window.open('about:blank') !== null) {
    throw new Error('the native chat document has unexpected renderer capabilities')
  }

  async function waitFor<T>(read: () => T | undefined, label: string): Promise<T> {
    const deadline = Date.now() + 20000

    do {
      const value = read()

      if (value) { return value }
      await new Promise(resolve => setTimeout(resolve, 40))
    } while (Date.now() < deadline)

    throw new Error(`native Fenko chat did not reach ${label}`)
  }

  const button = (text: string) => Array.from(document.querySelectorAll('button')).find(node =>
    !node.disabled && node.textContent?.trim() === text)

  const transcript = () => document.querySelector('[data-slot="thread"]')?.textContent ?? ''
  const firstQuestion = 'Fenko native desktop question'
  const firstReply = 'Fenko streamed the first native desktop answer.'
  const question = scene === 'first' ? firstQuestion : 'Fenko native desktop follow-up'
  const reply = scene === 'first' ? firstReply : 'Fenko remembered the native desktop conversation.'

  await waitFor(() => document.querySelector('h1')?.textContent === 'Fenko' || undefined, 'Fenko heading')

  if (scene === 'first') {
    (await waitFor(() => button('New conversation'), 'new conversation control')).click()
  } else {
    const history = await waitFor(() => document.querySelector<HTMLButtonElement>('nav[aria-label="Conversation history"] button:not([disabled])') ?? undefined,
      'retained conversation')

    history.click()
    await waitFor(() => transcript().includes(firstQuestion) && transcript().includes(firstReply) || undefined, 'retained transcript')
  }

  const input = await waitFor(() => document.querySelector<HTMLTextAreaElement>('textarea[aria-label="Message Fenko"]:not([disabled])') ?? undefined,
    'enabled message input')

  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')?.set?.call(input, question)
  input.dispatchEvent(new Event('input', { bubbles: true }))
  const send = await waitFor(() => button('Send'), 'send control')

  send.click()
  await waitFor(() => transcript().includes(reply.slice(0, 16)) && !transcript().includes(reply) || undefined, 'visible partial reply')
  await waitFor(() => transcript().includes(reply) && button('New conversation') || undefined, 'settled visible reply')

  if (transcript().indexOf(question) >= transcript().indexOf(reply) || !transcript().includes(question)) {
    throw new Error('native Fenko transcript did not preserve message order')
  }
}

export async function captureChatProbe(window: BrowserWindow, bundle: string, scene: 'first' | 'resume') {
  if (!window.isVisible()) { throw new Error('the owned Fenko window is hidden') }

  await window.webContents.executeJavaScript(`(${verifyFenkoConversation.toString()})(${JSON.stringify(scene)})`)
  const image = await window.webContents.capturePage()

  if (image.isEmpty()) { throw new Error('the owned Fenko window did not render an image') }

  writeFileSync(path.join(bundle, `fenko-${scene}.png`), image.toPNG(), { flag: 'wx', mode: 0o600 })
}
