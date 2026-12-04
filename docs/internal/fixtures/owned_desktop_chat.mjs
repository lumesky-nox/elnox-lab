// Bundled by the Linux integration test. Simulates the Electron IPC boundary
// while running the installed bootstrap, broker, gateway and SQLite for real.
import assert from 'node:assert/strict'
import { EventEmitter, once } from 'node:events'
import { readFileSync, symlinkSync, unlinkSync } from 'node:fs'
import { hostname } from 'node:os'
import { join } from 'node:path'
import { compileFunction } from 'node:vm'

import { chatChannels } from '../../../apps/desktop/electron/elnox-chat-bridge'
import { bindElnoxOwnedChat } from '../../../apps/desktop/electron/elnox-owned-chat'
import { leaseElnoxDesktopState } from '../../../apps/desktop/electron/elnox-startup'
import { startElnoxWindowBackend } from '../../../apps/desktop/electron/elnox-window-backend'

const url = 'file:///owned-renderer/index.html'
const wire = new EventEmitter()
const callbacks = new Map()
const owner = Object.assign(new EventEmitter(), {
  isDestroyed: () => false,
  mainFrame: { url, send: (channel, event) => wire.emit(channel, { sender: owner }, event) }
})
const ipc = {
  handle: (key, handler) => callbacks.set(key, handler),
  removeHandler: key => callbacks.delete(key)
}
const invoke = (method, params, sender = { sender: owner, senderFrame: owner.mainFrame }) =>
  callbacks.get(chatChannels.request)(sender, method, params)
const ipcRenderer = {
  invoke: (channel, method, params) => {
    assert.equal(channel, chatChannels.request)
    return invoke(method, params)
  },
  on: (channel, listener) => wire.on(channel, listener),
  removeListener: (channel, listener) => wire.removeListener(channel, listener)
}
const preload = compileFunction(readFileSync(process.argv[2], 'utf8'), ['require', 'process'])
const exposed = new Map()
const requireSandboxModule = name => {
  assert.equal(name, 'electron')
  return { contextBridge: { exposeInMainWorld: (key, value) => exposed.set(key, value) }, ipcRenderer }
}
preload(requireSandboxModule, { isMainFrame: false })
assert.equal(exposed.size, 0)
preload(requireSandboxModule, { isMainFrame: true })
assert.deepEqual([...exposed.keys()], ['elnoxChat'])
const chat = exposed.get('elnoxChat')
assert.deepEqual(Object.keys(chat).sort(), ['onClosed', 'onEvent', 'request'])

const lease = leaseElnoxDesktopState(__ELNOX_DESKTOP_BUILD__)
const singleton = []
let dispose, broker
try {
  for (const [name, target] of [
    ['SingletonLock', hostname() + '-' + process.pid],
    ['SingletonCookie', 'fixture-cookie'],
    ['SingletonSocket', 'fixture-socket']
  ]) {
    const file = join(lease.context.desktop_user_data, name)
    symlinkSync(target, file)
    singleton.push(file)
  }
  broker = startElnoxWindowBackend(lease)
  await assert.rejects(broker.chatGrant(), /status must be verified/)
  const status = await broker.readStatus()
  assert.equal(lease.context.profile, 'fenko')
  await assert.rejects(bindElnoxOwnedChat(ipc, owner, 'file:///foreign/index.html', broker), /does not own/)
  dispose = await bindElnoxOwnedChat(ipc, owner, url, broker)

  await assert.rejects(invoke('session.list', {}, { sender: owner, senderFrame: { url } }), /does not own/)
  await assert.rejects(invoke('session.list', {}, { sender: {}, senderFrame: owner.mainFrame }), /does not own/)
  await assert.rejects(invoke('session.list', { limit: '200' }), /unsupported/)
  await assert.rejects(invoke('session.resume', { session_id: 'session', profile: 'echo' }), /unsupported/)
  await assert.rejects(invoke('prompt.submit', { text: 'missing session' }), /unsupported/)
  await assert.rejects(chat.request('session.create', { source: 'tool' }), /unsupported/)
  await assert.rejects(chat.request('config.get'), /unsupported/)

  const saved = process.argv[3]
  let session
  if (saved) {
    const listed = await chat.request('session.list')
    assert.ok(listed.sessions.some(row => row.id === saved))
    session = await chat.request('session.resume', { session_id: saved })
    assert.equal(session.session_id, saved)
    assert.ok(JSON.stringify(session.messages).includes('First desktop chat turn'))
    assert.ok(JSON.stringify(session.messages).includes('Retained fixture answer.'))
  } else {
    session = await chat.request('session.create')
  }

  const frames = []
  const signal = AbortSignal.timeout(20000)
  const listener = event => {
    if (event.session_id !== session.session_id) return
    frames.push(event)
    if (event.type === 'message.complete') wire.emit('complete', event)
  }
  const unsubscribe = chat.onEvent(listener)
  const completed = once(wire, 'complete', { signal })
  await chat.request('prompt.submit', { session_id: session.session_id,
    text: saved ? 'Continue the desktop chat' : 'First desktop chat turn' })
  const [answer] = await completed
  unsubscribe()
  assert.equal(answer.payload.text, 'Retained fixture answer.')
  assert.ok(frames.some(event => event.type === 'message.delta' && typeof event.payload.text === 'string'))
  assert.ok(frames.filter(event => Number.isInteger(event.seq)).every((event, i, ordered) =>
    i === 0 || ordered[i - 1].seq < event.seq))
  await chat.request('session.detach', { session_id: session.session_id, subscription_id: session.subscription_id })
  assert.equal((await broker.readStatus()).instance, status.instance)
  console.log(JSON.stringify({ instance_id: status.instance, session_id: session.session_id }))
} finally {
  dispose?.()
  assert.equal(callbacks.size, 0)
  try {
    await broker?.stop()
  } finally {
    singleton.forEach(file => unlinkSync(file))
  }
}
