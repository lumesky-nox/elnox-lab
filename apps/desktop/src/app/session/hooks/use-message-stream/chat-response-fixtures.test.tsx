import { readdirSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'

import type { GatewayEvent } from '@hermes/shared'
import { act, cleanup } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { buildToolView } from '@/components/assistant-ui/tool/fallback-model'
import { chatMessageText, toChatMessages } from '@/lib/chat-messages'
import { $subagentsBySession } from '@/store/subagents'

import { renderMessageStream } from './test-harness'
import { STREAM_DELTA_FLUSH_MS } from './utils'

interface Fixture {
  id: string
  initial: { sessionId: string }
  sequence: Array<{
    kind: string
    frame?: { params?: GatewayEvent; result?: { rows?: Parameters<typeof toChatMessages>[0] } }
  }>
  expected: {
    desktop?: {
      replyText?: string[]
      reasoning?: string[]
      toolIds?: string[]
      unresolvedTools?: string[]
      systemIncludes?: string[]
      childStates?: string[]
    }
  }
}

const directory = resolve(import.meta.dirname, '../../../../../../../tests/fixtures/chat_response_surface')

const fixtures: Fixture[] = readdirSync(directory)
  .filter(file => file.endsWith('.json') && file !== 'schema.json')
  .sort()
  .flatMap(file => JSON.parse(readFileSync(resolve(directory, file), 'utf8')) as Fixture[])

function fixtureById(id: string): Fixture {
  const fixture = fixtures.find(item => item.id === id)

  if (!fixture) {
    throw new Error(`Missing response fixture ${id}`)
  }

  return fixture
}

afterEach(() => {
  cleanup()
  $subagentsBySession.set({})
  vi.useRealTimers()
})

for (const fixture of fixtures) {
  const expected = fixture.expected.desktop

  if (!expected) {
    continue
  }

  it(`replays ${fixture.id} through the Desktop intake hook`, async () => {
    vi.useFakeTimers()
    const stream = renderMessageStream(fixture.initial.sessionId)

    for (const step of fixture.sequence) {
      if (step.kind !== 'event' || !step.frame?.params) {
        throw new Error(`${fixture.id} needs an adapter for step kind ${step.kind}`)
      }

      const event = step.frame.params
      act(() => stream.handleEvent(event))
      await act(async () => void (await vi.advanceTimersByTimeAsync(STREAM_DELTA_FLUSH_MS + 10)))
    }

    const messages = stream.state().messages.filter(message => !message.hidden)
    const reply = messages.filter(message => message.role === 'assistant')
    const parts = reply.flatMap(message => message.parts)
    const tools = parts.filter(part => part.type === 'tool-call')

    if (expected.replyText) {
      expect(
        reply
          .map(chatMessageText)
          .map(text => text.trim())
          .filter(Boolean)
      ).toEqual(expected.replyText)
    }

    if (expected.reasoning) {
      expect(parts.filter(part => part.type === 'reasoning').map(part => part.text)).toEqual(expected.reasoning)
    }

    if (expected.toolIds) {
      expect(tools.map(tool => tool.toolCallId)).toEqual(expected.toolIds)
    }

    if (expected.unresolvedTools) {
      expect(tools.filter(tool => tool.result === undefined).map(tool => tool.toolCallId)).toEqual(
        expected.unresolvedTools
      )
    }

    if (expected.childStates) {
      const children = $subagentsBySession.get()[fixture.initial.sessionId] ?? []
      expect(children.map(child => `${child.id}:${child.status}`).sort()).toEqual(expected.childStates)
    }

    for (const text of expected.systemIncludes ?? []) {
      expect(
        messages
          .filter(message => message.role === 'system')
          .map(chatMessageText)
          .join('\n')
      ).toContain(text)
    }
  })
}

it.each([
  ['tool.unknown-custom', 'Summary for unfamiliar tool'],
  ['tool.malformed-custom-result', '{invalid fixture JSON']
])('keeps a readable fallback for %s', (id, expected) => {
  const payload = fixtureById(id).sequence.find(step => step.frame?.params?.type === 'tool.complete')?.frame?.params
    ?.payload as { name: string; args: Record<string, unknown>; result: string; tool_id: string }

  const view = buildToolView(
    {
      args: payload.args,
      result: payload.result,
      toolName: payload.name,
      toolCallId: payload.tool_id,
      type: 'tool-call'
    },
    ''
  )

  expect(view.title.trim()).toBeTruthy()
  expect([view.subtitle, view.detail].join(' ')).toContain(expected)
})

it('restores the stored diff and its reply with the original call identity', () => {
  const rows = fixtureById('history.tool-result-restored').sequence.at(-1)?.frame?.result?.rows ?? []
  const history = toChatMessages(rows)
  const parts = history.flatMap(message => message.parts)

  expect(parts.find(part => part.type === 'tool-call')).toMatchObject({ toolCallId: 'call-patch', toolName: 'patch' })
  expect(history.map(chatMessageText).join(' ')).toContain('Updated sample.')
})

it('keeps opaque persisted metadata out of readable reasoning', () => {
  const rows = fixtureById('reasoning.opaque-history').sequence.at(-1)?.frame?.result?.rows ?? []
  const history = toChatMessages(rows)

  expect(history.map(chatMessageText).join(' ')).toContain('Visible reply.')
  expect(history.flatMap(message => message.parts).some(part => part.type === 'reasoning')).toBe(false)
})
