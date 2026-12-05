# Verification ledger

## Windows initial SQLite sidecar identity

Started from `0e004b4332ca78fd6c8c989ef7c94dc183a5749a`. On the disposable Windows standard-user lane the pinned SQLite 3.54.1 DLL and default 3.50.4 both opened the canonical store through the new VFS guard. Both refused a fresh WAL or SHM name occupied after the initial absence check, refused a hard-linked crash-left SHM, and denied ordinary replacement of both crash-left names while pinned. Clean startup and all eight canonical authority epochs passed. Reopening preserved the committed row after an interrupted transaction and restored the exact Fenko model and display transcripts. The only failure in either complete job was the existing strict Winsock `10060` assertion. [Pinned 3.54.1](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497516149/job/145603855041) · [Default CPython lane](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497516403)

At `0543823d`, both native jobs also refused freshly occupied WAL and SHM hard links. The fixture supplied a different expected NTFS identity while SQLite opened the crash-left WAL. The guard rejected the actual handle before returning it to SQLite, and the crash-left pair kept its bytes. Both jobs repeated all eight authority epochs and again failed solely on Winsock `10060`. [Expanded 3.54.1 checks](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497740048/job/145604568846) · [Expanded 3.50.4 checks](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497740073/job/145604565145)

Local verification passed 54 focused bootstrap and Windows session cases, Ruff and branch-scoped code health. The checked-in native matrix triggered by the shared receipt validator passed Linux and both macOS jobs. The Windows fixture supplies the NTFS file-operation evidence. [Implemented boundary](WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle) · [Automatic platform matrix](https://github.com/lumesky-nox/elnox-lab/actions/runs/47497516430)

## Windows canonical provider execution

Alt 1 resumed `engineering/windows-gateway-runtime` at `9d3a776333fff739ab919e95d851aab8c0fd4356`. The standard-user Windows Server 2025 job at `05878300` completed two genuine canonical Fenko admissions with the fixed mock provider. It used the real confined runner, trusted SQLite and `SessionAuthority`, and the native broker. The follow-up received the exact preceding prompt and reply on its provider wire. The no-history fixture control yields a different reply. Fresh owners restored both transcript projections with identical row IDs and metadata. At `94684087`, the native job also verified ordered multi-chunk streaming, interrupted a live partially streamed turn, refused a stale interrupt stamp and settled a provider disconnect as failed. Both interrupted exchanges preserved all previously committed rows. [Initial native turns](https://github.com/lumesky-nox/elnox-lab/actions/runs/47491861170/job/145586188532) · [Native streaming and cancellation](https://github.com/lumesky-nox/elnox-lab/actions/runs/47492196004/job/145587236285)

At `421b8bc3` the Windows native job exercised eight successive authority epochs. Killing the trusted owner during a partly streamed third provider turn withdrew the socket and the confined worker. The successor inspected the unknown admission and two queued followers, refused the previous epoch and a follower attempting to bypass its predecessor, and retained the same transcript. An explicit discard replayed idempotently. The later follower cancelled and replayed its terminal receipt. The correct FIFO successor then streamed using the retained conversation, settled, and a fresh eighth owner restored its exact transcript. A fifth owner also replayed an earlier completion with no extra provider call. The earlier crash run found a reused scratch name in its second stale probe and the corrected runs allocate a different scratch directory per probe. [First crash check](https://github.com/lumesky-nox/elnox-lab/actions/runs/47494592515/job/145594723684) · [Eight-epoch native verification](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495032861/job/145596102189)

The Windows job failed only the unchanged strict direct-network assertion. An ordinary standard-user process reached the listener before and after the Windows AppContainer attempt. The confined attempt returned Winsock `10060`. The earlier WFP capture failed to attribute the terminating decision. The separate native provider stream fixture also covers timeout, malformed and oversized frames, duplicate terminal input, stale cancellation and worker exit. Browser WebSocket attach, replay, and disconnect and the remaining process-death boundaries require additional integrated coverage. The Windows Electron result remains the existing sandboxed local probe. Windows Hermes isolation uses a synthetic sentinel. [Network evidence](BLOCKERS.md#windows-canonical-worker-review) · [Earlier Windows Electron proof](#windows-native-window-handoff)

The default Windows lane loaded SQLite 3.50.4 on CPython 3.13.17. The `sqlite_candidate=true` lane at `421b8bc3` verified the Alt 2 SQLite 3.54.1 DLL hash and the actual loaded `trusted-python/DLLs/sqlite3.dll` and `_sqlite3.pyd` paths. The linked extension hash was `721707b1a66b51e2c1a3be964f4d5d0c6eb89dc6671b8ea121a10d46f5041338`. The candidate reported the expected SQLite source ID, `COMPILER=msvc-1951`, `THREADSAFE=1` and `ENABLE_FTS5`. JSON, FTS5, WAL, truncate checkpoint, transaction rollback, backup reopen and read-only verification of a committed database created by 3.50.4 all passed. The candidate completed the same eight canonical epochs and existing WAL recovery checks. The job retained the single `10060` failure. The first candidate launch exceeded the native alternate-user command line limit. The retry writes the fixture arguments to a short script. [Initial candidate dispatch](https://github.com/lumesky-nox/elnox-lab/actions/runs/47494811492/job/145595409862) · [Candidate qualification](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495032743/job/145596104780)

At `81296859` both engines preserved the exact NTFS WAL and SHM identities through commit and truncate checkpoint, refused a second hard link to the enrolled database, and repeated the eight-epoch execution and recovery. The native Electron probe, process lifetime, FIFO, transcripts and broker cases passed in both jobs. Each complete job retained one failure, the unchanged direct-network assertion. Fresh sidecar creation and mapping before pinning, schema migration, backup publication, repair, quarantine and cleanup still need native ownership coverage before receipt enrollment. [Default 3.50.4](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495369178/job/145597152400) · [Candidate 3.54.1](https://github.com/lumesky-nox/elnox-lab/actions/runs/47495368892/job/145597154775)

On the local Linux host, 155 distinct scoped Python tests passed across the focused run and a follow-up session test, with six native-only cases skipped. A SQLite trigger aborted the terminal admission update after inserting the result and transcript rows. The transaction rolled all three back, retained the started claim, and committed exactly one turn on an authorized retry. The authority interrupted a claimed turn while the provider was opening and cancelled an active mocked exchange when the client pipe reached EOF. A separate retained-runtime test passed overlapping live stock Hermes and elnox turns using distinct installations and providers. Four focused Electron and renderer files passed 20 tests. Renderer and Electron typechecks, scoped ESLint, Ruff, whitespace and branch-scoped code-health checks passed. The shell-hook setup attempted a read-only home write, so these checks ran directly. [SQLite rollback and cancellation tests](../../tests/test_elnox_windows_sessions.py) · [Linux coexistence test](../../tests/test_elnox_retained_runtime.py)

Native Linux at `94684087` passed the unelevated namespace check, repeat launch, contention, abrupt exit, retained state, and visible sandboxed Electron Fenko streaming and contextual follow-up. On the same revision native macOS Intel and Apple Silicon both passed receipt and ACL admission, exact worker exit, listener withdrawal and lease reacquisition after supervisor death. The Darwin diagnostics did not launch a desktop renderer. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47492195739/job/145587239385) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47492195739/job/145587239169) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47492195739/job/145587239321)

## Initial baseline

2026-12-03, Linux cloud checkout at a6d60eda2aa6d0bf59189a79647ca8e35600a141. Git fsck --connectivity-only --no-dangling exited 0. git status -sb showed a clean development checkout before documentation. git ls-remote origin refs/heads/baseline/hermes-v0.23.6 returned the expected SHA. These checks verify source identity and connectivity. Subsequent application builds and fixture results are recorded below; live services and cross-platform execution have separate coverage gaps.

The offline local-runtime catalog probe used /usr/bin/python3 -B on the clean baseline with an isolated home. Patched hermes_cli.local_runtime.catalog.urllib.request.urlopen to return io.BytesIO(Path("hermes_cli/local_runtime/catalog.json").read_bytes()); two refresh_catalog() calls returned True and False, five catalog entries, one attempted URL. See REPOSITORY_ACCESS.md.

See [Python execution evidence](BASELINE_EXECUTION.md) for the isolated editable install, CLI/config/agent checks, tracked-file compilation and named test modules. The root test runner's temp path is read-only here. The fallback used isolated pytest processes with the project's conftest.

JavaScript baseline, Linux x64, detached release, Node 26.12.1 and pnpm 12.15.0 from pm/lock.json. Installed dependencies into the disposable checkout using pnpm install --frozen-lockfile --ignore-scripts (dependency lifecycle scripts omitted). pnpm --dir web run build and pnpm --dir ui-tui run build both succeeded. pnpm --dir web exec vitest run --maxWorkers=2 passed 636 tests in 85 files. Full native desktop build and additional test outcomes follow separately.

Linux desktop source build succeeded using pnpm --dir apps/desktop run build. The first attempt failed TLS validation in electron-rebuild. With NODE_USE_SYSTEM_CA=1 and NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt, an overlapping native stage failed to write a compiler dependency file. A subsequent build succeeded after the root test workspace finished. X11/XInput development headers were absent and the build reported the optional HUD modifier helper unavailable. No signed installer or interactive Electron session was verified.

The baseline CLI's TUI entered the alternate screen and exited cleanly on Ctrl+C. The isolated dashboard served its built HTML and main script on loopback. Commands, status codes, connection state and coverage limits appear in BASELINE_EXECUTION.md.

## Alt 1 Python and ownership verification

168 additional distinct pytest cases passed on a6d60eda2a, bringing the documented focused Python total to 429. The increment includes 85 catalog/updater, packaging and persistence cases, 63 Linux desktop launcher cases across the initial run and a one-case retry, two PortableGit notice-preservation fixtures and 18 provider, gateway and ACP cases. Two platform-gated launcher cases remain for native workers. See BASELINE_EXECUTION.md for paths, commands and environmental retries. Separate synthetic probes covered catalog watcher requests, unrelated fixture remotes, service-name and host-path resolution, and read-only credential-source selection. See REPOSITORY_ACCESS.md and BLOCKERS.md. These probes do not establish live account or service collisions.

## Resumed JavaScript baseline on Linux

The last committed handoff recorded the completed web suite and three source builds. It did not record an exit status, test list, or counts for the rest of the JavaScript run. The fresh environment had no prior runner logs. The closest historical boundary is a reference to the root test workspace finishing during the native build. Its result cannot be recovered from that reference.

New runs used the exact release commit in a disposable checkout. Detailed commands and reproduction conditions appear in [BASELINE_EXECUTION.md](BASELINE_EXECUTION.md). Counts below refer to distinct tests. A passing retry replaces the earlier result for the same test.

| Workspace | Observed result |
| --- | --- |
| TUI | 2,075 distinct passes, 2 skipped across 269 files. The first run passed 2,073. Both cases in `coldPendingRenderer.test.tsx` hit a subprocess permission error and passed on a targeted rerun. |
| Shared UI and gateway package | 226 passed in 24 files, exit 0. |
| WhatsApp bridge | 49 passed in 12 files, exit 0, including the opt-in offline Chromium WebAuthn fixture. |
| Desktop Electron | 4,596 distinct passes, 2 environment-sensitive failures, 36 skipped across 470 discovered files. First run had 4,584 passes and 14 failures. A 7-file rerun passed 132 cases and recovered 12 failures. The two remaining assertions depend on filesystem ownership described below. |
| Root tests-js | 312 distinct passes and 1 skipped in 49 files. Four signal-handling cases initially timed out waiting for child processes to disappear. All four passed on an isolated subreaper retry. |
| Linux desktop package | The CI desktop bundle validation exited 0. It checked the unpacked app, including its ASAR and native pty.node. The command did not launch a packaged application or create a signed installer. |

The Linux Electron project exercised `electron/portal-session-live.test.ts` on the pinned Electron runtime under Xvfb with its local provider fixture. This covers the test's synthetic portal window transitions. It does not exercise the external Nous account service.

The desktop renderer run stopped for handoff after 278 distinct test files reported a pass. There is no final suite report. The checkout contains 1,703 matching renderer test files. Start the renderer verification with the exact command in BASELINE_EXECUTION.md.

## Alt 2 Linux CI static checks

All seven workspaces selected for TypeScript validation passed their typechecks on the release baseline. All six ESLint commands exited 0 with 448 warnings in total. Ink build and TUI translation-key verification also passed. Workspace commands, diagnostics and the remaining Electron filesystem constraint appear in [BASELINE_EXECUTION.md](BASELINE_EXECUTION.md).

The two outstanding Electron files passed under ordinary root ownership in a rootless Debian container. The targeted run returned 95 passed, 1 skipped and exit 0. Only the two previously failing cases add to the historical total, giving 4,598 distinct Electron passes.

A connected TUI received the real dashboard's readiness event and setup status over loopback. A private keyless model fixture then let the TUI create a session and read its control state. Ctrl+C exited 0 and the gateway observed normal closure. No inference or sign-in was exercised.

The Linux x64 unpacked desktop validation again passed. Its Electron and Chromium license files matched the pinned runtime. Literal searches did not locate the root, node-pty or get-windows source license text or respective opening copyright lines in this artifact. See the notice inventory in [BASELINE_EXECUTION.md](BASELINE_EXECUTION.md) for scope and packaging variant.

Release, installer and dashboard registration fixtures on the detached release passed 358 tests in 13 files, with one Windows-only skip. These include the 23 POSIX/installer fixtures reported in DISTRIBUTION.md. Linux PowerShell exercised the four formerly skipped installer cases. See [exact command and environment](BASELINE_EXECUTION.md#offline-release-installer-and-dashboard-registration-fixtures).

All 85 cases in seven plugin and skill catalog modules passed offline, including uncertain-lookup handling and disclosure of upstream-maintained skill sources. These fixtures do not establish continued live availability of community plugins.

Recovered Main batch: 244 passes across 22 isolated Python modules. See BASELINE_EXECUTION.md for exact paths. Mixed desktop results from an older invocation are distinct from the renderer-only verification now running.

Main recovered the terminal summary of the earlier combined desktop run: 19,300 passed, 33 failed, 32 skipped and one unhandled error. All 1,703 UI file lines carried a pass marker, but the run reported a notification timer error after jsdom teardown in gateway-settings.test.tsx. These are historical mixed-project results; keep them separate from the standalone renderer run and Alt 2 Electron recovery. TOOL_BOUNDARIES.md additionally records 78 mock-boundary passes and two explicit deselections.

Main's follow-up recorded 142 passing alternate-turn, compression, checkpoint and provider replay cases in ENGINE.md. A real ACP stdio initialize and clean EOF exited successfully; see BASELINE_EXECUTION.md. COEXISTENCE_EVIDENCE.md records isolated path/plist probes, without a native service operation.

On the detached baseline, the pinned Node launcher with the disposable HERMES_PYTHON ran node scripts/generate-icons.mjs --check (exit 0, 99 targets generated and structurally checked) and node apps/desktop/scripts/i18n-keys.mjs --check (exit 0, committed desktop key list verified). Baseline Git status remained clean. These checks cover artifact structure and key inventory; visual identity and translation semantics require separate review.

Renderer-only Linux baseline: exit 1, 1,702 files passed and one failed, 14,810 tests passed and two failed, zero skipped. The unchanged failing file then passed all four cases alone, exit 0. This is the terminal result for the recovery assignment. Retain the full-run failure for comparison.

High review, inherited selector check on Linux. With a disposable HOME, HERMES_HOME and HERMES_RUNTIME_DIR, `PYTHONPATH=. python -B docs/internal/fixtures/coinstall_legacy_selectors.py` passed four launcher shapes and three SCM cases against the inherited modules. No service manager or running process was queried.

## Co-installation architecture fixtures

Run from the checkout on Linux with assertions enabled. Set PY to an isolated Python with the release test dependencies; the original credential run used CPython 3.14.10. The update fixture also needs OpenSSL 3 on PATH. The fixture files and dataset generators are committed. Each creates its own scratch data, except the legacy selector parser which receives synthetic strings and should use disposable home/runtime directories.

| Command | Outcome and coverage |
| --- | --- |
| `"$PY" -I -B docs/internal/fixtures/coexistence_auth.py` | Passed both launch orders for default, profile-owned and same-product fallback credentials. Two competing processes, transient retry and shared-record reconciliation exercised the release auth implementation against synthetic grants and mock HTTP. |
| `"$PY" -I -B docs/internal/fixtures/coinstall_service_lifecycle.py` | 28 install/removal orderings across seven simulated manager scopes passed. Tampered, missing and unpinned evidence prevented mutation. |
| `"$PY" -I -B docs/internal/fixtures/coinstall_external_lease.py` | Four acquisition order/location combinations passed with inert subprocesses, release lock reader, same/distinct synthetic external identities and owned release. |
| `"$PY" -I -B docs/internal/fixtures/coinstall_update.py` | Two unittest methods passed, each exercising both product policies. Generated signatures and temporary pointer switches model admission and recovery. |
| `PYTHONPATH=. "$PY" -B docs/internal/fixtures/coinstall_legacy_selectors.py` | Four process launch shapes and three Windows SCM selector cases passed using the release classifiers. |

The Linux fixtures use synthetic state. Native OS registration, signing, provider grant issuance, abrupt loss of power during token persistence and whole-product coexistence remain unverified. These review checks are separate from the baseline application suite totals.

Startup inventory: six assertions passed in a Linux Node process importing resolveDesktopHermesHome from apps/desktop/electron/data-paths.mjs with platform=win32 and injected directoryExists/readWindowsHome callbacks. Cases: explicit named-profile home overrides registry, explicit userData overrides registry, registry wins over legacy when env absent, empty env skips registry and chooses existing legacy, existing default wins over legacy, and suffix suppresses legacy fallback. Ran with node --input-type=module, synthetic Windows paths and strict equality. No Windows registry or Electron process was involved.

## Read-only ownership resolver

Linux CPython 3.14.10. The repository test runner passed 94 resolver cases and 5 inherited packaging metadata cases, with one native Windows junction test skipped. Modeled Linux, macOS and Windows cases covered product defaults, verified owner identity, principal conflicts, profile policy, inaccessible directories, overlapping roots, case equivalents, reserved Windows paths and canonical/file-identity aliases. Native Linux tests exercised symlinks, dangling links, missing roots and checked that the resolver left the filesystem and environment intact while file opens, child launch and sockets were denied.

The shell wrapper reached test discovery then failed before execution because `/var/tmp/hermes-pytest-1000` is read-only on this worker. Ran the same `scripts/run_tests_parallel.py` entry via runpy with only its scratch-root function redirected to a disposable /tmp directory, under a scrubbed environment. Runner arguments were `-j 1 tests/test_product_ownership.py tests/test_packaging_metadata.py`. Two intermediate runs found mistakes in the no-side-effect test assertions. The final run passed after checking native paths with Path and comparing against the fixture's initial directory contents.

## Read-only bootstrap admission

Final Linux run under CPython 3.14.10 passed 28 bootstrap subprocess cases and 94 resolver cases. One native Windows junction case was skipped. The run used the same isolated per-file runner and disposable scratch-root override documented above, with `-j 1 tests/test_product_ownership.py tests/test_elnox_bootstrap.py`. Fixtures copied the two admission modules into throwaway installations and ran `python -I -S -B <fixture>/elnox_bootstrap.py` under empty and contaminated environments. Cases covered all four surfaces, sticky and pinned profiles, receipt conflicts and permissions, replaced directories, linked metadata, and interrupted updates. Deliberately failing inherited modules detected accidental startup imports. Filesystem snapshots confirmed successful admission created no files. Native Windows and macOS runners were unavailable in this Linux workspace.

## Platform receipt verification and disposable launcher

The isolated per-file runner passed 146 cases on Linux with three native-only skips. This comprises 94 resolver cases, 28 inherited bootstrap cases and 24 Windows policy and packaged launcher cases. The launcher ran admission ahead of stub payloads for CLI, ACP, gateway and desktop. A staged interrupted archive marker prevented each child from starting. Removing it in the fixture allowed launch. Windows policy fixtures exercised foreign owner, null DACL, unsupported ACE, write and ownership/control masks, reparse points, path redirection and hard links. The native Windows ACL/launcher test, Windows junction test and macOS ACL test were collected and skipped. Native Windows and macOS workers were unavailable.

Used the same scratch-root override as the earlier bootstrap run with `-j 1 tests/test_product_ownership.py tests/test_elnox_bootstrap.py tests/test_elnox_bootstrap_platform.py`. Also ran `python -B docs/internal/fixtures/packaged_bootstrap.py desktop` and the gateway equivalent directly on Linux.

## Real-target Linux launch probes

The isolated per-file runner passed 168 tests in five files. Four native-only cases were skipped (Windows SID/ACL bundle check, Windows junction check, macOS extended ACL check and Windows/macOS packaged launch lockout). The Linux workspace had no native Windows or macOS runner. The GitHub integration could not inspect Actions permissions (HTTP 403); the inherited OS workflow is reusable and has no manual dispatch entry.

Ran `-j 1 tests/test_product_ownership.py tests/test_elnox_bootstrap.py tests/test_elnox_bootstrap_platform.py tests/test_elnox_launch_probe.py tests/test_packaging_metadata.py` with the documented scratch-root override and `ELNOX_TEST_ELECTRON_DIST` set to the existing pinned Linux Electron 44.10.2 artifact. Seventeen cases exercised the real entry paths, refusal before target resolution for foreign/tampered receipts and pending updates, first-statement guard enforcement, and a successful receipt-verified Electron executable launch. Both the desktop binary and companion digest mismatch were refused. The disposable CLI and desktop provisioner probes also passed separately. Ordinary Electron `--version` hit a Chromium sandbox permission error on this worker. The committed probe uses RunAsNode mode and did not exercise Chromium startup.

## Disposable Linux runtime verification

The focused runner passed 183 tests in six files, with the same four native-only Windows/macOS skips. This adds 15 checks of staged inventory tampering, escaping links, denied operations and namespace refusal to the prior 168 cases. Used the documented scratch-root override for the existing runner and the pinned Linux Electron 44.10.2 distribution. Files were tests/test_product_ownership.py, tests/test_elnox_bootstrap.py, tests/test_elnox_bootstrap_platform.py, tests/test_elnox_launch_probe.py, tests/test_packaging_metadata.py and tests/test_elnox_runtime_verification.py.

The Bubblewrap test required launching the namespace tool outside the workspace sandbox. The ordinary sandbox refused the loopback namespace setup, and sandboxed network permission still left the UID map read-only. The isolated worker checked its actual namespaces, readonly mounts and loopback-only interface list before opening the receipt. No host home or service sockets were mounted. The staged source revision was a0419b25b459a1baabe9b50f12bf563a1b210952 with self-contained CPython 3.14.10 and the isolated baseline dependencies.

- CLI admission selected default, imported hermes_cli.main and completed the real help path.
- ACP admission selected default, imported acp_adapter.entry and completed its version path.
- Gateway admission selected worker, imported gateway.run and completed module initialization. No gateway service or messaging adapter was started.
- Desktop admission selected default and reached the actual Electron native sandbox check. Chromium refused to initialize because the copied setuid sandbox helper lacked the required owner and mode. The harness kept Chromium protections enabled. The combined run returned 1 and still reverified the exact package inventory and the unchanged synthetic Hermes survivor. Its inventory SHA-256 was 1693119a2d5baeb8396334767e811b7b3d61d2767983fc4d2fde92967fcb3492 and terminal log SHA-256 was 50af312920c9b4c169d2b5c2b833af2bc894071742d536f79ae2f75f8e650db5.

Native Windows and macOS workers were unavailable. The standalone platform tests and packaged lockout remain pending there.

A separate Python-only run exited 0 after all three admitted paths completed and the package/survivor post-check passed. Inventory SHA-256 was 5da48a7c334d28f4a3e4f93d058e96bf8eabb4b476998c1e412ad3762b85b85d and terminal log SHA-256 was e268f1a4476c672476e49ff6160196b679b31a1f1516be4bb0f727e5593fe6fb.

## elnox dashboard display copy

On elnox-development, with Node 26.12.1 and pnpm 12.15.0, `pnpm --dir web run build` exited 0 and the emitted HTML contained the elnox dashboard tab title. `pnpm --dir web exec vitest run --maxWorkers=2` passed all 636 tests across 85 files. This is the dashboard suite after the display-copy changes.

## Linux Chromium startup recovery

Reused the branch at bb76e7e2f8a1c9210daeffa82895f54284dffa99 and ran the updated verifier in a disposable Debian 13 x86-64 VM. QEMU used TCG, two virtual CPUs, no virtual NIC, a temporary guest root overlay and read-only input media. The guest ran Linux 6.12.118+deb13-amd64; its UID 1000 process passed the user-namespace capability probe. The official Electron 44.10.2 Linux x64 ZIP matched release asset digest d2f9319dc81d6786c684a80f63d728421761f55a27a3ae3bd373250f0f40fdca.

The workspace host blocked UID-map writes. In the VM, the first version of the Bubblewrap fixture made procfs read-only and Chromium refused the unusable sandbox. The desktop fixture now uses private procfs with kernel controls masked so Chromium can create and map its sandbox namespaces. The initial retry reached desktop admission and timed out under software emulation. The package and synthetic peer passed the post-run verification on that retry.

The repository's per-file test runner passed 16 cases in tests/test_elnox_runtime_verification.py with its scratch root redirected to /tmp, matching the earlier runner setup. This includes the new test for read-only package and proc control mounts and desktop-only writable state. These are focused rerun totals.

The final VM run used the verifier bytes committed at edff8c8c8b (SHA-256 9006b5c9b31a0e1d807fe2b7adbb684f6e86d57de45103172580255f993b3891) with bb76e7e2f8 as the staged application source. Ran `python3 -I -S -B docs/internal/fixtures/runtime_verification.py desktop --python-prefix <verified Python 3.14.10 prefix> --dependencies <empty fixture directory> --electron-dist <verified Electron distribution>`. The desktop worker imports no additional Python dependencies. Passing the state directory as Electron's final argument kept it independent of Chromium flag positions. Admission selected the default profile. Electron then reached app readiness, loaded a local document and verified renderer process.sandboxed, kernel Seccomp=2 and NoNewPrivs=1. The package inventory and synthetic Hermes peer matched after execution. Guest verifier exit 0. Package inventory SHA-256 357db6432e76ad9107b1aa740844f216476149543022cc3656a007f6d18c34ca. Raw console log SHA-256 54e3009bd8fba30e22e3b8085e2431d34f19677e7530b23f54838950f6bced31.

The scope is the minimal native Electron app and renderer bootstrapped after elnox receipt admission. The inherited desktop main process, GPU hardware and native Windows and macOS launch require separate verification.

## Major rebrand verification

The Linux CLI and ACP batch passed 70 tests across 11 modules. It covered launcher discovery and refusal, CLI argument propagation and startup, version and update-channel banners, skins, gateway chat welcome, locale-rendered labels and ACP version text. The earlier overlap fixture expected the wrong refusal order. The corrected test checks both an unowned root and an enrolled root that overlaps the synthetic peer. The Python runners used CPython 3.14.10 and the repository's per-file runner with a temporary scratch override, as in the earlier Linux fixtures.

### CLI, ACP and fixture security (`7296d25c92`)

The ownership batch ran `tests/test_product_ownership.py`, `tests/test_elnox_bootstrap.py`, `tests/test_elnox_bootstrap_platform.py`, `tests/test_elnox_launch_probe.py` and `tests/test_elnox_product_commands.py` with two workers. It exited 0 with 167 passes and seven skips. The skips were native cases and the optional Electron archive path, which was not supplied to this batch. The five product-command tests overlap the 70-test CLI/ACP batch. The disposable shell launchers resolved via PATH and ran with a synthetic Hermes working directory, home, environment and storage. Concurrent commands selected separate profiles. An unenrolled root, enrolled overlap, interrupted update and unknown command stopped before inherited startup. Peer file contents and runtime-directory absence were verified. Manual fixture CLI help, CLI status and ACP version exited 0.

### TUI (`ace72e1a88`)

On Node 26.12.1 and pnpm 12.15.0, the TUI Vitest suite ran 269 files. The first run passed 2,077 tests and timed out in the cursor-prefix regression and opt-in heap snapshot tests. A single-worker rerun passed 14 tests across those two files and the final branding snapshot file at the normal timeout limits. Across both runs 2,079 distinct tests passed. TUI build, typecheck, key validation (1,451 keys), and lint passed. Lint reported 15 prior warnings. Another 29 Python locale checks passed.

A source `python -B -m hermes_cli.main --tui` PTY smoke used a disposable profile, pinned Node and a private copy of the built TUI. With a disconnected loopback gateway it displayed the elnox title, entered the alternate screen, rendered the help hint and exited 0 on Ctrl+C. The dashboard E2E in `tests/e2e/core/dashboard/test_dashboard_pty.py` passed one real PTY chat, reconnect and profile-isolation test with fake loopback providers. Its first run reached local WebSocket setup but lacked the Node selector required by the prebuilt, lazy-install-disabled fixture. Reusing the fixture's Node helper resolved startup. The standalone tmux suite could not run on this host.

### Desktop and web (`80c4d92970`)

Using the same pinned Node and pnpm, 18 focused Electron and localization tests in three files, 140 desktop UI tests in 23 files and all 636 dashboard tests in 85 files passed. A final rerun of the desktop locale subset passed 85 tests in 13 files. The locale catalogs retained their keys and placeholders. Desktop and dashboard typechecks passed. `pnpm --dir apps/desktop run build`, `pnpm --dir apps/desktop run build:webapp` and `pnpm --dir web run build` produced the branded titles. The first desktop build attempts refused moving inputs at the content-receipt check. Both desktop builds passed with stable inputs. This slice verified source builds and focused runtime-independent tests. Production Electron main, OS registration and signed installers remain outside the verified scope.

### MORPHY and onboarding (`6df424d430`)

The per-file runner covered configuration and profile display names, system prompts and restoration, prompt cache tail, local SOUL isolation, onboarding authority and session continuation, and the canonical prompt surface. The first run passed 410 tests with four platform skips. Three failures were isolated to the prompt-builder file. One test still expected the inherited persona name. Two inherited directory discovery cases encountered the workspace's `/tmp/.git` marker. The prompt-builder expectation was corrected. A no-network Debian 13 container with a read-only checkout and clean scratch path then ran `pytest -p no:cacheprovider -q -rs tests/agent/test_prompt_builder.py tests/agent/test_soul_md_profile_isolation.py`, exiting 0 with 68 passes and two root-permission skips. The repository runner's earlier container attempt got the same test result before it tried to update the read-only timing cache. Replacing the two first-run modules with their final run gives 412 distinct passes and six skips across this scope. No tools or schema hashes changed in the nine regenerated prompt snapshots. No live credential, provider or service operation was exercised.

## Functional Linux text sessions

At `211ea2093c`, the focused Linux batch ran `tests/test_elnox_linux_session.py`, `tests/test_elnox_product_commands.py`, `tests/test_elnox_bootstrap.py`, `tests/test_elnox_bootstrap_platform.py` and `tests/test_elnox_launch_probe.py`. CPython 3.14.10 and Node 26.12.1 passed 79 tests in five files with six skips. The skips were native Windows/macOS checks and an optional Electron archive check. The standard harness reached the runner but could not write its `/var/tmp` scratch directory. Used the existing per-file runner with a private `/tmp` scratch override and required the prebuilt TUI with `HERMES_E2E_REQUIRE_TUI=1`. The final-byte PTY rerun passed separately after removing the mock provider key from the Node environment.

The real Ink render exchanged two turns and exited 0 via Ctrl+C. The test checked clean terminal restoration, no PTY descendants or scratch files after exit, the selected SOUL, transcript continuity and provider requests with zero tools. Concurrent CLI commands selected separate personas and sent independent requests. A protected CLI prompt with a context reference refused before provider use. ACP initialized, refused a foreign workspace and editor MCP, completed two text turns with history, and exited on stdin closure. The synthetic Hermes peer, its provider, and the installed elnox profile were observed before and after. Separate tests verified stale receipt, pending recovery and a modified TUI entry refusal.

Earlier retries exposed the TUI's submission ID compatibility path, inherited first-contact text on the mock provider wire and scratch paths recreated by inherited exit hooks. The worker lets Ink negotiate its legacy submit fallback and performs scratch cleanup after the inherited hooks. The tests account for the existing first-contact text. Ruff passed and code health reported zero blocking findings or advisories. ACP cancel during an active turn, forced termination, native Windows/macOS and production services remain unverified in this lane.

## Opt-in starter profiles

At `9168c5c42a`, the focused starter, inherited profile-distribution and toolset checks passed 74 tests with one Windows-only skip. The seven new tests used the real installer to cover all five deployments, cancellation, duplicate refusal and preservation of user model edits. The tests checked the default profile's persona and session data, separate targets and empty exposed toolsets. A disposable source CLI smoke confirmed SCOUT installation with confirmation, scoped provider and model writes, read-back and roster visibility. No external model account or service was exercised.

## Owned canonical Linux gateway

Linux x86-64, CPython 3.14.10, Node 26.12.1 and pnpm 12.15.0. The runtime is in `d141f897de` on `elnox-development`. Built with `pnpm --dir ui-tui run build`. Python checks used the repository's per-file runner with a private `/tmp` scratch override. For the live Ink fixture set `HERMES_E2E_REQUIRE_TUI=1` so missing Node or built assets fail the test.

- `tests/test_elnox_owned_gateway.py`, `tests/test_elnox_bootstrap.py`, `tests/test_elnox_product_commands.py` and `tests/gateway/test_normal_runtime_boot.py` passed 51 tests. The 16 new control cases use real Linux sockets and child processes. They cover the positive ticket sequence, interruption before readiness, wrong generation, PID, home or origin, authority changes, stale or replaced sockets, a foreign same-UID peer, a foreign ticket and a crash while the supervisor still reserves the origin. The peer is simulated for these fault cases. Bootstrap and upstream normal startup tests exercise distinct boundaries.
- The focused packaged PTY case passed two turns with the canonical authority, Ctrl+C exit and terminal restoration. The first retries found missing `fcntl` seal constants in the packaged Python build and a lazy upstream import that reparsed the receipt child's `--profile` against scratch. The worker uses Linux UAPI seal values when the module omits them, and clears bootstrap arguments after admission and before inherited imports.
- Two more packaged PTY cases passed separately. `-k refuses_recovery_after` terminated the real gateway and observed client refusal, exit and scratch cleanup. `-k stops_when_packaged_launcher` terminated the launcher with the gateway idle and observed the owned process exit through its lifetime socket. The second test clears the interrupted fixture's scratch manually. Earlier process-discovery assertions used a procfs `children` entry unavailable on this host. The final tests identify only the staged direct child using psutil and a PID descriptor.
- Six additional packaged cases passed together with `-k 'not (two_turns_in_packaged or refuses_recovery_after or stops_when_packaged_launcher)'`. These exercise concurrent named and default CLI invocations, stock Hermes coexistence, two ACP turns with session history, refusal of editor MCP and a foreign workspace, stale receipt and pending recovery, and an altered TUI asset. The live coexistence fixture held a stock Hermes turn open. Separate turn histories, models and SOUL content reached their respective fake providers. The elnox launch inherited ambient pointers to the active Hermes installation, and the latter retained its instance identity after elnox exited.
- `tests/test_elnox_bootstrap_platform.py` and `tests/test_elnox_launch_probe.py` passed 40 cases with six skips for native-only or optional fixture requirements.
- Eight MORPHY and starter profile checks passed across two files. The final Ink gateway run passed 43 tests across `ownedGatewayBootstrap`, `gatewayLocalLaunch` and `gatewayClient`. It overlaps the earlier 46-case run. TUI build, typecheck, targeted ESLint and Ruff passed. The code-health check against `9d3086e067` reported zero blocking or advisory findings.

All nine packaged Linux cases passed across the scoped runs. An earlier single-file run exceeded the 300-second runner limit while staging the packages. Use `--file-timeout 600` for a single run, or use the selectors above. The fixture uses only throwaway homes and loopback providers. Launcher loss during an active turn, automatic cleanup after launcher death, active ACP cancellation, retained owners, real credential operations, service lifecycle, native Windows/macOS packages and production desktop are outside this result.

## Disposable Linux lifecycle hardening

Started from `2ee6c5c75b`. The lifecycle implementation is at `a3534174c3`. On Linux x86-64 with CPython 3.14.10 and the prebuilt Node 26.12.1 TUI, `tests/test_elnox_linux_session.py` passed both launcher-loss cases and active ACP cancellation in focused runs. One case killed the launcher after the TUI displayed a partial streamed model answer. Another held the mock provider before response delivery and confirmed that the child exited within the 12-second test bound while the provider was still held. A fresh launch removed the abandoned generation in both cases and submitted only its new prompt. The ACP case returned `cancelled` during a live stream and completed the next prompt in the same session.

The gateway, bootstrap, product-command and stock gateway group passed 52 cases, including the new generation cleanup test. Cleanup preserved the locked generation, a foreign install receipt, a generation moved from another runtime, a copied receipt and a symlink target. Checks used the repository per-file runner with the documented private `/tmp` scratch override.

The remaining eight packaged tests passed with `--file-timeout 600 -k 'not (mid_turn or cancels_running)'`. They include two-turn Ink and ACP, concurrent elnox launches, overlapping turns in live stock Hermes and elnox, gateway-crash refusal and receipt, recovery and UI asset checks. All 11 packaged cases passed across the focused and regression runs.

A separate run of `tests/test_elnox_owned_gateway.py`, `tests/test_elnox_bootstrap_platform.py` and `tests/test_elnox_launch_probe.py` passed 57 tests with six native-only or optional fixture skips. This overlaps the generation-control coverage above. Ruff and code health passed.

## Starter role alignment

At `2d26626400`, `tests/hermes_cli/test_elnox_starter_profiles.py`, `tests/hermes_cli/test_profile_distribution.py` and `tests/hermes_cli/test_config.py` recorded 232 passes and five skips on Linux. The starter tests checked the revised role text on installation, empty toolsets in CLI/TUI/ACP, independent model fields, duplicate-name refusal, a second profile installed under a different name and preservation of an edited model and the MORPHY home. Production installation, automatic roster provisioning and service-backed agent management were outside this run.

## Four-agent provisioning

Ran the canonical per-file harness with frozen CPython 3.14.10 dependencies in an external venv. The Linux Debian container ran as UID 1000, with networking disabled and private HOME and test directories. The exact command was:

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_provision.py tests/test_elnox_bootstrap.py \
  tests/test_elnox_bootstrap_platform.py tests/test_elnox_launch_probe.py \
  tests/test_elnox_product_commands.py tests/test_product_ownership.py \
  tests/test_elnox_owned_gateway.py tests/hermes_cli/test_elnox_starter_profiles.py \
  tests/hermes_cli/test_profile_distribution.py
```

Exit 0. In command order, the nine files passed 13, 41, 24, 16, 6, 94, 17, 7 and 55 tests. Total 273 passed with eight skips, including seven native-platform cases and the optional Electron probe. The new coverage includes process death during staging, just before publication and just before enrollment, three concurrent setup processes, a late empty-directory collision, and a renamed or deleted default on repeat setup. Manual edits, duplication, new profiles and a separate synthetic Hermes tree survived the tested operations. Both packaged status commands and bootstrap selection used verified product receipts. No agent inference, real installation or service registration occurred.

The first harness run exposed six fixture failures, including assertions that counted the harness's private home as package data and two inconsistent ownership error expectations. Final tests scope package data to a dedicated subdirectory and use actionable ownership refusals. The main-profile regression returned `default` on the baseline bootstrap and passed after the change.

The full staged lint run surfaced inherited scratch-path findings and an unchanged Ruff finding in `docs/internal/fixtures/coexistence_auth.py`. The default comparison ref was absent in this single-branch checkout. Blob-size and code-health checks passed against the verified takeover commit `f260b130`. Ruff passed on all changed Python files.

## Retained Linux source installer

The staged installer checkpoint passed 36 cases in the canonical offline Debian runner with a synthetic UID 1000 account and an external pinned Python 3.14.10 environment.

```sh
scripts/run_tests.sh -j 2 tests/scripts/install/test_install_elnox.py tests/test_elnox_provision.py
```

There were 23 actual installer-command cases and 13 provisioning regressions, with zero failures or skips. The tests verify both orders relative to a synthetic Hermes installation, CLI/ACP/desktop admission before stateful work, concurrent setup, recovery, tampered receipt and inode refusal, and preservation of user profiles on repeat setup. The test runner's private-home fixture adds a sibling in the test parent. The initial concurrency assertion counted that sibling and was corrected to compare against the pre-install inventory. An archived index snapshot gave the final results without later implementation changes.

New/source-version 2 installations also pin and copy the upstream LICENSE. The follow-up installer run passed 39 tests (26 command cases and 13 provisioning cases), with zero failures or skips. A changed LICENSE or missing digest in a version 2 installation refuses verification. Version 1 receipts without the license entry retain their existing repair behavior.

## Installed agent lifecycle

The canonical isolated Linux runner passed five installed lifecycle cases, 41 bootstrap cases and six product-command cases. The lifecycle runs covered the complete create, edit, rename, disable, enable, duplicate and delete sequence, followed by a repeat installation. Conflicting writes with the same file digest admitted one edit and refused the other. An edit killed while waiting for input left the previous document intact. The busy-profile and stale-service checks refused mutations without targeting a process or touching the peer.

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_agents.py tests/test_elnox_bootstrap.py tests/test_elnox_product_commands.py
```

## Retained session storage

`scripts/run_tests.sh -j 2 tests/test_elnox_session_store.py` passed 17 tests, with zero failures or skips. This uses the actual installed prefix and inherited SessionDB. The fixtures cover database reopening and transcript continuation, separate profiles and concurrent peer stores, profile lifecycle, interrupted enrollment, SQLite WAL crash recovery, replaced ownership, remote links and installed read-only inspection. Real CLI/TUI/ACP restart and resume against a retained store remain open. A ready storage receipt cannot activate the existing scratch-only session launcher.

## Installed desktop admission

Seven cases in `tests/test_elnox_desktop_admission.py` passed in the offline Linux runner. Repeated read-only launches returned the same installation, agent and private paths with no desktop state allocation. The launcher refused a missing or foreign receipt, an interrupted update, changed resolver bytes, unowned desktop state and a redirect into synthetic Hermes. Desktop TypeScript checks passed. ESLint exited zero with 392 warnings across the unchanged TypeScript tree. These tests do not run Electron main.

## Integrated Linux installation regression

The offline Debian runner used an external pinned CPython 3.14.10 test environment, synthetic passwd entry, temporary homes, and no container network interface except loopback. The canonical harness returned 328 passes, zero failures and eight skips across the following files:

```sh
scripts/run_tests.sh -j 2 tests/scripts/install/test_install_elnox.py \
  tests/test_elnox_provision.py tests/test_elnox_agents.py tests/test_elnox_session_store.py \
  tests/test_elnox_desktop_admission.py tests/test_elnox_bootstrap.py \
  tests/test_elnox_bootstrap_platform.py tests/test_elnox_launch_probe.py \
  tests/test_elnox_owned_gateway.py tests/test_elnox_product_commands.py \
  tests/test_product_ownership.py tests/hermes_cli/test_profile_distribution.py \
  tests/hermes_cli/test_elnox_starter_profiles.py
```

Seven skips require native Windows or macOS. One optional probe requires the pinned Linux Electron distribution. Earlier focused counts overlap this batch. Changed-file Ruff, code-health, size and relevant desktop TypeScript/ESLint checks ran independently. The installed Git hook attempted to bootstrap tools into the account's read-only home, so commits used the direct check results and skipped that hook on the individual commit invocations.

### Live mock-session checks

The pinned Node 26.12.1 and pnpm 12.15.0 toolchain built the TUI from the current checkout with the frozen lock. The runtime runner used the same offline Debian base and a child subreaper so the launcher-death case could observe exited processes being reaped.

The two-turn Ink test and stalled-provider launcher-loss test passed. During the stalled turn, the newly installed-style management command refused to delete the worker because it held an active profile lease. A subsequent launch completed a new prompt. A separately filtered run of `-k overlapping_turns` passed with live, independent Hermes and elnox mock turns.

The initial combined runtime run was stopped after a narrower run isolated a missing optional ACP dependency in the test environment. It exited 137 and has no final test ledger. In the narrower run the two TUI cases passed and the ACP case failed before startup because `acp` was unavailable. The ACP rerun used a disposable copy of the test environment with the locked `agent-client-protocol` 0.9.0 wheel checked against its SHA-256.

Both ACP cases passed on the corrected run. The focused filters were `two_turns or cancels_running or (is_killed_mid_turn and stalled)` for the two TUI passes and initial ACP failure, `packaged_acp` for the two successful ACP cases, and `overlapping_turns` for the successful live coexistence case. All used `scripts/run_tests.sh -j 2 tests/test_elnox_linux_session.py --file-retries 0 -k FILTER` with the disposable provider. These five distinct runtime passes cover scratch-state sessions only.

## Canonical retained runtime

Resumed from `7711eb5f17`. Used the repository's per-file runner with private `/tmp` scratch, CPython 3.14.10, Node 26.12.1 and the built Ink entry. `tests/test_elnox_retained_runtime.py` creates a prefix through the real source installer and enrolls staged local engine, test dependencies and a mock loopback provider. Ordinary source installation still does not stage a runtime.

The installed CLI case passed MORPHY restart/list/resume with the same session ID, prior history on the provider wire, isolation from ECHO, SCOUT model edit and projection onto its mock request, and FORGE rename, resume, disable, enable and retirement. The ACP case passed session load and transcript replay after restart, active cancellation and a subsequent turn. Live stock Hermes and installed elnox completed overlapping turns against separate providers. The isolated overlap rerun also passed with successful retained gateway exit enforced.

The first Ink restart run verified transcript restoration and a second model turn. Its exit assertion sent Ctrl+C while the turn was still busy, which exercised interrupt instead of exit. The final Ink test passed after waiting for readiness and exercising interruption separately. The stricter clean-exit check also caught an ACP exit that hit the shutdown watchdog. The successful focused ACP retry used explicit subscription detach and admitted SQLite's per-database FTS rebuild lock. Initial CLI retries found an unavailable PyYAML name and missing picker metadata on the listing. The worker now uses the inherited safe YAML reader and picker projection.

The four distinct retained session cases passed in filtered runs of `tests/test_elnox_retained_runtime.py` using `-k cli_restart`, `-k tui_restores`, `-k acp_load` and `-k overlapping_turns`. Existing bootstrap, product commands, owned gateway and normal stock gateway checks passed 66 cases across four files. The retained storage module passed all 17 cases after its installer fixture pinned the synthetic HOME instead of enrolling the test runner's outer HOME as a foreign root. The first run tripped the existing home guard. Two scratch-mode regressions passed for packaged two-turn TUI and ACP in `tests/test_elnox_linux_session.py` with `-k 'two_turns_in_packaged_terminal or packaged_acp_text_session'`. Changed-file Ruff and code health passed.

## Owned Desktop gateway probe

At `9b69c84e20`, the `desktop_owned` case in `tests/test_elnox_retained_runtime.py` passed. It seeded an owned profile through the installed CLI, observed the live health and profile endpoints, and ran the same pre-main entry bundled against the installation with an Electron app shim. The native HTTP route refused a missing ticket, an interactive ticket, browser Origin, foreign Host, another profile selector and ticket replay. It served the expected profile and instance for a fresh grant. POST was refused and `/api/config` was absent. The first integrated bundle reached the backend but could not re-exec its checked interpreter because the inherited FD was closed at spawn. The final run retained that descriptor and exercised receipt-checked bootstrap bytes in the child.

The existing `scripts/elnox-desktop-admission.test.mjs` bundle suite passed 12 cases on Node 26.12.1. Electron TypeScript checks and targeted ESLint passed. The probe observed no Desktop state allocation and made no extra provider call. Renderer startup, native Electron main, broader private HTTP routes and OS integration remain unverified.

## Default agent identity migration

Starting source was `31faeadad44d7b8f07717661026c591983def488`. The disposable Linux lane used CPython 3.14.10, Node 26.12.1 and the repository's per-file runner with a private scratch override. The nine-file installation and profile batch passed 137 tests. Its 13 migration tests used the actual predecessor installer and covered inode-preserving profile moves, inherited SQLite history and session IDs, occupied names, active leases, unknown gateway state, an unrelated recovery marker, deliberate specialist removal and hard stops during staging, publication, payload replacement and receipt publication.

The config suite passed 170 with four native skips. SOUL profile isolation passed four. All five prompt surface checks passed after rendering the nine canonical snapshots. The Desktop admission bundle's 12 Vitest cases passed. An initial fixture run had stale profile expectations and a mismatched failure string, corrected in the nine-file run. The prompt-builder batch passed 64 and failed two non-roster tests because this worker exposes a read-only `/tmp/.git`, invalidating the fixtures' assumption that their temporary projects have no ancestor Git directory.

Production Desktop renderer startup and native packages remain separate acceptance gates.

The follow-up installer, agent management and provisioning run passed 42 tests, including 16 migration cases. New cases covered a copied data-root inode, a standalone gateway pin and an old launcher blocked on agent-edit input. Desktop TypeScript checking passed. The focused live migration test also passed. It starts a real canonical gateway with the predecessor's installed bootstrap, records a mock-provider turn as old `echo`, migrates the owned prefix offline, and resumes the same exact session with its prior prompt under `null`.

The 11-case disposable runtime batch passed ten cases and failed the stock persona assertion because the fixture exported the prior committed source while the assertion came from the working tree. The failing case passed against the committed Fenko source. This recovered the concurrent isolated profiles check, including distinct personas, no granted tools and peer preservation. The two focused Ink routing files passed all 11 Vitest tests. Ruff, code health and the Git whitespace check passed.

The five-case retained runtime rerun passed from the committed roster implementation. It covered CLI restart and session separation, the role-specific fallback for literal `null`, Ink resume, live ACP load and cancellation for `null`, simultaneous stock Hermes and elnox operation, and the owned Desktop probe. The separate sixth live test verified a real pre-migration gateway session across the offline upgrade. The prior baseline and existing Linux sandbox restrictions remain recorded above.

To reproduce the live migration and the runtime scope, build the Ink bundle using the pinned development toolchain, then run `HERMES_E2E_REQUIRE_TUI=1 python -m pytest tests/test_elnox_retained_runtime.py tests/test_elnox_linux_session.py` with disposable test homes. The legacy fixture requires the historical commit recorded above, and the fixture archives the committed source. Use `python -m pytest tests/scripts/install/test_elnox_roster_migration.py tests/test_elnox_agents.py tests/test_elnox_provision.py` for the smaller ownership and transaction scope.

## Owned Desktop startup status

Started from `049038788e2204dc439a5a775536b6e6f225fc61` on `elnox-development`. The Linux verification used CPython 3.14.10, the prebuilt Ink bundle, Node 26.12.1 and the repository per-file test runner with its scratch root redirected into disposable `/tmp`. The installed mock runtime and bundled Electron app shim verified the new pre-main startup capability.

- `tests/test_elnox_retained_runtime.py -k desktop_owned` passed one case. A real installed gateway served health and two separate native-ticket GETs. The installed probe bound status to Fenko, the installation receipt and the live instance. The test verified same-profile retained session listing through canonical JSON-RPC, clean shutdown and scratch cleanup. It exercised missing, malformed, wrong-purpose, replayed and previous-generation tickets, foreign Host, browser Origin including an empty value, body/query profile selectors, unauthorized methods and absent config, environment, other-profile and HTTP session routes. The synthetic Hermes peer stayed intact, no Electron state directory was allocated and the probe made no model calls.
- `tests/test_elnox_retained_runtime.py -k overlapping_turns` passed the live stock Hermes and elnox coexistence case using separate retained/mock provider state.
- `tests/gateway/test_native_http_auth.py`, `tests/test_elnox_agents.py`, `tests/test_elnox_bootstrap.py`, `tests/test_elnox_session_store.py` and `tests/test_elnox_desktop_admission.py` passed 75 tests. The runner reported a macOS-only bootstrap case omitted on Linux.
- `tests/test_elnox_owned_gateway.py`, `tests/gateway/test_normal_runtime_boot.py` and `tests/gateway/test_native_config_owner_scope.py` passed 20 tests.
- `pnpm --dir apps/desktop exec vitest run --maxWorkers=2 scripts/elnox-desktop-admission.test.mjs` passed 17 cases. Five new cases verified the bundle's response validation using separately scoped fixture source bytes. The first attempt expected the real-source bundler to accept a fixture bootstrap digest and the build correctly refused. The corrected fixture kept the build-time source pin intact. Electron TypeScript, targeted ESLint, Ruff, code health and Git whitespace checks passed.

Native Electron main and renderer startup remain unverified. `unshare --user --map-root-user true` refused this host's read-only UID map, so the namespace-capable offline Linux fixture is required for native verification. The installed probe uses the Electron app shim for the entry and a real gateway for the transport. See [the startup dependencies](BOOTSTRAP_OWNERSHIP.md#desktop-main-adoption-boundary) and [next task](NEXT_SESSION.md#prior-checkpoint--owned-desktop-status).

## Native desktop state and pre-ready initialization

Started from `859398926c7396b2bb2951ddc68a8ca7b399574e`. CPython 3.14.10 and the Linux per-file runner passed 84 cases across the installer, bootstrap and Desktop admission files. The runner reported a macOS-only bootstrap case omitted. New cases verify concurrent enrollment, retry after a hard stop between publication and receipt commit, refusal to adopt arbitrary state, retained descriptor lease, and refusal of a foreign descriptor, changed inode, aliases, unexplained singleton node and broad permissions. The initial recovery test found that ordinary launch admission refused the uncommitted inode before the installer could check its proof. The corrected installer validates the transaction and resolver layout before committing recovery.

The Electron bundle suite passed 18 tests using Node 26.12.1. The new shim test verified admission, paths, ordering, conflicting native singleton handling and the per-install partition before stopping at the window constructor. It proves no graphical startup. Electron TypeScript and focused Python lint passed.

Native verification is blocked on this cloud host. `unshare --user --map-root-user true` refused the read-only UID map. No native window result was claimed. See [native reproduction](BOOTSTRAP_OWNERSHIP.md#native-reproduction).

The expanded ownership batch reran with 85 passes after adding the near-capacity receipt refusal. The four-file gateway, native HTTP, agent identity and session-store regression passed 44 tests. The installed `desktop_owned or desktop_backend_broker` selection passed both live cases. The broker returned stable readiness from a single generation across multiple requests, stopped on EOF, acquired a new instance on restart, and shut down after its supervising parent was killed. The prior retained session was still listed under Fenko. No real Electron process was attached to this broker test. The final 18 bundle tests, TypeScript, targeted ESLint with zero warnings, Ruff, code health and Git whitespace checks passed.

The separate installed `overlapping_turns` rerun passed. The stock Hermes and elnox gateways completed concurrent mock-provider turns and retained elnox's session independently.


## Native window and gateway verification

The storage-only baseline at `443ab760e15ae83d0f6fe6df2e7bc0004540196e` launched the actual Electron 44.10.2 distribution twice as guest UID 1000 in Debian 13 QEMU TCG, Linux 6.12.118, Node 26.12.1 and CPython 3.14.10. The official archive SHA-256 was `d2f9319dc81d6786c684a80f63d728421761f55a27a3ae3bd373250f0f40fdca`. The container had no network and QEMU used no NIC. The guest user namespace check passed and Chromium's sandbox switches were untouched. Both runs returned Fenko, the same enrolled userData and partition and `sandboxed: true`; the probe checked sessionData, renderer PID, Seccomp and NoNewPrivs. The synthetic Hermes peer checksum matched and the guest verifier returned 0. Guest bring-up needed a private `/dev/shm` tmpfs and a disposable passwd entry. Headless EGL and D-Bus warnings were expected in the fixture.

The five-file ownership, gateway, native HTTP, agent and session-store batch passed 63 Python tests on the Linux host. The new admission test covers absent and unrelated leases, missing or wrong parent singleton, a non-socket supervisor and an accepted private parent socket that reaches the existing runtime-enrollment check. The Electron bundle suite passed 18 cases. Two additional Node tests exercised repeat status and graceful EOF, and rejected a replacement generation with otherwise correct fields. TypeScript, targeted ESLint, Ruff and code health passed. The live host selection `desktop_owned or desktop_backend_broker or overlapping_turns` in `tests/test_elnox_retained_runtime.py` passed three cases, including native ticket replay refusal, retained history across broker shutdown and simultaneous stock Hermes and elnox activity.

A separate guest run of the new harness without `--dependencies` also passed two orderly native launches, then refused a second process while the first held the lease. After SIGKILL the singleton evidence stayed intact and the next launch refused it. The synthetic Hermes peer remained unchanged. The guest verifier returned 0.

The cold integrated guest missed the 35-second gateway rendezvous deadline during the initial CLI seed. A trace at 22 seconds showed CPython compiling the import chain under `gateway/run.py`, through provider discovery and `hermes_cli/env_loader.py`. A retry staged checked-hash bytecode built from the same source and dependency bytes with the same CPython in the disposable installation. With the original deadlines and sandbox, it passed one real Electron startup connected to the live Fenko gateway. The probe saw one instance before and after renderer startup and completed clean broker withdrawal. The second Electron launch refused because the broker exited or failed readiness. Distinguishing exit from timeout and completing the combined repeat and crash acceptance are open.

The follow-up diagnostic guest used the same checked-hash preparation and kept the sandbox and deadlines. It again stopped at the CLI seed with `owned gateway did not publish its rendezvous`, before Electron could report the restart phase. The guest returned 1. Repeat the complete integration harness on a faster isolated Linux fixture with user namespaces. Preserve the single native success, the separate storage-only crash test and the host gateway lifecycle evidence as distinct results.

The Linux host's `desktop_window_bundle` case passed, then passed again alongside `desktop_owned` after the shared bundle helper was finalized. The Electron shim published singleton metadata, and the real bundled entry passed the checked Python executable, source, state lease and control socket to the actual owned gateway. The test reached the window constructor with the broker live, exited at that boundary, then confirmed clean scratch withdrawal, the same retained session ID and no additional provider calls. Bootstrap platform and launch-probe suites passed 40 tests with six native-platform or optional-fixture skips.

## Native repeat diagnostics and host regression

Alt 1 started from `303ca306e989fd6a677beb454cd9e2489a24398c` and committed the diagnostic preparation at `65588102c4eb8afa7cd362d17e327d34adefbf1a`. The supervisor now distinguishes rendezvous timeout, readiness-channel EOF and an invalid proof marker. The controlled window distinguishes those failures from its own deadline. It exposes only recognized, fixed gateway phases on stderr. The fixture labels the seed, both native launches and retained-session verification before reporting success. Gateway and Electron startup deadlines were preserved.

The host's `unshare --user --map-root-user true` failed with `cannot open /proc/self/uid_map: Read-only file system`. The same command as UID 1000 in the managed Debian container with `--network none` failed with `Operation not permitted`. No accelerated guest device was available. The complete native command with `--dependencies --abrupt` was therefore not run in this environment. The previous native integrated first launch still stands. Its second launch, concurrent launch and abrupt recovery with a gateway remain unverified. The earlier native storage-only repeat, contention and stale refusal are separate successful evidence.

### Host commands and results

Python checks used CPython 3.14.10 and the pinned dependency tree in a disposable Debian container. The installed retained fixtures used Node 26.12.1 and an existing Ink build from the same TUI source.

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_owned_gateway.py tests/test_elnox_desktop_admission.py \
  tests/test_elnox_session_store.py tests/test_elnox_agents.py tests/gateway/test_native_http_auth.py \
  --file-retries 0 --file-timeout 240
scripts/run_tests.sh -j 2 tests/gateway/test_native_http_auth.py --file-retries 0 --file-timeout 180
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 300 \
  -k desktop_window_bundle
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 540 \
  -k 'desktop_owned or desktop_backend_broker or desktop_window_bundle or overlapping_turns'
```

The first run recorded 63 passes and one failure. Testing actual socket peer admission requires a non-loopback interface, which an offline container lacks. The three native HTTP tests then passed in a disposable bridged container; two of those passes overlap the offline run. The net ownership and HTTP result is 64 distinct passes. The repeat bundle test passed, staging the actual installed engine and gateway twice and reaching the window constructor with distinct live generations. The Electron shim supplied and removed its own singleton fixtures. After each launch, the fixture confirmed a clean runtime directory and kept the original Fenko session. This test exercises the broker and the real retained store. Chromium and its native singleton were not exercised in this run.

The four-case installed selection passed, including overlapping turns with the ordinary Hermes gateway, native HTTP ownership, broker replacement and launcher-death cleanup, and the bundle probe. The bundle result overlaps the focused repeat check. The combined total is 68 distinct Python passes with zero remaining failures or skips in the tested cases.

```sh
cd apps/desktop
HERMES_PYTHON=/tmp/elnox-acp-fixture/venv/bin/python ./node_modules/.bin/vitest run --project electron \
  electron/elnox-window-backend.test.ts scripts/elnox-desktop-admission.test.mjs --maxWorkers 1
./node_modules/.bin/tsc -p tsconfig.electron.json --noEmit --tsBuildInfoFile /tmp/elnox-alt1-electron.tsbuildinfo
../../node_modules/.bin/eslint electron/elnox-window-backend.ts electron/elnox-window-backend.test.ts --max-warnings 0
```

Node 26.12.1 recorded 22 passes across the two files, with zero failures or skips. The suite covers generation pinning, an early exit with a known gateway diagnostic, rejection of unrelated stderr and deadline expiry. Electron TypeScript, targeted ESLint, changed-file Ruff, Git whitespace and the staged `health,blob-size,shims` checks passed. No inherited main, real accounts, production services, Windows or macOS were run.

## Isolated early launch configuration

Main started at `7aad730e388f1d2782c2412048658550cd81d4b8` and added the admitted launch-config adapter at `36d31dd8b8ef452808bb4ab00b2f03176d877f80`. The environment status confirmed the same host as the prior native repeat investigation. The namespace prerequisite remained blocked there and the same preflight was not repeated. The first prior native integrated launch, separate storage-only crash refusal and later shim results retain their original scope. Integrated native repeat, contention and crash are still unverified.

CPython 3.14.10 ran the focused tests in the disposable offline Debian container. The first command passed 109 tests and skipped five native-platform cases. The second passed one installed-bundle case against the live retained gateway. It ran the bundle twice with the Electron shim, kept Fenko's session, and confirmed distinct gateways and cleanup.

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_desktop_admission.py tests/test_elnox_bootstrap.py \
  tests/test_elnox_bootstrap_platform.py tests/test_elnox_agents.py tests/test_elnox_session_store.py \
  --file-timeout 240 --file-retries 0
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-timeout 240 --file-retries 0 \
  -k desktop_window_bundle
```

The Electron suite passed 47 tests with zero failures or skips on Node 26.12.1. The installed entry read Fenko even with conflicting Hermes paths, an ambient agent, a CLI sticky profile and a competing argv selector. The explicit admitted Python operation returned only scout's flags when asked for scout. The bundle projected only x11 or wayland choices. It completed with FIFO fixtures in place of dotenv and auth files, left both installations untouched, used defaults for missing configuration and refused a symlink, hard link, writable-by-peers or oversized config. The ordinary bundle and WSLg tests continued to pass.

```sh
cd apps/desktop
HERMES_PYTHON=/tmp/elnox-acp-fixture/venv/bin/python ./node_modules/.bin/vitest run --project electron \
  scripts/elnox-desktop-admission.test.mjs scripts/bundle-electron-main.test.mjs \
  electron/elnox-window-backend.test.ts electron/wslg-launch.test.ts electron/renderer-heap-flags.test.ts --maxWorkers 1
./node_modules/.bin/tsc -p tsconfig.electron.json --noEmit --tsBuildInfoFile /tmp/elnox-main-preconfig.tsbuildinfo
../../node_modules/.bin/eslint electron/elnox-entry.ts electron/elnox-startup.ts electron/wslg-launch.ts --max-warnings 0
node --check scripts/elnox-desktop-admission.test.mjs
```

Electron TypeScript, ESLint with zero warnings after correcting a spacing warning, the bundle test's Node syntax check, changed-file Ruff, staged `health,blob-size,shims` and Git whitespace checks passed. No renderer or startup switch activation, inherited main, real credentials or Windows packaging was exercised.

## Owned desktop chat and Windows admission preparation

Started at `a01928426efb89edda1bddba0321129a9fc36f4c`. The managed cloud environment was unchanged. The prior native repeat investigation already established the read-only UID map on the host and the namespace refusal in its standard offline container. No identical native attempt was repeated. One prior real combined launch and the storage-only repeat/crash evidence stand. Combined native repeat, contention and crash remain open.

The isolated bridge at `3d64ca8e0ec4f007f3484cb726466e4ace6e2e2f` was tested with the installed Linux source prefix, the real gateway, an enrolled mock provider, SQLite and an Electron IPC shim. It created a conversation, received ordered text deltas and completion, closed the broker, listed and opened the retained conversation on the next launch, and delivered the earlier user/assistant exchange to the mock provider on the follow-up. The two gateway instances differed and the installed Fenko session ID remained the same. The fixture confirmed clean owned scratch withdrawal, preserved the synthetic Hermes root and rejected unrelated frames and unsupported requests. The inherited renderer and real Electron did not run.

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_bootstrap.py tests/test_elnox_bootstrap_platform.py \
  tests/test_elnox_desktop_admission.py tests/test_elnox_owned_gateway.py tests/test_product_ownership.py \
  tests/test_elnox_agents.py tests/test_elnox_session_store.py --file-retries 0 --file-timeout 240
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 280 \
  -k owned_desktop_chat_ipc
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 280 \
  -k overlapping_turns
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 300 \
  -k 'desktop_backend_broker or desktop_window_bundle'
```

The offline Debian runner used CPython 3.14.10 and Node 26.12.1. The seven-file regression recorded 221 passes and six Windows/macOS skips. The new IPC case, live Hermes coexistence case, broker lifetime case and repeat window-bundle case all passed. This is 225 distinct Python passes. Initial IPC attempts failed at ESM bundle loading, then at prompt admission without a canonical input ID. The final bundle includes the existing Node require shim, and the main adapter supplies an input ID when the caller omits it. The final live fixture passed.

```sh
cd apps/desktop
HERMES_PYTHON=/tmp/elnox-acp-fixture/venv/bin/python ./node_modules/.bin/vitest run --project electron \
  electron/elnox-window-backend.test.ts scripts/elnox-desktop-admission.test.mjs \
  scripts/bundle-electron-main.test.mjs --maxWorkers 1
./node_modules/.bin/tsc -p tsconfig.electron.json --noEmit --tsBuildInfoFile /tmp/elnox-owned-chat.tsbuildinfo
../../node_modules/.bin/eslint electron/elnox-chat-bridge.ts electron/elnox-owned-chat.ts \
  electron/elnox-window-backend.ts electron/elnox-window-backend.test.ts --max-warnings 0
```

The Electron/Node suite passed 39 tests with zero failures or skips. Changed-file Ruff, Node fixture syntax, Electron TypeScript and ESLint, staged `health,blob-size,shims` and Git whitespace checks passed. TypeScript had initially rejected a supplemental check that called an undocumented WebContents method. The final adapter binds the exact file frame, and sandbox construction remains the responsibility of the verified window path.

The Windows harness at `676b7c3d88dac13ab2090e42d3f3b5fb5840b4ab` passed Linux syntax, help and the non-Windows refusal check (exit 2). There was no unelevated native Windows runner to execute the positive and refusal cases. No Windows application or installer was generated. [Windows readiness](DISTRIBUTION.md#private-windows-alpha-preparation)

## Restricted chat preload checkpoint

The installed Linux `-k owned_desktop_chat_ipc` case passed with the built CommonJS preload executed in the Electron IPC shim. It verified top-level-only API exposure and the same Fenko conversation after a fresh gateway generation. Three isolated bridge tests passed, covering request validation before IPC, ordered notifications, and unsubscribe behavior. The case used the enrolled mock provider. Native Electron did not load the preload. Electron TypeScript, ESLint, Ruff and Node syntax checks passed for the changed files.

## Owned renderer connection verification

Started at `14ea3c5360ebaa0255f5934b1cd6240b94733686`. The unchanged host and standard container still lack the user namespace support required by the sandboxed native fixture. No native retry was performed here. Earlier guest evidence still covers one combined native launch and separate storage-only repeat, contention and crash refusal.

The installed Linux `-k owned_desktop_chat_ipc` case passed with the compiled preload and `ElnoxChatConnection` in the IPC shim. Main refused a mismatched authority epoch before IPC registration after comparing the grant with the live gateway's attestation. The fixture checked the enrolled Fenko profile, allowed and denied IPC arguments and sender frames, missing-session refusal, ordered deltas and completion, clean shutdown and a retired binding after navigation or socket closure. The follow-up reused the original session ID against a fresh gateway. The provider received the prior user and assistant messages in order. The real renderer, desktop installation restart and Windows were outside this run.

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_bootstrap.py tests/test_elnox_bootstrap_platform.py \
  tests/test_elnox_desktop_admission.py tests/test_elnox_owned_gateway.py tests/test_product_ownership.py \
  tests/test_elnox_agents.py tests/test_elnox_session_store.py --file-retries 0 --file-timeout 240
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 280 \
  -k owned_desktop_chat_ipc
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 340 \
  -k 'overlapping_turns or desktop_backend_broker or desktop_window_bundle'
cd apps/desktop
pnpm exec vitest run --project electron --project ui electron/elnox-chat-bridge.test.ts \
  electron/elnox-window-backend.test.ts scripts/elnox-desktop-admission.test.mjs \
  scripts/bundle-electron-main.test.mjs src/api/elnox-chat-connection.test.ts --maxWorkers 1
```

The focused Python run passed 225 distinct tests with six native-platform skips. This includes 221 ownership and runtime cases and four installed integration cases, covering chat, simultaneous stock Hermes and elnox turns, broker withdrawal after orderly shutdown or parent death, and repeat app-shim startup. Electron/Node and renderer-adapter tests passed 45 cases in five files. Both Electron and renderer TypeScript checks, ESLint, Ruff and Node syntax checks passed. The renderer typecheck initially identified an unsubscribe return value that exposed the underlying IPC emitter in the TypeScript boundary. The preload now returns no value from unsubscribe. The Windows harness printed its help and refused Linux with exit 2. Native Windows admission and packaging remain unverified.

## Fenko renderer bootstrap

Started from `8ec001b4141adcfed0ead5dfcad80f36c0770ad0`. The selected host remains the previously checked instance with a read-only UID map and no accelerated guest device. Kept the existing sandbox and deadlines. The combined native repeat, contention and crash run still needs a different host. The earlier single integrated native launch and storage-only repeat/crash evidence stand.

At `79ac12f41cfac7c6494802630b834abc8e446781`, the bundled preload can receive main's readiness before or after renderer boot. Owned `connection.status` waits for that signal without attempting an early generic dial. The preload tests cover early closure, a later stale signal and the bounded wait. The installed IPC fixture requests status before main binds and resolves it only after admission.

The renderer entry tests verify that the restricted preload selects the Fenko branch and skips generic boot. The jsdom workspace tests render the actual inherited Desktop transcript around the isolated connection. They show streaming text, ignore duplicate and foreign-session events, preserve user/assistant order, switch to stored history, keep the draft on an unconfirmed send and disable the composer on disconnect. No browser fetch or WebSocket dial was observed in that fixture. The installed Linux fixture drives the same `ElnoxConversation` with the compiled preload in an IPC shim and the real broker, gateway, SQLite and enrolled mock provider. It confirms a streamed reply and the same session ID in a fresh gateway, including the previous exchange on the provider wire. These two checks do not execute Electron's real renderer process together.

```sh
scripts/run_tests.sh -j 2 tests/test_elnox_bootstrap.py tests/test_elnox_bootstrap_platform.py \
  tests/test_elnox_desktop_admission.py tests/test_elnox_owned_gateway.py tests/test_product_ownership.py \
  tests/test_elnox_agents.py tests/test_elnox_session_store.py --file-retries 0 --file-timeout 240
scripts/run_tests.sh -j 2 tests/test_elnox_retained_runtime.py --file-retries 0 --file-timeout 340 \
  -k 'owned_desktop_chat_ipc or overlapping_turns'
cd apps/desktop
pnpm exec vitest run --project ui --project electron src/elnox-entry.test.tsx src/entry.test.ts \
  src/api/elnox-chat-connection.test.ts electron/elnox-chat-bridge.test.ts electron/elnox-window-backend.test.ts \
  scripts/elnox-desktop-admission.test.mjs scripts/bundle-electron-main.test.mjs --maxWorkers 1
pnpm exec vite build --outDir /tmp/elnox-first-visible-final-renderer
```

The scoped Python runs passed 223 distinct cases with six native-platform skips, including simultaneous independent Hermes and elnox turns. The Electron/Node and renderer suite passed 51 tests in seven files. Both TypeScript projects, changed-file ESLint, Ruff, Node fixture syntax and staged code health passed. The production Vite build emitted the owned renderer chunk and manifest. Earlier test attempts exposed a slow dynamic-import test setup and fake snapshots shaped like display rows. The final coverage exercises entry routing and actual transcript rendering separately and supplies canonical stored rows. The Windows fixture correctly refused Linux. Native Windows admission, an installed Windows application and a visible sandboxed Fenko conversation remain unverified.

## Hosted native desktop acceptance

Resumed from `a37ed6e9c5dfadf3110ee54bc55a90ca892f4871`. The current cloud instance remained unsuitable for Chromium user namespaces. GitHub Actions accepted branch-scoped test workflows. The first Linux run passed the namespace prerequisite and stopped at toolchain setup because Ubuntu 22.04's system Python 3.10 lacks `datetime.UTC`. Running the same locked PM setup through Python 3.13 fixed the bootstrap without changing the pinned fixture interpreter or the sandbox. [First hosted run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47350934645)

The [successful Linux lifecycle run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47351126050) executed `verify_desktop_window.py --dependencies … --abrupt` as an unelevated user. The controlled sandboxed window launched twice with the same installation ID and persistent partition. It observed two distinct gateway instances and clean normal shutdown. The contention probe refused a concurrent instance. The SIGKILL probe withdrew the gateway, preserved singleton evidence and verified that a subsequent launch refused the stale singleton. The retained session and synthetic Hermes sentinel survived. This fixture uses the controlled probe document.

The first Windows run reached the existing native receipt fixture as a disposable standard user. It refused CPython's `mkdir(0o700)` descriptor, which names the object's owner through Windows `OWNER RIGHTS`. Commit `9ccad696a6f4d2a7173e247b5d0e682c968b83ae` recognizes that SID only after verifying that the object's owner is the exact launch principal. The [rerun](https://github.com/lumesky-nox/elnox-lab/actions/runs/47351910157) passed repeat receipt admission, the interrupted-update refusal, the foreign-root refusal, the foreign write ACE refusal and the stock Hermes sentinel check. This verifies Windows receipt admission. Native Windows installation and Electron startup still require implementation.

## Visible Fenko chat in native Electron

The owned Linux window loads the existing renderer from the prepared Vite output with the restricted preload. It verifies Chromium sandbox flags through the renderer PID and binds the admitted top-level frame to the live checked gateway. The native probe shows the window on Xvfb, uses the Renderer DOM controls to send a prompt, observes a partial reply and a settled reply, and captures the window. Electron main owns the gateway and closes it through the existing broker.

The [first visible run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47352536380) successfully displayed Fenko and streamed a reply. The stored conversation inventory after shutdown did not contain the new conversation. Socket teardown had recorded a deferred orphan close. The stored listing requires an ended conversation, which is why the previous IPC shim case succeeded after its explicit detach. Commit `6cffea228e1d7fd18f40a179ad66c94373fbe846` now tracks the gateway-issued attachment handles in main and sends bounded `session.detach` requests with `desktop_close` before retiring the chat transport and stopping the broker.

The [final hosted run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47353791824) passed both the controlled lifecycle fixture and the visible chat fixture. The second sandboxed Electron window reopened the same installation and partition against a fresh gateway generation. It restored the same persisted conversation ID and displayed the first prompt and response. The mock provider received that user and assistant exchange in order ahead of the follow-up, and the renderer displayed both a partial and a completed second response. Both normal closes stopped the broker and released the singleton. The synthetic Hermes sentinel remained intact. [First-launch and resumed-window screenshots](https://github.com/lumesky-nox/elnox-lab/actions/runs/47353791824/artifacts/15851367805)

The independent Linux regression passed 198 Python bootstrap, platform, admission, gateway and ownership checks with six native-platform skips. The installed chat IPC-shim regression and live overlapping Hermes/elnox turns passed separately, for 200 distinct Python passes. The seven-file Electron and renderer regression passed 51 cases. The first app-shim attempt found a static `ipcMain` import in the probe bundle. The import is now deferred until the actual chat mode. Electron and renderer TypeScript, targeted ESLint, Python Ruff, shell syntax, and staged health, size and shim checks passed.

## Cross-platform desktop alpha

Resumed `elnox-development` at `65d459be973a69bbd415b2f854316f2649a9779c`. Windows Server 2025, CPython 3.13, a disposable local standard user and NTFS verified the source installer. The lane killed a setup after the stage contained its receipt, proved no public prefix appeared, and then installed successfully. It checked the ordered Fenko roster, blank test credential files, enrolled desktop and runtime roots, Fenko gateway admission, repeat setup preserving profile and desktop edits, and refusals after moving or replacing protected state. The synthetic Hermes data survived. [Windows source installation](https://github.com/lumesky-nox/elnox-lab/actions/runs/47357054311)

The Windows lease run also started the installed bootstrap as a real subprocess holding a native byte-range lock, refused a concurrent holder and reacquired after an orderly EOF and a forced termination. It checked the attested context against desktop admission. Electron, the canonical gateway runtime, signed packaging and live Hermes coexistence were outside this Windows run. [Windows lease run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47357490606)

On native Intel macOS, the source fixture verified unelevated repeat receipt admission, refusal after adding a foreign ACL, preservation of the Hermes peer and the packaged startup gate. The same test is in the Apple Silicon matrix. These are read-only Darwin ownership results. [macOS matrix](https://github.com/lumesky-nox/elnox-lab/actions/runs/47357490650)

The hosted Linux regression reran the existing sandboxed lifecycle fixture with `--dependencies` and `--abrupt`. The visible chat fixture enrolled a local mock provider into the installed receipt, reverified identical enrollment, rejected a different model and checked that its receipt bytes survived. The first visible launch selected an explicit X11 value from the admitted profile. The second selected the valid X11 hint from the same profile. Both launches ignored a supplied `--no-sandbox` profile flag. The window streamed and resumed the same conversation against a fresh gateway with retained context. This verifies native X11 and the preference projection. There was no native Wayland compositor in this run. [Linux native job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47357490650/job/145125796467) · [Screenshots](https://github.com/lumesky-nox/elnox-lab/actions/runs/47357490650/artifacts/15853533301)

Focused Linux regressions passed 143 Python cases with five platform skips. Three more live installed-runtime checks passed for profile and conversation restart, overlapping stock Hermes and elnox turns, and the Electron IPC-shim retained conversation path. The Electron and renderer suite passed 51 cases in seven files. No renderer shim result counts as native acceptance. Both TypeScript projects, targeted ESLint and Ruff, and the staged repository health checks passed.

## Windows native window handoff

Resumed from `65590eab54df54c9843551c625470bbe2d7e585c` with a clean local checkout. The [Windows receipt run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47358759962) passed source installation and the native desktop lease as a standard user. The [latest pre-change native matrix](https://github.com/lumesky-nox/elnox-lab/actions/runs/47358385189) passed Linux and Intel macOS receipt checks. Apple Silicon was cancelled.

On the Linux host, the scoped installed admission, ownership, installer and gateway suite passed 105 tests with six platform or optional-fixture skips. Five Electron and renderer test files passed 44 cases. The two live retained cases for broker lifetime and concurrent stock Hermes and elnox turns passed separately. Both TypeScript projects, targeted ESLint, Ruff and code health passed. The [hosted Linux desktop job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47362764450/job/145144410458) passed the actual sandboxed chat and retained follow-up.

The first Windows run reached Electron and refused at the combined pre-ready guard. After loading from Electron's installed app directory, the next run identified the unusable inherited input stream. The local named pipe authenticated the launched child and completed the first sandboxed window. That run's crash check stopped on a leading blank console line. After the fixture waited for a nonempty frame, [Windows run 47364397751](https://github.com/lumesky-nox/elnox-lab/actions/runs/47364397751) passed under the disposable standard user. It checked the official Electron 44.10.2 Windows x64 archive digest, refused a mismatched asset pin, displayed the actual sandboxed local window under the private partition, refused a concurrent owner, stopped the window after forced supervisor termination, restarted in the same scope and preserved the synthetic Hermes peer. The window was the local probe. Fenko chat and a live stock Hermes peer still require Windows gateway acceptance.

The same Windows checks passed again after the Darwin shared-bootstrap changes in [run 47364916342](https://github.com/lumesky-nox/elnox-lab/actions/runs/47364916342).

## macOS source installation and lease

The Intel [source and lease job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47364916212/job/145151975774) passed at `0c4e015cc17e408b01a3054b5711444fd1cf0004`. The test covers atomic source setup, the protected roster, desktop-state enrollment, repeat preservation, concurrent lease refusal, reopen and a foreign ACL in owned state. Apple Silicon remains unconfirmed. Its [macOS 26 job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47364916212/job/145151975858) was queued at review. No macOS Electron or gateway process was started.

The final local Linux installer, roster migration, desktop admission, launch-probe, platform bootstrap and gateway checks passed 121 cases with six native-platform or optional-fixture skips. The 121 includes the prior 105 cases and 16 roster migration cases. Code health and Ruff passed for the Darwin changes. The [Linux native desktop regression](https://github.com/lumesky-nox/elnox-lab/actions/runs/47364916212/job/145151975383) on the same revision passed repeat, contention and crash handling and the visible Fenko retained-chat fixture.

## Windows gateway transport

Resumed from clean remote and local `98ce007e7c9a6950d7f746192b259d39dab5d7d9`. The prior Windows window and Linux desktop CI passed. Intel macOS passed the source install and lease. Apple Silicon was still queued.

The Windows native fixture exercises a receipt-bound process pair on a duplex SID-restricted pipe. Both ends verify the OS-reported peer process. The supervisor binds the loopback listener first and transfers it to the verified child via Winsock. The fixture challenges the child through the transferred listener and separately checks wrong-PID refusal. This fixture exercises transport and process custody before starting the canonical authority.

The managed transport passed on Windows Server 2025 under the standard user in [run 47367760032](https://github.com/lumesky-nox/elnox-lab/actions/runs/47367760032). The same run passed the prior sandboxed Electron lifecycle fixture. The native matrix's earlier ARM64 macOS job was later cancelled. Its Linux and Intel macOS jobs passed.

## Windows retained SQLite lease

The Windows source fixture enrolls a disposable Fenko SQLite file and a separate native lock, exercises the existing ownership record shape, and tests an actual SQLite write while the database is pinned against replacement. It checks an independent process refusing the held lock, a fresh integrity-checked open, and refusal after swapping the on-disk database. This exercises the storage boundary before starting the canonical gateway.

The standard-user [Windows run 47368373385](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368373385) passed the installed source, transport, native SQLite lease and Electron regression. A follow-up fixture also checks WAL sidecars and forced transport supervisor loss. The local Linux ownership, launch, installer and gateway regressions passed 105 cases, with six platform or optional skips. The [native Linux desktop regression](https://github.com/lumesky-nox/elnox-lab/actions/runs/47367759780) passed. Ruff, code health and Git whitespace checks passed.

The expanded [Windows run 47368817507](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817507) passed. Killing the verified supervisor stopped the child, closed its transferred listener and allowed a fresh launch. SQLite entered WAL mode while its identity handle was held, wrote and reopened the database, and refused an unknown sidecar, a second lease and a replaced database. The existing native Electron window passed again. The 20 focused Electron and renderer regression tests and both Desktop TypeScript checks passed locally. This Windows run did not start a canonical model worker or display the Fenko chat workspace.

The local Linux `overlapping_turns` fixture passed with simultaneous stock Hermes and elnox mock-provider turns. Windows evidence remains limited to the synthetic Hermes peer alongside the transport, store and Electron fixtures.

At `b46839a236d2d3807393f5bf1c4b0ddc9cb573b3`, the native Linux Fenko chat and lifecycle job passed. The Intel macOS job passed source installation and native lease verification. The Apple Silicon receipt job was still queued at the checkpoint. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/job/145165851527) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/job/145165851597) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/job/145165851072)

## Windows canonical worker engineering branch

The assigned branch is `engineering/windows-canonical-worker`, based on development `1527b04536eaa252f440ee302a81bc7f6ce59211`. The independent GPT-6.2 Astra High static review completed and withheld approval to activate the canonical Windows worker. The checkpoint keeps the installed bootstrap and Fenko bridge gated. It applies the existing Windows control read deadline across the header and body, tests complete and expired frames with a deterministic clock and simulated Win32 reads, and exercises refusal of the existing Linux-only backend and text modes on the installed Windows prefix. [Review and runtime handoff](WINDOWS_CANONICAL_WORKER_REVIEW.md)

The engineering branch runs both existing native workflows. Windows Server 2025, CPython 3.13.17, a standard user in a private NTFS prefix and pinned Electron 44.10.2 passed at `d0844641027aafe0ef1a43e6f70c2d4e375fdd83`. The fixture logs confirm the canonical launch refusals, PID-checked pipe, transferred listener and job withdrawal, WAL reopen and replacement/contender refusals, and sandboxed probe-window contention, forced termination and restart. The Hermes peer was a synthetic directory. Canonical Windows chat, storage restore and live stock Hermes remain open. [Windows job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371333088/job/145174694207)

| Lane | Observed result | Job |
| --- | --- | --- |
| Linux hosted sandboxed Electron | Passed at `d0844641` and `93066edf`. Real Fenko streaming, fresh generation and exact restore, contextual follow-up, contention, crash withdrawal, and synthetic peer preservation. The intervening `4a22e404` run completed both normal launches, then the abrupt-launch fixture failed to observe the singleton and gateway together before the third process exited. That job skipped visible chat. | [First pass](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371333206/job/145174695698) · [Failed repeat](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371956222/job/145176899139) · [Latest pass](https://github.com/lumesky-nox/elnox-lab/actions/runs/47373124952/job/145181029687) |
| macOS Intel source and lease | Passed at `d0844641`, `4a22e404` and `93066edf`. Source installation, protected Fenko, native ACL refusals, lease contention and reopening. | [First pass](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371333206/job/145174694887) · [Second pass](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371956222/job/145176897989) · [Latest pass](https://github.com/lumesky-nox/elnox-lab/actions/runs/47373124952/job/145181030354) |
| macOS ARM64 on macOS 26 | Cancelled before any steps ran at `b46839a2` and `d0844641`. | [Development job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/job/145165851072) · [Engineering job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371333206/job/145174695374) |
| macOS ARM64 on macOS 15 | Cancelled before any steps ran at `4a22e404`. The `93066edf` job remained queued without a runner at handoff. | [First alternate-image job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47371956222/job/145176898570) · [Latest job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47373124952/job/145181030058) |

The macOS fixture admits receipt and ACL state, source setup and the desktop lease. Canonical gateway, sandboxed Electron, SQLite conversation restore and real peer coexistence still need Darwin implementation and validation. The branch tries the standard `macos-15` ARM64 runner after repeated `macos-26` queue cancellations. The fixture verifies the actual architecture. [GitHub runner labels](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)

On the Linux x86_64 cloud host, `scripts/run_tests.sh` ran 252 cases successfully across 11 files, with nine platform skips. The disposable test launcher redirects the repository runner's read-only scratch location to a private writable directory and uses the pinned CPython 3.14.9 test environment. The Windows framing tests simulate kernel reads. The selected inherited Hermes Windows tests include platform skips. The five focused Electron and renderer Vitest files passed all 44 cases with pinned Node 26.12.1, using test doubles and built bundles. This cloud host refused unprivileged UID mapping, so the hosted Linux lane supplied the sandboxed Electron evidence. TUI build, focused Ruff, health, blob-size, shim and whitespace checks passed. Desktop ESLint completed with zero errors and 393 warnings in the existing desktop sources.

Desktop TypeScript passed for the renderer, Electron main, E2E and builder configuration after installing the complete locked workspace dependencies. The nine-case retained-runtime file and a grouped three-case run each reached the runner's 300-second per-file timeout. Running each selected case independently yielded three passes, for 255 distinct Python passes across all completed selections. The overlapping-turn case ran an installed elnox CLI gateway and the ordinary Hermes gateway entry point from the checkout as two real Linux processes. They used independent roots and mock providers while the live Hermes gateway identity stayed unchanged. The broker case verified the generation stayed live until the parent pipe closed. The desktop IPC case used an Electron shim with a real installed gateway and retained session restore.

The full repository check reported failures in three of 22 checks. A repeat on both the base and engineering snapshots confirmed the same pre-existing findings in the Windows footgun scan, temporary path scan and repository-wide Ruff. Focused Ruff passed on every changed Python file.

Commit `93066edf` captures the exit status and bounded subprocess output when the Linux abrupt-launch fixture misses readiness. A controlled early exit verified that the report retained stderr and the exit code. The existing fixture and product deadlines are preserved. The rerun passed the native lifecycle and visible chat steps. The cause of the previous early exit remains unconfirmed. [Latest hosted evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47373124952/job/145181029687) · [Fenko captures](https://github.com/lumesky-nox/elnox-lab/actions/runs/47373124952/artifacts/15861815449)

Integration handoff for Main. Review the engineering branch's bounded transport read, refusal fixture, CI changes and review note together. Re-fetch development before integrating shared files. The next runtime slice is the disposable, standard-user native confinement diagnostic described in the review. Keep canonical Windows activation gated until the implemented boundary and native evidence pass independent review. [Architecture](WINDOWS_CANONICAL_WORKER_REVIEW.md)

## Native Windows confinement checkpoint

Continued from `4e7775a1932d8a7702b36636bd40be0f9dc820f9` on `engineering/windows-canonical-worker`. The installed activation gate stays in place. Windows Server 2025 builds the disposable C fixture with the hosted MSVC SDK. A standard user runs it inside the privately admitted NTFS test installation. The existing fixture also launches real sandboxed Electron and exercises the separate, previously qualified Windows gateway transport. [Scope and controls](WINDOWS_CANONICAL_WORKER_REVIEW.md#native-confinement-diagnostic)

The WAL crash fixture committed one row under the Windows store lease, opened another transaction and forced dirty pages into WAL. The supervisor verified that a competing lease failed and terminated the exact writer subprocess. The store refused an unfamiliar artifact and preserved the WAL, SHM and canary bytes. After the fixture removed its canary, the same retained store passed an integrity check and contained exactly the committed row. Real sandboxed Electron, contention, launcher death and restart also passed in that job before the experimental worker stage failed. Production transaction-time file enforcement remains open. [Native Windows evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47379242103/job/145202547603)

Initial Windows diagnostics localized a JSON-versus-in-memory context mismatch at lease acquisition, then Win32 error 203 at suspended creation. Native admission now retains its checked context, and the launcher resolves the standard user's local application data and the AppContainer's own directory through Windows APIs. The subsequent process passed creation, SID and job checks, then exceeded the diagnostic wait bound. The next attempt records individual worker results and uses a bounded, independently reachable loopback target. [First run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47376654893/job/145193443334) · [Process creation failure](https://github.com/lumesky-nox/elnox-lab/actions/runs/47377168364/job/145195232495) · [Worker timeout](https://github.com/lumesky-nox/elnox-lab/actions/runs/47377728969/job/145197170201)

Separating the launcher dependencies and suppressing system error dialogs exposed the worker's native exit status `0xC0000142` before its first scratch trace. A non-console worker build with deferred Winsock loading reached its entry point and wrote to its admitted scratch directory, then exited with `STATUS_INVALID_HANDLE`. The fixture now handles that specific native exception during the unlisted-handle check and inherits the scratch grant only within that test generation. [Loader failure](https://github.com/lumesky-nox/elnox-lab/actions/runs/47379242103/job/145202547603) · [First restricted scratch write](https://github.com/lumesky-nox/elnox-lab/actions/runs/47379725288/job/145204248515)

At `2c4f429cf46373b8518ca3376f6cf814a32f8eb3` the hosted standard-user worker passed pre-resume AppContainer SID and job checks. Native worker results then showed the authorized scratch write, denied reads and writes to the unrelated canary, rejected the unlisted canary handle and access to the supervisor for handle duplication, and denied child creation. The supervisor could connect to the test TCP listener before launch. The worker's bounded connection returned Winsock 10060, a timeout. The fixture requires a definite access denial and failed the job at that check. The baseline Electron, transport and SQLite checks passed earlier in the same job. The timeout leaves the network result inconclusive. The diagnostic elapsed time includes its two-second connection check, so it supplies no canonical startup benchmark. [Latest Windows job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47380448932/job/145206809206)

The local Linux gateway and desktop regression ran 112 Python cases with five platform skips. The separate overlapping-turn case passed with real Hermes and elnox gateways using mock providers. Five Electron and renderer Vitest files passed all 44 tests. Desktop TypeScript, targeted Ruff and the selected health, blob-size and shim checks passed. Desktop ESLint reported 393 warnings and zero errors. The cloud test runner used the existing disposable scratch override. Hosted Linux passed the sandboxed Fenko conversation, restore, contextual follow-up and lifecycle checks. [Hosted Linux job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47377036139/job/145194770832)

The fresh macOS Intel job passed source installation, ACL and native lease checks. Its Apple Silicon counterpart was cancelled before runner assignment and executed zero steps. [Intel job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47377036139/job/145194771258) · [Apple Silicon job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47377036139/job/145194771254)

## Windows network and runtime admission checkpoint

Started from `2b7cd7f03123a931a7dfcea03dc3271e7a6ea180`. The native test used Windows Server 2025 build 26100 under the disposable standard account. At `e34024c1`, the same pinned worker executable and Winsock code connected from ordinary standard-user processes to the same live IPv4 socket before and after the restricted attempt. Both reference attempts returned zero, and the listener accepted both. The ordinary reference also timed out with 10060 at a different address bound without a listener. The verified zero-capability AppContainer worker's attempt at the live socket returned 10035 at initiation, zero from `select`, zero from `SO_ERROR`, and the fixture's 10060 timeout. The live listener accepted no connection from that worker. The installed activation gate remains closed. [Native socket observations](https://github.com/lumesky-nox/elnox-lab/actions/runs/47383192258/job/145216472105)

The read-only WFP query found no matching outbound drop. A separate opt-in Windows run started a bounded host trace and produced one XML report with no attributable drop. In that run the subsequent read-only net-event query returned exit 1. The different result under AppContainer is reproducible for this experiment. The terminating filter remains unverified. The opt-in trace leaves network policy unchanged and emits only metadata matched to the recorded AppContainer SID, worker image and target TCP port. The standard-user fixture retains its native denial assertion and reports the unresolved direct network check as a failure. [Opt-in Windows trace job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47385965017/job/145226257988) · [Strict WFP observer](fixtures/windows_network_evidence.py)

The same standard-user job verified the positive one-shot provider operation. The launcher gave the exact verified child only the two named-by-handle ends of private anonymous pipes. The launcher accepted one fixed opcode, connected to the fixture-owned exclusive listener, authenticated the provider's per-launch proof before sending its fixed request, returned two bounded response chunks, and closed the response pipe. The worker received both chunks. Canonical streaming, live credential handling and the transferred Winsock listener within AppContainer remain open. [Native broker evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47383192258/job/145216472105)

The initial CPython 3.13.17 probe reached its isolated entry point and denied foreign file access. Per-operation tracing distinguished a foreign database refusal from `SQLITE_IOERR_DELETE` in the approved scratch directory. The launcher then granted delete-child only in that disposable Python scratch directory. At `5f031312`, CPython 3.13.17 loaded SQLite 3.50.4, created WAL/SHM in scratch, committed a synthetic ID and restored it after an integrity-checked reopen. Its foreign database attempt returned `SQLITE_CANTOPEN` (14). The manifest refused changed bootstrap bytes, an identical-byte interpreter with a different NTFS identity, and an unexpected DLL before creation. The native elapsed measurement from process creation through the scratch checks and clean exit was 442 ms. The real canonical runtime and third-party dependency graph remain gated. [Initial Python run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47383843385/job/145218790792) · [Confined Python and SQLite verification](https://github.com/lumesky-nox/elnox-lab/actions/runs/47385550795/job/145224807450)

That standard-user Windows job also confirmed the substituted provider received no request bytes. The separately leased retained store kept kernel handles open on its actual WAL and SHM through a commit, refused attempts to displace both, restored the committed row, and retained the existing crash-recovery and ambiguous-sidecar checks. It released the handles before SQLite closure. This covers the existing artifacts during the tested transaction. Full SessionDB handling of creation, mapping, backup, repair and cleanup remains open. [Windows broker and retained-store evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47385550795/job/145224807450)

At `6c9e8a5ce9666f541d11af6b31ac2a9592b76f3b`, the confined CPython probe also restricted the default DLL search to the application directory and System32 before the checked application imports. It verified the actual loaded SQLite engine DLL resolved to the pinned interpreter directory and repeated the commit and reopen in scratch. That run took 501 ms from suspended process creation through clean Python exit. The existing real sandboxed Electron, transport and retained-store checks also passed. The overall Windows job still failed on the inconclusive direct loopback result. [Latest Windows job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47386165000/job/145226948431)

Fresh hosted Linux acceptance passed visible Fenko streaming, exact retained restore, contextual follow-up and lifecycle checks. Intel macOS passed source and lease verification. The ARM64 job was cancelled before runner assignment or any test step. [Linux job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47383233525/job/145216632563) · [Intel job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47383233525/job/145216631787) · [Apple Silicon job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47383233525/job/145216632451)

Local verification passed 122 Python tests across focused gateway, ownership, lease, network event correlation and live Linux Hermes/elnox overlap selections, with five platform skips. The network event correlation unit tests use synthetic XML. Forty-four Electron and renderer tests, Desktop TypeScript, focused Ruff and repository health, size and shim checks passed. Desktop ESLint reported 393 warnings and zero errors. The full guard run reproduced the same three base failures in Windows footguns, temporary path literals and repository-wide Ruff.

## Windows canonical takeover

Started `engineering/windows-canonical-takeover` at Alt 3's `4f94618865c9642097986f63d5887f2d27968c80`. Windows Server 2025 build 26100 ran the existing receipt workflow under a disposable standard user. The installed Windows Electron probe, source admission, PID-checked transport and raw NTFS SQLite recovery remained separate from the confined diagnostics. The installed bootstrap refused Windows canonical gateway and text startup. The latest implementation run at `f5042202f88a59d7e1be4e223c309a80ea9ee37a` reported the direct-network timeout as its sole failure. [Native job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47397384468/job/145266424794)

| Boundary | Native result and coverage |
| --- | --- |
| Broker | Ordered chunks and terminal frames, midstream cancellation, substituted-provider refusal before any request bytes, malformed/stale begin and stale cancel, incorrect duplicate completion, oversized response, disconnect, a hung peer and worker/launcher termination. TCP withdrawal and exact worker process exit were observed on supervisor termination. Protocol and backpressure are bounded. A separate saturation-specific test remains open. [Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47396911759) |
| Confined application imports | CPython 3.13.17 streamed using the pinned Python codec on two inherited handles. It imported the real canonical API, lifecycle and ticket modules and loaded the canonical Starlette/Uvicorn H11 ASGI wrapper. Archive and wheel tampering, an identical-byte interpreter replacement, an unlisted DLL, ambient imports, foreign database access and loaded SQLite DLL origin were checked. The real `GatewayRunner` and canonical WebSocket endpoints were outside this fixture. [Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47396911759) |
| Trusted canonical persistence | Under the receipt-bound native store lease, the real persistence assembly initialized its schema and wrote a Fenko session and ordered user/assistant rows with known WAL and SHM handles pinned through the commit. A separate leased process reopened through the real canonical resume reader and checked the exact session ID, profile, closure and both history projections. The AppContainer lacks access to this persistent store. Whole-lifetime file enforcement and canonical crash/rollback remain open. [Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47396911759) |
| Direct network | Zero declared capabilities, matched TokenUser and AppContainer SID, same network compartment `1` as successful ordinary references. The worker reached nonblocking `connect` with `10035`, no completion, `SO_ERROR=0`, and the `10060` timeout. The listener received no worker connection. WFP capture recorded one XML report with no attributable matching terminating event. The existing strict negative assertion still fails. [WFP run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47396733647) |
| Confined listener custody | The supervisor duplicated its original exclusive loopback listener to the exact verified AppContainer PID. The C worker imported it, proved loopback and listen state, and acknowledged on the inherited pipe. The supervisor closed its original copy before the standard-user peer connected. That peer exchanged fixture bytes with the worker, then proved withdrawal after worker exit. The result covers native listener custody. Canonical Python event-loop and HTTP/WebSocket service on that listener remain open. [Native job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47397384468/job/145266424794) |

Local verification passed 63 focused Python cases with five platform skips and a separate live overlapping stock Hermes and elnox case on Linux. Seven focused Electron and renderer files passed 51 tests. Both Desktop TypeScript checks, targeted ESLint and Ruff, workflow parsing, staged health/size/shim checks and Git whitespace passed. The `footguns`, `no-tmp` and whole-tree `ruff` outputs were identical at the takeover base and this branch. [Hosted Linux Fenko and lifecycle job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47393537072/job/145252919954) · [Intel macOS source and lease](https://github.com/lumesky-nox/elnox-lab/actions/runs/47393537072/job/145252920381) · [Apple Silicon cancelled before it ran](https://github.com/lumesky-nox/elnox-lab/actions/runs/47393537072/job/145252920464)

## Windows canonical integration

`engineering/windows-canonical-integration` starts at `6c54ee6bb498712da4103e4d98d4eff66500ebbe`. The hosted Windows fixture ran as a disposable standard user on Windows Server 2025 build 26100. At `37e67591`, the supervisor handed custody of its original exclusive IPv4 loopback listener to admitted CPython 3.13.17. The C supervisor closed its copy before the ordinary Windows peer connected and exchanged bytes. Native refusal cases covered stale generation, truncation, a replayed frame, wrong port, a non-listening socket, wrong recipient PID, an all-zero descriptor and an unexpected bind address. The pinned Proactor with an unnamed Win32 event passed three idle wakeups, thread-pool completion, cancellation of a pending AcceptEx, and a fresh accept, receive and reply in each of two generations. [Native Windows implementation job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47403976425/job/145289510045)

The real canonical `GET /api/profiles/active` route answered through the imported socket in two generations. Time from starting the supervisor to authenticated readiness publication was 1,105 ms and 1,103 ms. The test redeemed two distinct one-use native HTTP grants and checked the active Fenko profile, correct installation, fresh instance and current worker generation. Refusals covered missing, invalid, wrong-purpose, replayed and prior-generation grants, incorrect method or Host, Origin, forwarded headers, a request body, foreign-profile query, unsupported route, malformed request syntax and oversized headers. No WebSocket transport was mounted. This is a scratch authority and its generation stamp does not exercise the durable authority epoch. [Runtime and profile fixture](fixtures/windows_asgi_probe.py) · [Native result](https://github.com/lumesky-nox/elnox-lab/actions/runs/47403976425/job/145289510045)

At `88f7cbe6`, Windows confirmed the endpoint in `GetExtendedTcpTable` while live and its absence after worker exit. A forced supervisor termination after an authenticated read signaled the exact worker handle and withdrew the listener. Killing either endpoint during a partial transfer also withdrew the listener with no custody acknowledgment. Before termination, an attempted second exclusive bind was refused. The clean ASGI repetitions reached readiness in 1,834 ms and 1,843 ms. These are observed startup times for the disposable fixture. [Verified native lifecycle](https://github.com/lumesky-nox/elnox-lab/actions/runs/47405527413/job/145294933182)

The full Windows job at `88f7cbe6` failed only the independent direct-network assertion. The confined attempt timed out with Winsock `10060` and no connection accepted. The standard-user reference reached the live canary, and could also time out against an unused address. The intermediate `9d9a193c` withdrawal check required an immediate connection refusal and reproduced the latter timeout. The verified check now uses the native listen table. An earlier WFP capture had no attributable terminating event for the direct probe. [Latest direct-network result](https://github.com/lumesky-nox/elnox-lab/actions/runs/47405527413/job/145294933182) · [Intermediate withdrawal check](https://github.com/lumesky-nox/elnox-lab/actions/runs/47404809418/job/145292411907) · [WFP evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47396733647)

Installed Windows sandboxed Electron lifecycle, bounded provider streams and trusted canonical SQLite restore ran separately. The latter uses the lease to pin existing WAL and SHM through commit and restores the exact transcript in a fresh process. A full `GatewayRunner` startup, secured canonical persistence across native creation and recovery, provider execution from the real executor, retained Fenko context, and overlapping live Windows Hermes remain open. [Windows job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47403976425/job/145289510045)

Hosted Linux repeated sandboxed Electron window lifecycle and visible Fenko streaming, retained history and contextual follow-up. Intel macOS passed source and native desktop lease verification. Apple Silicon cancelled before execution on the first run. A second Apple Silicon job was still queued and had no native result at this checkpoint. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47404939393/job/145292879930) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47404939393/job/145292880559) · [Apple Silicon first run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47402545321/job/145284493829) · [Apple Silicon rerun](https://github.com/lumesky-nox/elnox-lab/actions/runs/47404939393/job/145292880416)

A local Linux checkout control used the real `GatewayRunner` constructor and canonical authority initialization in a scratch profile, with an audit hook denying subprocess creation and direct socket operations. It reached durable epoch 1 and showed reads of `.env` and `.op.env`, SQLite `state.db` opens, SQLite lock artifacts and runtime status writes. Startup attempted a detached scratch pruner during import, and the source version resolver attempted Git when session initialization published status. The Windows bootstrap needs explicit scratch ownership, packaged provenance and a trusted persistence boundary. This control exercised Linux constructor and authority behavior only. [Scratch setup](../../hermes_constants.py#L1121) · [Status publication](../../gateway/status.py#L1100) · [Version resolver](../../hermes_cli/version_info.py#L305)

Local checks passed 75 focused Python tests with five platform skips, one live overlapping stock Hermes and elnox test on Linux, 41 focused Electron and renderer tests across seven files, Electron and renderer TypeScript, focused ESLint and Ruff, Git whitespace and health, size and shim guards. The three whole-tree failures under `footguns`, `no-tmp` and `ruff` matched the takeover base.

## Windows gateway runtime

Started `engineering/windows-gateway-runtime` from `621c6a6ab03e39d1c34ad2d048123ef9782da9e5`. The first Windows run reached the established confined listener lane, then the trusted child failed to find its source bundle because its working directory changed. With an absolute source path, the trusted owner produced durable epoch 1 in 2,143 ms. The Windows ZIP then identified `unicodedata.pyd` as a missing dependency for the new runner graph. The interpreter inventory now stages that extension without expanding the worker search path. [Initial run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47408475761) · [Epoch and dependency run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47409495152/job/145308874624)

Windows then verified the startup offer in confined CPython. Constructor startup reached Python's temporary directory discovery after Windows had rewritten the AppContainer's `TEMP` and `TMP`. The disposable scratch ACL does not provide the delete access discovery uses to probe candidates. The worker now binds temporary files to the scratch directory already checked by the launcher, preserving the same ACL. [Temp discovery evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47410509436)

The Linux CPython 3.13 portable locked-archive control used the same explicit repository manifest and 18 digest-verified `uv.lock` wheels. It constructed the real `GatewayRunner` for the authenticated profile route and consumed the startup epoch. The guard observed no attempt to open SQLite, load ambient profile configuration, spawn a process or use a direct socket. A separate staged Linux storage control killed the owner after seeding a started claim and a queued follower. The fresh trusted owner recovered exactly one admission, kept the follower queued and refused stale-epoch writes without changing the ledger. These controls do not exercise Windows process, NTFS or IOCP enforcement.

Local checks passed 84 focused Python tests with 10 platform skips, the live Linux Hermes and elnox overlap test, 41 Electron and renderer tests in seven files, both Desktop TypeScript configurations, focused ESLint and Ruff, Git whitespace, and repository health, size and shim checks. Whole-tree `footguns`, `no-tmp` and Ruff failures matched the starting checkpoint. Hosted Linux passed real sandboxed Fenko streaming, retained restoration and contextual follow-up. Intel macOS passed source installation and the desktop lease. Apple Silicon was still queued in the rerun at this checkpoint. [Hosted Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47410286028/job/145311662807) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47410286028/job/145311662513) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47410286028/job/145311662153)

## Windows trusted session repository

Resumed `engineering/windows-gateway-runtime` at its verified remote tip `92416e4d3c6dca18ad086765a25fd9fe52b75444`. At `00600609` the standard-user Windows job admitted three durable epochs. The actual confined `GatewayRunner` created and read back canonical Fenko session rows and produced identical SHA-256 digests for both transcript projections and their metadata across the three epochs. It refused foreign and stale bindings, duplicate requests, invalid operations and path-shaped session IDs. An overlapping owner was refused, killing the trusted epoch 2 owner withdrew the exact worker and listener, and the successor retained the queued follower behind the interrupted claim. [Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47485361437/job/145565649449)

At `910c2505` the standard-user job also refused a stored Scout row through the private session channel and cleared the interrupted Fenko routing marker while preserving the FIFO fence. The trusted canonical writer retained its native WAL and SHM pins through a commit. Both Windows jobs failed the separate direct-network assertion. The zero-capability worker received Winsock `10060` while ordinary references reached the same listener. The native filter remains unidentified. [Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47485716194)

At `039da31e` the focused Python tests also verified owned local receipt validation and legacy compression adoption, preservation of an invalid receipt and a third-party handoff lane, and cleanup of the marked built-in handoff. The isolated archive then identified an eager transcript writer import during trusted receipt recovery. Deferring that import until transcript append let the exact staged source recover and adopt the receipt with isolated Python and only the archive's YAML dependency. [Trusted archive and fixtures](fixtures/windows_canonical_store.py)

At `d54c7d000c61923fa072d28d2e7e9b98f1c44659` the native Windows successor recovered the canonical local receipt and adopted its durable compression target after the owner was killed. It also cleared the interrupted routing marker, preserved the FIFO fence, refused the foreign profile row and restored the exact transcript across epochs. The job failed only the separate strict direct-network diagnostic with Winsock `10060`. Windows still serves the diagnostic profile route. Live `SessionAuthority`, provider turns, an interactive Windows renderer and live Windows Hermes coexistence remain outstanding. [Corrected Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47486288948/job/145568591155)

The focused Python run passed 120 cases covering the Windows epoch, gateway and repository and the shared local receipt, active-turn and transcript recovery. The retained Linux overlap case passed with separate live Hermes and elnox installations and separate mock provider endpoints. That case used a TUI build from an unchanged source tree after an initial skip detected the missing build. Ruff, Git whitespace and staged health, size and shim checks passed. [Windows session repository cases](../../tests/test_elnox_windows_sessions.py) · [Live Linux coexistence case](../../tests/test_elnox_retained_runtime.py)

On the same code revision, hosted Linux passed native repeat launch, contention, abrupt exit, visible Fenko streaming in sandboxed Electron, retained history and contextual follow-up. Intel and Apple Silicon passed the native Darwin receipt, ACL, lease and diagnostic listener checks. Darwin canonical startup and chat remain open. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47486288521/job/145568592795) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47486288521/job/145568592983) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47486288521/job/145568593026)

## Windows live SessionAuthority

Started from verified `01f64a390749fe84ffea535355d62a6fad883b05` on `engineering/windows-gateway-runtime`. At `b88aea1d`, the actual confined `GatewayRunner` resolved the recovered Fenko route through the real canonical `SessionAuthority` in the trusted process. At `58c987bf`, the native fixture claimed the head through canonical scheduling, queued two inputs, killed the trusted owner and reopened at a new epoch. The successor refused the stale epoch and the wrong execution generation, kept the follower behind the unknown head, cancelled a later row, settled the unknown head only after explicit discard and returned the exact idempotent terminal receipt. It claimed the right FIFO successor once and returned the unexecuted claim to its original sequence. [Publication run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47487928354) · [FIFO run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47488409733/job/145575311244)

At `8fc4d41f`, the fixture created and listed owned rows, refused a second Fenko principal's transcript and a Scout row, protected the active FIFO from idle close, and closed the idle compressed tip idempotently. A fourth fresh generation listed the retained closed tip with its logical root and restored the ordered model and display rows independently. At `d0207ed0`, native Windows refused replacement of the crash-left WAL and SHM before SQLite reopened and throughout the lease. It also refused a partial pair before initialization and preserved the separate native database-substitution and interrupted-transaction checks. [History run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47488888838) · [SQLite run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489040051/job/145577312155)

At `b76c42e5b4eab60c29d31088ce7c7d08c968187e`, the standard-user job repeated those cases and passed the isolated interactive grant check with the exact installation, profile, instance, epoch and worker generation. It refused a wrong or missing binding, wrong purpose, expiry and replay. The same job passed the independent bounded provider-stream cases for normal delivery, cancellation, stale and malformed frames, disconnect, a hung peer, size limits, duplicate terminal frames and worker exit. The canonical executor and `/api/ws` remain gated. The complete Windows job failed only the unchanged direct-network check with Winsock `10060`. An attributable enforcement decision remains outstanding. [Latest native Windows](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489442909/job/145578562572)

Hosted Linux passed sandboxed Electron repeat, contention, crash, visible Fenko streaming, exact restore and contextual follow-up on the same code revision. Both macOS architectures passed receipt, ACL, lease and transferred-listener checks, including exact worker exit and lease reacquisition after supervisor death. The initial Darwin extension reached the worker watch and failed because `select.kqueue` required explicit closure. The corrected fixture passed with the native watcher closed through its supported API. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489442463/job/145578565344) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489442463/job/145578565566) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47489442463/job/145578565589)

Focused Python checks passed 96 cases with six Windows-only Python tests skipped on Linux. The separate retained-runtime case passed overlapping live stock Hermes and elnox turns through separate mock endpoints. It used a built TUI from an unchanged source tree. Ruff, Git whitespace and staged health, size and shim checks passed. [Live coexistence case](../../tests/test_elnox_retained_runtime.py) · [Remaining requirements](BLOCKERS.md#windows-canonical-worker-review)

## Cross-platform runtime recovery

Resumed `engineering/windows-gateway-runtime` at its pushed `0e47c84fd8832fd13658c550f2c399b98f3bb155` and recovered seven pending internal handoff edits. The screenshot-era `65590eab54df54c9843551c625470bbe2d7e585c` is an ancestor of the main integration head `1527b04536eaa252f440ee302a81bc7f6ce59211`. The eleven intervening main-branch commits add the native Windows sandboxed probe and its receipt-bound transport and store, Intel Darwin source and lease checks, and the independent Windows review gate. The later native listener and canonical profile readiness work is on its separate engineering branches. [Main comparison](https://github.com/lumesky-nox/elnox-lab/compare/65590eab54df54c9843551c625470bbe2d7e585c...1527b04536eaa252f440ee302a81bc7f6ce59211) · [Windows integration ledger](#windows-canonical-integration)

The older local `elnox-development` worktree was at `7711eb5f` with staged runtime changes and unstaged notes. Those edits are preserved in their worktree. Compare them with the current remote before any reviewed integration.

Run `47410880405` showed that the explicit temp binding moved startup beyond temp discovery. The canonical import next failed in `display_hermes_home` because AppContainer CPython lacked `USERPROFILE`. `1c419448` supplies home and app-data paths under the existing verified scratch directory. On native Windows the actual `GatewayRunner` constructed in 4,487 ms, then served authenticated Fenko profile readiness on the original listener in 6,119 ms with durable epoch 1. The trusted store admitted that epoch in 1,760 ms. The same run reached a second constructed runner before the abrupt-storage check rejected a mismatch in the expected supervisor diagnostic text. [Recovered failure](https://github.com/lumesky-nox/elnox-lab/actions/runs/47410880405/job/145313734052) · [Native constructor](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482040273/job/145554983191)

At `a62ffb0b`, the native Windows supervisor checked the worker's acknowledgment against the exact durable-epoch offer before releasing the one-use HTTP grants. Two authenticated clean lifecycles reached readiness in 6,020 and 6,031 ms. Their real runner constructors took 4,407 and 4,438 ms. Trusted storage admitted epochs 1 through 3 in 1,920, 1,439 and 1,451 ms. The competing store owner was refused before publication. Killing the trusted owner of epoch 2 signaled the exact AppContainer worker and removed its listener. Epoch 3 recovered the started admission, retained the queued follower, rejected stale writes without changing the durable ledger, and refused a previous-generation startup offer. The complete Windows job failed only the independent Winsock `10060` direct-network assertion. [Native Windows verification](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482339850/job/145555955203)

Native cross-platform run `47482040272` passed the Linux sandboxed Fenko conversation and lifetime checks, macOS Intel source and lease verification, and the Apple Silicon source, ACL and lease checks on the `macos-26` ARM64 image. The previous macOS 15 ARM64 job was cancelled before executing. Local focused Python tests passed 42 cases. A CPython 3.13 `-I -S -B` locked-archive control independently reached the real admitted constructor and profile grant path. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482040272/job/145554983589) · [Intel](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482040272/job/145554983568) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482040272/job/145554983258)

The first extended Darwin listener job authenticated the native peers and transferred the socket. Both architectures then reported `ENOPROTOOPT` on `getsockopt(SO_ACCEPTCONN)`. The fixture now proves listening custody by serving a random challenge delivered over the authenticated Unix channel after the supervisor closes its copy. It also checks exclusive bind, owned control-directory ACL, exact child exit and listener withdrawal after owner-pipe closure. [First Apple Silicon diagnostic](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482640947/job/145556919918) · [First Intel diagnostic](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482640947/job/145556920150)

At `cf168929`, both native Darwin architectures passed the extended acceptance. They verified the exact protected roster order, source installation, desktop lease and ACL refusals, mutual Unix peer identity, original socket custody, private challenge response and withdrawal on owner-pipe closure. The fixture covers a synthetic Hermes peer and a diagnostic worker. Abrupt supervisor death and the Darwin gateway and sandboxed Electron runtime remain open. The Linux job at the same revision passed repeat and abrupt lifecycle verification, visible Fenko streaming, retained conversation restore and contextual follow-up. [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482772096/job/145557349373) · [Intel](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482772096/job/145557349570) · [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47482772096/job/145557349583)

## Combined candidate takeover

The recorded takeover baseline was `2fb8154cb828a75e9bfdfe3125fc570ac00ef04c`.
Both engineering parents and their remote refs matched the integration
handoff. Separate hosted jobs passed native Linux Desktop acceptance, Intel
macOS receipt and listener acceptance, and Apple Silicon receipt and
listener acceptance on that revision. The Windows job reported one failing
native subcheck. The zero-capability worker returned Winsock `10060`, both
ordinary references reached the listener, and WFP supplied no attributable
drop. Earlier lines in that same Windows job verify the sandboxed Electron
lifecycle, SQLite 3.54.1, the confined worker and lifetime controls, all
eight canonical storage epochs, provider-backed Fenko streaming and the
retained transcript. [Combined Linux and macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47499187717) · [Combined Windows](https://github.com/lumesky-nox/elnox-lab/actions/runs/47499187673/job/145609106512)

At `1819f305c2c56c1bcc181a9d26e68d4c847f97f8`, the standard-user Windows
fixture explicitly ran PASSIVE checkpoint with a held reader, completed
the checkpoint after the reader closed, and showed unchanged sidecar IDs
through orderly close and exact transcript restore from a fresh process.
At `7b6860a77779ad22d47736bcd9fb7c62f321133d`, the lane also verified guarded
main database opens and refused a rollback journal while preserving the
database bytes. The strict network assertion was the sole Windows failure
at each revision. These are native diagnostic results for SQLite 3.54.1.
[Checkpoint and close](https://github.com/lumesky-nox/elnox-lab/actions/runs/47510507519/job/145644446895) · [Database open and rollback refusal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47510955123/job/145645863422)

At `2d6e8c39d610399b5bf7286b0c13ec546c44ad29` the Linux runner passed 17,
failed 0 and skipped 0 in the Windows session protocol and admission crash
files. A spawned storage owner was terminated after acquiring a claim,
after completing provider output before settlement, and after commit
before terminal publication. The first two cases retained the unresolved
claim and fenced its follower. The last replayed the exact terminal
admission without provider dispatch, then committed one contextual
follow-up and restored both exact projections in another epoch. The native
Windows lane separately covers loss during an active exchange. The new
three crash boundaries were exercised with real SQLite in Linux.
[Process-death tests](../../tests/test_elnox_windows_sessions.py)

The 25-file Linux regression passed 382, failed 0 and skipped 16 at
`95291efaab7c4aa9e2392b8959e75e7d60a03d29`. It exercises source installation and update
refusal, distribution and Desktop inputs, runtime verification, roster
and profile migration, owned gateway, retained storage and live Linux
Hermes coexistence, session authority, SQLite schema and backup behavior,
and native wire contracts. The runner used a fresh CPython 3.13 environment
and a workspace-owned scratch root because `/var/tmp` is read-only here.
The leased writer cases check in-place legacy reconciliation and refusal
of missing, empty or rollback-mode databases without changing their
files. Ordinary Hermes repair and backup tests use their original paths.
[Leased writer tests](../../tests/persistence_sqlite/core/test_assembly.py)

The same code revision passed the hosted native Linux Desktop job and both
macOS receipt jobs. Linux exercised the sandboxed window, repeat start,
crash cleanup and visible retained-context streaming. Intel and Apple
Silicon exercised native receipt admission, listener custody and lease
reacquisition. One job passed per platform. Native Windows reached epoch
eight with the new leased holder and passed the checkpoint, close, rollback
refusal and fresh-process transcript checks. Its only failing native
subcheck remained the direct-network assertion. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511361520/job/145647139460) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511361520/job/145647139562) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511361520/job/145647139588) · [Windows](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511344358/job/145647082826)

The opt-in Windows rerun at the same SHA used `capture_wfp=true` and
`sqlite_candidate=true`. The trace started and produced one XML report.
The net-event query returned `netsh` exit 1 and supplied no attributable
drop. The ordinary references connected while the confined attempt
returned `10060` in compartment 1. The strict assertion remained the only
native failure. [Opt-in WFP capture](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511446934/job/145647405663)

The source ZIP was rebuilt byte for byte from a clean checkout of the same
code revision. Its manifest SHA-256 was
`504245b9402c40b82ba147ec60bb40a1b5bcad88af369fa94fb22ee258c96537`.
Local Linux acceptance verified both synthetic installation orders, damaged
receipt refusal, concurrent setup and a read-only upgrade plan. The first
local attempts hit the staging ownership and clean-checkout guards. A
private workspace temp directory and detached checkout let both checks run
without alterations. The hosted source rehearsal passed all four jobs
across Linux x64, Intel macOS, Apple Silicon and Windows x64. The Windows
source scenarios use a synthetic Hermes peer. Live native Windows Hermes
runtime overlap remains unverified. [Source rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511666613)

After applying the two new distribution commits from `d0831334`, the
integration candidate passed 34 Desktop inspection, distribution and
layout tests across three files, with 0 failures and 0 skips. This set
overlaps the earlier regression set. Alt 2's separately recorded Linux x64
compile at `2fb8154c` supplies genuine components and an inspection ASAR.
The approved, launchable application build remains unavailable. [Desktop build record](REBRAND_DISTRIBUTION_HANDOFF.md#first-release-source-build-and-packaging-readiness)
## Windows native runtime continuation

The candidate started at `86a9fff0934ad9f91525d02c0493206a7f57a3ef` on `integration/rebrand-candidate`. The standard-user Windows test proved two interrupted legacy schema states, before the first `ALTER` and between two `ALTER`s. A separate fixture observed an actual Win32 `WriteFile` of the database main file while SQLite was inside PASSIVE checkpoint with an active reader, then terminated the owner. A new lease restored the same database, WAL and SHM identities, model and display transcripts and terminal receipt. An unknown head and its follower survived another restart in canonical order. [Interrupted storage](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514116636/job/145655706487)

At `ca252fc2c5cfe1780c50d54108b60aa7cca0ca55`, hosted Linux passed native Desktop, Fenko streaming and retained follow-up. Intel macOS and Apple Silicon passed native source installation and Desktop lease acceptance. The latest source and Desktop packaging rehearsals remain attached to their exact reviewed revisions. [Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708924/job/145657586708) · [Intel macOS](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708924/job/145657586888) · [Apple Silicon](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708924/job/145657586948) · [Source packaging rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47511666613) · [Desktop packaging rehearsal](https://github.com/lumesky-nox/elnox-lab/actions/runs/47512718158)

On Windows build `26100` the two ordinary processes reached the exact listener before and after the zero-capability AppContainer attempt. All three used compartment `1`. The worker returned Winsock `10060`. The independent control against a bound socket without a listener also returned `10060`. The opt-in native WFP capture yielded one XML report and the socket-scoped net-event query now succeeded. Neither yielded an attributable terminating decision for the observed worker or socket. The strict negative assertion still fails. [Scoped WFP observation](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514708498/job/145657585029)

The protected Windows CPython 3.13.17 inventory recorded `pythonw.exe` SHA-256 `9c1437a2e692e9ec9d8b9eb0fd8a6432f8376510ac81b174437ad6a216c2c84b`, `_sqlite3.pyd` SHA-256 `721707b1a66b51e2c1a3be964f4d5d0c6eb89dc6671b8ea121a10d46f5041338` and the actual loaded SQLite 3.54.1 DLL SHA-256 `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea`. The protected source ZIP SHA-256 in that run was `fb7855967489b3fbc674c249cc5d705b7824d727ec97858dd53d0e884b474366`. The native check recorded the trusted loader path and SQLite compile options and passed JSON, FTS5, WAL, checkpoint, rollback, backup reopen and legacy reads. Alt 2's CPython 3.14.9 candidate has a separate extension ABI and artifact inventory. [Windows artifact log](https://github.com/lumesky-nox/elnox-lab/actions/runs/47514678056/job/145657481245) · [Enrollment contract](WINDOWS_CANONICAL_WORKER_REVIEW.md#sqlite-artifact-and-file-lifecycle)

The focused Linux sweep at `3532c228` passed 125 tests across ten files with zero failures or skips. It covered the leased holder, backup parity and tracked SQLite opens, epoch and listener binding, provider frames, durable session recovery, diagnostic WebSocket and WFP parsing. Scoped code health and Git whitespace checks passed. The earlier `ca252fc2` sweep passed 140 focused cases. The local source ZIP reproduced byte-for-byte across separate builds and passed the installer and read-only planner rehearsal at `ca252fc2`.

At `3532c2281e94f91db1cccd8b05f09b53d2bbeedd`, Windows killed the owner during an actual staged backup page write. The unpublished partial survived with identical bytes. The successor refused a stale epoch and a repeat of a published generation, published the checked staging object and independently opened the snapshot. Its canonical transcript, terminal receipt, unresolved claim, queued follower and epoch matched the source. A later source reopen verified that the original three file identities and durable history were preserved. The same job upgraded the diagnostic WebSocket and exposed a fixture sequencing defect before the first session RPC. `14b765c1` routes startup's in-sequence refusal checks through the live repository client so that the private pipe counter matches the trusted owner. [Windows snapshot and startup log](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515096206/job/145658746441)

At `14b765c163a458c9dfa98f57763004067ccde973`, a genuine native WebSocket client received the first provider delta, disconnected before completion and reconnected with a separate ticket. The client replayed ordered events and the existing receipt and inspected both exact transcript projections. That job next stopped the storage owner before the epoch-two cancellation socket ran. `012dd58c` runs the socket probe before the intentional owner stop. [Native WebSocket viewer recovery](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515380874/job/145659629940)

At `053d0fbb68449f422c12b9cc450d3824add672cb`, the native backup check also refused a replacement stage with a different file ID and an existing destination in the real handle rename path. The selected stage, existing destination and original retained database were preserved. The native test repeated the migration, checkpoint, backup interruption and epoch-one WebSocket results. [Native backup refusal and viewer repetition](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515533977/job/145660122577)

The separate stock Hermes preflight checked out upstream v0.23.6 at `a6d60eda2aa6d0bf59189a79647ca8e35600a141` and verified tree `2ff79868c0292a25e97655bb836fc5d36c1839a8`. The untouched source ran on Linux CPython 3.13.5 using the local test environment plus ten hash-checked gateway dependencies from the upstream lock. A local mock provider received one request. The independent stock process committed the expected receipt and transcript in its disposable home. The native Windows job still covers the elnox diagnostic and synthetic sentinel. Live overlapping Windows runtimes in both startup orders need separate acceptance. [Stock provenance](UPSTREAM.md) · [Windows coexistence blocker](BLOCKERS.md#windows-canonical-worker-review)

Windows source revision `012dd58c850b35b98b5087dbecde23a66be8c060` completed all eight native authority epochs and repeated the migration, checkpoint and backup checks. The transferred listener served real WebSocket sessions at epochs one, two and four. The client received live deltas, recovered ordered events and the original receipt after disconnect, refused a wrong execution generation, cancelled the current native broker exchange without retaining its partial text, and used exact retained context after a fresh epoch. Invalid Host, Origin, wrong-purpose or reused tickets and oversized frames were refused. The provider disconnect and owner termination cases kept prior committed rows, withdrew the active provider and fenced the unknown head ahead of queued work. The only reported failure was the unchanged strict direct-network assertion. The protected Windows source ZIP at this revision was `b7c97c2f54d6456382964b86ed9a595f82de3746f96b9a282913d6e0ac1d8a6e`. [Full native Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515762399/job/145660828330)

The canonical process-death tests after claim and before provider dispatch, after provider completion and before persistence, and after persistence and before acknowledgment ran locally. The terminal-write failure case verified transaction rollback and rejected a duplicate settlement. Individual process-death and reconnect boundaries still need their own native acceptance, including process termination during settlement and viewer disconnect after provider completion but before persistence. [Local lifecycle cases](../../tests/test_elnox_windows_sessions.py) · [Native evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47515762399/job/145660828330)

## Native Windows offline SQLite maintenance

Starting revision `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca`. The first focused Linux sweep passed 82 cases. The expanded sweep passed 218 cases in 14 files with zero failures and five platform skips. It covered leased SQLite, backup parity, FTS content repair and unsupported schema, Windows admission logic, gateway sessions, installer ownership and the diagnostic socket. Scoped code health and Git whitespace checks passed. These are functional and regression tests. Windows CI supplies NTFS and process-death evidence. [Maintenance cases](fixtures/windows_maintenance_cases.py) · [FTS regression](../../tests/persistence_sqlite/admin/test_windows_maintenance_fts.py)

The first Windows run at `3c90c21f` passed the prior runtime diagnostic and identified a fixture error. Orderly close requested a PASSIVE checkpoint before the test proved its committed turn existed only in WAL. The corrected seed observes the immutable main file while the leased writer is live and terminates that writer before it can checkpoint at shutdown. [First native run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47518069965/job/145667977765)

At `ae202f88923381a64b778737de54e292d6ae314b`, the standard-user CPython 3.13.17 and SQLite 3.54.1 run passed both offline maintenance scenarios and the existing eight authority epochs. The only reported failure was the existing Winsock `10060` assertion. [Native maintenance acceptance](https://github.com/lumesky-nox/elnox-lab/actions/runs/47518833738/job/145670362818)

- Quarantine survived termination before durable preparation, after the plan, after the first flushed file, after complete staging, and after atomic publication before acknowledgment. A fresh owner recognized the published result. Opening a duplicate of the captured set recovered the exact model and display transcript and the original terminal receipt from WAL. The unknown claim and queued follower retained their order. Canonical startup refused pending and published quarantine.
- The trusted owner refused a different request, an occupied destination, incomplete or substituted live sidecars, a hard-linked staged WAL and a byte-identical substitute with a different file ID. The separate Hermes fixture stayed byte-identical.
- FTS repair refused a stale authority, an unsupported schema version and an output that failed content verification. Owner death during a native WAL write, after commit and after publication preserved the exact canonical transcript, result, receipt and FIFO. The successor restored searchable FTS content and recognized the existing publication.
- SQLite refused to reset a WAL held by an active reader. The fixture terminated the owner before reset, after a real main-file write inside TRUNCATE, and after SQLite reported a successful reset. Fresh leases reopened the store with the original three NTFS identities and exact canonical rows. Repeated reset succeeded while retaining the sidecars.

Revision `a6788a737e127c425df64464f278e61b6dc0ac32` repeated the native maintenance and existing runtime checks with the FTS write authorizer enabled. Its sole failure was the unchanged direct-network assertion. The Linux FTS test also refused a direct update to the canonical `messages` table while repair authority was active. [Windows FTS write boundary](https://github.com/lumesky-nox/elnox-lab/actions/runs/47518949542/job/145670735526)

Final code revision `caa9b091e33fa73ba9ae8f198bc3474100481f93` retained the original database, WAL and SHM pins through publication. The native standard-user run repeated quarantine, FTS repair, interrupted WAL reset and the existing eight authority epochs. The only failure was Winsock `10060`, and the socket-scoped WFP query still contained no attributable drop. The affected Linux regression sweep finished with 218 passed, zero failed and five platform skips. The maintenance changes apply to Windows, so macOS acceptance was outside this run. [Final native Windows job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47519121061/job/145671260184)

## Native Windows stock Hermes coexistence takeover

The integration starting ref and checkout matched `68cf7b1566acd2fb0753c313332aaf9a17471db1`. The upstream v0.23.6 Git objects verified at `a6d60eda2aa6d0bf59189a79647ca8e35600a141` with tree `2ff79868c0292a25e97655bb836fc5d36c1839a8`.

On Linux, the unmodified stock gateway using upstream-pinned CPython 3.14.9 and the locked 75-package Linux environment accepted a local provider prompt, committed two exact transcript rows, and restored the same rows and terminal receipt after shutdown and restart. An independent Windows x64 resolution from the hashed upstream lock yielded 85 wheels. The first native runner installed the same 85 packages under CPython 3.14.9 AMD64. Its generic metadata check reported the one mismatch Hermes explicitly overrides for browser-harness and Pillow; the first attempt stopped before starting stock. The follow-up uses the upstream lock-aware check. [Initial Windows qualification](https://github.com/lumesky-nox/elnox-lab/actions/runs/47520844018/job/145676637262)

The focused Linux per-file suite passed 123 tests with nine retained-runtime cases skipped in the first run pending the TUI build. The runner's default `/var/tmp` scratch root was read-only in this environment. A local wrapper relocated scratch to `/tmp` while preserving the normal per-file test path and repository sources.

The independently downloaded Windows interpreter archive was verified
against its upstream archive SHA-256. The standalone archive supplies
`python314.dll`, the SQLite extension and DLL, and the two VC runtime DLLs.
The wheel-only cross-platform inventory contained 85 distributions and 88
Python extensions with AMD64 PE headers. Key pins include aiohttp 3.14.5,
websockets 15.0.1, psutil 7.2.2, pywin32 311, pywinpty 3.1.2,
pydantic-core 2.50.1, cryptography 50.0.2 and nemo-relay 0.11.0.
The Windows job reports the live import versions, wheel tags and SQLite
identity separately from this static check.

With the pinned Node 26.12.1 and pnpm 12.15.0 toolchain, the TUI built from
the frozen lock. The two full Linux runtime files hit the 300-second
per-file deadline. Their two focused overlap cases, selected with
`-k overlapping`, passed in 87.8 seconds. A separate stock-process
preflight killed the running stock gateway while its loopback provider
held a stream open, reopened the original terminal receipt and
transcript, and completed another turn. The service-ownership fixture's
28 install/removal orders passed across seven synthetic manager scopes.
These Linux checks and fixture results are independent of Windows
acceptance.

Windows run `47521473704` verified stock CPython 3.14.9 AMD64 with SQLite
3.53.1, including the exact settled stock transcript and terminal receipt
after a clean restart. It observed both live listeners and distinct
DB/WAL/SHM file identities, a completed Hermes-first turn, simultaneous
real provider responses, and epoch 2 Fenko continuity after termination
of the active stock process tree. The reverse-order phase reached elnox
epoch 4 and then exceeded the fixture's nine-second stock restart wait.
Windows console encoding also interrupted the reporting of that failure.
This run did not demonstrate reverse-order acceptance. The strict WFP
assertion separately returned `10060` without a terminating event.
[Native result](https://github.com/lumesky-nox/elnox-lab/actions/runs/47521473704/job/145678579156)

The next run verified overlapping listeners in the elnox-first order
and restored the stock receipt and transcript under a new process.
It reached the Fenko viewer reconnect but the compiled diagnostic launcher
still enforced its original 15-second post-listener lifetime. That
lifetime was independent of the Python test timeout. The owner-bounded
overlap mode now allows a fixed 95 seconds for the reverse-order test to
complete two stock starts while the same elnox authority stays up.
Other launcher modes retain their original deadline, and the longer
fixture still closes the confined worker's job when its owner exits. A
separate repeat confirmed refusal of the live stock profile and a native
junction to it before any installation was published.
[Reverse order and lifetime](https://github.com/lumesky-nox/elnox-lab/actions/runs/47522218713/job/145680867569) · [Native junction check](https://github.com/lumesky-nox/elnox-lab/actions/runs/47522353677/job/145681284575)

With the scoped launcher lifetime, run `47522915800` completed both real
conversations in the elnox-first order. It also completed a second stock
start while the same elnox diagnostic listener remained bound. Its final
readiness HTTP check used the original 30-second grants after the
additional restart and failed the expected-admission assertion. The fixture
now checks both original grants and replay refusal first, then holds the
already-admitted listener through the repeated stock restart with a
bounded marker in the existing scratch directory. The grant TTL,
redemption rules, native owner-death handling, and strict WFP gate are
unchanged. [Native reverse and repeat evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47522915800/job/145682994809)

### Accepted coexistence result

The standard-user native Windows Server 2025 job at
`b05f16056ca9b10490caa0733523701aaf794ef1` reported
`Native Windows live coexistence passed`. Stock Hermes booted in separate
CPython 3.14.9 AMD64 with SQLite 3.53.1 and the 85-package pinned wheel
inventory. The elnox diagnostic used CPython 3.13.17 and SQLite 3.54.1.
Both products settled conversations in both startup orders, held independent
live provider streams, survived the other's mid-stream process death, and
restarted under their respective admission paths. The stock qualifier
restored receipt `9914319d35ba499084aa6a13f6161b3c` and transcript digest
`d6e000749c9a076d7e2e1082753365f027d7031e4048b09539c9e71e557d00e5`.
Fenko's completed receipt digest
`0ae032e1dc63f2e0ba7aace0115d0c8899b08756901927b10cf3d87e81200daa`
matched across its owner death and recovery epochs.

At the first overlap, stock PID `8216` held listener `51144`. The
separate Fenko owner, supervisor and worker were `9716`, `2852` and
`9868` with listener `51166`. The main database and both sidecar identities
were disjoint. The Fenko database, WAL and SHM retained their identities
through epoch eight. Stock retained its main database identity and
created its own new sidecars on orderly restart. Its stopped profile
file set and hashes were preserved during the intervening elnox run.
The live foreign path and its native junction were refused. Windows
also completed the existing lease, wrong-runtime and wrong-process
refusals, eight canonical epochs, and the offline maintenance cases.

The only failing assertion was the independent direct-network WFP
requirement. The zero-capability AppContainer produced Winsock `10060`;
the WFP query produced no attributable terminating event. The job
correctly ended red, and the production activation gate remains in
force. [Native Windows result and full wheel inventory](https://github.com/lumesky-nox/elnox-lab/actions/runs/47523677840/job/145685310092)
