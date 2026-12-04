import { type AdmissionStatus, type CanonicalListResult, type CanonicalSessionListRow, type CanonicalSnapshot, type GatewayEvent, randomUuid } from '@hermes/shared'

import { ElnoxChatConnection, type OwnedChatPreload } from './elnox-chat-connection'

interface ActiveTurn {
  inputId: string
  prompt: string
  reply: string
  admissionId?: string
  generation?: number
  outcome?: 'complete' | 'error' | 'interrupted'
}

interface ConversationState {
  connection: 'connecting' | 'ready' | 'closed'
  sessions: CanonicalSessionListRow[]
  session?: CanonicalSnapshot
  turn?: ActiveTurn
  opening: boolean
  error?: string
}

const CLOSED = 'The elnox gateway disconnected. Reopen elnox to reconnect.'

/** Renderer state for one admitted document. Durable transcript and session IDs belong to the gateway. */
export class ElnoxConversation {
  private readonly chat: ElnoxChatConnection
  private readonly listeners = new Set<() => void>()
  private state: ConversationState = { connection: 'connecting', sessions: [], opening: false }
  private unlisten: (() => void) | undefined
  private sequence = 0
  private listRevision = 0
  private disposed = false

  constructor(preload: OwnedChatPreload) {
    this.chat = new ElnoxChatConnection(preload, () => this.update({ connection: 'closed', opening: false, error: CLOSED }))
  }

  getSnapshot = () => this.state

  subscribe = (listener: () => void) => {
    this.listeners.add(listener)

    return () => { this.listeners.delete(listener) }
  }

  private update(patch: Partial<ConversationState>) {
    if (this.disposed) { return }

    this.state = { ...this.state, ...patch }

    for (const listener of this.listeners) { listener() }
  }

  async start() {
    if (this.unlisten || this.disposed) { return }

    this.unlisten = this.chat.onAny(event => this.handleEvent(event))

    try {
      const { profile } = await this.chat.connect()

      // This first chat surface is scoped to the enrolled Fenko home.
      if (profile !== 'fenko') { throw new Error('The enrolled desktop profile must be Fenko') }

      this.update({ connection: 'ready' })
      await this.refreshSessions()
    } catch {
      this.chat.close()
      this.update({ connection: 'closed', error: 'The enrolled Fenko gateway is unavailable.' })
    }
  }

  private async refreshSessions() {
    const revision = ++this.listRevision

    try {
      const { sessions } = await this.chat.request<CanonicalListResult>('session.list')

      if (revision === this.listRevision) { this.update({ sessions }) }
    } catch {
      if (revision === this.listRevision && this.state.connection === 'ready') {
        this.update({ error: 'Could not load conversation history.' })
      }
    }
  }

  async open(storedId?: string): Promise<boolean> {
    const { connection, opening, session, turn } = this.state

    if (connection !== 'ready' || opening || (turn && !turn.outcome) || session?.running) { return false }

    this.update({ opening: true, error: undefined })

    try {
      const next = storedId
        ? await this.chat.request<CanonicalSnapshot>('session.resume', { session_id: storedId })
        : await this.chat.request<CanonicalSnapshot>('session.create', { request_id: randomUuid() })

      this.select(next)

      if (session && session.session_id !== next.session_id) {
        await this.chat.request('session.detach', { session_id: session.session_id, subscription_id: session.subscription_id })
          .catch(() => undefined)
      }

      return this.state.connection === 'ready'
    } catch {
      if (this.state.connection === 'ready') {
        this.update({ error: storedId ? 'Could not open this conversation.' : 'Could not create a conversation.' })
      }

      return false
    } finally {
      this.update({ opening: false })
    }
  }

  private select(session: CanonicalSnapshot) {
    this.sequence = session.last_sequence
    this.update({ session, turn: undefined })
  }

