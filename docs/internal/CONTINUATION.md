# Resume elnox engineering

Read [NEXT_SESSION.md](NEXT_SESSION.md) and [OWNER_ACTIONS.md](OWNER_ACTIONS.md) at takeover. Update owner-dependent findings as they arise or resolve. The owner-authorized High review selected the contract in [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md).

Use the elnox-development branch. On a fresh clone run `git fetch origin` and `git switch elnox-development`. Inspect `git status -sb`, `git remote -v`, `git log -5 --oneline` and existing edits. Read README.md, this file, PROJECT_STATE.md, SESSION_LOG.md and BLOCKERS.md before touching source. Verify against Git and test evidence, then consult the focused technical documents. Add the upstream remote from UPSTREAM.md if absent.

- Completed — gateway lifecycle implementation at `a3534174c3` on `elnox-development`. CLI/TUI and desktop/web branding, Fenko's stock identity and the getting-started guide are implemented. The original source is Hermes v0.23.6 at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.
- Verified — scoped Python and JavaScript regressions, source builds, Linux product command isolation, source TUI and mock-provider dashboard PTY. The prior Chromium result verified the minimal sandboxed Electron fixture. See TEST_RESULTS.md for failures, retries and skips.
- Completed — receipt-checked disposable Linux gateway with an owned canonical authority and scoped tickets. Interactive TUI, one-shot CLI and ACP use the same checked launch path. A stock Hermes turn and an elnox turn completed in separate installations during the same interval. The five optional starter distributions continue to use the existing source profile installer. See NEXT_SESSION.md and TEST_RESULTS.md.
- Verified — disposal after launcher death while a reply streams or stalls, next-launch reaping of owned abandoned generations, and active ACP cancellation with a subsequent turn. Unmarked historical scratch entries remain outside automatic cleanup.
- Completed — owned Linux source installation and protected roster operations. The v2 seed creates Fenko, scout, echo and null in order. The receipt protects Fenko and makes specialist selections per launch. See [NEXT_SESSION.md](NEXT_SESSION.md) for the offline v1 migration and verification.
- Verified in an enrolled, installed mock runtime — retained CLI/ACP/Ink restart and resume, profile rename, clean terminal exit, active cancellation and separate stock Hermes operation. Ordinary source installation still stages no engine runtime dependency tree.
- Verified — current Linux roster installation and migration, including 16 transaction cases and a live pre-migration conversation resumed under `null`. The five retained runtime cases and the scoped disposable follow-up passed. See [TEST_RESULTS.md](TEST_RESULTS.md#default-agent-identity-migration).
- Verified — the build-bound Desktop startup probe now checks live `/api/status` with fresh native authority and the existing health/profile reads. See [TEST_RESULTS.md](TEST_RESULTS.md#owned-desktop-startup-status).
- Verified — two real controlled Electron launches in the offline namespace-capable Debian guest used the same enrolled Fenko partition and sandboxed renderer. Focused Linux admission and app-shim results are separate. [Evidence](TEST_RESULTS.md#native-window-and-gateway-verification)
- Verified in one real native launch — the controlled window used the enrolled state lease, verified singleton and parent-bound control socket to start the owned broker. Same-installation repeat and crash acceptance remain open. The [test ledger](TEST_RESULTS.md#native-window-and-gateway-verification) records each guest and host result.
- Blocked — pushing the latest evidence commits requires refreshed GitHub write access. Preserve the local development branch and compare it with the remote before resuming. [Handoff](NEXT_SESSION.md)
- Pending — read-only early configuration from the admitted profile before considering inherited main. Full production startup, runtime enrollment, native packages and distribution have separate gates. [Handoff](NEXT_SESSION.md)
- Blocked — Windows and macOS packaged launch until native platform verification. Production mutation and release work still require the contract and owner-dependent prerequisites in BLOCKERS.md and OWNER_ACTIONS.md.

At every subsystem, test milestone, significant discovery, stage transition or interruption, update this file and related evidence, check status, commit coherent changes and push to origin/elnox-development. Checkpoint substantial progress about every 20–30 minutes. Only validated work is complete.

## Reasoning and delegation policy

Use GPT-6.2 Astra Medium by default for inspection, implementation, tests and debugging. Reuse recorded evidence and keep tool output focused. Maintain audit coverage and report failures and verification gaps. Limit concurrent subagents to two. Obtain owner approval before exceeding two and assign distinct scopes.

When High reasoning would materially improve a decision, stop the affected task at a recoverable point. Record evidence, uncertainty and exact next actions here and in the relevant technical document. Inspect Git status, commit and push coherent work where appropriate. Explain why Medium is insufficient and what High would resolve, explicitly ask the owner to switch to GPT-6.2 Astra High, and wait for the owner's decision before resuming that task. Independent safe work can continue. Once the issue is resolved, explicitly recommend returning to Astra Medium.

The most recent owner directive selected GPT-6.2 Sol High for functional Linux integration. Apply the standing default above for subsequent sessions unless the owner selects a model for that task. Preserve application and user state during independent verification.
