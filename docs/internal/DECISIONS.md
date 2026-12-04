# Decisions

## Preserve both starting points during the original import

The owner-created main commit contains README.md. The imported Hermes release has unrelated ancestry. Keep main intact, branch baseline/hermes-v0.23.6 at the exact upstream commit, and base development on the latter. This preserves both histories without a forced update. Inherited workflows deploy or build on main and match release tags. Pushing an ordinary dedicated branch avoids those triggers.

The owner later replaced the lab branches with a clean snapshot history. The import preserved the full tree and README attribution links to the original upstream history. See UPSTREAM.md.

## Product and installation ownership

Adopt a build-bound product identity and shared resolver for elnox. Bind credential writes to their supplying store and lifecycle mutations to an installed receipt plus independently verified runtime/OS state. Preserve upstream contracts and historical data. Future implementation and native acceptance must follow [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md).

## Permanent home identity and legacy role collision

Bind Fenko to the enrolled profile directory in the v2 seed and require that seed in managed source receipts. Keep the selector, display name and editable persona separate. The legacy `default` directory still owns inherited root and shared layout. Exposing it as an alternate home, retaining sticky selection, or inferring home from the currently launched agent would let a specialist replace the intended home. The v2 list publishes ordered metadata and an explicit home flag. Gateway pins and profile, request and session IDs remain string contracts.

Migrate owned v1 names offline with an inode-preserving staged transaction and a launch gate the prior bootstrap already honors. A direct rename would overwrite or confuse the two distinct uses of `echo`. Copying profiles would change the database ownership evidence. Unknown names or ownership require review of the specific prefix. Preserve per-profile settings and session history. A stock persona can update after exact comparison. Users can still edit ordinary model, tool, permission and persona configuration. See [implementation and recovery](BOOTSTRAP_OWNERSHIP.md#offline-roster-migration).

## Project only owned readiness for Desktop pre-main status

Serve the existing `/api/status` path on the restricted gateway. Project the enrolled installation, verified profile, live instance and readiness. The inherited dashboard handler probes machine-wide topology, potentially creates an installation ID and reads account/configuration state; using it would exceed the verified startup scope. Reuse the existing native HTTP issuer and redemption gate, with a fresh grant per private GET. Keep the main-process broker and account storage decisions separate. See [the startup trace](BOOTSTRAP_OWNERSHIP.md#desktop-main-adoption-boundary).

## Diagnose native startup within the existing deadlines

Report the last fixed gateway startup phase and distinguish a rendezvous timeout, early EOF and Electron broker timeout. Treat diagnostics as local evidence only. The gateway still requires the same startup marker, private peer and generation proof. Leave the inherited configuration reader and main gated until the integrated native run verifies clean restart and safe crash refusal. [Repeat acceptance](BLOCKERS.md#native-desktop-repeat-acceptance)

## Isolate the early display configuration read

Use the installed bootstrap's profile lease and checked file reader for `desktop.electron_flags`. The pre-ready diagnostic returns an Ozone platform and hint limited to x11 and wayland. Apply either setting only in a future verified owned launch. The existing renderer can reach a private alpha after the owned main-process connection and narrow transcript reads are available. [Alpha acceptance](NEXT_SESSION.md#private-desktop-alpha)

## Keep desktop chat tickets in the owning process

The isolated client uses a one-use grant from the parent-checked broker. The main process checks the canonical authority on its own direct socket and forwards only admitted text operations and canonical events to the scoped renderer interface. The previous URL-based renderer connection won't be used to hand over an ownership grant. Native renderer activation, product identity selection and external credentials retain separate acceptance requirements. [IPC contract](INTERFACES.md#isolated-owned-chat-ipc)

## Use Windows process custody and a client-checked pipe for Electron

Keep the verified desktop lease in the source supervisor. Attach the supervisor to an unnamed kill-on-close job before creating Electron, so a race before assignment cannot leave a running window with an unowned lease. Electron's GUID-scoped named pipe accepts only the installation SID. The supervisor authenticates the pipe client against the live child before sending the handoff. The installed app reads and verifies it before selecting the owned partition. Inherited standard input proved unavailable as a pipe in Electron GUI mode. Retain the canonical gateway grants above a future duplex control channel with its own mutual process checks. [Native results](TEST_RESULTS.md#windows-native-window-handoff)
