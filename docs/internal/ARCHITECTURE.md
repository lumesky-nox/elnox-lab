# Architecture evidence

Source baseline and tree identity are in UPSTREAM.md. See AUDIT_INDEX.md for inspection depth. The linked reports trace selected application paths and identify the remaining platform and runtime gaps.

[Engine control flow](ENGINE.md) records callers, initialization, execution and persistence. For self-capability questions the prompt can direct the model toward the Hermes help skill and documentation (agent/system_prompt.py:784–795). A separate updater path classifies origin by URL and conditionally fetches upstream/main and offers synchronization (hermes_cli/update_cmd_git.py:289,378 onward). Neither establishes that any individual reasoning turn accessed GitHub. Test the updater with local fixture remotes.

## Client, worker and storage boundaries

[Interface audit](INTERFACES.md) follows CLI dispatch, TUI-to-gateway bootstrap, Electron, web, messaging, cron dispatch and tool execution. Async scheduler submission and confirmed external delivery are distinct events.

- Persistence. `persistence_assembly.py:218–240` caches a profile-keyed backend with reference-counted handles. Eager failure closes the handle. The read-only assembly at lines 241–277 resolves a profile or explicit database file, opens a separate read-only backend, and closes it on exit. Admin capabilities are checked before opening an admin handle. SQLite's holder handles corrupt-store state, contention and close-time checkpointing (persistence/sqlite/_holder.py:1157–1295). Co-install review must include the key and backend bindings across both applications. No store was migrated.
- Logging. `hermes_logging.py:166–187,381–437,670–778` handles detached stdio, formatter-based redaction and profile-routed file handlers. The queue/listener and drain APIs at lines 833–920 move writes off the caller thread. Logger display names and profile routing have distinct responsibilities; test both if changing labels.
- Error recovery. `hermes_startup_watchdog.py:177–264,270–310` separates liveness, progress leases and diagnostic collection. A fired watchdog records phase, elapsed time and stacks, then permits supervisor restart. Exercise with a fake process boundary. Inspecting diagnostic output in development must respect profile privacy.
- File and shell tools. FileOperations in tools/file_operations.py:98–133 defines typed read, write, patch, move and search operations. ShellFileOperations binds these operations to a terminal environment and can obtain a fenced or bounded read (:216–289,343 onward). terminal_backends/backends.py dispatches local, container, SSH and managed backend configuration and records unavailability for CLI diagnostics. These are extension and trust boundaries.
- Runtime configuration. hermes_cli/config.py:427–467 resolves the config path and enforces parseability. Seeding a missing config and default SOUL uses separate paths at :505–563. A change to loading defaults can affect first-run writes, child processes and desktop startup; config structure validation starts at :1048.

CI dispatch is source-sensitive. .github/workflows/ci.yaml:76 onward classifies changes and calls specialized workflows. .github/workflows/tests.yml:109 runs individual Python files in fresh processes and :271 onward derives upgrade shards. tests-os.yml, js-tests.yml, rust-tests.yml and the release bundle jobs cover additional targets. The default Python runner excludes tests/e2e, tests/integration and tests/docker (scripts/run_tests_parallel.py:110–134); a passing Python run alone would not validate a native upgrade.

## Future extension points

agent/memory_provider.py:84 defines the memory-provider interface. plugins/context_engine/__init__.py:35–103 discovers and loads context engines through a plugin collector. agent/web_search_provider.py:64 defines the research-provider boundary. Use these and the existing skills and delegation registration paths in ENGINE.md for future enhancements. Preserve profile-scoped provider state and measure prompt size, cache reuse and behavior using the same offline baseline. No new provider or curated workflow was installed.

## Local gateway selection and reconnect

`hermes_cli/gateway_runtime_attach.py:92–115` checks whether the supplied home runs elsewhere, resolves the profile, and either discovers its endpoint or ensures a running owner. The recover flag allows an ensure when a discovery result cannot be attached. A successful attachment mints a single-use ticket via the owner. The host can serve several profile homes. A ready process and a grant to a particular profile are separate conditions.

When the owner has stopped, `hermes_cli/gateway_runtime_multiplex.py:multiplexer_serves_home` (41) consults profile boot policy, then recorded served names in the root's `gateway_state.json` when that policy is inconclusive. `implied_host_root` (27) directs a named profile to its root except when policy explicitly marks it standalone. Include a stopped host with a previously served profile, an explicitly standalone profile and an unrelated root with the same profile name in a coexistence fixture. The [service identity findings](BLOCKERS.md) describe how service-manager lookup differs from this profile routing.

The cross-product ownership decision and its limits are recorded in COINSTALL_ARCHITECTURE.md. Apply it at the bootstrap, authentication and lifecycle boundaries before any independent distribution or persistent-data changes.

## Implemented elnox presentation boundaries

