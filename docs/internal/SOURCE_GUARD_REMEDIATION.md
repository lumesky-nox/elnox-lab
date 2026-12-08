# Source guard remediation

Reviewed on December 8, 2026. Starting review `ab3046dbddf48e2cb5339939bb2ec2440024c0eb`. Remediated candidate `512217ecba8e36b656c51220cf0903be57c503f7`. The changes are contained in commits `c0791710`, `17384279` and `512217ec`.

## Reproduction and disposition

The portability, backend-import and health checks passed on main `494c28c37ae73ef6f4c9a1d1c91713d97709f0e1` against itself. The same 37 distinct findings reproduced on the original consolidation `588e8df1` and the starting High-review candidate against current main. The findings are counted by original path, location and rule. The pair of lines in the stock fixture and the two rollback connections each have an independent finding. The final candidate clears all 12 portability findings and all 12 blocking health findings. One health advisory is resolved. Seven blocking backend imports and five advisories remain.

### Windows portability

All of these are reported as blocking by the Windows footgun check. Locations refer to the starting candidate. A line-specific POSIX annotation records the existing platform guard where the scanner cannot see it.

| Location | Rule | Cause and resolution |
| --- | --- | --- |
| `scripts/elnox_distribution_acceptance.py:14` | Subprocess encoding | Native installer output was decoded with the host locale. Decode UTF-8 explicitly with replacement for mixed native diagnostics. The installer exit and refusal checks stay in force. |
| `scripts/install_elnox.py:398` | Text-mode fdopen encoding | The nested open obscured binary mode from the checker. Name the descriptor before opening the same binary stream. |
| `scripts/install_elnox.py:428` | Bare POSIX UID | Windows dispatches to its own installer, and the fall-through requires Linux or macOS. Record the guard beside the real UID read. |
| `scripts/install_elnox.py:429` | Bare POSIX UID/GID | The real and effective ID checks run in the same Linux or macOS path. Record that guard at the comparison. |
| `scripts/elnox_macengine/runtime.py:282` | Bare POSIX UID | The staging entry could reach a POSIX owner check on Windows. Refuse before any staging check on non-POSIX systems and retain the owner comparison on POSIX. |
| `scripts/elnox_macengine/native.py:21` | Subprocess encoding | macOS tool metadata depended on locale decoding. Decode UTF-8 strictly for native qualification records. |
| `scripts/elnox_macengine/native.py:34` | Bare POSIX UID | The UID checks were short-circuited on non-macOS, but sysctl ran before the platform refusal. Move the refusal before sysctl and document the Darwin guard on the UID check. |
| `scripts/elnox_dist/upgrade.py:48` | Bare POSIX UID | Windows observations use `_windows_source`. The finding was in the POSIX observer. Record the dispatch boundary. |
| `scripts/elnox_dist/native_check.py:96` | Subprocess encoding | ELF and Mach-O tool output used locale decoding. Parse it as strict UTF-8. Windows uses its dedicated import analysis. |
| `scripts/elnox_dist/engine_payload.py:280` | Bare POSIX UID | Staging verifies Linux x64 before entering the POSIX branch. Document the guard and preserve every ancestor and owner comparison. |
| `scripts/elnox_dist/staging.py:35` | Bare POSIX UID | The UID read is in the alternative to the Windows SID/ACL branch. Document the split. |
| `scripts/elnox_desktop_dist/electron.py:184` | Subprocess encoding | The Linux readelf loader inventory used locale decoding. Read it as strict UTF-8 and preserve rejection of unexpected names and search paths. |

### Code health

