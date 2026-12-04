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
import { ElnoxConversation } from '../../../apps/desktop/src/api/elnox-conversation'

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
const invoke = async (method, params, sender = { sender: owner, senderFrame: owner.mainFrame }) => {
  const handler = callbacks.get(chatChannels.request)
  if (!handler) throw new Error('the fixture chat IPC is closed')
  return handler(sender, method, params)
}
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
let dispose, broker, conversation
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
  await assert.rejects(bindElnoxOwnedChat(ipc, owner, url, {
    chatGrant: async () => {
      const grant = await broker.chatGrant()
      return { ...grant, epoch: grant.epoch + 1 }
    }
  }), /verified desktop chat connection could not be opened/)
  assert.equal(callbacks.size, 0)
  const readyRequest = chat.request('connection.status')
  dispose = await bindElnoxOwnedChat(ipc, owner, url, broker)

  await assert.rejects(invoke('session.list', {}, { sender: owner, senderFrame: { url } }), /does not own/)
  await assert.rejects(invoke('session.list', {}, { sender: {}, senderFrame: owner.mainFrame }), /does not own/)
  await assert.rejects(invoke('session.list', { limit: '200' }), /unsupported/)
  await assert.rejects(invoke('session.resume', { session_id: 'session', profile: 'echo' }), /unsupported/)
  await assert.rejects(invoke('prompt.submit', { text: 'missing session' }), /unsupported/)
  await assert.rejects(chat.request('session.create', { source: 'tool' }), /unsupported/)
  await assert.rejects(chat.request('config.get'), /unsupported/)
  const ready = await readyRequest
  assert.equal(ready.profile, 'fenko')
  assert.deepEqual(Object.keys(ready).sort(), ['authorityEpoch', 'profile'])
  await assert.rejects(chat.request('session.resume', { session_id: 'missing-session' }), /session was not found/)

  conversation = new ElnoxConversation(chat)
  await conversation.start()
  assert.equal(conversation.getSnapshot().connection, 'ready')

  const saved = process.argv[3]
  if (saved) {
    assert.ok(conversation.getSnapshot().sessions.some(row => row.id === saved))
    assert.equal(await conversation.open(saved), true)
    const session = conversation.getSnapshot().session
    assert.equal(session.session_id, saved)
    assert.deepEqual(session.messages.filter(row => ['user', 'assistant'].includes(row.role)).map(row => [row.role, row.text]),
      [['user', 'First desktop chat turn'], ['assistant', 'Retained fixture answer.']])
  } else {
    assert.equal(await conversation.open(), true)
  }
  const session = conversation.getSnapshot().session

  const frames = []
  const signal = AbortSignal.timeout(20000)
  const unsubscribe = chat.onEvent(event => {
    if (event.session_id !== session.session_id) return
    frames.push(event)
    if (event.type === 'message.complete') wire.emit('complete', event)
  })
  const replies = []
  const unsubscribeState = conversation.subscribe(() => {
    const next = conversation.getSnapshot()
    if (next.turn?.reply && !next.turn.outcome) replies.push(next.turn.reply)
    if (!next.opening && !next.turn && next.session?.last_sequence > session.last_sequence) wire.emit('settled')
  })
  const completed = once(wire, 'complete', { signal })
  const settled = once(wire, 'settled', { signal })
  assert.equal(await conversation.send(saved ? 'Continue the desktop chat' : 'First desktop chat turn'), true)
  const [answer] = await completed
  await settled
  unsubscribe()
  unsubscribeState()
  assert.equal(answer.payload.text, 'Retained fixture answer.')
  assert.ok(replies.length > 0, 'the renderer conversation must consume live text before completion')
  assert.equal(conversation.getSnapshot().session.session_id, session.session_id)
  assert.ok(frames.some(event => event.type === 'message.delta' && typeof event.payload.text === 'string'))
  assert.ok(frames.filter(event => Number.isInteger(event.seq)).every((event, i, ordered) =>
    i === 0 || ordered[i - 1].seq < event.seq))
  const current = conversation.getSnapshot().session
  await chat.request('session.detach', { session_id: current.session_id, subscription_id: current.subscription_id })
  assert.equal((await broker.readStatus()).instance, status.instance)
  if (saved) {
    const disconnected = once(wire, chatChannels.closed, { signal: AbortSignal.timeout(10000) })
    await broker.stop()
    await disconnected
    assert.equal(conversation.getSnapshot().connection, 'closed')
    assert.equal(await conversation.send('A retired connection cannot submit'), false)
  } else {
    owner.emit('did-start-navigation', { url, isMainFrame: false, isSameDocument: false })
    assert.equal(callbacks.size, 1)
    owner.emit('did-start-navigation', { url, isMainFrame: true, isSameDocument: false })
    assert.equal(callbacks.size, 0)
    await assert.rejects(chat.request('connection.status'), /IPC is closed/)
  }
  console.log(JSON.stringify({ instance_id: status.instance, session_id: session.session_id }))
} finally {
  conversation?.dispose()
  dispose?.()
  assert.equal(callbacks.size, 0)
  assert.equal(owner.listenerCount('did-start-navigation'), 0)
  try {
    await broker?.stop()
  } finally {
    singleton.forEach(file => unlinkSync(file))
  }
}
