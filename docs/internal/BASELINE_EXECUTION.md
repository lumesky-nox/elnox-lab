# Python baseline execution, 2026-12-03

Tested the clean detached Hermes v0.23.6 checkout at a6d60eda2aa6d0bf59189a79647ca8e35600a141 on Linux x86-64. The editable build and tests ran under CPython 3.14.10 in a dedicated worktree. The launcher passed through PATH, proxy and CA variables and set disposable HOME, HERMES_HOME, HERMES_RUNTIME_DIR, TMPDIR, XDG_CACHE_HOME and uv cache/interpreter directories. It also set TZ=UTC, LANG=C.UTF-8, PYTHONHASHSEED=0 and HERMES_SKIP_PIP=1. No user account, model credentials or installed services were needed.

## Setup and startup

- `uv sync --frozen --python "$lane/bin/python3.14" --group test --group dev` built the local editable package and installed 96 packages. An initial invocation supplied test as an extra. It is a dependency group. The corrected command succeeded.
- `.venv/bin/hermes --help` and `.venv/bin/hermes --version` exited 0. Version printed v0.23.6, Python 3.14.10 and OpenAI SDK 2.54.0. Installed distribution metadata reported 0.0.0 as declared by pyproject.toml. Ordinary wheel/sdist builds are intentionally guarded outside Nix; this run verifies the editable build.
- A fresh Python process imported `run_agent.AIAgent`, confirmed `hermes_constants.get_hermes_home()` pointed at the disposable profile, and verified that `hermes_cli.config.load_config()` returned a dictionary.
- CPython py_compile with doraise=True compiled all 13,263 tracked *.py files. Paths were enumerated with `git ls-files -z '*.py'`, and each bytecode destination mirrored its relative path below a disposable directory. This checks syntax independently of imports.
- On the original sources with the lab as origin, the version screen labeled 9870d0a0 as upstream, reported 80,022 carried commits and recommended an update. `hermes_cli/banner.py:179–188` computes this label and count from local origin/main and HEAD. This illustrates a repository-layout assumption. It does not prove a newer Hermes release exists. The updater was never invoked.

## Focused tests

The canonical `HERMES_PYTHON="$PWD/.venv/bin/python" bash scripts/run_tests.sh -j 3 <10 files>` discovered the first ten files listed below, then exited 1 before executing tests because /var/tmp/hermes-pytest-1000 is read-only here (scripts/run_tests_parallel.py:92–110). Reran each file in its own process with the isolated launcher and project conftest. The fallback command was `.venv/bin/python -m pytest -q --tb=short "$file" --basetemp="$lane/tmp/pytest-$stem"` with --disable-warnings on the first ten files. No test or source edits were required.

| Test path | Passed |
| --- | ---: |
| tests/ci/test_prompt_surface.py | 5 |
| tests/agent/test_turn_facade_lease_persistence.py | 4 |
| tests/agent/test_memory_manager_fork_scope.py | 4 |
| tests/agent/test_context_compressor_cross_session_guard.py | 2 |
| tests/agent/test_context_compressor_reasoning_fallback.py | 4 |
| tests/tools/test_skill_view_dedup.py | 12 |
| tests/providers/test_plugin_discovery.py | 3 |
| tests/test_packaging_metadata.py | 5 |
| tests/test_packaging_build_guard.py | 2 |
| tests/test_load_yaml_file_readonly.py | 2 |
| tests/agent/test_dict_tool_call_args.py | 1 |
| tests/agent/test_affordable_402_main_loop.py | 2 |
| tests/agent/subagents/test_delegate_tool_sessions.py | 3 |
| tests/cron/test_catchup_policy.py | 4 |

All 14 per-file processes returned 0, comprising 53 passing tests. This includes an agent conversation with a fake client and mock tool handler, two recording fake-provider error/retry cases, child session resolution under parent scope using a disposable database, and scheduler catch-up policy. Real provider execution, third-party messaging, OAuth, service installation, packaged distribution builds, the full Python suite and non-Linux runtime behavior remain unverified by this lane.