| Original location | Rule | Severity | Resolution or current disposition |
| --- | --- | --- | --- |
| `apps/desktop/electron/main.ts:1` | FILE_LINES | Blocking | Resolve registered and presentation names together through the existing identity module. Main returns to 17,762 lines. Tests cover development overrides and registered name precedence. |
| `docs/internal/fixtures/packaged_bootstrap.py:256` | HX006 | Blocking | Bound the disposable launcher subprocess to 120 seconds. |
| `docs/internal/fixtures/runtime_verification.py:114` | HX006 | Blocking | Bound Git revision lookup to 15 seconds. |
| `docs/internal/fixtures/runtime_verification.py:121` | HX006 | Blocking | Bound Git archive generation to 120 seconds with a disposable file, then extract the successful tar through the existing data filter. |
| `docs/internal/fixtures/runtime_verification.py:260` | PS-P05 | Advisory | Pass the explicit cleared fixture environment to Electron, including its original private scratch paths. |
| `docs/internal/fixtures/verify_windows_admission.py:1` | FILE_LINES | Blocking | Extract three loopback mock-provider functions verbatim. The receipt workflow watches and stages the additional file. Native admission and confinement logic stay in the original harness. |
| `docs/internal/fixtures/verify_windows_admission.py:440` | HX015 | Advisory | A direct fixture connection creates the deliberately unsupported rollback state. Current line 446. Keep the native test until changes to connection behavior can be qualified. |
| `docs/internal/fixtures/verify_windows_admission.py:446` | HX015 | Advisory | The refusal test directly opens SQLite through the guarded VFS. Current line 452. Keep that native observation. |
| `docs/internal/fixtures/verify_windows_admission.py:1828` | BLE001 | Blocking | Log the original traceback and preserve aggregation with stock coexistence results. |
| `docs/internal/fixtures/windows_iocp_probe.py:89` | HX012 | Advisory | The standalone thread observes an event and signals the native loop. It reads no profile context. Preserve the native timing fixture. |
| `docs/internal/fixtures/windows_live_coexistence.py:87` | BLE001 | Blocking | Log the captured traceback while retaining the first failure and releasing the stock fixture. |
| `docs/internal/fixtures/windows_live_coexistence.py:119` | HX015 | Advisory | The fixture deliberately takes a real competing writer lock on the disposable stock DB. Current line 120. Preserve the contention check. |
| `docs/internal/fixtures/windows_stock_hermes.py:143` | HX011 | Blocking | Dispatch the four existing stock probe actions by table with the same unknown-action refusal. |
| `docs/internal/fixtures/windows_stock_hermes.py:340` | HX012 | Advisory | The server thread serves the disposable mock provider in the stock fixture. Current line 342. Leave the stock execution context and native harness unchanged. |
| `hermes_cli/main.py:1` | FILE_LINES | Blocking | Move adjacent gateway-subcommand detection into the existing startup helper while preserving the watchdog’s activation point. |
| `tests/hermes_cli/test_config.py:1` | FILE_LINES | Blocking | Move the five initial persona and legacy migration cases into a focused file with identical test bodies. |
| `tests/test_elnox_bootstrap.py:232` | HX011 | Blocking | Select the same five receipt corruption cases by table and retain the refusal assertions. |
| `tests/test_elnox_runtime_verification.py:34` | HX011 | Blocking | Select the same five package mutations by table and retain inventory refusal assertions. |

### Remaining backend imports

The backend-import guard still fails at all seven original locations. The source and fixture referenced by this table are byte-identical to the starting review.

| Location | Severity | Reason for keeping the finding visible |
| --- | --- | --- |
| `elnox_windows_store.py:280` | Blocking | The production-module backup function directly imports the private WAL copier. The Windows receipt owner holds the lease and owns both verified SQLite connections. The path-based admin API owns its connection opening and has a different native ownership contract. |
| `docs/internal/fixtures/windows_canonical_store.py:184` | Blocking | Uses the declared SQLite schema version to seed the exact prior-version fixture while retaining an enrolled transcript. A public test interface would need to preserve the declared version used for seeding. |
| `docs/internal/fixtures/windows_canonical_store.py:209` | Blocking | Patches native execution of the real schema initializer to interrupt at precise ALTER boundaries. |
| `docs/internal/fixtures/windows_canonical_store.py:389` | Blocking | Runs the exact FTS integrity probe inside a controlled maintenance transaction. |
| `docs/internal/fixtures/windows_canonical_store.py:406` | Blocking | Interrupts the backend repair strategy so the fixture can prove invalid repair is refused. |
| `docs/internal/fixtures/windows_canonical_store.py:436` | Blocking | Exercises private maintenance entry points with real custody, staged handles, and interruption points. |
| `docs/internal/fixtures/windows_canonical_store.py:513` | Blocking | Hooks the same copier used by the backup path and interrupts at the observed physical write boundary. |

A storage owner and native Windows reviewer should agree where the backend operation and interruption probes live and ensure the caller retains sole authority to open the source and destination under the receipt-bound lease and verified VFS. Keep the same busy deadline, WAL consistency, memory journal, epoch check, integrity check and checked no-replace publication. Requalify native ACL and SID refusals, sidecar substitution and crash-left replay, stale epochs, backup interruption, complete restore, collision and replacement refusals, and live stock Hermes coexistence. Installed Windows activation separately needs the independently attributed WFP evidence described in the previous review.

## Verification commands

The toolchain came from the existing PM lock. Python 3.14.9, Node 26.12.1, pnpm 12.15.0 and Ruff 0.15.22 were used. The pinned pnpm store was reusable offline.

```sh
python scripts/check --only footguns,no-tmp,backend-imports,ruff,health,blob-size,line-endings --base origin/main
python -m scripts.code_health --base origin/main
ruff check .
git diff --check origin/main HEAD
git diff --check ab3046db HEAD
```

The separate code-health run exited successfully with zero blocking and five advisory findings. The seven-check command exited 1 solely for backend imports. Ruff, scratch paths, blob size, line endings and Git whitespace passed.

