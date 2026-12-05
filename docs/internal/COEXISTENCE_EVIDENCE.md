# Service ownership and removal selectors at v0.23.6

This evidence complements BLOCKERS.md. The later authorized review and its selected design are in [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md).

| Operation | Entry point and selector |
| --- | --- |
| macOS gateway install and lifecycle | hermes_cli/gateway_launchd.py:31–75 derives the label from the shared profile suffix, probes the GUI domain first, then the user domain, and caches the current domain. Install checks the target definition's pinned home before overwriting, with an explicit repoint option (:694–702). The individual gateway uninstall and start also call the foreign-definition check (:783–799). gateway_service_owner.py:26–38,80–94 reads the plist environment and accepts a missing definition or missing home pin. |
| macOS whole-application uninstall | hermes_cli/uninstall.py:236–269 dispatches to the platform remover. Its macOS path (:301–337) enumerates current and legacy gateway plist filename families in the account LaunchAgents directory, boots out matching labels in both domains and unlinks matching paths. Its enumerator accepts no profile/root argument and does not apply the individual gateway definition check. The separately selected dashboard cleanup (:1039–1098) parses ProgramArguments and handles daemon and user domains. Profiles use another cleanup path (hermes_cli/profiles.py:1886). Verify each entry point independently. |
| Windows task and login item | hermes_cli/gateway_windows.py:308–351 derives the Scheduled Task name from the same suffix. The generated task script resides under the profile's gateway-service directory; the login VBS and legacy CMD use the per-account Startup directory and the task-derived basename. Whole-application removal (hermes_cli/uninstall.py:340–357) checks installation indicators and dispatches to stop/uninstall. gateway_windows.py:1419–1475 queries and removes by task name and cleans up startup and script files. The task's registration XML has separate inspection/drift routines (:1477–1574). The removal selector does not compare the registered action's executable and profile root here. |
| Windows profile delete/rename | hermes_cli/profiles.py:1867–1892 routes to profiles_service_cleanup.py:58 onward. This implementation uses a direct Scheduled Task operation to avoid interactive elevation. Verify this path independently of the ordinary uninstall. Recognizing SCM services during migration or update is a separate selector (gateway_windows.py:141–163). |

## Offline selector verification

Detached a6d60eda, Python 3.14.10 on Linux using the existing isolated baseline launcher. Created two temporary profile directories with identical relative name profiles/research under separate roots, and a shared synthetic APPDATA. Overrode only the bare-unit ownership probe to return false and the OS gate for the Windows path methods. Called get_launchd_label, get_task_name, get_startup_entry_path and get_task_script_path under each HERMES_HOME. Both produced ai.hermes.gateway-research and Hermes_Gateway_research. The startup entry paths were equal; the gateway script paths differed. The script-path helper creates its containing directory, confined to the disposable fixture.

In a second fixture, created current, legacy and unrelated plists under a temporary LaunchAgents directory, each pinning the other synthetic profile. Redirected get_launchd_plist_path to the fixture. The whole-app enumerator selected both gateway plists and omitted the unrelated plist. The individual ownership predicate returned False for the current plist when evaluated from the other profile. All assertions passed. No launcher, registration API, uninstall or OS service manager was invoked.

These results establish an ownership-check difference between entry points and a collision in the computed names. Native host observations remain outstanding: accepted launchd domains and task actions, permissions and elevation, a pre-pinning legacy installation, order of install and removal, signed receiver behavior, and post-operation survival of the other installation. Verify using disposable native installations after the required review.

## Reverse compatibility checkpoint

The owner authorized the High review after 73ef5d0b. A read-only fixture exercises the inherited `looks_like_gateway_runtime_command_line`, `_hermes_holder_subcommand`, `_parse_dashboard_runtime` and `hermes_owns_windows_service` on hypothetical launch shapes. Hermes recognizes its own executable and an elnox-path interpreter still using `-m hermes_cli.main`. The elnox executable and distinct elnox module are unselected in these cases. The SCM predicate recognizes a Hermes-prefixed service name or an executable under the supplied Hermes roots. Preserve these negative controls when integrating new launchers. The probe only parses strings.

