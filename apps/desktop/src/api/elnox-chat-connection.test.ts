import { type GatewayEvent } from '@hermes/shared'
import { expect, test, vi } from 'vitest'

import { ElnoxChatConnection } from './elnox-chat-connection'

function fixture() {
  const events = new Set<(event: GatewayEvent) => void>()
  const closes = new Set<() => void>()
  const request = vi.fn().mockResolvedValueOnce({ profile: 'fenko', authorityEpoch: 4 })
  const onClosed = vi.fn()

  const connection = new ElnoxChatConnection({
    request,
    onEvent: fn => {
      events.add(fn)

      return () => { events.delete(fn) }
    },
    onClosed: fn => {
      closes.add(fn)

      return () => { closes.delete(fn) }
    }
  }, onClosed)

  return { connection, request, onClosed, events, closes }
}

test('uses attested readiness, projects the canonical transcript and preserves ordered stream events', async () => {
  const { connection, request, events } = fixture()
  const listener = vi.fn()
  const args = { session_id: 'retained' }

  await expect(connection.request('session.resume', args)).rejects.toThrow('gateway is unavailable')
  expect(request).not.toHaveBeenCalled()
  expect(connection.connect()).toBe(connection.connect())
  await expect(connection.connect()).resolves.toEqual({ profile: 'fenko', authorityEpoch: 4 })
  expect(request).toHaveBeenCalledExactlyOnceWith('connection.status')
  request.mockResolvedValueOnce({ session_id: 'retained', authority_epoch: 4,
    messages: [{ role: 'user', content: 'Hello' }], display_messages: [{ role: 'user', text: 'Hello' }] })
  await expect(connection.request('session.resume', args)).resolves.toMatchObject({
    session_id: 'retained', messages: [{ role: 'user', text: 'Hello' }]
  })

  connection.on('message.delta', listener)
  connection.on('message.complete', listener)
  const delta = { type: 'message.delta', session_id: 'retained', seq: 7, authority_epoch: 4, payload: { text: 'World' } } as const
  const complete = { ...delta, type: 'message.complete', seq: 8 } as const

  for (const deliver of events) {
    deliver(delta)
    deliver(complete)
  }
  expect(listener.mock.calls).toEqual([[delta], [complete]])
  connection.close()
})

test('retires the connection on a changed authority and ignores pending results and late completions', async () => {
  const { connection, request, onClosed, events, closes } = fixture()
  const listener = vi.fn()
  const result = Promise.withResolvers<{ admitted: true }>()

  await connection.connect()
  connection.on('message.complete', listener)
  request.mockReturnValueOnce(result.promise)
  const pending = connection.request('prompt.submit', { session_id: 'retained', text: 'Hello' })
  const deliver = [...events][0]
  const close = [...closes][0]

  deliver({ type: 'message.complete', session_id: 'retained', authority_epoch: 5 })
  deliver({ type: 'message.complete', session_id: 'retained', authority_epoch: 4 })
  close()
  result.resolve({ admitted: true })
  await expect(pending).rejects.toThrow('gateway closed during the request')
  await expect(connection.connect()).rejects.toThrow('Open elnox again')
  expect(onClosed).toHaveBeenCalledTimes(1)
  expect(listener).not.toHaveBeenCalled()
  expect(events.size + closes.size).toBe(0)
})

test('passes through a generation-fenced interrupt and keeps startup errors free of internal details', async () => {
  const { connection, request } = fixture()
  const args = { session_id: 'retained', execution_generation: 9 }

  await connection.connect()
  request.mockResolvedValueOnce({ interrupted: true })
  await expect(connection.request('session.interrupt', args)).resolves.toEqual({ interrupted: true })
  expect(request).toHaveBeenLastCalledWith('session.interrupt', args)
  connection.close()

  const failed = fixture()

  failed.request.mockReset().mockRejectedValue(new Error('internal fixture detail'))
  await expect(failed.connection.connect()).rejects.toThrow(/^The elnox gateway is unavailable$/)
  expect(failed.onClosed).toHaveBeenCalledTimes(1)
  expect(failed.events.size + failed.closes.size).toBe(0)
})
