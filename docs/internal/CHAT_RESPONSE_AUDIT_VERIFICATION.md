# elnox chat response audit verification

**Ready with constraints.** The pinned reference is sufficient to redesign persistent replies and ordinary activity while preserving the current action routes. Replace interactive and native shell surfaces only against their explicit owner contracts and verified host behavior. The [compatibility requirements](CHAT_UI_COMPATIBILITY_REQUIREMENTS.md) state those preservation rules. The [fixture collection](../../tests/fixtures/chat_response_surface/README.md) separates source contracts, normalized client outputs and known discrepancies.

## Method and revisions

| Revision | Role |
|---|---|
| `650ced15994d8afe345c0a428183676cf35239ca` | App source for all pinned references and tests |
| `6a0ed3332679f8bd5e53531ac6b0c847d6c3cbf2` | Original audit commit. Its parent is the source pin and its two changes are the audit and JSON inventory. |
| `7711eb5f17d7099f64f828bb3d9faa2ba358ceaf` | Development HEAD at initial and final read-only checks. Its four-file diff was verified separately. |

The verification branch starts at the original audit commit. Independent producer-side and consumer-side passes reopened the high-risk implementation, compared generated schema and actual dispatchers, checked unverified producer routes and examined meaningful test assertions. The source ledger counts opened ranges and test source separately from structural scanning. Test execution used the declared package pins and isolated fixtures.

## Adversarial review

| Question | Determination |
|---|---|
| Are the 104 original presentations distinct? | They are independently addressable inventory rows, with intentional overlap among tool state, displayed result and cross-surface projection. They are neither disjoint wire types nor an exhaustive renderer census. Existing IDs stay stable. |
| What was missing? | MCP typed form elicitation, staged memory/skill write review, parent-scoped stored child retrieval as an API-only presentation, and Telegram's native multi-select action lifecycle now have explicit rows. |
| What had been grouped too closely? | Canonical vs legacy approval, model clarify vs MCP form, the live child tail vs its stored pager, committed notes vs live side-result appends, and browser Desktop vs dashboard PTY all need distinct conditions. |
| Are any names transport-dependent? | Yes. The registered legacy `tool.complete` schema differs from canonical output, which adds `context`, aliases and `is_error`. `tool.output_risk` has a legacy publication and hosted hook handoff. The canonical local viewer drops it. The stock clients reviewed did not show a dedicated renderer. HTTP SSE and editor names retain their families in the JSON. |
| Which claimed renderers have conditional activation? | Folder/site approval is verified at the legacy contract and Desktop receiver. The production producer and enforcement remain unverified. Plugin tool-media has an extension and consumer, with no bundled claim located in the inspected registry. Dashboard PTY availability and alternate route depend on host/settings. |
| Which producers lack a proved stock consumer? | `agent.step` has a canonical producer and no linked presentation. The hosted risk projection does not prove an installed consumer. Extension and real host consumers require separate evidence. |
| Which active renderers lack a proved producer? | The typed Desktop legacy folder/site cards are the clearest example. The typed handler accepts the shapes, while the searched queue, managed worker and canonical producer paths do not supply that activation in production. |
| Are requests distinct from activity? | Yes. Clarify, approval, credential, connection and staged review use distinct request, operation or durable pending IDs. Preserve actionable buttons and inputs independently from a tool summary. |
| Does replay equal restoration? | No. The event ring is bounded and ordered. Current waiters come from request snapshots. Display history can omit raw result bodies, and raw canonical resume is a different read. |
| Does the generic fallback cover unknown results? | It keeps readable name, useful summary and detail when activity is visible. A present malformed result can receive ordinary success display if no error marker is found. Missing results retain a distinct state. |
| Which fields can be lost? | Legacy approval response handling drops the optional denial reason. ACP live completion emits a string result only in its active gateway mapping. Managed-worker reasoning forwarding, compact result bodies, oversized stored rows and native adapter choice UI each have explicit reductions. |
| Which verified labels needed qualification? | ASK-02/04, APR-01/02/03, TOL-14/16, RSN-01/02, CHD-03/04, SYS-05, SET-05, ACP-02 and MSG-02 now carry narrower source or transport scopes. Source evidence for other rows remains at its original level. |

## Reconciled high-risk contracts

### Questions and permission