The offline update design fixture generates ephemeral Ed25519 keys using OpenSSL. It exercises successful signed admission for both product policies and rejection after changing the product, family, platform, variant, channel, feed, version, signer or digest. The recovery test interleaves synthetic journal and pointer states, verifies rejection of a foreign receipt and unexpected generation, then compares the survivor tree and local user data after completing and replaying the owned move. The host verifier is a model. No native signer, updater or rollback engine ran.

## Credential fixture results


Run the frozen baseline interpreter from repository root with `/tmp/elnox-audit-arch/venv/bin/python -I -B docs/internal/fixtures/coexistence_auth.py`. Any equivalent Python environment with the project dependencies works on Linux. Uses fresh subprocesses, temporary trees, synthetic unsigned JWT-shaped data, and the actual auth provider transaction, lock, merge and persistence functions. httpx.MockTransport handles every refresh exchange in process. The elnox context is a proposed projection over the inherited engine. Neither an installed elnox binary nor a real OAuth grant is involved.

* Both launch orders × default / same-name profile-owned / same-name fallback, for both writers. Distinct grants were seeded with identical subject across products. Each concurrent stale-bearer pair received one synthetic refresh POST and two correct results. A 503 left JSON bytes untouched before retry. Each success returned the exact supplying path, preserved the selected unrelated provider and produced the correct product-local mirror. The entire peer tree's file set and byte digests survived each direction. With a named fallback, the owned profile can acquire pool/cache, lock and config artifacts. In this run its providers.nous remained absent. A separate inspection found the rotated pair in root auth.json and shared/nous_auth.json with own profile auth.lock, cache/oauth_heal_clean.json, config backup and SOUL.md. Treat provider ownership and incidental owned writes separately.
* Two separate named profiles with independently locked source files and matching synthetic grants converged on one rotated pair through their product's shared lock. A newer shared record was adopted without a POST. A stale shared record was repaired from newer source state even when the following exchange returned 503. A separate subject's newer primary survived rotation; the renewal went to its own slot. A completely missing source raised nous_auth_missing despite synthetic credentials in the other product and a shared record in the active product.
* Plain HERMES_HOME selection retained a legacy absolute shared override. A real gateway_child_env builder preserved stale foreign shared/runtime selectors despite rebinding home. Applying the fixture's owner projection after this builder supplied the expected profile/global/shared/runtime paths in the fresh grandchild. The scope-override control independently reproduced different roots for active and fallback credentials.
* Native Windows locks/ACLs, junction handling, clean boot of installed elnox binaries, actual Portal redemption, interrupted writes, live packaged launches, and provider entitlement compatibility remain outside this proof. Run identity-based file-alias and fault-injection checks as part of future implementation acceptance, alongside native platform lifecycle checks. Owner authorization is needed for live provider/signed package operations.

## Service and gateway fixture results


- `python -B docs/internal/fixtures/coinstall_service_lifecycle.py`: 28 orders passed (Linux user/nondefault XDG and system, macOS GUI and user, Windows task, Startup and SCM). Each order installs both default and research profiles for each product, starts them, updates/stops/resumes/removes one, checks survivor bytes and running state at every step, and exercises then removes the survivor. Missing, malformed/legacy and mismatched receipt/definition/effective binding tested independently, including account, action, manager, name, install/root/profile. Same-product second-root name distinctness also checked. These are JSON manager projections in a private temp tree, including *modeled* stock-name registrations; the fixture does not call either native uninstaller or render real unit/plist/XML.
- `python -B docs/internal/fixtures/coinstall_external_lease.py` using the checkout's Python dependencies: four two-process acquisition/location cases passed on Linux. Both product orders under default shared lock path and matching explicit override, each with equal and distinct fake bot IDs, fair handoff following owner release, unsuccessful foreign release, and real v0.23.6 guard refusing an elnox record before any takeover signal. Both held actual per-home locks for default/research and all three role locks concurrently and published/read private host records and synthetic tokens; peer operations preserved bytes. Only the proposed elnox host-directory resolver and lease writer are modeled. Hermes uses its supported process-owned reservation; the fixture ran neither a full gateway/adaptor nor a live OAuth/messaging/service registration. Deliberate serial acquisition tests two launch orders with overlapping live holders, not simultaneous initial creation/crash races.
- Next proof requires disposable native side-by-side pairs with the unmodified stock peer: install order × removal order, native launch/boot after logout/reboot, user/system and elevation domains, custom XDG, macOS registration/receipt and real Task Scheduler/SCM/Startup target, junction/symlink paths, signed updater/rollback/recovery and post-upgrade/post-uninstall peer checks. Add duplicate external identity under authorized disposable adapter simulation with real gateway processes, `--replace`, same/different lock overrides, socket/port conflicts, stale PID/birth, alternate lock namespaces, malformed or pre-pinning records, concurrent registration/removal and interruption. Local projections and inherited reader behavior only establish the design's discriminators.

