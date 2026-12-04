# Research, delegation and tool boundaries

Baseline a6d60eda. Source inspection and one offline citation fixture. Read ENGINE.md and INTERFACES.md for the shared agent, tool registration and gateway paths.

## Research dispatch and evidence

The bundled grounded-citations skill describes a model-directed workflow: retrieve a source with available tools, register its URL, attach evidence, render the source list and verify the draft (skills/research/grounded-citations/SKILL.md:17–53,59–82). These instructions are only active when the model uses the skill. Search returns metadata; extraction independently filters URLs, selects a backend and caps inline text (tools/web_tools.py:302,396). The trust and quality of a provider's answer are separate from the ledger verifying text.

The citation helper prefers an explicit ledger path, then an environment override, then the profile cache (skills/research/grounded-citations/scripts/sources.py:65). It locks mutations (lines 100–113,165–195) and checks a minimum-length verbatim quote against caller-supplied evidence before writing (265–288). Draft verification checks unknown citation IDs, URL mismatches and missing quotes in evidence mode (422–457,561–572). The helper does not independently fetch the URL or establish whether a quote supports the author's claim.

On 2026-12-03 the baseline checkout ran `python -B skills/research/grounded-citations/scripts/sources.py --ledger "$fixture/ledger.json"` with the subcommands below. The fixture directory was temporary; HOME and HERMES_HOME pointed inside it. The input was a local file containing “The baseline uses disposable fixtures.” The ledger URL was https://example.invalid/fixture. No external fetch occurred.

| Subcommand | Observed outcome |
| --- | --- |
| add with the fixture URL | Exit 0; source [1] assigned |
| quote 1 with the exact fixture text and --from page.txt | Exit 0; one evidence quote attached |
| quote 1 with “This quote is absent.” and the same page | Exit 1; missing verbatim quote reported |
| render | Exit 0; rendered the registered URL and source ID |
| verify draft.md --evidence | Exit 0; one distinct source cited and one carrying evidence. The fixture's citation followed sentence punctuation, and the separate sentence-provenance statistic reported zero credited sentences. |

For each safe, independent subtask the model can request delegate_task. run_agent.py:1401 intercepts it. tools/delegate_tool_tasks.py:36–106 normalizes legacy single goals and arrays, checks placeholders, rejects missing goals and caps batch size. agent/delegation_registry.py:133–140 raises DelegationRouteError if the selected backend is unavailable. plugins/delegation/default/__init__.py:17–38 delegates route selection to the configured delegation section and registers the default provider. agent/subagents/spawn.py:590–727 bounds one-shot child count and nesting, normalizes the task list, resolves routes and constructs children before dispatch. The construction path closes already-built children after a sibling refusal (lines 533–535). The schema also communicates whether children are joined; tools/delegate_task_tool.py:212–254 recovers this mode from the session-pinned tool definitions. Preserve the protocol name, delivery semantics, per-child budget accounting and provider registration contract.

## Interaction boundaries

- Terminal approval has distinct client and unattended paths. approval/gate.py:149–239 maps gateway replies to outstanding requests. Lines 442–480 distinguish scopes; 1020–1074 mediate a human decision. Lines 1357–1391 combine environment and host-access policy, floors, session grants, findings and a pending decision. Preserve request/session identities and denial semantics when changing visible messages. Avoid using a real terminal command as evidence for all approval policies.
- File read/write/patch steps perform task-aware resolution. tools/file_tools.py:657–701 selects the read path and applies protected-store checks; lines 827–846 handle sensitive and cross-profile targets, binary content, protected instructions and aggregate approval. write_file_tool starts at line 919 and patch_tool at 1015. The user-facing product name is not a safe replacement key for a source guard, path policy, session lock or store owner.
- tools/browser_use_cli.py:525–552 routes by consent, request type, task and available backend. Real profile, fresh local sidecar and selected remote backend have different state. A local request without configured consent can return a specific refusal. A local fallback can stay local even when a cloud backend is configured. Lines 594–611 run and bound the child process group; a timeout cleans up descendants before propagating the failure. Use disposable browser fakes to validate route selection. Avoid opening a signed-in browser to test visibility labels.
- Native computer use performs lease admission first, then action checks and the approval scopes appropriate to a destructive operation or focus change (tools/computer_use/tool.py:277–319). It checks lease ownership again under the call lock and compares the lease epoch before and after dispatch. Changed ownership discards the result; backend startup and action failures are returned separately (lines 319–345). Foreground delivery and background capture have separate side effects. Preserve scope keys and handoff behavior.

