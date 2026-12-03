# Resume elnox engineering

Read [OWNER_ACTIONS.md](OWNER_ACTIONS.md) at takeover. Update it as owner-dependent findings arise or resolve, and include it in every handoff. The owner-authorized High review selected the contract in [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md). Resume Main on Medium.

Use the elnox-development branch. On a fresh clone run `git fetch origin` and `git switch elnox-development`. Inspect `git status -sb`, `git remote -v`, `git log -5 --oneline` and existing edits. Read README.md, this file, PROJECT_STATE.md, SESSION_LOG.md and BLOCKERS.md before touching source. Verify against Git and test evidence, then consult the focused technical documents. Add the upstream remote from UPSTREAM.md if absent.

- Completed — verified full-history source import and recovered Main, Alt 1 and Alt 2 documentation through fe170db88d. The baseline remains a6d60eda2aa6d0bf59189a79647ca8e35600a141.
- Completed — the full renderer-only verification exited 1; the only failing file passed on a separate retry. See TEST_RESULTS.md.
- Verified — Python and JavaScript fixture results, source builds, Linux unpacked validation and connected loopback TUI. See TEST_RESULTS.md and BASELINE_EXECUTION.md for exact scopes and overlap.
- Selected — build-bound product identity with checked credential, gateway and service ownership. Native proof, implementation and distribution licensing remain open. See BLOCKERS.md and OWNER_ACTIONS.md.
- Pending — gated rebrand implementation, cross-platform/live validation and release work. No release has been authorized.

At every subsystem, test milestone, significant discovery, stage transition or interruption, update this file and related evidence, check status, commit coherent changes and push to origin/elnox-development. Checkpoint substantial progress about every 20–30 minutes. Only validated work is complete.

## Reasoning and delegation policy

Use GPT-6.2 Astra Medium by default for inspection, implementation, tests and debugging. Reuse recorded evidence and keep tool output focused. Maintain audit coverage and report failures and verification gaps. Limit concurrent subagents to two. Obtain owner approval before exceeding two and assign distinct scopes.

When High reasoning would materially improve a decision, stop the affected task at a recoverable point. Record evidence, uncertainty and exact next actions here and in the relevant technical document. Inspect Git status, commit and push coherent work where appropriate. Explain why Medium is insufficient and what High would resolve, explicitly ask the owner to switch to GPT-6.2 Astra High, and wait for the owner's decision before resuming that task. Independent safe work can continue. Once the issue is resolved, explicitly recommend returning to Astra Medium.

Read NEXT_SESSION.md for the latest checkpoint. Preserve application and user state during independent verification.

Next: read NEXT_SESSION.md and the selected contract. Start Medium implementation planning from the entry-point inventory. Keep real installations, credentials and registrations untouched.

The Medium startup inventory in [BOOTSTRAP_OWNERSHIP.md](BOOTSTRAP_OWNERSHIP.md) traces recovery before launcher-home pinning, desktop early reads, child-side and parent-side path selection, and the first auth lock. It scopes a read-only resolver and its acceptance cases.