## Non-editable packaging check

On the same detached baseline, `uv build --wheel --out-dir "$lane/dist" --python "$lane/bin/python3.14"` exited 2. The upstream setuptools build guard rejected bdist_wheel and produced no wheel. The check exercised the actual guard without setting the Nix-build flag. The special wheel used by uv2nix is built under its Nix derivation (nix/python.nix:125–145). This worker has no nix executable, so that artifact's contents remain unverified. As a separate check of the installed editable distribution, iterating importlib.metadata.distribution("hermes-agent").entry_points and calling load() resolved all three console scripts to callables: hermes to hermes_cli.main:main, hermes-acp to acp_adapter.entry:main and hermes-agent to agent.legacy_cli:main.

## Extended offline checks

Same per-file pytest command, without --disable-warnings. The source-check fixture creates temporary local Git repositories and redirects the GitHub API, raw-content and release-asset HTTP requests to a loopback server. In test_target_worktree_owns_admission_and_fork_comparison the supported installation requests a branch commit and a comparison. Assertions check the path list, the ahead count and unchanged Git metadata. This verifies one reason for remote repository traffic in a fixture and is independent of tool use by an LLM.

| Test path | Passed |
| --- | ---: |
| tests/hermes_cli/test_source_check.py | 60 |
| tests/hermes_cli/test_banner_distribution_label.py | 2 |
| tests/hermes_cli/test_banner_release_channel.py | 3 |
| tests/hermes_cli/test_config_loader_e2e.py | 2 |
| tests/hermes_cli/test_plugin_manifest_v2.py | 32 |
| tests/gateway/test_fence_chunker.py | 43 |
| tests/gateway/test_send_retry_hooks.py | 4 |
| tests/gateway/test_slack_send_retry.py | 3 |
| tests/gateway/test_platform_base_chunk_tables.py | 3 |
| tests/test_log_isolation.py | 2 |
| tests/test_hermes_logging_package_names.py | 16 |
| tests/tools/test_registry.py | 36 |
| tests/tools/test_registry_store_error_text.py | 2 |

208 additional passes (261 cumulative in 27 files). All 13 processes exited 0. The plugin manifest v2 tests emitted 17 warnings. Gateway checks used mocked transports and formatting utilities. Live messaging remains unverified.

## Terminal and dashboard startup

On the same baseline with the built JS assets, both launches used separate disposable OS/app homes, runtime and temporary directories. Neither smoke submitted a prompt or initiated sign-in.

- Spawned `.venv/bin/hermes --tui` in a 120-column, 30-row pseudo-terminal with TERM=xterm-256color, HERMES_TUI_DIR pointing to the built ui-tui directory, HERMES_NODE pointing to Node v26.12.1 and HERMES_PYTHON pointing to the isolated interpreter. Directed HERMES_TUI_GATEWAY_URL to an unused loopback port to test startup without starting a real agent backend. Observed the alternate screen buffer, Hermes title, input prompt and reconnecting state. Ctrl+C exited with status 0. This covers rendering and disconnected startup. A connected TUI session remains unverified.
- Started `.venv/bin/hermes dashboard --isolated --skip-build --no-open --host 127.0.0.1 --port <unused-port>`. An HTTP GET to / returned 200, text/html and an HTML document. Parsed the same-origin JS asset from its HTML and fetched it with GET: 200, text/javascript, 100,229 bytes. Terminated the disposable process group with SIGTERM. This confirms Python serving the compiled dashboard. Interactive browser navigation, authenticated routes and provider calls remain unverified.

## Resumed Python checks on the release

On the clean lab baseline at a6d60eda2a, installed CPython 3.14.10 and ran `uv sync --frozen --group test --group dev` with an explicit interpreter, dedicated editable environment and cache. Each module used a separate scrubbed process, disposable OS/profile/runtime/temp roots, checkout working directory, and `python -m pytest -q --tb=short <file> --basetemp=<private-dir>`.

