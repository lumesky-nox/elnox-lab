# Integration guide

## Repository context

Inspection used `elnox-development` at `bd0022c764956f1e8a2f9e489154bb75c24a144e`. No remote head identified itself as the Alt 2 custom UI branch. The two chat audit branches are named for verification and were insufficient to identify that workstream. The proposal follows the accessible renderer and should be reconciled with Alt 2’s current component API before adoption. [Inspected revision](https://github.com/lumesky-nox/elnox-lab/tree/bd0022c764956f1e8a2f9e489154bb75c24a144e)

- `apps/desktop/src/app/chat/elnox-chat-workspace.tsx` exposes Fenko, connection status, conversation list, transcript, new session, send, stop and inline error. The mockup’s messages, release checklist and tool activity illustrate design states using sample content.
- `apps/desktop/src/app/chat/elnox-chat-root.tsx` is the product-specific chat mount. `apps/desktop/src/app/settings/appearance-settings.tsx` and `apps/desktop/DESIGN.md` show the broader inherited renderer conventions. Settings, Agents and provider setup in this packet describe the proposed custom UI.
- `apps/desktop/package.json` pins Lucide React 0.577.0 in the Electron renderer. Use the same icon family and existing primitives. The sprite in this delivery supports the HTML mockups.
- `apps/desktop/electron-builder.config.cjs` selects desktop icon resources. Installer, app, DMG volume, tray, distribution and compatibility artwork have separate roles and should be reviewed deliberately.

## Apply tokens after owner selection

Define one semantic mapping in the elnox route or theme adapter. Reuse the existing renderer’s primitives wherever possible. Scope tokens to the product shell and portaled overlays owned by that shell. Let the current theme provider own theme choice and system appearance changes. The CSS exports are directly usable with `data-elnox-theme="dark"`, `"light"` or `"system"`.

| Existing role to inspect in `apps/desktop/src/styles.css` | Proposed token |
|---|---|
| `--background`, `--ui-bg-editor` | `--elnox-color-app` |
| `--dt-sidebar` or sidebar primitive background | `--elnox-color-sidebar` |
| `--dt-card`, layout field and composer fill | `--elnox-color-surface` |
| `--dt-popover`, overlay primitive fill | `--elnox-color-elevated` |
| `--foreground`, `--ui-text-primary` | `--elnox-color-text` |
| `--ui-text-secondary`, `--dt-muted-foreground` | `--elnox-color-secondary`, `--elnox-color-muted`, respectively |
| Structural `--dt-border`, control `--dt-input`, keyboard `--dt-ring` | `--elnox-color-border`, `--elnox-color-control-border`, `--elnox-color-focus` |
| Solid primary button fill and text | `--elnox-color-accent`, `--elnox-color-on-accent` |
| Menu/dialog elevation | `--elnox-shadow-overlay` |

Resolve aliases at the scope where existing primitives read them. Test context menus, dialogs and other portals against the theme wrapper. Keep user-selected appearance, font scale, keyboard shortcuts and platform controls tied to current state owners.

## Connect production artifacts after selection

1. Record the approved candidate and source hash. Review the authentic original alongside the candidates when its PNG is available. Keep the original bytes in the review source folder with provenance if the owner elects to provide it.
2. For a new candidate, regenerate its specific containers from its SVG using the commands in the [package README](../README.md). Align branding and mockup references with the approved candidate and regenerate their exports.
3. Review the packaging entry points with Alt 2 and release engineering. Use the ICO for Windows shell/installer where applicable, the ICNS for the desktop bundle path that consumes it, and the sized Linux PNGs for icon theme directories. Map package names and icon paths to the concrete product configuration in use.
4. The ICNS adds transparent canvas around the existing mark. macOS 26 Icon Composer and Microsoft Store tile art are separate deliverables if the selected packaging paths require them. Confirm appearance in Dock and Finder, Windows taskbar/Start and Explorer, and a native Linux launcher at their actual scales. Verify signing and installation using normal release workflows.
5. Verify keyboard focus, app and OS theme changes, reduced motion, window resizing, font scaling, contrast, reconnect, cancellation, and long chat history before accepting a custom renderer integration.

Keep integration on a follow-up change approved by the owner and coordinated with Alt 2.