## Recovered fixture verification

On 2026-12-03, Linux x86-64, detached baseline a6d60eda2aa6d0bf59189a79647ca8e35600a141 and the isolated Python 3.14.10 editable environment described in BASELINE_EXECUTION.md. Each module ran in its own process with the project conftest, a disposable HOME, HERMES_HOME, runtime and cache, and a fresh per-module basetemp. The launcher retained basic executable paths and network trust configuration. All ten processes exited 0. No changes to tracked baseline files were observed.

```sh
python "$lane/envrun.py" .venv/bin/python -m pytest -q --tb=short \
  -m 'not live and not allow_network and not live_system_guard_bypass' \
  --basetemp="$audit/temp-$stem" "$file"
```

| Test module | Passed | Behavior exercised |
|---|---:|---|
| tests/tools/test_delegate_gateway_inline.py | 9 | Session-pinned delegation schema survives refresh and routes inline or nested calls |
| tests/tools/test_delegate_timeout_cleanup.py | 1 | Parent sees timeout while a fake child unwinds, and child close waits for the worker |
| tests/tools/test_delegated_output_redaction.py | 15 | Synthetic output projection through parent summaries, stored results, replay and hooks |
| tests/tools/test_web_extract_cache_final_url.py | 5 | Final URL policy on cached responses, interleaved cache writes and response normalization |
| tests/tools/test_web_extract_timeout.py | 3 | Hanging synthetic provider and explicitly uncapped dispatch |
| tests/tools/test_browser_use_cli_owned_daemon.py | 8 | Registration, replacement and teardown with process fixtures; two guard-bypass cases deselected |
| tests/approval/test_approval_gateway_wait_identity.py | 3 | Decision identity and coalescing across similar rendered prompts |
| tests/computer_use/test_permissions_resolution.py | 2 | Simulated permission status with a managed driver and absent binary |
| tests/tools/test_file_operations_edge_cases.py | 23 | Binary detection, linter selection, invalid JSON and bounded temporary file reads |
| tests/bots/desktop/test_bot_desktop_lease.py | 9 | Cross-process ownership, conflicting viewers, capture during handoff and validity of stale releases |

Total 78 passed and 2 deselected. The marker expression held for every module. The two omitted fake-daemon process-death cases opt out of the live-system guard; they remain unverified by this run. No signed-in browser, screen driver, external provider account or live approval client was used.

## Remaining boundaries

Source and fixture evidence support preserving the session-pinned protocol names, approval identities, timeout semantics and lease epochs while branding text. tools/web_tools_extract.py:114–147 distinguishes unavailable, unsupported and configured extract providers, and lets a profile disable its default time cap. agent/subagents/child_run.py:978–1018 makes timeout behavior configuration-dependent; cleanup can continue after the parent receives its result. A timeout fixture cannot establish bounded lifetime for every SDK subprocess. Native UI permission prompts and driver behavior on supported OSes, real provider latency, cancellation of third-party transports and cross-product ownership remain outside this verification. Use controlled platform fixtures for native behavior and keep co-installation decisions reserved for High review.

## Current default roles and authority

Fenko is the permanent home and orchestrator. scout carries editable Quick and Deep research slots. Those slots do not provide mode selection, search permissions, or a different execution budget. echo covers coding and debugging, and null covers complex reasoning, architecture and planning. Their profiles begin without additional tool grants. Choosing a specialist for a launch leaves home unchanged. Existing explicit delegation and approval boundaries still apply. Provisioning starts no specialist and adds no automatic delegation. See [managed roster](ARCHITECTURE.md#managed-agent-identity).