| File | Passed | Evidence |
| --- | ---: | --- |
| tests/hermes_cli/test_model_catalog.py | 30 | Mocked primary/fallback ordering, stale/cache behavior, profile-specific backoff and catalog routing |
| tests/hermes_cli/test_update_fork_sync_identity.py | 6 | Temporary Git remotes, exact upstream target, move failure/recovery and deferred fixture push |
| tests/hermes_cli/test_steward_detection.py | 14 | Managed install-stamp classification, source checkout priority and update admission |
| tests/scripts/test_channel_build_versions.py | 3 | Stamped channel inputs and rejection of a mismatched checkout |
| tests/contracts/housekeeping/test_profile_identity_contract.py | 32 | Fixture-store rekey/purge, receipt and delivery ownership, idempotence and scope isolation |

All five processes exited 0 (85 passes). A separate mocked gateway watcher probe and the service-name probe are described in REPOSITORY_ACCESS.md and BLOCKERS.md.

The Linux launcher module `tests/hermes_cli/test_linux_desktop_entry.py` returned 62 passes and three skips. Repeating only `::test_app_id_matches_the_desktop_build_identity` with pinned Node 26.12.1 ahead of the scrubbed PATH passed, leaving the macOS and Windows cases platform-gated. The two parametrizations of `tests/scripts/test_bundle_native.py::test_trim_portable_git_removes_allowlisted_docs_and_vim_while_preserving_runtime_and_licenses` also passed.

Six further modules used the same isolated per-file pytest command. Provider profile layers (tests/providers/test_profile_home_layers.py, 2), registry home scope (tests/providers/test_registry_home_scope.py, 3) and gateway runtime home identity (tests/hermes_cli/test_gateway_runtime_home_identity.py, 2) passed. The ACP modules tests/acp_adapter/test_gateway_cancel_admission.py (6), test_gateway_submit_retry.py (3) and test_gateway_acp_session_end.py (2) passed in a frozen environment with `--extra acp` (agent-client-protocol 0.9.0). Two async processes initially stalled under the default sandbox. A minimal asyncio.to_thread probe showed the same symptom and returned normally with socket permission. The final ACP runs used fixtures. All six final processes exited zero.

A separate updater probe used two unrelated, one-commit local main histories, cloned the fixture origin, added the other history as upstream, and called `_sync_with_upstream_if_needed(["git"], client, assume_yes=True)`. It returned true for completed comparison, fetched the upstream tracking ref, printed the origin-only skip, and preserved both HEADs and a clean client. The lab's actual updater was never run.

## JavaScript continuation environment