```sh
scripts/run_tests.sh -j 5 --file-retries 0 \
  tests/hermes_cli/test_config.py tests/hermes_cli/test_home_init_soul.py tests/hermes_cli/test_startup_fast_guards.py \
  tests/hermes_cli/test_unsupervised_pid1_warning.py tests/test_elnox_bootstrap.py tests/test_elnox_bootstrap_platform.py \
  tests/test_elnox_runtime_verification.py tests/scripts/test_elnox_{runtime_distribution,desktop_distribution,macos_engine}.py \
  tests/persistence_sqlite/admin/test_backup_parity.py tests/persistence_sqlite/admin/test_backup_opens_tracked.py \
  tests/test_elnox_windows_{gateway,sessions,epoch,network_evidence,provider,listener_offer,diagnostic_socket}.py \
  tests/tui_gateway/test_chat_response_surface_fixtures.py tests/ci/test_plugin_catalog_ci_confinement.py
scripts/run_tests.sh -j 2 --file-retries 0 tests/scripts/test_elnox_source_package.py tests/scripts/test_elnox_engine_payload.py
scripts/run_tests.sh -j 1 --file-retries 0 tests/hermes_cli/test_plugins_cmd_catalog.py
pnpm --dir apps/desktop exec vitest run electron/product-identity.test.ts electron/elnox-chat-bridge.test.ts \
  electron/local-gateway-unsafe-path.test.ts electron/source-backend.test.ts electron/appimage-payload.test.ts \
  electron/updater/appimage-install.test.ts scripts/elnox-desktop-admission.test.mjs src/components/assistant-ui/clarify/ \
  src/app/session/hooks/use-message-stream/chat-response-fixtures.test.tsx --maxWorkers=2
pnpm --dir apps/desktop exec eslint electron/main.ts electron/product-identity.ts electron/product-identity.test.ts
pnpm --dir web exec vitest run --maxWorkers=2
pnpm --dir ui-tui run build:ink
pnpm --dir ui-tui exec vitest run src/__tests__/createGatewayEventHandler.test.ts --maxWorkers=1
```

The Python runner used an external launcher to change its scratch root only. The host marks `/var/tmp` read-only and gives `/tmp` UID 65534. The source-package and engine tests reproduced the same three failures and eight setup errors on the old and repaired candidates with foreign-owned scratch. Both suites passed all 50 tests with owner-controlled workspace scratch. The offline catalog diagnostic used four previously digest-verified locked wheels and changed only the detached setup fixture’s acquisition path. A portable loopback diagnostic exercised all six canonical mock-provider rounds. The extracted provider functions and the five persona test bodies matched their original ASTs. The staged Windows fixture lookup and a real Git export completed. Windows-native ownership, WFP and the installed Electron sandbox still require suitable hosts.

| Suite | Passing | Notes |
| --- | ---: | --- |
| Focused Python | 538 | 21 files, zero failed, ten skipped across native-platform lanes |
| Source package and engine payload | 50 | Two files with owner-controlled scratch, zero failed |
| Offline catalog | 41 | Detached fixture acquisition points to the locked wheelhouse, zero failed |
| Desktop | 173 | 11 files, explicit `0022` umask |
| Dashboard | 639 | 86 files |
| TUI | 107 | Ink build passed before the regression suite |

## GitHub state

The isolated review branch advanced from `ab3046dbddf48e2cb5339939bb2ec2440024c0eb` to `512217ecba8e36b656c51220cf0903be57c503f7` by fast-forward. Staging is `b1f32f80f817dba4996a54c69905c76eb15ec556`. Main is `494c28c37ae73ef6f4c9a1d1c91713d97709f0e1` and development is `1527b04536eaa252f440ee302a81bc7f6ce59211`. The README, license and notices, Desktop clarification fix, restored chat fixtures, and the production storage and release gates match the prior review.

Run [47997320239](https://github.com/lumesky-nox/elnox-lab/actions/runs/47997320239) remains queued for `blacksmith-2vcpu-ubuntu-2404` with no runner or steps at `437c37402e3e0c6f85c50e294e7a0d6319a3cfc2`. The latest main CI is also waiting for that runner label. GitHub records zero runs for `512217ecba8e36b656c51220cf0903be57c503f7`. When the backend findings are resolved and the runner is available, verify the review ref and dispatch one CI run with `release=false`. Record its reported head SHA.

## Files changed in the review candidate

- `.github/workflows/elnox-windows-receipt.yml`
- `apps/desktop/electron/main.ts`
- `apps/desktop/electron/product-identity.test.ts`
- `apps/desktop/electron/product-identity.ts`
- `docs/internal/fixtures/packaged_bootstrap.py`
- `docs/internal/fixtures/runtime_verification.py`
- `docs/internal/fixtures/verify_windows_admission.py`
- `docs/internal/fixtures/windows_live_coexistence.py`
- `docs/internal/fixtures/windows_provider_fixture.py`
- `docs/internal/fixtures/windows_stock_hermes.py`
- `hermes_cli/_startup_fast.py`
- `hermes_cli/main.py`
- `scripts/elnox_desktop_dist/electron.py`
- `scripts/elnox_dist/engine_payload.py`
- `scripts/elnox_dist/native_check.py`
- `scripts/elnox_dist/staging.py`
- `scripts/elnox_dist/upgrade.py`
- `scripts/elnox_distribution_acceptance.py`
- `scripts/elnox_macengine/native.py`
- `scripts/elnox_macengine/runtime.py`
- `scripts/install_elnox.py`
- `tests/hermes_cli/test_config.py`
- `tests/hermes_cli/test_home_init_soul.py`
- `tests/scripts/test_elnox_macos_engine.py`
- `tests/test_elnox_bootstrap.py`
- `tests/test_elnox_runtime_verification.py`