The model `clarify` producer normalizes up to five questions. It decorates the first label when there are two or more choices, and removes the decoration from stored answers. There is no recommendation/default metadata on that model tool. MCP upstream schemas have real required/default fields and typed values. The form callback projects hints into question prose, can apply defaults to blanks, reprompts on invalid fields, and returns to the MCP server. A completely skipped form without defaults declines. The MCP projection does not synthesize a settled model-clarify tool row. Plugin command choices can independently bind a viewer owner and return a typed value associated with a label. [Model clarify](../../tools/clarify_tool.py#L18-L112) · [MCP form](../../tools/mcp/elicitation_form.py#L249-L316) · [Plugin choice](../../hermes_cli/plugin_choices.py#L48-L96)

Batch is explicit per admission. The canonical owner chooses it using a validated, persisted `clarify_batch` flag and viewer route. The managed worker asks sequentially. Per-question locks permit partial answers; the final lock releases the waiter and the registry can replay a still-open batch with accepted locks. The exact request identity and scoped entitlement determine whether a stale lock returns `expired`. A viewer dismissal can preserve locks already accepted. The connected feature should preserve composer, dedicated card, Skip, Other and stored results separately. [Admission flags](../../gateway/session_cli_turn.py#L25-L89) · [Scoped lock](../../gateway/session_clarify_lock.py#L15-L38) · [Replay registry](../../gateway/session_server_requests.py#L112-L225)

**Known discrepancy and reproduction.** In `ask.expired-lock-race` the question open, final locking attempt and timeout are separate messages. Return `{status: "expired"}` to the Desktop dedicated pending form before the result row settles. The form waits for the RPC but does not inspect its return before local acknowledgement. The composer removes optimistic Q&A on that reply. A compatible UI must avoid confirming success until the owner accepts it, and keep the authentic timed-out/unanswered result. This is a source-confirmed acknowledgement discrepancy, with a contract fixture rather than a packaged reproduction. A similar source-level Discord race can paint a choice as answered before its exact waiter accepts the answer. [Desktop form](../../apps/desktop/src/components/assistant-ui/clarify/pending.tsx#L174-L217) · [Composer](../../apps/desktop/src/store/clarify.ts#L328-L341) · [Discord choice](../../plugins/platforms/discord/adapter.py#L6595-L6644)

Command and protected-edit approval are active canonical routes. The exact live prompt includes generation, scope, redacted command/description and applicable options. A protected edit narrows choices. An exact request ID wins over a bulk flag in the queue. Legacy folder/site shapes validate target and allow a reason at the viewer. Canonical live payloads omit these typed targets; the in-tree legacy responses also omit forwarding denial reasons, even though the queue supports reasons on other input paths. We found no active structured production emitter or enforcement to certify these as ordinary permission grants. Compatibility fixtures assert only the typed viewer contract. Staged memory/skill changes are profile-owned pending records reviewed later through separate commands. Masked credentials, native vault input, connector operations and catalog consent remain separate lifecycle classes. [Canonical controls](../../gateway/session_pending_controls.py#L19-L112) · [Legacy answer](../../tui_gateway/server.py#L701-L725) · [Legacy queue RPC](../../tui_gateway/methods_prompt.py#L1369-L1383) · [Staged review](../../approval/write_approval.py#L66-L140)

### Multiple agents and delayed work

Parent delegation generates distinct child and delegation IDs, attaches goal/model and correlates per-child activity and terminal status. Desktop has running-state detail, bounded tail/file summaries and routed steer/stop. Its composer removes terminal rows from the live chooser; global Agents may retain local disclosure. A late authorized terminal child event can still settle known child UI after parent Stop. Out-of-order progress cannot establish a new child by itself. Canonical live roster and legacy snapshot archival differ. The new fixtures assert three child state outcomes through the real Desktop hook.

The parent-scoped stored read is `session.transcript {session_id,subagent_id}`. It binds the cursor to the parent, child and order, checks the current profile/authority and walks descendant/compression lineage. It returns stored rows and status, or a scoped unavailable result. The audit examined stock Desktop child-detail routes and Ink/ACP call sites. No finished-child navigation to that pager was found in the inspected routes. A stored child API response and a working Desktop navigation are separate acceptance criteria. Bot Chat, Groups and Kanban each use other owner routes. [Child stored read](../../gateway/session_transcript_subagent.py#L19-L67) · [Roster](../../gateway/session_ancillary.py#L251-L276) · [Desktop live detail](../../apps/desktop/src/app/chat/composer/status-stack/subagent-section.tsx#L21-L101)

Late side results can append to the origin chat after final content. A live append alone does not prove a durable row. Process completion, delegated work, plugin notes and cron use ownership, note/wake and admission rules. An unviewed completion may be a durable note while another route can wake or admit work; an explicitly closed owner and mismatching route change the behavior. Preserve chronological ownership across replay and a switch to another session. [Late events](../../gateway/local_viewer_events.py#L90-L137) · [Completion notes](../../gateway/session_completion_notes.py#L63-L146) · [Side results](../../apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/status.ts#L200-L290)

### Reasoning, tool fallback and persistence

Provider reasoning output can be native readable text, summary, an interleaved detail, a usage count, or opaque replay metadata. Desktop status-only content uses the existing wait/elapsed UI. Readable streamed reasoning can form separate groups around tool/prose boundaries. Collapse/expand is local visual state keyed to message and part index. Before visible prose, `reasoning.available` may replace **all** reasoning in the current bubble; Ink fills an empty aggregate instead. Cold hydration can consolidate a stored row's readable data. Managed workers can report usage without a live reasoning stream. The known provider encrypted/redacted fields are opaque; top-level string aliases on an arbitrary detail object are permissively read, so a malformed producer object needs explicit classification. [Desktop replacement](../../apps/desktop/src/app/session/hooks/use-message-stream/index.ts#L590-L623) · [Ink aggregate](../../ui-tui/src/app/turnController.ts#L862-L877) · [Opaque field handling](../../apps/desktop/src/lib/chat-messages/parts.ts#L86-L112)

Canonical runtime wire tool output is bounded, and the generic fallback recognizes readable fields or raw material when eligible. Its inferred success decoration is weaker than a proven successful operation. Missing completion, explicit error and explicit deny still have separate state. Display projection retains full result content selectively; the pager can truncate even a recognized transcript row to identity and text. Raw resume alone can be requested independently. Duplicate and stale fixtures exercise actual Desktop intake and the replay ring without asserting that a live owner emits a forbidden generation. [Canonical projection](../../gateway/run_turn_progress.py#L97-L124) · [Generic states](../../apps/desktop/src/components/assistant-ui/tool/fallback-model/index.ts#L663-L747) · [Display pager](../../gateway/session_stored_reads.py#L281-L391) · [Replay ring](../../gateway/session_events.py#L70-L138)

### Platform and extension boundaries

Native processes have a separate ID-keyed buffer and close means close its view. Pane reveals and tips are foreground-gated, and reaction write/overlay scope protects the view from unrelated runtime IDs. Native notifications route through Electron IPC and carry the appropriate source to the limited runtime answer actions. Web notification capability and native actions need separate verification. The fresh real Electron attempt is recorded below, with packaged behavior still open. [Bridge dispatcher](../../apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/desktop-bridge.ts#L10-L133) · [Notification IPC](../../apps/desktop/electron/notification-ipc.ts#L33-L149)

Bundled Desktop extensions include Bot Mode, Kanban and Radio; core supplies the preview directive. Plugin card notes carry required fallback text and optional directive metadata. An unknown claim uses text. A crashing claimed directive can use an isolated retry warning. Tool media matches the actual path and owning tool package, retains default media on an absent/failing claim and needs provenance in the retained window. No active bundled claim for this particular extension was located. Arbitrary third-party output remains conditional. [Bundled discovery](../../apps/desktop/src/contrib/plugins.ts#L21-L91) · [Directive selection](../../apps/desktop/src/components/assistant-ui/thread/plugin-card.tsx#L13-L31) · [Media owner](../../apps/desktop/src/lib/tool-media-renderers.ts#L264-L294)

Stock dashboard mounts real Ink over PTY, with a React sidebar and chrome, plus Windows ConPTY when available. Embedded chat can be disabled or overridden by a dashboard plugin. Browser-hosted Desktop is the React chat and negotiates browser/OS-specific access. ACP uses its declared form for open, enum and multi-choice queries when advertised and a narrower choice/Skip fallback otherwise. Dismissing clarification can send Skip, while dismissal of approval can leave its owner waiter open. Ordinary chat and tool output are protocol updates; the editor renders those itself. Telegram native toggles and Send differ from Discord/Slack one-tap and Other, while shared formatted text handles multiple indices or labels. Mocked adapter tests prove the checked request and callback behavior. [Dashboard route](../../web/src/App.tsx#L768-L795) · [PTY host](../../hermes_cli/web_server_chat.py#L29-L43) · [Webapp build](../../scripts/build/webapp.mjs#L67-L99) · [ACP form](../../acp_adapter/elicitation.py#L13-L71) · [Telegram multi-select](../../plugins/platforms/telegram/telegram_clarify_multi.py#L19-L108)

## Machine inventory validation

Pinned tree reconstruction independently matched 28,472 paths and its SHA-256 inventory digest. TypeScript 6.0.3 parsed 5,568 pinned JavaScript/TypeScript inputs under the original scan rules. All 104 original stable IDs and 16 families remain; four variants were added for 108. The 80 declared events and eight additional canonical IDs remain separate from 16 server requests. There are 127 unique event/update strings across the inspected projections, 68 named tool registrations and 27 interactive variants. The original 94 selected renderer names correspond to **96 definitions** because MarkdownImage and MarkdownLink are each defined in two distinct modules. They are valid independent definitions.

The verifier checked every response field and confidence label, unique IDs, nonempty transitions/surfaces, response and interactive edges, registered event schemas, client method names, source/reference ranges and Markdown row parity. The 19 canonical method entries previously lacking locations resolve to real tuple-registered declarations. The one directory-only Kanban reference was narrowed to actual source. `agent.step` remains an explicitly unresolved renderer join. Additional producer/environment/extension limits remain in the source and test evidence below. The 325 ranged files and 346 referenced files in the original ledger were recountable; the verification does not assign whole-file status to those baseline numbers.

## Fixture and test results

58 fixtures link to 46 response IDs across 11 families. Remaining interface families use the named source and existing protocol tests, with their fixture adapter work still open. Selected Desktop fixtures exercise actual intake; fallback and stored-history checks run through its existing model and normalizer. Additional Python tests validate the schema, registered wire payloads, owner-only extensions, ordering and correlation, and exercise replay and bounded results. Test evidence from the original session remains historical and is not included here.

| Run | Passed | Failed | Skipped |
|---|---:|---:|---:|
| Gateway and provider checks | 118 | 0 | 0 |
| Owner controls, child and MCP forms | 62 | 0 | 0 |
| Stop, reasoning and saved/late state | 82 | 0 | 0 |
| ACP, PTY, CLI and scheduler | 34 | 0 | 0 |
| Fixture schema, wire, replay and size | 61 | 0 | 0 |
| Desktop Vitest | 69 | 0 | 0 |
| Ink Vitest | 17 | 0 | 0 |
| Dashboard Vitest | 22 | 0 | 0 |
| Native Electron loopback diagnostic | 0 | 1 | 0 |
| Final focused suites, deduplicated by test file | 437 | 0 | 0 |

The focused suite total counts 437 distinct passing assertions. Four repeated Python file runs and preliminary/intermediate reruns are excluded from that total. The baseline's previously reported 277 passes are historical. The Python runner uses the pinned test interpreter with a disposable scratch-root shim for read-only /var/tmp; it executes the existing isolated runner otherwise. Desktop and Ink use the pinned Node and pnpm dependencies. The dashboard test uses jsdom, with its existing canvas warnings.

Electron 44.10.2 was downloaded to the temporary work area and verified against the dependency checksum. Its sandbox required unavailable host support. The separate headless loopback diagnostic used the pinned upstream Electron with an isolated profile and sandbox disabled for that test process. Its hidden-preview operation timed out. This failed diagnostic is recorded separately from the focused suite total. Packaged Desktop and external user installs were not exercised.

### Exact test selections

The Python command sets below show the resolved file lists. Named logs are local working evidence. The JS selections start from their package directories, using the pinned Node on PATH.

```bash
HERMES_PYTHON=/workspace/work/audit-test-python \
  bash scripts/run_tests.sh -j 3 --file-retries 0 \
    tests/gateway/test_local_viewer_clarify_batch.py \
    tests/gateway/test_clarify_lock_owner.py \
    tests/gateway/test_clarify_lock_keeps_locked_answers.py \
    tests/gateway/test_session_subagent_transcript.py \
    tests/gateway/test_session_subagent_transcript_scope.py \
    tests/gateway/test_server_request_resume_replay.py \
    tests/tui_gateway/test_show_reasoning_display_gate.py \
    tests/tui_gateway/test_approval_cancelled_on_reap.py \
    tests/tui_gateway/test_tui_gateway_event_replay.py \
    tests/agent/test_streamed_reasoning_details.py \
    tests/gateway/test_telegram_clarify_multiselect.py \
    tests/gateway/test_discord_clarify_buttons.py \
    tests/gateway/test_slack_clarify_buttons.py \
    tests/tui_gateway/contracts/test_generated.py

HERMES_PYTHON=/workspace/work/audit-test-python \
  bash scripts/run_tests.sh -j 2 --file-retries 0 \
    tests/gateway/test_clarify_lock_owner.py \
    tests/gateway/test_managed_worker_clarify_timeout.py \
    tests/gateway/test_tui_approval_redaction.py \
    tests/tools/mcp/test_mcp_elicitation_form.py \
    tests/tools/mcp/test_mcp_elicitation_callbacks.py \
    tests/gateway/test_session_subagent_transcript.py \
    tests/gateway/test_session_subagent_transcript_scope.py

HERMES_PYTHON=/workspace/work/audit-test-python \
  bash scripts/run_tests.sh -j 2 --file-retries 0 \
    tests/gateway/test_canonical_stop_hard_cancel.py \
    tests/gateway/test_unviewed_completion_notes.py \
    tests/gateway/test_session_transcript_snapshot.py \
    tests/gateway/test_local_viewer_reasoning.py \
    tests/agent/test_streamed_reasoning_details.py

HERMES_PYTHON=/workspace/work/audit-test-python \
  bash scripts/run_tests.sh -j 2 --file-retries 0 \
    tests/acp_adapter/test_gateway_editor_clarify.py \
    tests/acp_adapter/test_gateway_replay_gap.py \
    tests/hermes_cli/test_pty_keepalive_ws.py \
    tests/hermes_cli/test_stream_json.py \
    tests/gateway/test_kanban_notifier_wake_only_ordering.py

HERMES_PYTHON=/workspace/work/audit-test-python \
  bash scripts/run_tests.sh -j 1 --file-retries 0 \
    tests/tui_gateway/test_chat_response_surface_fixtures.py

# apps/desktop
node_modules/.bin/vitest run --project ui --maxWorkers 3 \
  src/app/session/hooks/use-message-stream/chat-response-fixtures.test.tsx \
  src/components/assistant-ui/clarify/clarify-set-form.test.tsx \
  src/app/session/hooks/approval-card-waiting.test.tsx \
  src/app/session/hooks/use-message-stream/gateway-event/tools-subagent-interrupt.test.ts \
  src/app/chat/composer/status-stack/subagent-hydration.test.tsx \
  src/components/assistant-ui/tool-media-slot.test.tsx \
  src/app/session/hooks/use-message-stream/replay-gap.test.tsx \
  src/components/assistant-ui/markdown-text.reasoning.test.tsx

# ui-tui — after pnpm run build:ink
node_modules/.bin/vitest run --maxWorkers 2 \
  src/__tests__/approvalPromptPaging.test.tsx src/__tests__/clarifyBatchReconnect.test.tsx \
  src/__tests__/clarifyTranscript.test.ts src/__tests__/reasoning.test.ts src/__tests__/replayGapReattach.test.tsx

# web
node_modules/.bin/vitest run --maxWorkers 2 src/pages/ChatPage.test.tsx

# apps/desktop, isolated loopback diagnostic
timeout 38 /workspace/work/verify-electron/dist/electron --no-sandbox \
  --ozone-platform=headless electron/preview-activity-native-fixture
```


## Development compatibility delta

Read-only inspection confirmed that development advanced from the source pin to `7711eb5f17d7099f64f828bb3d9faa2ba358ceaf`. The optional receipt-bound Linux entry verifies installation context, reports success on stdout or refusal on stderr, then exits. The development diff changes the bundle entry selection and adds a probe test; it does not modify app chat dispatch, message/permission schemas, subagent routes, provider projections, or storage modules. A release can therefore still fail before reaching chat via this optional entry, and follow-up must exercise the real startup route once it proceeds into the chat runtime. [Four-file development diff](https://github.com/lumesky-nox/elnox-lab/compare/650ced15994d8afe345c0a428183676cf35239ca...7711eb5f17d7099f64f828bb3d9faa2ba358ceaf)

## Remaining work before changing action surfaces

1. Make the expired-lock fixture a regression gate on any replacement clarification card, checking real owner and local acknowledgement separately. Verify duplicate rejection after reconnect and owner switch.
2. Use an isolated packaged Desktop run to check native notification action routing, OS prompts, read-only terminal output, and preview focus across windows. Keep evidence specific to the real package and backend route.
3. Preserve the legacy folder/site schema and viewer controls. Establish a current emitter, enforced grant lifetime and forwarded deny reason before claiming end-to-end support. Verify private credential paths and connector actions independently.
4. Keep live child controls and late child results in scope. Test the parent read if a stock saved-child view is introduced. Preserve current generic fallback and explicit unknown outcomes as optional providers, plugins and adapters expand.

## Verification source ledger

162 unique pinned files were reopened at the listed ranges, including 13 test or harness files. The ledger excludes AST-only index hits and counts a shared file once.

| Pinned path | Opened ranges | Evidence | Verified scope |
|---|---|---|---|
| `acp_adapter/elicitation.py` | 13–71, 17–71 | Implementation | True editor form versus permission options. / Host and protocol identity |
| `acp_adapter/gateway_reply.py` | 34–93, 131–144 | Implementation | Host and protocol identity |
| `acp_adapter/gateway_server.py` | 950–1051, 1141–1222, 1141–1223 | Implementation | Request dedupe and form/editor response to owner. / Host and protocol identity |
| `acp_adapter/server.py` | 167–207, 285–294 | Implementation | Host and protocol identity |
| `agent/agent_runtime_helpers.py` | 1017–1050 | Implementation | Permissive inbound reasoning-detail extraction. |
| `agent/bedrock_adapter.py` | 1162–1202 | Implementation | Reasoning, persistence and generic tool display |
| `agent/codex_runtime.py` | 919–935, 1041–1050 | Implementation | Reasoning, persistence and generic tool display |
| `agent/managed_worker.py` | 244–346, 429–468 | Implementation | Remote prompt callback, no direct reasoning event, process result channels. |
| `agent/stream_delivery.py` | 430–494 | Implementation | Inline tag recovery and fencing. |
| `agent/subagents/sessions.py` | 1–7, 17–39, 42–89 | Implementation | Child identity, finished histories and interruption |
| `agent/tool_executor.py` | 735–775 | Implementation | MCP callback bound to active call. |
| `agent/transports/anthropic.py` | 71–113 | Implementation | Ordered signed/redacted carrier. |
| `agent/transports/codex.py` | 603–639 | Implementation | Effort/summary/encrypted include gates. |
| `agent/transports/codex_app_server_session.py` | 707–782 | Implementation | Command/patch/general permissions and elicitation decision table. |
| `agent/turn_response_intake.py` | 116–166 | Implementation | Readable preview, child first line and dedup. |
| `approval/clarify_gateway.py` | 140–245 | Implementation | Messaging surfaces |
| `approval/gate.py` | 149–187, 149–188, 407–517, 988–1031, 988–1091, 1228–1300, 1370–1429, 1393–1429 | Implementation | Scope and command permission result. / Clarification and permission joins |
| `approval/prompt.py` | 296–354 | Implementation | One-time MCP consent when no real form. |
| `approval/write_approval.py` | 1–13, 66–140, 169–251 | Implementation | Durable staged input and memory inline consent. |
| `apps/desktop/electron/notification-ipc.test.ts` | 47–136 | Test assertions | Read tests and remaining limits |
| `apps/desktop/electron/notification-ipc.ts` | 33–149 | Implementation | Native Desktop bridges |
| `apps/desktop/electron/preload.ts` | 365–366, 631–642 | Implementation | Native Desktop bridges |
| `apps/desktop/electron/preview-activity-native.test.mjs` | 1–100 | Test source | Native isolated fixture and loopback page |
| `apps/desktop/src/api/canonical-protocol.ts` | 40–49, 559–571, 769–786 | Implementation | Clarification and permission joins |
| `apps/desktop/src/api/client.ts` | 107–210, 471–478, 525–544 | Implementation | Clarification and permission joins; Read tests and remaining limits |
| `apps/desktop/src/app/agents/index.tsx` | 159–212, 342–438 | Implementation | Group IDs and finished disclosure without stored navigation. / Child identity, finished histories and interruption |
| `apps/desktop/src/app/chat/composer/status-stack/subagent-controls.tsx` | 15–53 | Implementation | Explicit owner/child control and failure feedback. |
| `apps/desktop/src/app/chat/composer/status-stack/subagent-section.tsx` | 21–101 | Implementation | Live-only composer detail. / Child identity, finished histories and interruption |
| `apps/desktop/src/app/chat/composer/status-stack/subagent-transcript.tsx` | 15–79, 22–79 | Implementation | Live tail and owner-safe polling. / Child identity, finished histories and interruption |
| `apps/desktop/src/app/chat/composer/status-stack/use-subagent-snapshot.ts` | 13–88 | Implementation | Child identity, finished histories and interruption |
| `apps/desktop/src/app/contrib/controller.tsx` | 344–356 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/app/contrib/hooks/use-desktop-integrations.ts` | 339–406 | Implementation | Native Desktop bridges |
| `apps/desktop/src/app/right-sidebar/terminal/agent-terminal-stream.ts` | 29–49, 69–169 | Implementation | Native Desktop bridges |
| `apps/desktop/src/app/right-sidebar/terminal/terminals.ts` | 339–379, 511–535 | Implementation | Native Desktop bridges |
| `apps/desktop/src/app/right-sidebar/terminal/use-agent-terminal.ts` | 176–194 | Implementation | Native Desktop bridges |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/approval-request.ts` | 22–125 | Implementation | Clarification and permission joins |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/desktop-bridge.reaction.test.ts` | 49–94 | Test assertions | Read tests and remaining limits |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/desktop-bridge.ts` | 10–133 | Implementation | Native Desktop bridges |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/index.ts` | 85–146, 204–258, 269–321 | Implementation | Native Desktop bridges |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/input-requests.ts` | 58–121, 125–264 | Implementation | Clarification and permission joins; Plugin output contracts and active consumers |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/lifecycle.ts` | 181–225 | Implementation | Ink, classic CLI and replay verification |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/message-stream.ts` | 101–129, 302–345, 302–411 | Implementation | Reasoning available vs delta and distinct MoA. / Reasoning, persistence and generic tool display |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/plugin-card.ts` | 11–43 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/server-requests.ts` | 137–219, 260–349, 819–835, 839–904 | Implementation | Clarification and permission joins |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/status.ts` | 203–222, 269–290 | Implementation | Ink, classic CLI and replay verification |
| `apps/desktop/src/app/session/hooks/use-message-stream/gateway-event/tools.ts` | 223–247 | Implementation | Child identity, finished histories and interruption |
| `apps/desktop/src/app/session/hooks/use-message-stream/index.ts` | 569–622, 590–623 | Implementation | Replace and preserved order semantics. / Reasoning, persistence and generic tool display |
| `apps/desktop/src/app/session/hooks/use-message-stream/late-tool-events.test.tsx` | 40–150 | Test source | Late/missing tool event assertions |
| `apps/desktop/src/app/session/hooks/use-message-stream/segment-identity-replay.test.tsx` | 15–90 | Test source | Existing replay test assertions |
| `apps/desktop/src/app/session/hooks/use-message-stream/segment-identity.ts` | 29–81 | Implementation | Ink, classic CLI and replay verification |
| `apps/desktop/src/app/session/hooks/use-message-stream/test-harness.tsx` | 20–105 | Test source | Existing Desktop hook driver |
| `apps/desktop/src/app/session/hooks/use-session-actions/restore-pending-clarify.ts` | 11–99 | Implementation | Clarification and permission joins |
| `apps/desktop/src/components/assistant-ui/catalog-install-tool.tsx` | 82–145, 152–219 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/components/assistant-ui/clarify/index.tsx` | 21–115 | Implementation | Clarification and permission joins; Read tests and remaining limits |
| `apps/desktop/src/components/assistant-ui/clarify/pending.tsx` | 77–283 | Implementation | Clarification and permission joins; Read tests and remaining limits |
| `apps/desktop/src/components/assistant-ui/clarify/settled.tsx` | 13–56 | Implementation | Clarification and permission joins |
| `apps/desktop/src/components/assistant-ui/thread/message-parts.tsx` | 137–201, 230–265, 370–482 | Implementation | Reasoning, persistence and generic tool display |
| `apps/desktop/src/components/assistant-ui/thread/plugin-card.test.tsx` | 76–118, 153–182 | Test assertions | Read tests and remaining limits |
| `apps/desktop/src/components/assistant-ui/thread/plugin-card.tsx` | 13–31 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/components/assistant-ui/thread/system-message.tsx` | 90–115, 190–229 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/components/assistant-ui/tool-media-slot.test.tsx` | 163–214 | Test assertions | Read tests and remaining limits |
| `apps/desktop/src/components/assistant-ui/tool-media-slot.tsx` | 57–146 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/components/assistant-ui/tool/approval.tsx` | 381–496, 561–686 | Implementation | Clarification and permission joins |
| `apps/desktop/src/components/assistant-ui/tool/fallback-model.test.ts` | 520–574 | Test assertions | Reasoning, persistence and generic tool display |
| `apps/desktop/src/components/assistant-ui/tool/fallback-model/index.ts` | 663–745, 1097–1141, 1494–1534 | Implementation | Generic semantic assumption and result unavailable. |
| `apps/desktop/src/components/assistant-ui/tool/fallback.tsx` | 129–195, 371–449, 1148–1175 | Implementation | Reasoning, persistence and generic tool display |
| `apps/desktop/src/components/assistant-ui/transcript-directive.tsx` | 41–83, 122–185 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/contrib/plugins.ts` | 21–91 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/contrib/react/boundary.tsx` | 38–69 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/lib/browser-desktop-bridge.ts` | 174–226, 238–246 | Implementation | Host and protocol identity |
| `apps/desktop/src/lib/chat-messages/hydration.ts` | 379–397, 633–671, 635–654 | Implementation | Compact stored reasoning part. / Ink, classic CLI and replay verification; Reasoning, persistence and generic tool display |
| `apps/desktop/src/lib/chat-messages/parts.ts` | 16–112, 35–112, 559–635, 628–635 | Implementation | Typed nested vs permissive top-level detail extraction. / Reasoning, persistence and generic tool display |
| `apps/desktop/src/lib/host-capabilities.ts` | 19–84 | Implementation | Host and protocol identity |
| `apps/desktop/src/lib/tool-media-renderers.ts` | 264–294, 354–419 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/lib/tool-result-metadata.ts` | 13–40 | Implementation | Parse result or retain derived hints separately. |
| `apps/desktop/src/plugins/hermes-bots/plugin.tsx` | 113–149 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/plugins/kanban/plugin.tsx` | 81–168 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/plugins/radio/plugin.js` | 683–698 | Implementation | Plugin output contracts and active consumers |
| `apps/desktop/src/store/clarify.ts` | 226–389 | Implementation | Clarification and permission joins; Read tests and remaining limits |
| `apps/desktop/src/store/native-notifications.ts` | 133–164, 293–320, 445–484 | Implementation | Native Desktop bridges |
| `apps/desktop/src/store/pane-focus.ts` | 14–49 | Implementation | Native Desktop bridges |
| `apps/desktop/src/store/prompts.ts` | 510–544 | Implementation | Clarification and permission joins |
| `apps/desktop/src/store/subagents.ts` | 149–240, 244–319, 333–376 | Implementation | Child identity, finished histories and interruption |
| `apps/shared/src/json-rpc-channel.ts` | 488–530 | Implementation | Ink, classic CLI and replay verification |
| `apps/shared/src/json-rpc-gateway.ts` | 236–242, 603–711 | Implementation | Ink, classic CLI and replay verification; Read tests and remaining limits |
| `gateway/local_desktop_ui.py` | 90–137 | Implementation | Native Desktop bridges |
| `gateway/local_viewer_events.py` | 34–73, 90–161, 116–161 | Implementation | Late child events and canonical reasoning/MoA filter. / Child identity, finished histories and interruption; Reasoning, persistence and generic tool display |
| `gateway/platforms/base.py` | 2730–2766, 2792–2819 | Implementation | Messaging surfaces |
| `gateway/plugin_cards.py` | 51–118 | Implementation | Plugin output contracts and active consumers |
| `gateway/plugin_messages.py` | 96–131 | Implementation | Plugin output contracts and active consumers |
| `gateway/run_notifications.py` | 147–174, 1583–1634 | Implementation | Coalescing/sibling IDs and per-profile recovery. |
| `gateway/run_turn_progress.py` | 97–124 | Implementation | Canonical-only aliases on tool result |
| `gateway/run_turn_runner.py` | 634–674, 676–685, 676–714, 800–883 | Implementation | Finite vs interactive routing before asking. / Messaging surfaces |
| `gateway/session_ancillary.py` | 226–276, 251–276, 427–452, 628–649 | Implementation | Roster/stop/live tail. / Child identity, finished histories and interruption |
| `gateway/session_authority.py` | 997–1027, 1096–1150 | Implementation | Turn stop, generation and request authorization. |
| `gateway/session_clarify_batch.py` | 13–42 | Implementation | Batch wire adapter. / Read tests and remaining limits |
| `gateway/session_clarify_lock.py` | 15–38 | Implementation | Stale, invalid and lock replies. / Read tests and remaining limits |
| `gateway/session_cli_turn.py` | 20–89, 167–188 | Implementation | Explicit per-admission batch gating. |
| `gateway/session_completion_notes.py` | 27–38, 63–98, 113–146 | Implementation | Post-parent FIFO wake/notes with scope. / Plugin output contracts and active consumers |
| `gateway/session_controls.py` | 772–792, 828–845 | Implementation | Distinct history and prompt/replay snapshots. |
| `gateway/session_events.py` | 60–138 | Implementation | Ordered stream replay and catch-up handoff. |
| `gateway/session_managed_worker.py` | 380–417, 733–769 | Implementation | Validated managed frames, remote responders. |
| `gateway/session_pending_controls.py` | 1–5, 13–112, 41–52, 63–111 | Implementation | Single prompt/command shape, generation, post-answer distinction. / Clarification and permission joins |
| `gateway/session_server_requests.py` | 112–146, 183–225 | Implementation | Fanout registry, reconnect, withdrawal. |
| `gateway/session_stored_reads.py` | 281–292, 349–408, 476–503, 484–512 | Implementation | Display page, oversized-row and child routing. / Child identity, finished histories and interruption |
| `gateway/session_tool_events.py` | 4–30 | Implementation | Canonical per-call limits. |
| `gateway/session_transcript_subagent.py` | 19–67 | Implementation | Parent profile, live/finished child, cursor read. / Child identity, finished histories and interruption |
| `gateway/session_viewer_close.py` | 71–88 | Implementation | Explicit close stops its own child work. |
| `gateway/stream_consumer.py` | 688–709 | Implementation | Messaging surfaces |
| `gateway/stream_consumer_transport.py` | 350–409 | Implementation | Messaging surfaces |
| `hermes_cli/cli_modal_mixin.py` | 1012–1113 | Implementation | Ink, classic CLI and replay verification |
| `hermes_cli/cli_single_query.py` | 149–205 | Implementation | Ink, classic CLI and replay verification |
| `hermes_cli/gateway_agent.py` | 1133–1234, 1527–1559 | Implementation | Ink, classic CLI and replay verification |
| `hermes_cli/main.py` | 1477–1503 | Implementation | Ink, classic CLI and replay verification |
| `hermes_cli/plugins_capability_ctx.py` | 122–132 | Implementation | Plugin output contracts and active consumers |
| `hermes_cli/web_routers/chat_ws.py` | 475–495, 580–629 | Implementation | Host and protocol identity |
| `hermes_cli/web_server_chat.py` | 29–43, 492–567 | Implementation | Host and protocol identity |
| `hermes_cli/web_server_surface.py` | 59–104 | Implementation | Host and protocol identity |
| `hermes_cli/write_approval_commands.py` | 17–31, 64–100, 145–163 | Implementation | Pending list, approval only consumes successful writes, rejection and skill diff. |
| `plugins/platforms/discord/adapter.py` | 3188–3259, 5446–5472, 5520–5574, 6545–6660 | Implementation | Messaging surfaces |
| `plugins/platforms/discord/adapter_exec_approval_view.py` | 16–151 | Implementation | Messaging surfaces |
| `plugins/platforms/discord/adapter_vault_code.py` | 41–99 | Implementation | Ink, classic CLI and replay verification |
| `plugins/platforms/slack/adapter.py` | 2435–2526, 5065–5085, 5505–5555, 5557–5632, 5727–5766, 5768–5843 | Implementation | Messaging surfaces |
| `plugins/platforms/slack/adapter_vault_code.py` | 126–179 | Implementation | Ink, classic CLI and replay verification |
| `plugins/platforms/telegram/adapter.py` | 3721–3731, 3844–3861, 3881–3901, 4347–4384, 4443–4497 | Implementation | Messaging surfaces |
| `plugins/platforms/telegram/telegram_clarify_multi.py` | 19–108 | Implementation | Messaging surfaces |
| `plugins/platforms/telegram/telegram_vault_code.py` | 84–115, 144–188 | Implementation | Ink, classic CLI and replay verification |
| `scripts/build/webapp.mjs` | 67–99 | Implementation | Host and protocol identity |
| `tests/acp_adapter/test_gateway_editor_clarify.py` | 50–104 | Test assertions | Read tests and remaining limits |
| `tests/gateway/test_session_subagent_transcript.py` | 41–94 | Test assertions | Child identity, finished histories and interruption |
| `tests/gateway/test_session_subagent_transcript_scope.py` | 49–87 | Test assertions | Child identity, finished histories and interruption |
| `tests/gateway/test_telegram_clarify_multiselect.py` | 68–127 | Test assertions | Read tests and remaining limits |
| `tools/clarify_tool.py` | 19–47, 50–112, 115–151 | Implementation | Clarification and permission joins |
| `tools/connectors/catalog_tool.py` | 102–145 | Implementation | Plugin output contracts and active consumers |
| `tools/file_tools_write_guards.py` | 350–421 | Implementation | Input-specific write approval through shared gate. |
| `tools/focus_pane_tool.py` | 11–21 | Implementation | Native Desktop bridges |
| `tools/mcp/elicitation_form.py` | 1–141, 249–343 | Implementation | Real defaults/required, retry and consent branches. |
| `tools/mcp/sampling.py` | 351–403 | Implementation | Form, affirmative fallback, timeout and decline. |
| `tools/react_to_message_tool.py` | 29–69 | Implementation | Native Desktop bridges |
| `tui_gateway/change_watcher.py` | 485–501, 513–535 | Implementation | Scheduler invalidation |
| `tui_gateway/contracts/canonical_sessions.py` | 304–382 | Implementation | Fixture request and replay result contracts |
| `tui_gateway/contracts/canonical_stored_reads.py` | 15–56 | Implementation | Fixture stored read shape |
| `tui_gateway/contracts/connectors_operation.py` | 199–301 | Implementation | Connection operation fixture |
| `tui_gateway/contracts/events.py` | 137–198, 265–309, 421–492, 628–701, 742–804 | Implementation | Fixture notification field contract |
| `tui_gateway/contracts/prompt_voice.py` | 267–288 | Implementation | Lock shape, nullable arbitrary JSON answer. |
| `tui_gateway/contracts/server_requests.py` | 36–63, 169–238, 187–232, 248–264 | Implementation | Clarification and permission joins / Fixture interactive request shapes |
| `tui_gateway/contracts/tools_commands.py` | 285–334 | Implementation | Staged write review result fixture |
| `tui_gateway/hosted_room_member_activity.py` | 126–147 | Implementation | Reasoning, persistence and generic tool display |
| `tui_gateway/methods_prompt.py` | 1369–1383 | Implementation | Clarification and permission joins |
| `tui_gateway/server.py` | 575–584, 620–638, 639–651, 639–725, 706–719, 960–979 | Implementation | Legacy queue-backed approval and sidecar batch. / Clarification and permission joins / Global broadcast and fixture session scope |
| `tui_gateway/session_history.py` | 275–373 | Implementation | Compact assistant and tool projection omission. |
| `tui_gateway/session_notifications.py` | 909–931 | Implementation | Native Desktop bridges |
| `tui_gateway/tool_progress.py` | 396–403, 406–418, 507–516 | Implementation | Reasoning, persistence and generic tool display |
| `ui-tui/src/app/createGatewayEventHandler.ts` | 1289–1306, 1508–1556 | Implementation | Reasoning, persistence and generic tool display |
| `ui-tui/src/app/createServerRequestHandler.ts` | 56–164 | Implementation | Ink, classic CLI and replay verification |
| `ui-tui/src/app/gatewayCanonicalEvents.ts` | 53–159 | Implementation | Ink, classic CLI and replay verification |
| `ui-tui/src/app/turnController.ts` | 816–932 | Implementation | Reasoning, persistence and generic tool display |
| `ui-tui/src/app/useMainApp.ts` | 931–945 | Implementation | Read tests and remaining limits |
| `ui-tui/src/domain/messages.ts` | 43–54 | Implementation | Plugin output contracts and active consumers |
| `web/src/App.tsx` | 768–795 | Implementation | Host and protocol identity |
| `web/src/components/ChatSidebar.tsx` | 391–449 | Implementation | Host and protocol identity |
| `web/src/pages/ChatPage.tsx` | 499–531, 1208–1252, 1320–1353 | Implementation | Host and protocol identity |