Linux x86-64. `git rev-parse HEAD` in the disposable baseline clone returned `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. Used Node 26.12.1 (including its npm 11.20.0 for the final workspace contract run) and standalone pnpm 12.15.0. Both Linux artifacts matched the SHA-256 hashes in `pm/lock.json`. The clean checkout installed all workspaces with `pnpm install --frozen-lockfile` and enabled the repository's reviewed dependency lifecycle scripts. The install preserved the workspace policy file. Electron preparation used `node scripts/build/electron-runtime.mjs --source .` with system CA trust and `NODE_USE_ENV_PROXY=1` for the environment's proxy. This prepared version 44.10.2 after a direct fetch failed.

The command environment started empty and supplied PATH, explicit proxy and CA settings, locale, timezone, CI mode, and private OS, Hermes, runtime, temp and cache directories. The Electron contracts used the isolated editable Python interpreter via HERMES_PYTHON. The host has four CPU equivalents. Vitest used `--maxWorkers=2` and emitted default and JSON reports to scratch storage. This exercised the checked-in tests without editing them. The exact workspace commands were:

- `pnpm --dir ui-tui run build:ink` followed by `pnpm --dir ui-tui exec vitest run --maxWorkers=2`. Retried `src/__tests__/coldPendingRenderer.test.tsx` after enabling the sandbox's network permission, which permits child IPC and loopback sockets.
- `pnpm --dir apps/shared exec vitest run --maxWorkers=2`.
- `npm ci --ignore-scripts --no-audit --no-fund --prefix scripts/whatsapp-bridge` and `node --test --test-reporter=tap scripts/whatsapp-bridge/*.test.mjs`. Two files failed without loopback access. The TAP run with loopback passed 48 and skipped the optional browser case. With `PASSKEY_TEST_BROWSER=/usr/bin/chromium` all 49 passed. Chromium 156.0.8078.79 used a virtual authenticator and test-supplied responses.
- `pnpm --dir apps/desktop exec vitest run --maxWorkers=2 --project electron`. For the optional real portal window test, Debian's matching xvfb package was verified through the signed APT repository and extracted under the private test lane. No desktop or service registration was performed.
- `pnpm --dir tests-js exec vitest run --maxWorkers=2`. The first run without sandbox network permission returned 135 failures and three unhandled errors including loopback and child IPC denials. The full rerun used loopback permission and the npm shipped with pinned Node.

The Electron retry used umask 022 inside the private lane, and a Python launcher using Linux PR_SET_CHILD_SUBREAPER and wait(2) to reap orphaned fixture processes. PID 1 in this sandbox is `tail`, and the original umask is 077. The failing assertions for stale temporary files, native payloads and AppImage replacements expect the fixture to create mode 0644 or 0755. The process-tree cases wait for dead child PIDs to disappear. Rerunning the affected Electron files under these conditions passed 132 tests in 7 files. The filter covered `prepared-native-deps.test.mjs`, `appimage-payload.test.ts`, `hardening.test.ts`, `remote-lifecycle-spawn.test.ts`, `appimage-install.test.ts` and `checkout-handoff.test.ts` (substring matching also selected a related file).

Two Electron checks still fail on this mount namespace. The deep-HOME case in `electron/ssh-connection.test.ts` refuses /tmp as the control socket parent. `ssh-connection.ts::checkShortControlParent` requires ownership by root or the running user. The gateway repair-message fixture in `electron/local-gateway-unsafe-path.test.ts` hardcodes UID 0 for /. Here `stat` reported UID 65534 for both / and /tmp, and the test user was UID 1000. Repeat these two cases on an ordinarily owned Linux filesystem. Do not alter host permissions or relax the inherited ownership checks.

Root tests-js recovered four signal tests with the same subreaper and this focused command: `pnpm --dir tests-js exec vitest run --maxWorkers=2 node-deps.test.mjs -t 'pnpm gets the signal|to the job during the install leaves no lock'`. It returned 0. Filtered-out cases in this retry are excluded from the distinct case totals.

The Linux packaging command `pnpm --dir apps/desktop run test:desktop:all` finished with exit 0 under umask 022 and NODE_USE_ENV_PROXY=1. Linux mode builds a local unpacked app with publishing disabled and validates its contents. A subsequent `git status -sb` in the baseline checkout was clean.

Resume the renderer with `pnpm --dir apps/desktop exec vitest run --maxWorkers=2 --project ui`. For continuation on this same machine, the ANSI log at /tmp/elnox-js/logs/renderer.log contains completed filenames. In a new environment a complete renderer-only invocation gives an independently verifiable final status. Lint, typecheck and full cross-platform CI remain separate checks.

## Alt 2 Linux JavaScript CI static checks

On December 3, 2026, a fresh detached worktree at `a6d60eda2aa6d0bf59189a79647ca8e35600a141` installed the frozen workspace with the Linux x64 Node 26.12.1 and standalone pnpm 12.15.0 archives. Both SHA-256 digests matched `pm/lock.json`. Commands used disposable HOME, HERMES_HOME, HERMES_RUNTIME_DIR, TMPDIR and XDG_CACHE_HOME. The install exited 0. The root prepare script installed its normal Lefthook pre-commit hook in the shared local Git directory.

Compared the workspaces selected by `node .github/scripts/run-workspace-checks.mjs --list` with the package scripts behind `.github/workflows/js-tests.yml`. Ran the static components individually with `pnpm --dir <workspace> run <script>`. On Linux x86-64, every command below exited 0.

| Workspace | Scripts run | ESLint warnings |
| --- | --- | ---: |
| apps/bootstrap-installer | check (typecheck and lint) | 0 |
| apps/desktop | typecheck and lint | 390 |
| apps/shared | typecheck and lint | 13 |
| tests-js | typecheck and lint | 1 |
| ui-tui | build:ink, typecheck, i18n:keys:check and lint | 15 |
| ui-tui/packages/hermes-ink | typecheck | — |
| web | typecheck and lint | 29 |

The 448 ESLint warnings are diagnostics from the unmodified release. No auto-fix ran. Platform-specific CI jobs and publication gates retain their separate evidence requirements. This host again reported UID 65534 for both / and /tmp, with UID 1000 for the test user. It cannot resolve the two earlier Electron filesystem-owner assertions under the required ordinary ownership.

### Ordinary-owner Electron retry

A rootless Docker container supplied the ordinary Linux ownership the host mount lacks. The image was the release Dockerfile's Debian base, `debian:trixie-20261020@sha256:4c25275446ca371766b8b093c696782eabce06263fccacb8d5d813b3dc44b308`. The copied release tree, frozen dependencies and pinned binaries ran with `--init --network none --user 1000:1000`, umask 022 and disposable OS, profile and runtime homes. The root directory belonged to UID 0 with mode 0755 and /tmp belonged to UID 0 with mode 1777. No host permission or product ownership check was changed.

`pnpm --dir apps/desktop exec vitest run --maxWorkers=2 --project electron electron/ssh-connection.test.ts electron/local-gateway-unsafe-path.test.ts` exited 0. The unsafe-path file passed all 5 cases. The SSH file passed 90 and skipped 1. Both earlier ownership failures now have passing retries, bringing distinct Electron passes across Linux runs to 4,598.

### Connected Linux TUI smoke

The frozen CPython 3.14.10 editable build, `pnpm --dir ui-tui run build` and `pnpm --dir web run build` supplied the CLI and frontend assets. Started `hermes dashboard --isolated --skip-build --no-open --host 127.0.0.1 --port <fixture-port>` with a disposable session token. Started `hermes --tui` on a 120-column, 30-row pseudo-terminal with the built assets and an explicit loopback HERMES_TUI_GATEWAY_URL. A private forwarding WebSocket recorded RPC method names and response status. The dashboard handled each message. The children used disposable OS, profile, cache and runtime roots. The Python socket guard rejected external name resolution and connections. Catalog refresh was disabled.

With an empty model profile the gateway sent `gateway.ready`, responded to `client.capabilities`, `setup.status` and a heartbeat, and the TUI displayed **Setup Required**. Ctrl+C exited 0. In a separate private profile, configured a keyless custom model at an unused loopback inference URL and declined the metrics offer. The TUI received successful responses to `session.create`, `session.control.read` and `session.active_list`. Ctrl+C exited 0. The gateway recorded 15 messages, normal closure (1000), one detached session and zero parse errors, dispatch crashes or send failures. No prompt was submitted and no inference server was running. The dashboard process was stopped after each run. This covers connected TUI startup and session creation through an explicitly supplied dashboard URL. Automatic shared-owner discovery, native service installation and real-provider execution require separate evidence.

### Notice inventory in the unpacked Linux desktop package

Prepared pinned Electron 44.10.2 with `node scripts/build/electron-runtime.mjs --source .`, then reran `pnpm --dir apps/desktop run test:desktop:all` in the private release worktree. The Linux x64 unpacked package passed the CI validation (exit 0). The build reported the optional X11 HUD modifier unavailable because development headers were absent. This was the plain package variant with publishing disabled. Its resources did not include the bundled variant's agent-payload.

Enumerated the unpacked files, including ignored paths, and all 1,228 paths returned by `@electron/asar.listPackage` for resources/app.asar. The only standalone notice-named files in the filesystem were LICENSE.electron.txt (1,096 bytes) and LICENSES.chromium.html (20,115,518 bytes). Both matched the corresponding files from the locked Electron runtime byte for byte. No app.asar entry name contained license, licence, copying or notice, matched case-insensitively.

The staged runtime contained node-pty 1.1.0 and get-windows 9.3.0. For each of their installed source licenses and the repository root LICENSE, a literal byte search across every nonempty regular file in the unpacked package found neither the complete trimmed source text nor its first copyright line. This identifies three concrete items to check when preparing release notices. The check did not evaluate reformatted equivalents, every transitive obligation, other variants, signed installers or the final branded distribution.

### Offline release, installer and dashboard registration fixtures

Detached v0.23.6, Linux x86-64, rootless Docker with networking disabled, UID 1000, umask 022, private HOME and writable temporary checkout. Used the first Debian image digest in Dockerfile, host Debian userland tools mounted read-only, frozen Python 3.14.10 test dependencies in an external venv and PowerShell 7.7.0 for Linux. Verified the PowerShell archive against its GitHub release asset SHA-256 `c89d9c682d2c403dfe726f3df948e359675235a5bd6fab535776de69729ca0cb`.

```sh
scripts/run_tests.sh -j 2 \
  tests/scripts/{test_release_r2,test_release_store,test_release_darwin,test_release_linux,test_release_handoff,test_release_channels}.py \
  tests/hermes_cli/{test_source_release_channels,test_release_channels,test_dashboard_register}.py \
  tests/scripts/install/{test_install_clone_throttle_fallback,test_install_diverged_rescue_ref,test_install_sh_existing_destination,test_install_sh_repository_stage}.py \
  -k 'not path_uv and not interactive_stages'
```

Exit 0, 358 passed and 1 Windows-only skip across 13 files in 109.5 s. Totals by file in command order: 81 (+1 skip), 46, 19, 46, 14, 20, 42, 48, 15, 7, 2, 3, 15. This includes the 23 installer cases in DISTRIBUTION.md and four more with Linux pwsh. Store, macOS and dashboard registration results are contract/fixture checks. No signing account, publication or external registration was used.

The host runner could not create its fixed /var/tmp scratch directory. An initial nine-file container run put the interpreter in the source checkout's .venv. Two transient-channel cases hit the owning-install redirection when their mocked project root differed from the interpreter's owner, and the read-only checkout could not record runner durations. The successful run used the same dependency set outside a product checkout and let the runner write its timing cache to a disposable checkout. No product or test changes were made.

On the same offline checkout and external venv, `scripts/run_tests.sh -j 2 tests/tools/test_skills_upstream_provenance.py tests/ci/test_catalog_dead_repos.py tests/hermes_cli/{test_plugin_catalog,test_plugin_catalog_known_issues,test_plugin_catalog_presence,test_plugin_catalog_parse_once}.py tests/scripts/test_validate_plugin_catalog.py` returned exit 0. In command order the seven files passed 7, 2, 26, 2, 3, 3 and 42 tests (85 total). These cover upstream-source disclosure, manifest validation, client parsing and removal decisions against fixture lookup responses.

## Recovered Main isolated Python batch

Detached release, disposable baseline-lane interpreter and home, each module invoked independently using `.venv/bin/python -m pytest -q --tb=short -m "not live and not allow_network" --basetemp=<disposable dir> <module>`. Verified each surviving module summary and exit record. Counts here describe this batch only; no cross-session total inferred.

| Module | Passed |
|---|---:|
| tests/agent/test_prompt_cache_boundary.py | 24 |
| tests/agent/test_prompt_cache_prefix_contract.py | 2 |
| tests/agent/test_memory_provider.py | 70 |
| tests/agent/test_soul_md_profile_isolation.py | 3 |
| tests/agent/test_soul_legacy_bot_protocol.py | 2 |
| tests/providers/test_registry_home_scope.py | 3 |
| tests/providers/test_transport_parity.py | 9 |
| tests/providers/test_provider_registry.py | 4 |
| tests/providers/test_provider_profiles.py | 10 |
| tests/providers/test_named_custom_reasoning.py | 6 |
| tests/skills/test_grounded_citations_skill.py | 42 |
| tests/skills/test_skill_blueprint_contracts.py | 9 |
| tests/skills/test_optional_skill_self_paths.py | 1 |
| tests/persistence_sqlite/core/test_assembly.py | 16 |
| tests/persistence_sqlite/core/test_admin_doors.py | 4 |
| tests/persistence_sqlite/core/test_wal_checkpoint_strategy.py | 7 |
| tests/persistence_sqlite/core/test_storage_failure_copy.py | 7 |
| tests/cron/test_timezone.py | 11 |
| tests/cron/test_scheduler_storage_retry.py | 7 |
| tests/cron/test_recurring_persisted_error_recovery.py | 3 |
| tests/tui_gateway/test_model_switch_reasoning_flag.py | 2 |
| tests/tui_gateway/test_image_render_config.py | 2 |

244 passes across 22 modules.

## ACP public entry point on recovery

Detached Linux baseline, same disposable Python 3.14.10 lane. Ran uv sync --frozen --extra acp --group test --group dev. The installed hermes-acp --check exited 0. A new hermes-acp process received newline-delimited JSON-RPC initialize, ID 1, protocolVersion 1, empty clientCapabilities, and clientInfo named baseline-fixture. The response reported agentInfo.name hermes-agent, agentInfo.version 0.0.0, protocolVersion 1 and loadSession true. Closing stdin produced exit 0. This verifies the editor handshake and clean EOF, including the externally visible distribution version. No auth method or model turn was invoked.

## Main recovery — terminal renderer verification

Clean detached a6d60eda, Linux x86-64, Node 26.12.1, standalone pnpm 12.15.0, Vitest 4.1.12. Reused the prepared workspace; pnpm install --frozen-lockfile exited 0. The command ran with a scrubbed environment, isolated HOME and HERMES_HOME, system CA trust, CI=true and umask 022. No test, application source or timeout was changed.

| Command | Exit | Files | Tests | Duration |
|---|---:|---|---|---:|
| pnpm --dir apps/desktop exec vitest run --maxWorkers=2 --project ui | 1 | 1,702 passed, 1 failed | 14,810 passed, 2 failed, 0 skipped | 2,996.87 s |
| Same command with src/lib/ui-preferences/sync-defaults.test.ts appended | 0 | 1 passed | 4 passed, 0 skipped | 11.09 s |

The full-run assertion at sync-defaults.test.ts:168 expected the explicit false auto-speak preference in the synthetic native store after a fixed wait. The file contained the theme alone. The browser-reload case at :171 timed out after 15 seconds. The fixture uses real async writes, timers and repeated module loads; the isolated run did not reproduce either failure. A timing dependency is plausible; the runs do not establish the cause. Both outcomes predate application changes. Treat retry passes as overlapping with this suite.

Raw full-run log SHA-256: 1a2750eb3433efeff398f48f79981af4843f5dc64d1125b25069bbd459171dbc. Machine-local files are work/ui-run/recovery/ui.log, status, retry.log and retry-status. The detached checkout remained clean. This is jsdom renderer coverage; it does not exercise the native window manager, signed installer, live accounts or a real OS registration.
