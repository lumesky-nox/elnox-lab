import { EventEmitter } from 'node:events'

import type { IpcRenderer } from 'electron'
import { describe, expect, test, vi } from 'vitest'

import { chatChannels, createElnoxChatBridge, type ElnoxChatMethod } from './elnox-chat-bridge'

function fixture() {
  const ipc = Object.assign(new EventEmitter(), { invoke: vi.fn().mockResolvedValue({ admitted: true }) })

  return { ipc, chat: createElnoxChatBridge(ipc as unknown as IpcRenderer) }
}

describe('owned desktop chat preload boundary', () => {
  test('waits for the private readiness signal before invoking connection status', async () => {
    const { chat, ipc } = fixture()
    const status = chat.request('connection.status')

    expect(ipc.invoke).not.toHaveBeenCalled()
    ipc.emit(chatChannels.ready, { sender: ipc })
    await expect(status).resolves.toEqual({ admitted: true })
    expect(ipc.invoke).toHaveBeenCalledExactlyOnceWith(chatChannels.request, 'connection.status', {})
    expect(ipc.listenerCount(chatChannels.ready)).toBe(0)
    expect(ipc.listenerCount(chatChannels.closed)).toBe(0)
  })

  test('refuses readiness after early closure and ignores a later signal', async () => {
    const { chat, ipc } = fixture()
    const status = chat.request('connection.status')

    ipc.emit(chatChannels.closed, { sender: ipc })
    ipc.emit(chatChannels.ready, { sender: ipc })
    await expect(status).rejects.toThrow('gateway is unavailable')
    expect(ipc.invoke).not.toHaveBeenCalled()
  })

  test('bounds readiness when main never admits the document', async () => {
    vi.useFakeTimers()

    try {
      const { chat, ipc } = fixture()
      const status = expect(chat.request('connection.status')).rejects.toThrow('gateway is unavailable')

      await vi.runAllTimersAsync()
      await status
      expect(ipc.invoke).not.toHaveBeenCalled()
      expect(ipc.listenerCount(chatChannels.ready)).toBe(0)
    } finally {
      vi.useRealTimers()
    }
  })

  test('uses the single admitted request channel and preserves Unicode text and identifiers', async () => {
    const { chat, ipc } = fixture()
    const text = '🌙'.repeat(32768)
    const params = { session_id: 'session', text, input_id: 'retry-id' }

    await expect(chat.request('prompt.submit', params)).resolves.toEqual({ admitted: true })
    expect(ipc.invoke).toHaveBeenCalledExactlyOnceWith(chatChannels.request, 'prompt.submit', params)
    await chat.request('session.interrupt', { session_id: 'session', execution_generation: 2 })
    expect(ipc.invoke).toHaveBeenLastCalledWith(chatChannels.request, 'session.interrupt',
      { session_id: 'session', execution_generation: 2 })
  })

  test('rejects invalid values and authority selectors before touching IPC', async () => {
    const { chat, ipc } = fixture()

    const accessor = Object.defineProperty({}, 'session_id', {
      enumerable: true, get: vi.fn(() => 'session')
    })

    const invalid = [
      ['config.get', {}], ['constructor', {}], ['session.create', { source: 'tool' }],
      ['session.list', []], ['session.list', { limit: 201 }], ['session.list', { cursor: {} }],
      ['session.resume', { session_id: 'session', profile: 'echo' }], ['session.resume', accessor],
      ['session.detach', { session_id: 'session' }], ['session.events.since', { session_id: 'session', last_sequence: -1 }],
      ['prompt.submit', { session_id: 'session', text: ' ' }],
      ['prompt.submit', { session_id: 'session', text: '🌙'.repeat(32769) }],
      ['session.interrupt', { session_id: 'session', execution_generation: 1.5 }]
    ] as const

    for (const [method, params] of invalid) {
      await expect(chat.request(method as ElnoxChatMethod, params as Record<string, unknown>))
        .rejects.toThrow('unsupported owned desktop chat request')
    }

    expect(Object.getOwnPropertyDescriptor(accessor, 'session_id').get).not.toHaveBeenCalled()
    expect(ipc.invoke).not.toHaveBeenCalled()
  })

  test('forwards canonical events in order, discards the Electron event and releases listeners', () => {
    const { chat, ipc } = fixture()
    const event = vi.fn()
    const closed = vi.fn()
    const offEvent = chat.onEvent(event)
    const offClosed = chat.onClosed(closed)
    const first = { type: 'message.delta', session_id: 'session', authority_epoch: 1, seq: 1, payload: { text: 'one' } }
    const last = { type: 'message.complete', session_id: 'session', authority_epoch: 1, seq: 2, payload: { text: 'one' } }

    ipc.emit(chatChannels.event, { sender: ipc }, first)
    ipc.emit(chatChannels.event, { sender: ipc }, last)
    ipc.emit(chatChannels.closed, { sender: ipc })
    expect(offEvent()).toBeUndefined()
    expect(offClosed()).toBeUndefined()
    ipc.emit(chatChannels.event, { sender: ipc }, last)
    ipc.emit(chatChannels.closed, { sender: ipc })

    expect(event.mock.calls).toEqual([[first], [last]])
    expect(closed.mock.calls).toEqual([[]])
  })
})