## Native Windows stock peer fixture

Main started from integration commit `68cf7b1566acd2fb0753c313332aaf9a17471db1`.
The Windows receipt workflow fetches the original Hermes v0.23.6 tag into a
separate checkout, checks commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141`
and tree `2ff79868c0292a25e97655bb836fc5d36c1839a8`, and runs Git object
verification. It downloads the upstream-locked Windows x64 CPython 3.14.9
build and uv 0.13.5 by hash, installs wheel-only from the upstream lock in
a separate environment, and runs the stock gateway under the disposable
standard user. The lock's deliberate Pillow override is interpreted with
Hermes' existing checker. [Provenance](UPSTREAM.md) · [Preparation](fixtures/prepare_windows_stock_hermes.ps1)

The live fixture places both products' `fenko` profiles under separate
roots. Stock uses its original gateway and Windows control pipe with a
loopback Chat Completions provider. elnox uses the existing scoped socket,
confined runner, trusted canonical SQLite store, and separate broker
fixture. The peer hooks run in the existing eight-epoch lane. They hold a
stock stream open while Fenko emits a live delta, terminate the owned stock
tree mid-stream, launch stock again behind the already-listening elnox
worker, and exercise stock after the elnox storage owner dies. Native
listener-table PID checks, file identities, terminal receipts, and
foreign-path checks have independent assertions. Task and Startup
selectors are read-only. A real service registration or removal is outside
this diagnostic. [Stock fixture](fixtures/windows_stock_hermes.py) · [Overlap assertions](fixtures/windows_live_coexistence.py)

| Scenario | Fixture observation |
| --- | --- |
| A. Hermes first | Commit a stock prompt, open a stock stream, then admit the first Fenko authority and settle its native WebSocket turn. |
| B. elnox first | Start the stopped stock peer after the fourth Fenko listener is ready. Verify its original terminal receipt and settle a new stock prompt during the overlapping Fenko turn. |
| C. Concurrent streams | Keep the stock provider open after the first SSE chunk while the native Fenko viewer receives its live delta. Verify both independent provider contexts and their terminal transcripts. |
| D. Stock process death | Kill the owned Windows stock tree during the held stream. Confirm the listener withdrew, Fenko completes the interruption checks, and stock restores the exact prior receipt and transcript. Compare the stopped stock profile's file set and byte hashes across the intervening elnox run. |
| E. elnox process death | Use the existing sixth-epoch storage-owner termination while its broker stream is active. Stock settles a new turn and rereads its previous receipt. Fenko recovers through the seventh native authority, preserving the prior completed receipt and transcript. |
| F. Repeated startup and shutdown | Stop and restart stock during the live fourth elnox epoch. The existing later epochs repeatedly reopen elnox while stock stays active. Verify the survivor's authority and exact earlier state. |

Managed service cleanup remains a separate scope. The native fixture
refuses a source-install attempt into the live Hermes profile and checks
that a junction to that profile is refused. Existing native receipt tests
cover wrong and stale authority, unapproved processes and binaries,
occupied listeners, and substituted database and sidecar identities. The
service lifecycle model covers foreign registration selectors and
preservation with synthetic manager state.

All six overlap scenarios completed on native Windows in the receipt lane.
The job records the actual provider settlements, listener PIDs, NTFS store
identities and exact receipt recovery. Windows production startup, signing,
and integration of the Alt 2 distribution branch remain separate.
[Accepted coexistence evidence](TEST_RESULTS.md#accepted-coexistence-result)
