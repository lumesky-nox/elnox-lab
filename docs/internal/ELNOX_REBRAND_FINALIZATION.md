# elnox user-facing identity finalization

| Reference | Commit |
| --- | --- |
| Reviewed integration base | `0dfebbb01db03d039ae4b326a734b0e70c27d47f` |
| Protected development reference | `1527b04536eaa252f440ee302a81bc7f6ce59211` |
| Review branch | `engineering/rebrand-finalization` |

The remote integration candidate matched the supplied reference at the
start of the work. This branch was created in a separate worktree. The
prior CLI, the Ink TUI, the Dashboard wordmarks and the Desktop display
adapter were already branded. The home roster remains Fenko → scout →
echo → null. The first profile uses Fenko and the existing profile
resolver still chooses user-controlled names and profile-local SOUL files.
Delegated agents without a configured persona use the neutral elnox
delegate identity. The retained transcript and prompt cache still govern
resumed sessions.

## Classified inventory

A tracked, case-insensitive search of the selected Python CLI, ACP,
prompt, TUI, Dashboard and Desktop locale paths at the base found
1,470 candidate files. These are the decision groups from that review.

| Group | Reviewed paths and decisions |
| --- | --- |
| User-facing copy | `agent/prompt_builder.py`, the CLI parser and PID 1 diagnostic, ACP entry help/check text, plugin compatibility guidance, TUI RPC and local-model messages, Desktop onboarding/reply/gateway locale entries, and Web memory, restart, consent and theme labels. |
| Compatibility identifiers | `hermes` and `hermes-acp` remain this source tree’s installed console entry points. Receipt-backed elnox launchers expose their existing, separately admitted command sets. Retain Python imports, provider and model IDs, `HERMES_*` selectors, profile keys, RPC and protocol fields, `requires_hermes`, the Hermes engine baseline, `MEDIA:`, steering tags, `data-hermes-send` and `window.hermes.send`. |
| Upstream attribution and external destinations | Preserve Hermes Agent v0.23.6 and Nous Research provenance, the `hermes-agent` help skill and its original documentation, original plugin metadata, license notices and named external services. The Dashboard retirement modal links to the real upstream web app, and Desktop remote SSH setup can target a stock Hermes host. Those references still identify their destination. |
| Historical evidence, schemas and fixtures | Existing stock update, manifest, theme-ID, installer and protocol tests retain the original names when checking their contracts. Prompt snapshots reflect the changed copy only. |

The architecture review used `REBRAND_PLAN.md`, `INTEGRATION_READINESS.md`,
`COINSTALL_ARCHITECTURE.md`, `BOOTSTRAP_OWNERSHIP.md`, `TEST_RESULTS.md`,
`UPSTREAM.md` and `BLOCKERS.md`. The Desktop review covered the existing
display adapter, application identity configuration, and localization.
The web review covered the document title, navigation, system controls,
notices and theme presets. Provider setup, legal terms, remote host
references, stock helper commands and branding of third-party plugins
remain contextual.

## Changes

The 25 distinct copy fixes are counted by message or behavior, with
translations and duplicate render paths counted once.

| Surface | Fixes | Evidence |
| --- | ---: | --- |
| Prompts | 4 | Steering, HUD, TUI and Desktop instructions use accurate surface descriptions. The system prompt’s persona and upstream guidance remain distinct. The HUD text stays per-turn, and the Desktop hint keeps media and widget contracts verbatim. |
| CLI and ACP | 6 | elnox PID 1 warning, inherited command explanation, accurate update example, ACP description, ACP setup text and ACP check success. The warning keeps its remediation and the parser retains the invoked command names. |
| Plugin compatibility | 3 | Install, single-pin update and batch-plan messages give elnox’s existing update-channel refusal when appropriate. The stock view still names the supported Hermes update path. Compatibility verdicts, status and pin selection are unchanged. |
| TUI | 2 | A version mismatch directs users to matching elnox builds. The local-model guidance identifies elnox desktop and the real inherited `hermes model` command. Both keys were updated in the 16 translated TUI packs. |
| Desktop | 6 | The localized copy for connection loss, first installation, slow startup, readiness, reply loading and reply failure describes the state without naming the owning or remote agent. This also avoids overriding a user’s chosen agent name. The component tree and product identity adapter are unchanged. |
| Web | 4 | The consent notice identifies Nous as recipient, the built-in memory description refers to the agent across all bundled locales, the restart confirmation identifies the gateway, and both default theme sizes display Classic Teal. Their preset IDs, palette, spacing and font values remain the same. |

The existing catalog producer in `apps/shared/src/catalog-install.ts`
still emits `hermes://skill/install` and `hermes://plugin/install`. The
Desktop receiver in `apps/desktop/electron/deep-link-protocol.ts`
still handles, guards and registers the existing scheme. A distinct
elnox scheme needs one reviewed change to producer, receiver,
installation confirmation and OS registration, with coexistence and
ownership tests. The rebrand makes no claim to that registration.

## Verification

- The isolated Python suite ran 16 files with 236 passes, zero
  failures and nine skips. It covered real Linux fixture agent
  selection and text sessions, CLI/ACP help, elnox and stock plugin
  compatibility, updater refusal, HUD, profile SOUL isolation and
  custom/default persona behavior. The prompt renderer produced nine
  surfaces. The exact delta is eight text snapshots and their recorded
  digests, with no tool schema changes.
- A separate source-entry smoke captured elnox CLI help, version, ACP
  help and plugin listing in a disposable profile. The stock fixture
  retained the upstream help and `Hermes Agent v0.23.6` version banner.
- TUI and Desktop translation key checks passed, including 1,451 TUI
  keys. Desktop localization tests checked placeholder structure,
  fallback and scoped overlays. The TUI, Desktop and Web TypeScript
  checks passed. Focused Vitest suites passed 42 TUI, 59 Desktop and
  22 Web tests with zero failures.
- The focused Desktop tests exercised locale overlays, the owned
  display adapter, the stock identity case, plugin install copy and
  the deep-link receiver. The hosted native Windows qualification for
  the distribution branch does not cover this display-only branch.
- A built Dashboard rendered in Chromium using a loopback fixture
  backend. The window title and navigation displayed elnox, the
  palette displayed Classic Teal, and the consent banner named Nous.
  Unimplemented fixture endpoints returned an error response. The
  smoke test exercised these user-visible states with no live gateway.
- Ruff, changed-file ESLint, code health, blob size, shim rules, line
  endings and Git whitespace were checked. The local Cloud host
  refuses the unprivileged user-namespace probe required by the
  repository’s sandboxed native Electron fixture
  (`/proc/self/uid_map` is read-only). Native Electron launch,
  WFP isolation and installed production surfaces remain separately
  qualified or gated by their owners.

## Handoff to Main

1. Review the branch against the recorded integration base, including
   the copy-only Desktop locale edits and the exact prompt snapshot
   differences. Review overlapping copy separately if the integration
   branch has advanced.
2. Re-run the prompt snapshot, focused locale and Desktop display
   adapter tests in the combined integration candidate. Use the
   approved disposable product fixture for a real native visual pass.
3. Keep package, publisher, application, updater and URI registration
   decisions tied to the existing owner review. Evaluate visual assets,
   Windows identity, WFP and signed release promotion in their owning
   workstreams.

No production permissions or signing decisions are introduced by this
branch. The existing upstream-dependent operator and maintenance copy
requires the owner’s review when a new installed command, OS identity,
Desktop backend or release channel replaces that compatibility path.
