import { AssistantRuntimeProvider, useExternalStoreRuntime } from '@assistant-ui/react'
import { useMemo, useState, useSyncExternalStore } from 'react'

import type { ElnoxConversation } from '@/api/elnox-conversation'
import { Thread } from '@/components/assistant-ui/thread'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { assistantTextPart, textPart, toChatMessages } from '@/lib/chat-messages'
import { NEW_SESSION_TITLE, toRuntimeMessage } from '@/lib/chat-runtime'
import type { SessionMessage } from '@/types/hermes'

const NO_ROWS: SessionMessage[] = []

export function ElnoxChatWorkspace({ conversation }: { conversation: ElnoxConversation }) {
  const { connection, error, opening, session, sessions, turn } = useSyncExternalStore(conversation.subscribe, conversation.getSnapshot)
  const [draft, setDraft] = useState('')
  const history = useMemo(() => toChatMessages((session?.messages as SessionMessage[] | undefined) ?? NO_ROWS).map(toRuntimeMessage), [session])

  const messages = useMemo(() => {
    if (!turn) { return history }

    const user = toRuntimeMessage({ id: `user-${turn.inputId}`, role: 'user', parts: [textPart(turn.prompt)] })

    const reply = toRuntimeMessage({ id: `assistant-${turn.inputId}`, role: 'assistant', parts: [assistantTextPart(turn.reply)],
      pending: !turn.outcome && connection === 'ready', interrupted: turn.outcome === 'interrupted' || connection === 'closed' })

    return [...history, user, reply]
  }, [connection, history, turn])

  const streaming = Boolean(turn && !turn.outcome) || Boolean(session?.running)
  const available = connection === 'ready' && !opening && !streaming
  const canSend = available && !turn && Boolean(draft.trim())
  const runtime = useExternalStoreRuntime({ messages, isRunning: streaming && connection === 'ready', onNew: async () => {} })

  async function submit() {
    if (canSend && await conversation.send(draft)) { setDraft(current => current === draft ? '' : current) }
  }

  return (
    <main className="grid h-full min-h-0 grid-cols-[minmax(10rem,16rem)_minmax(0,1fr)] bg-background text-foreground">
      <aside aria-label="Conversations" className="flex min-h-0 flex-col gap-2 border-r border-border p-3">
        <Button disabled={!available} onClick={() => void conversation.open()} variant="outline">New conversation</Button>
        <nav aria-label="Conversation history" className="min-h-0 overflow-y-auto">
          {sessions.map(row => (
            <Button aria-current={row.id === session?.stored_session_id ? 'true' : undefined}
              className="w-full justify-start" disabled={!available} key={row.id} onClick={() => void conversation.open(row.id)} variant="ghost">
              <span className="min-w-0 truncate">{row.title || row.preview || NEW_SESSION_TITLE}</span>
            </Button>
          ))}
        </nav>
      </aside>
      <section aria-label="Fenko conversation" className="flex min-h-0 min-w-0 flex-col">
        <header className="flex items-center justify-between border-b border-border px-4 py-3">
          <h1 className="font-medium">Fenko</h1>
          <span className="text-xs text-muted-foreground" role="status">
            {connection === 'connecting' ? 'Connecting to elnox' : connection === 'closed' ? 'Disconnected' : 'Connected'}
          </span>
        </header>
        <div className="min-h-0 flex-1">
          <AssistantRuntimeProvider runtime={runtime}>
            <Thread loading={opening && !session ? 'session' : undefined} sessionId={session?.session_id} sessionKey={session?.stored_session_id} />
          </AssistantRuntimeProvider>
        </div>
        <form className="mx-auto flex w-full max-w-3xl flex-col gap-2 px-4 pb-4" onSubmit={event => {
          event.preventDefault()
          void submit()
        }}>
          {error && <p className="text-sm text-destructive" role="alert">{error}</p>}
          <Textarea aria-label="Message Fenko" disabled={connection !== 'ready'} onChange={event => setDraft(event.currentTarget.value)}
            placeholder="Message Fenko" value={draft} />
          <div className="flex justify-end gap-2">
            {connection === 'ready' && streaming && <Button disabled={turn?.generation === undefined && !session?.running}
              onClick={() => void conversation.stop()} type="button" variant="outline">Stop</Button>}
            <Button disabled={!canSend} type="submit">Send</Button>
          </div>
        </form>
      </section>
    </main>
  )
}
