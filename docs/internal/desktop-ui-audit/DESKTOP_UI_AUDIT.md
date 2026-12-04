# elnox Desktop UI audit

The primary source is [elnox-development at 1527b04536](https://github.com/lumesky-nox/elnox-lab/tree/1527b04536eaa252f440ee302a81bc7f6ce59211/apps/desktop). It inherits [Hermes v0.23.6 at a6d60eda2](https://github.com/NousResearch/hermes-agent/tree/a6d60eda2aa6d0bf59189a79647ca8e35600a141/apps/desktop). The lab's parentless import and original baseline are recorded in [UPSTREAM.md](../UPSTREAM.md). The package source uses a version placeholder, and release packaging supplies the app version. The user's installed Windows version, build channel and connected gateway version are unverified. A public v0.26 release was not found and is outside the corrected scope. The separate [upstream comparison](UPSTREAM_DESKTOP_COMPARISON.md) is pinned to the public development branch and is outside the inventory totals.

## Executive summary

The [feature matrix](FEATURE_VISIBILITY_MATRIX.md) inventories 168 families. Of these, 32 are visible by default in their parent surface, 30 are preference-controlled, 88 need a capability, 3 involve OS permission, 6 are developer fixtures, 4 are unsupported or unconfirmed, and 5 depend on an external account. These are primary classifications. Opening Settings is distinct from configuring a provider, and some capability-gated settings render their shell before a provider is configured.

The largest practical reveal is **Settings → Appearance → Window & layout → Interface mode → Advanced**, followed by opening panes independently. Advanced preserves the saved layout. It leaves the Product tool view in place unless the user changes Chat display. The next most consequential distinction is the entry point. Installed elnox under its verified Linux receipt exposes Fenko chat. The Windows owned launcher opens a sandboxed probe. A disposable **inherited full-shell** runtime is needed to see the rest of the Desktop inventory. See the [visual state matrix](UI_STATE_COVERAGE.md) and the [Windows guide](WINDOWS_UI_SHOWCASE_GUIDE.md).

Reuse the transcript renderer, composer contracts, pane tree, explicit connection/profile routing and settings deep links. Restyle shell hierarchy, chat typography, disclosure density and the visual relationship between the profile rail, sessions and Bot Mode. Keep interactive approvals, protected input and focus recovery visible at the point of work. [Adaptation plan](ELNOX_UI_ADAPTATION_PLAN.md)

## Entry points and operating scope

| Entry | Ownership and output |
| --- | --- |
| `apps/desktop/electron/elnox-entry.ts` | Installed development launcher selects a bounded probe or the explicitly admitted Linux native chat. On unsupported paths it returns the admission outcome. This entry does not boot inherited Electron main. |
| `apps/desktop/electron/elnox-native-window.ts` and `elnox-native-chat.ts` | Verify Linux native window prerequisites, use the private backend handoff and restricted preload, and show the Fenko conversation surface. Windows uses `elnox-windows-window.ts` for its probe. |
| `apps/desktop/src/entry.ts` | With `window.elnoxChat`, imports the small owned chat root. Otherwise hydrates preferences before importing `main.tsx`. This fork limits which registered inherited UI is reachable from owned startup. |
| `apps/desktop/src/app/chat/elnox-chat-workspace.tsx` | Renders a conversation history list, selected session, restored and streaming text, connect/disconnect state, draft, Send, Stop and errors. Reuses the transcript component. Its restricted data adapter exposes a narrower protocol than the stock gateway. |
| `apps/desktop/electron/entry.ts` → `main.ts` → `preload.ts` | Inherited native app. Electron owns the window, native capabilities, known gateway lifecycle, OS services and installer/updater UI. Review its separate sandboxed development path only. |
| `apps/desktop/src/main.tsx` → `src/app/index.tsx` → `src/app/contrib/controller.tsx` | Inherited renderer. Window role, preferences, routing, overlays, panes and feature contributions compose the shell. `src/lib/host-capabilities.ts` separates native capabilities from the browser-hosted renderer. Dashboard/Ink and the browser-hosted Desktop renderer do not substantiate native Windows features. |

At the pinned lab revision, Simple and Advanced are display policies on the same pane-tree shell. The alternate Portal shell and its release toggle exist in the newer upstream comparison. A workspace, secondary window, browser pop-out, HUD and Quick Entry are distinct mount contexts, governed by window role and host support. `src/app/contrib/panes.tsx`, `wiring.tsx`, `layout-presets.ts`, and `src/components/pane-shell/tree/` own layout and rendering. File and preview panes have separate identities, so opening a file can dock a distinct preview next to the tree. Terminal instances use their own lifecycle. Hiding one is not equivalent to stopping its PTY.

The gateway is authoritative for conversation sessions, tools, model choices and configuration. Electron owns native operations. The renderer maintains view state and cached projections. A route can exist without a live data provider, and switching a route is not permission to operate on the newly selected profile. Keep connection, profile, durable session and runtime-scoped identifiers attached to actions and responses.

## Route and mounting inventory

| Family | Registered paths | Mount |
| --- | --- | --- |
| Chat | `/`, `/:sessionId` | Workspace, with new and stored-session flows |
| Full workspace pages | `/capabilities`, `/messaging`, `/artifacts`, `/inbox` | Workspace; the chat tab strip yields to the page where required |
| Shell overlays | `/session-import`, `/agents`, `/command-center`, `/cron`, `/profiles`, `/settings`, `/starmap`, `/webhooks` | Overlay, shell titlebar clusters suppressed |
| Contributions | `/kanban` when its plugin registers, plus validated contributed paths | Workspace and contribution error boundary |
| Compatibility | `/new`, `/sessions/:sessionId`, `/move-to-cloud`, unmatched fallback | Redirects; saved links are handed off or normalized |

The 13 fixed route IDs come from `src/app/routes.ts`. Dynamic chat and compatibility routes are in `src/app/contrib/surfaces.tsx`. The overlay controller and `src/app/shell/hooks/use-overlay-routing.ts` own the app-level overlays. Plugin routes must avoid reserved paths, supply a renderer and follow the registry contract. A route is distinct from its sidebar row. Built-in sidebar navigation comes from `src/app/chat/sidebar/nav-items.tsx`. The palette, title/status controls, profile rail, settings search, context menus and contribution registrations add separate discovery paths. The Inbox row is capability-gated even though the route is registered.

## Exact interface mode behavior

`src/store/interface-mode.ts` resolves a shadowed surface from a temporary reveal, then the Simple policy, then the user's own preference. Advanced has an empty policy table, so it reads the actual preferences. Fresh fallback is Advanced, and the key `hermes.desktop.interfaceMode.v1` stores Simple. Switching mode is live. The arrangement persists independently per mode through `src/lib/layout-persistence.ts`, with non-primary window handling. Temporary reveals clear on mode changes or restart, while ordinary layout and view preferences have their own stores. Record the fixture's previous mode and close the revealed pane, or switch back to the previous mode. Avoid resetting layout to restore a toggle.

| Surface | Fresh Advanced / underlying preference | Simple policy | Reveal and restore |
| --- | --- | --- | --- |
| Status bar | Shown by default, `statusbar-prefs.ts` | Hidden unless onboarding or the free-tier sign-in entry needs it | Ctrl+Shift+S, then repeat. In Simple this is temporary. |
| Profile rail | Preference true, with host and single-profile condensation | Visible when profile count > 1 or connection count > 1 unless temporarily overridden | Search the palette or use the layout editor. Restore the same control. |
| Terminal | Placement and state depend on preset/window | Resting closed | Ctrl+backtick in disposable workspace; repeat to hide. |
| Files | Default preset has a Files slot; effective open state is derived from the pane tree and its scope | Resting closed | Ctrl+J or palette Show Files; repeat or close its pane. |
| Review | Stored open preference false | Resting closed | Ctrl+G against a disposable Git project; repeat. |
| Tool details | Product view by default | Product overrides the underlying preference | Chat display → Technical in Advanced, then restore Product. An explicit reveal in Simple is temporary. |
| Inline diffs | Hide-diffs preference false | Hidden while changed-file summaries remain available | Toggle inline diff display with a synthetic diff; restore the prior preference. |
| Reasoning | Collapsed-by-default preference false | Collapsed by default, with duration/disclosure affordance | Expand a real reasoning block, or change Chat display in fixture. |
| Sidebar metadata | User-selected; defaults in `src/store/layout.ts` | Preview and updated only | Sidebar context menu; restore previous fields. |
| Advanced-tier actions | Rows and items marked `tier: 'advanced'` can show | Tier filter removes them from affected menus or chrome | Switch mode or use equivalent palette/keybind where registered. Scheduled Jobs and Artifacts remain reachable. |

Simple presets list Sidebar left and Sidebar right. Advanced lists Default, Basic, Focus, Terminal deck and Quad. Demo is unlisted and used by the controlled first-run flow. Profile count can refer to the active gateway while connection count is app-wide context. Plain disclosure of a collapsed thinking block requires actual reasoning content to display. App launch does not turn off provider or tool availability when switching modes.

## Beyond presentation preferences

| Gate | Code to verify | What changes |
| --- | --- | --- |
| Window type and host | `src/store/windows.ts`, `src/lib/host-capabilities.ts`, `electron/main.ts` | Window chrome, layout persistence, shortcuts, native file dialogs, browser popup, HUD, platform material, clipboard and webview availability. |
| Runtime boot and ownership | `electron/elnox-entry.ts`, `electron/elnox-startup.ts`, `electron/elnox-windows-window.ts` | Whether the installed path produces a probe, owned chat or refusal. Inherited menus do not become available through changing stored preferences. |
| Gateway and groups | `src/hermes.ts`, `src/app/gateway/`, `src/plugins/hermes-bots/canonical-group-capabilities.ts` | Connections, capabilities, history, prompts, turns, Bot chat, parallel room controls, negotiated group behavior and older-server fallback. |
| Session/owner | `src/store/session-request-router.ts`, `src/store/connections.ts`, `src/app/capabilities/scope-selector.tsx` | A page may be visible with a foreign/unsupported scope but cannot use the currently active gateway for writes against a different backend. |
| Provider/model/settings | `src/components/model-picker.tsx`, `src/app/shell/reasoning-menu-panel.tsx`, `src/app/settings/config-settings.tsx` | Selection, reasoning, voice and media controls vary with profile schema, model metadata and configured provider. |
| Local models | `electron/feature-flags.ts`, `src/store/local-models-flag.ts` | Source enables the GUI on Windows, Darwin and Linux x64/arm64, or an explicit `--local` for other builds; actual model execution needs eligible hardware and runtime. A comment in Settings still describes the older flag-only behavior. |
| Local/remote origin | `src/app/settings/web-access-settings.tsx`, `src/app/settings/other-subpages.ts` | Native-only Gateway subpages and Web Access on the current eligible local connection. A remote connection cannot host Web Access via this window. |
| Entitlement, channel and update | `src/app/settings/billing/use-billing-state.ts`, `electron/app-version.ts`, `electron/app-updater.ts` | Signed-out/plan states, conditional Plans entry, package/feed-specific update capabilities and recovery. |
| File, permission and native bridge | `electron/preload.ts`, `electron/fs-ipc.ts`, `src/components/prompt-overlays.tsx` | File, capture, terminal, vault, approvals and privileged menus require their origin/owner checks and matching native support. Use synthetic events for sensitive states. |
| Plugins and contributions | `src/contrib/plugins.ts`, `runtime-loader.ts`, `registry.ts`, `settings-pages.ts` | Registry areas for routes, navigation, profile-group headers, pane/preset, status, palette/keys, composer slots, settings and other registered features. Runtime contributions can appear, disappear or fail independently. |
| Development | `package.json`, `src/app/contrib/dev/`, `src/app/settings/billing/dev-fixtures.ts` | Fake boot, isolated billing scenarios, preview/find fixtures, visual tests and performance probes. Their presence is not a release feature. |

## Plugin surfaces

The bundle glob eagerly discovers `src/plugins/*/plugin.{js,ts,tsx}` and inventories contributions separately from activation. Bot Mode defaults on. Its plugin adds Screen access per profile, empty-state controls, teammate notices, group/room rendering, @ completion, slash/palette entry points and send middleware. Kanban and Radio default off. Kanban contributes a workspace route and conditional board/nav, command and status affordances. Radio contributes a player to the status bar. `hello-runtime/plugin.runtime.js` is an authoring fixture and does not match the bundle glob.

Runtime plugins load from desktop-specific folders or from the desktop half of unified packages. `runtime-loader.ts` manages watched discovery and ownership. The user can distinguish Desktop Plugins, agent plugin packages, Skills, Connectors and Toolsets in Capabilities. Settings → Plugins presents registered settings pages. The boundary that owns contributions also owns unregistration. Catalog content, MCP transport, hosted OAuth and messaging accounts are independent data/capability layers. Enabling Advanced is not an instruction to install any plugin, start MCP processes or connect an account.

## Settings inventory and persistence

`src/app/settings/constants.ts` defines nine config groups. Their child routing is in `appearance-subpages.ts`, `config-subpages.ts`, and `other-subpages.ts`. `settings-manifest.ts` defines searchable renderer-owned labels and deep-link anchors. `config-settings.tsx` resolves server-backed settings from config/default metadata. The [settings field reference](SETTINGS_REFERENCE.md) inventories the curated config keys and searchable manifest entries. The feature matrix lists the nested groups and distinctions among renderer preferences, profile settings and host-native operations. Use `tab`, `page`, and where applicable `pview`, `kview`, and `bview`. Legacy MCP settings links redirect to Capabilities → Connectors, the old Connections tab aliases Gateway, and Advanced Delegation resolves to Models → Delegation. The visible page is not proof the gateway can write a setting.

## Evidence and limits

The review follows code from bootstrap/entry into registered routes, contributions, menu commands, native host checks, preference precedence, settings groups, plugin registrations, owner/capability gates and test fixtures. Coverage is at public component and state-family level. The baseline has 5,161 tracked Desktop paths, including 3,938 under `src` and 813 under `electron`. Locale copies, shared generic primitives, catalog/server enumeration and all combinations of backend/host/account permissions were not each opened in a native window. The records identify what was asserted and what still requires a capture.

Reused Alt 2's [chat response compatibility audit](https://github.com/lumesky-nox/elnox-lab/blob/0b6050b5c82e729690260901959fb89b4af83048/docs/internal/CHAT_UI_COMPATIBILITY_REQUIREMENTS.md) and [synthetic response fixtures](https://github.com/lumesky-nox/elnox-lab/tree/0b6050b5c82e729690260901959fb89b4af83048/tests/fixtures/chat_response_surface/). Its revision and cross-surface events are separate from the primary Desktop claims. No branch merge is required to use its evidence and fixture descriptions.

The three focused Vitest UI runs passed 346 tests across 33 files on the pinned Linux worktree. They covered mode and routing, settings, plugins, owned IPC, rich transcript rendering, attachments, prompt overlays and preview boundaries. See the [test record](TEST_RESULTS.md) for the exact file lists. Warnings included existing React act and test-localStorage diagnostics. Native CI verified real Linux Fenko display and retained follow-up using a mock provider. Windows CI verified the owned sandboxed window probe. The lab's latest documentation checkpoints do not change the relevant runtime trees after those runs. [Linux window evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/job/145165851527) · [Windows probe evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817507)

## Contribution and window mount cross-check

| Registry surface | Primary mount and discriminator |
| --- | --- |
| `routes`, `sidebar.nav`, `sidebar.profileGroup.header`, `workspace.pageHeader` | Validated registration and active route or expanded profile group. `src/app/routes.ts` |
| `panes`, `layouts` | Active workspace, compatible role and layout tree. Presets can be core, user or a contribution. `src/sdk/areas.ts`, `src/components/pane-shell/tree/presets.ts` |
| `titleBar.center`, `titleBar.left`, `titleBar.right`, `statusBar.left`, `statusBar.right` | Chrome needs the active titlebar/status bar and active tier. Menu placements and items can be configured. A hidden status bar unmounts its polling surface. `src/sdk/areas.ts`, `src/app/contrib/controller.tsx` |
| `palette`, `keybinds`, `sidebarNav.prefs` | Search/action registration, binding context, sidebar preferences and active scope. `src/app/command-palette/contrib.ts`, `src/lib/keybinds/actions.ts`, `src/store/sidebar-nav.ts` |
| `chat.empty`, `sessionRow.leading`, `sessionRow.trailing` | Empty chat contribution or scoped durable session row. `src/lib/chat-empty.ts`, `src/lib/session-row-slots.ts` |
| `composer.*` | Top, bottom, underside, leading, attachment, action, middleware, micro-action, completion, model pill and composer-context menu slots. Middleware can alter submission and must retain its owner. `src/app/chat/composer/contrib.ts` |
| `transcript.directives`, `transcript.toolMedia` and rich fences | Registered renderer, matching contribution owner and scoped transcript data. The built-in Markdown registry lazily handles Mermaid, SVG and listings, with source fallback during render or if untrusted/invalid. `src/lib/{transcript-directives,tool-media-renderers}.ts`, `src/components/assistant-ui/embeds/registry.tsx` |
| `modelMenu.row`, `themes`, `appearance.extra`, `settings.plugins`, `kanban.card.badges` | Registered plugin and relevant host/view. Appearance extras mount at top-level while plugin settings resolve registered page identity. `src/app/shell/model-menu-row-decorations.tsx`, `src/themes/user-themes.ts`, `src/app/settings/appearance-contrib.tsx`, `src/contrib/{settings-pages,kanban-card-badges}.ts[x]` |

HUD and browser pop-out each mount the shared prompt and plugin preview-consent overlays. HUD includes its context menu, and the regular window adds pane layout, close-running-session confirmation and contextual notice bars. These mounts explain why a UI element can exist outside the main window without appearing as another route.