`elnox_bootstrap.py:_product_command` admits the checked Linux receipt before returning help, version or status. A source prefix with an enrolled mock runtime can continue to the owned gateway for retained CLI, Ink and ACP sessions. `apps/desktop/electron/product-identity.ts:desktopPresentationName` supplies window and menu labels separately from application and storage identifiers. In Python, `hermes_cli/default_soul.py` supplies Fenko for first-run seeding and the home prompt fallback. `agent/system_prompt.py:_identity_parts` prefers the active profile's SOUL and uses a neutral fallback for unconfigured subagents. Existing session prompt restoration remains upstream behavior. See TEST_RESULTS.md for runtime and snapshot verification.

## Owned Desktop startup reads

The installed pre-main Electron probe reuses the verified interpreter and bootstrap. `elnox_gateway.py:_desktop_routes` offers two ticket-protected GETs alongside loopback health. The status projection uses the receipt's installation ID and the admitted gateway's instance and profile. Python checks those against its supervised child; `elnox-startup.ts:checkedBackend` checks the resulting snapshot against the build and admitted context. Scope, authority, data store and runtime generation continue to be separate. See [the inherited startup trace](BOOTSTRAP_OWNERSHIP.md#desktop-main-adoption-boundary).

## Native Desktop initialization and lease

The explicit source installer transaction enrolls the desktop state inode. `elnox-startup.ts:leaseElnoxDesktopState` gives the checked bootstrap a duplicate of Electron's open file description. Python verifies and locks the admitted directory. The descriptor deliberately remains open through process exit. The controlled native window uses this path before Electron ready, then uses an installation-specific persistent partition. The window can start the existing broker after Electron readiness and partition verification. The broker receives the locked state description, pinned interpreter and pinned code on separate descriptors, then verifies the Chromium singleton and an unnamed supervisor socket bound to the immediate parent. The gateway and retained profile lease remain scoped to that connection. Status checks bracket renderer startup and pin one instance. EOF executes the existing bounded shutdown and cleanup. The controlled renderer has no backend IPC. [Native window and gateway handoff](BOOTSTRAP_OWNERSHIP.md#native-window-and-gateway-handoff)

The supervisor distinguishes startup rendezvous timeout, early EOF and malformed proof. The controlled Electron broker also distinguishes a status timeout from child exit. Fixed startup milestones may reach local stderr after failure. They are excluded from the renderer, checked status and proof of ownership.

The isolated display configuration probe uses the build-pinned bootstrap, the admitted profile lease and the existing directory-relative file checks. It projects two typed Ozone settings through the current launch parser. The managed window and broker have no dependency on the inherited flag reader. The isolated chat transport provides a main-process connection pinned to the broker's admitted generation. Its IPC is attached to one exact top-level file renderer, with no connection URL, profile switch or ticket in the renderer contract. Native application wiring still needs the verified window and restricted preload. [Configuration probe](BOOTSTRAP_OWNERSHIP.md#isolated-early-launch-configuration) · [Chat IPC](INTERFACES.md#isolated-owned-chat-ipc)

The Desktop renderer entry checks for the restricted preload before starting generic gateway selection. Its owned branch mounts the existing transcript with an in-memory router. Main sends a private readiness notification after attestation and frame binding. The renderer requests the admitted profile and uses the canonical list, create, resume, submit and interrupt operations. On completion it replaces its live projection with the retained transcript from the same owner. The separate native acceptance gate still controls when Electron loads this branch. [Owned chat handoff](NEXT_SESSION.md#owned-desktop-chat-bridge)

## Native Windows and Darwin boundaries

Windows source setup publishes the protected roster, receipt and NTFS desktop lease. `elnox_windows_desktop.py` supervises the pinned installed Electron app inside a Windows job and sends the handoff only to the named pipe's verified client PID. `elnox-windows-window.ts` applies the verified desktop paths and launches the sandboxed local probe. The canonical gateway and retained SQLite authority still use Linux primitives.

Darwin shares the source transaction, exclusive rename and descriptor lease at the POSIX boundary. The Darwin adapter checks ACLs on the open objects before admission. The native Intel fixture covers installation, repeat preservation and lease contention. [Cross-platform test evidence](TEST_RESULTS.md#macos-source-installation-and-lease)

## Managed agent identity

`elnox_bootstrap.py:AGENT_ROSTER` sets the order and role metadata for Fenko, scout, echo and null. `elnox_provision.py` seeds their normal named-profile directories. The receipt requires a v2 seed that binds Fenko's directory identity. Explicit specialist selection changes the admitted profile for that invocation and preserves `home_agent`. The managed gateway inherits the verified profile through its existing lease and rendezvous. Stored sessions remain bound to profile and database identity. The independent inherited `default` layout remains available to Hermes source paths. See [agent management and migration](BOOTSTRAP_OWNERSHIP.md#installed-agent-management).