  async send(prompt: string): Promise<boolean> {
    if (!prompt.trim() || this.state.connection !== 'ready' || this.state.opening || this.state.turn || this.state.session?.running) {
      return false
    }

    if (!this.state.session && !(await this.open())) { return false }

    const { session, connection } = this.getSnapshot()

    if (!session || connection !== 'ready') { return false }

    const inputId = randomUuid()

    this.update({ turn: { inputId, prompt, reply: '' }, error: undefined })

    try {
      const receipt = await this.chat.request<AdmissionStatus>('prompt.submit', { session_id: session.session_id, text: prompt, input_id: inputId })
      const { turn } = this.getSnapshot()

      if (turn?.inputId === inputId && !turn.outcome) {
        if (receipt.status === 'unknown') {
          await this.recover(session, 'Check the retained transcript before sending again.')

          return false
        }

        if (receipt.status === 'terminal') {
          await this.recover(session)
        } else {
          this.update({ turn: { ...turn, admissionId: receipt.admission_id, generation: receipt.execution_generation ?? turn.generation } })
        }
      }

      return true
    } catch {
      if (this.state.connection === 'ready') { await this.recover(session, 'Could not confirm the send. Check the transcript before retrying.') }

      return false
    }
  }

  async stop() {
    const { session, turn } = this.state
    const generation = turn?.generation ?? (session?.running ? session.execution_generation : undefined)

    if (!session || generation === undefined || this.state.connection !== 'ready') { return }

    try {
      await this.chat.request('session.interrupt', { session_id: session.session_id, execution_generation: generation })
    } catch {
      if (this.state.connection === 'ready') { this.update({ error: 'Could not stop this reply.' }) }
    }
  }

  private handleEvent(event: GatewayEvent) {
    const { session, turn, connection } = this.state

    if (connection !== 'ready' || !session || event.session_id !== session.session_id) { return }

    if (event.type === 'session.replay_gap') {
      void this.recover(session, 'Refreshing the conversation after a stream interruption.')

      return
    }

    if (event.replay_epoch && event.replay_epoch !== session.replay_epoch) { return }

    if (typeof event.seq !== 'number' || event.seq <= this.sequence) { return }

    this.sequence = event.seq

    if (!turn && session.running && event.type === 'message.complete') {
      void this.recover(session)

      return
    }

    if (!turn || turn.outcome || !matchesTurn(turn, event, session.execution_generation)) { return }

    const next = projectTurnEvent(turn, event)

    if (next === turn) { return }

    this.update({ turn: next })

    if (next.outcome) { void this.recover(session, next.outcome === 'error' ? 'Fenko could not finish this reply.' : undefined) }
  }

  private async recover(previous: CanonicalSnapshot, message?: string) {
    if (this.state.opening || this.state.session !== previous) { return }

    this.update({ opening: true, error: message })

    try {
      const next = await this.chat.request<CanonicalSnapshot>('session.resume', { session_id: previous.stored_session_id })

      this.select(next)
      await this.refreshSessions()
    } catch {
      if (this.state.connection === 'ready') {
        const { turn } = this.state

        this.update({ turn: turn && { ...turn, outcome: turn.outcome ?? 'error' },
          error: 'Could not refresh the transcript. Reopen this conversation.' })
      }
    } finally {
      this.update({ opening: false })
    }
  }

  dispose() {
    this.disposed = true
    this.unlisten?.()
    this.chat.close()
    this.listeners.clear()
  }
}

function projectTurnEvent(turn: ActiveTurn, event: GatewayEvent): ActiveTurn {
  const generation = event.execution_generation ?? turn.generation
  const admissionId = event.admission_id ?? turn.admissionId

  switch (event.type) {
    case 'message.start':
      return { ...turn, generation, admissionId }
    case 'message.delta': {
      const { text } = (event as GatewayEvent<'message.delta'>).payload ?? {}

      return typeof text === 'string' ? { ...turn, generation, admissionId, reply: turn.reply + text } : turn
    }

    case 'message.complete': {
      const { text, status } = (event as GatewayEvent<'message.complete'>).payload ?? {}

      return { ...turn, reply: typeof text === 'string' && text ? text : turn.reply, outcome: status ?? 'complete' }
    }

    default:
      return turn
  }
}

function matchesTurn(turn: ActiveTurn, event: GatewayEvent, previousGeneration: number) {
  return (turn.admissionId === undefined || turn.admissionId === event.admission_id)
    && (turn.generation === undefined
      ? event.execution_generation === undefined || event.execution_generation > previousGeneration
      : turn.generation === event.execution_generation)
}
