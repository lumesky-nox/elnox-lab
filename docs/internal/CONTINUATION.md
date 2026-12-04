# Resume elnox engineering

Read [NEXT_SESSION.md](NEXT_SESSION.md) and [OWNER_ACTIONS.md](OWNER_ACTIONS.md) at takeover. Update owner-dependent findings as they arise or resolve. The owner-authorized High review selected the contract in [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md).

Use the elnox-development branch. On a fresh clone run `git fetch origin` and `git switch elnox-development`. Inspect `git status -sb`, `git remote -v`, `git log -5 --oneline` and existing edits. Read README.md, this file, PROJECT_STATE.md, SESSION_LOG.md and BLOCKERS.md before touching source. Verify against Git and test evidence, then consult the focused technical documents. Add the upstream remote from UPSTREAM.md if absent.

- Completed — latest implementation commit `211ea2093c` on `elnox-development`. CLI/TUI and desktop/web branding, MORPHY's stock identity and the getting-started guide are implemented. The original source is Hermes v0.23.6 at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.
- Verified — scoped Python and JavaScript regressions, source builds, Linux product command isolation, source TUI and mock-provider dashboard PTY. The prior Chromium result verified the minimal sandboxed Electron fixture. See TEST_RESULTS.md for failures, retries and skips.
- Completed — checked Linux fixture handoff for an interactive TUI, a one-shot CLI prompt and text ACP over stdio. The local mock-provider worker discards its session state on orderly exit. The five optional starter distributions install through the existing source profile installer. The combined runtime regression passed 79 tests with six skips. The starter-profile scope passed 74 tests with one skip. See NEXT_SESSION.md and TEST_RESULTS.md.
- Pending — checked canonical gateway attachment, persistent Linux sessions, production desktop startup, native package verification and independent distribution.
- Blocked — Windows and macOS packaged launch until native platform verification. Production mutation and release work still require the contract and owner-dependent prerequisites in BLOCKERS.md and OWNER_ACTIONS.md.

At every subsystem, test milestone, significant discovery, stage transition or interruption, update this file and related evidence, check status, commit coherent changes and push to origin/elnox-development. Checkpoint substantial progress about every 20–30 minutes. Only validated work is complete.

## Reasoning and delegation policy

Use GPT-6.2 Astra Medium by default for inspection, implementation, tests and debugging. Reuse recorded evidence and keep tool output focused. Maintain audit coverage and report failures and verification gaps. Limit concurrent subagents to two. Obtain owner approval before exceeding two and assign distinct scopes.

When High reasoning would materially improve a decision, stop the affected task at a recoverable point. Record evidence, uncertainty and exact next actions here and in the relevant technical document. Inspect Git status, commit and push coherent work where appropriate. Explain why Medium is insufficient and what High would resolve, explicitly ask the owner to switch to GPT-6.2 Astra High, and wait for the owner's decision before resuming that task. Independent safe work can continue. Once the issue is resolved, explicitly recommend returning to Astra Medium.

The most recent owner directive selected GPT-6.2 Sol High for functional Linux integration. Apply the standing default above for subsequent sessions unless the owner selects a model for that task. Preserve application and user state during independent verification.
