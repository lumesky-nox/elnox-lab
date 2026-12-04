import type { GatewayEvent } from '@hermes/shared'
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'

import type { OwnedChatPreload } from '@/api/elnox-chat-connection'
import { mountElnoxChat } from '@/app/chat/elnox-chat-root'
import { stubThreadEnvironment, stubThreadViewportSize } from '@/components/assistant-ui/test-utils'

afterEach(() => {
  act(() => window.dispatchEvent(new Event('pagehide')))
  window.document.body.replaceChildren()
  vi.unstubAllGlobals()
})

function bridge() {
  const base = { running: false, authority_epoch: 4, execution_generation: 0, replay_epoch: 'fixture', last_sequence: 0 }

  const retained = { ...base, session_id: 'retained', stored_session_id: 'retained', subscription_id: 'retained-sub', messages: [
    { role: 'user', content: 'Question from yesterday' }, { role: 'assistant', content: 'Saved response from yesterday' }
  ] }

  let created = { ...base, session_id: 'created', stored_session_id: 'created', subscription_id: 'created-sub',
    messages: [] as { role: string; content: string }[] }

  let rejectSend = false

  const events = new Set<(event: GatewayEvent) => void>()
  const closes = new Set<() => void>()

  const request = vi.fn(async (method: string, params?: Record<string, unknown>) => {
    if (method === 'connection.status') { return { profile: 'fenko', authorityEpoch: 4 } }

    if (method === 'session.list') { return { sessions: [{ id: 'retained', title: 'Yesterday' }] } }

    if (method === 'session.create') { return created }

    if (method === 'session.detach') { return { detached: true } }

    if (method === 'session.resume') {
      if (params?.session_id === 'retained') { return retained }

      if (params?.session_id === 'created') { return created }
    }

    if (method === 'prompt.submit') {
      if (rejectSend) { throw new Error('private fixture error detail') }

      return { status: 'started', admission_id: 'admission', execution_generation: 1 }
    }

    throw new Error(`Unexpected owned chat request ${method}`)
  })

  const preload: OwnedChatPreload = {
    request: request as OwnedChatPreload['request'],
    onEvent: fn => {
      events.add(fn)

      return () => { events.delete(fn) }
    },
    onClosed: fn => {
      closes.add(fn)

      return () => { closes.delete(fn) }
    }
  }

  function deliver(event: GatewayEvent) {
    for (const fn of events) { fn(event) }
  }

  return {
    preload, request, events, closes, deliver,
    rejectNextSend: () => { rejectSend = true },
    storeReply: () => {
      created = { ...created, last_sequence: 3, messages: [
        { role: 'user', content: 'Hello from the desktop' }, { role: 'assistant', content: 'Fenko streams a reply.' }
      ] }
    }
  }
}

test('boots the inherited transcript through owned IPC and streams, opens history and disconnects', async () => {
  stubThreadEnvironment()
  stubThreadViewportSize()
  const fake = bridge()
  const fetch = vi.fn()
  const webSocket = vi.fn()
  const root = window.document.createElement('div')

  root.id = 'root'
  window.document.body.append(root)
  vi.stubGlobal('fetch', fetch)
  vi.stubGlobal('WebSocket', webSocket)
  await act(async () => { mountElnoxChat(fake.preload) })

  expect(await screen.findByRole('heading', { name: 'Fenko' })).toBeTruthy()
  expect(await screen.findByText('Connected')).toBeTruthy()
  const yesterday = await screen.findByRole('button', { name: 'Yesterday' })

  fireEvent.click(screen.getByRole('button', { name: 'New conversation' }))
  const draft = screen.getByRole('textbox', { name: 'Message Fenko' })

  fireEvent.change(draft, { target: { value: 'Hello from the desktop' } })
  const send = screen.getByRole('button', { name: 'Send' })

  await waitFor(() => expect(send).toHaveProperty('disabled', false))
  fireEvent.click(send)
  await waitFor(() => expect(fake.request).toHaveBeenCalledWith('prompt.submit', {
    session_id: 'created', text: 'Hello from the desktop', input_id: expect.any(String)
  }))
  const stamp = { session_id: 'created', authority_epoch: 4, replay_epoch: 'fixture', execution_generation: 1, admission_id: 'admission' }
  const delta = { ...stamp, type: 'message.delta', seq: 1, payload: { text: 'Fenko streams' } } as const

  act(() => {
    fake.deliver(delta)
    fake.deliver(delta)
    fake.deliver({ ...delta, session_id: 'retained', payload: { text: 'Wrong conversation' } })
  })
  const transcript = screen.getByLabelText('Fenko conversation')

  expect(await within(transcript).findByText('Fenko streams')).toBeTruthy()
  expect(within(transcript).queryByText('Wrong conversation')).toBeNull()
  act(() => {
    fake.deliver({ ...delta, seq: 2, payload: { text: ' a reply.' } })
    fake.storeReply()
    fake.deliver({ ...stamp, type: 'message.complete', seq: 3, payload: { text: 'Fenko streams a reply.', status: 'complete' } })
  })
  await waitFor(() => expect(yesterday).toHaveProperty('disabled', false))
  const user = within(transcript).getByText('Hello from the desktop')
  const assistant = within(transcript).getByText('Fenko streams a reply.')

  expect(user.compareDocumentPosition(assistant) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  fireEvent.click(yesterday)
  expect(await within(transcript).findByText('Saved response from yesterday')).toBeTruthy()
  expect(within(transcript).queryByText('Fenko streams a reply.')).toBeNull()
  expect(fake.request).toHaveBeenCalledWith('session.resume', { session_id: 'retained' })
  fake.rejectNextSend()
  fireEvent.change(draft, { target: { value: 'Keep this draft' } })
  await waitFor(() => expect(send).toHaveProperty('disabled', false))
  fireEvent.click(send)
  expect((await screen.findByRole('alert')).textContent).toContain('Could not confirm the send')
  expect(draft).toHaveProperty('value', 'Keep this draft')
  expect(within(transcript).queryByText('private fixture error detail')).toBeNull()
  act(() => { for (const close of fake.closes) { close() } })
  expect(screen.getByRole('alert').textContent).toContain('The elnox gateway disconnected')
  expect(draft).toHaveProperty('disabled', true)
  expect(webSocket).not.toHaveBeenCalled()
  expect(fetch).not.toHaveBeenCalled()
  expect(fake.events.size + fake.closes.size).toBe(0)
})
