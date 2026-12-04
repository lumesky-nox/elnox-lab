# Adapting the inherited Desktop UI

Use elnox-development at `1527b04536eaa252f440ee302a81bc7f6ce59211` as the starting point. The [technical audit](DESKTOP_UI_AUDIT.md) distinguishes what the owned alpha exposes today from what exists in the inherited Desktop. This plan follows the audit and does not change UI or platform behavior.

## 1. Preserve the component and runtime boundaries

Reuse the thread, Markdown and code blocks, existing empty/loading/error distinctions, composer input, model picker, permission prompts, pane tree, profile-based routing and Settings search/deep links. Keep backend replies and tool events authoritative. The UI should render the scoped action it receives and preserve disabled/unavailable states. Behaviors verified across restart, including conversation ID and transcript continuity, are acceptance criteria.

Keep the existing fallback and owner checks for device, provider, plugin, artifact, approval and session actions. The full renderer requires many more capabilities than the current owned bridge. Revisit its mounted surfaces in small, verified increments. A design changeset must not widen account/credential access, local file access or gateway authority. Windows runtime work stays independent.

## 2. Set shell and content priorities

| Area | Observation at the pin | Proposed adaptation |
| --- | --- | --- |
| Navigation | Sessions, profile rail, status bar, titlebar and palette each expose overlapping navigation. Simple reduces the visible load but still supports explicit reveals. | Make the home conversation, agent switcher and history primary. Use a consistent location for secondary pages and keep the palette as the fast path. Preserve direct links and placement preferences. |
| Density and spacing | [Classic session-source reference](../../../apps/desktop/pr-assets/session-source-folders.png) has compact chrome and several small readouts. The owned [Fenko screenshot](screenshots/fenko-first.png) leaves substantial empty space in the rail and composer area at 800 × 573. | Set deliberate panel minimums, enough width for prose, a stable composer height and stated spacing scale. Let unused panes close without changing a running task. |
| Typography | Transcript prose, token metadata, labels and code serve different reading tasks. Long tool text is frequently subordinate. | Keep a separate readable transcript scale and monospace code, use fewer competing weights, and raise contrast on essential state text. Keep large display type limited to deliberate empty or brand states. |
| Color and hierarchy | Existing tokens and theme support tie text, surface and border to application state. Decorative branding should not mask functional priority. | Use the same design tokens across titles, buttons, menus, nested surfaces and destructive states. Keep a distinct focus indicator and redundant text for success, warning and denial. |
| Tools and reasoning | Product view gives summaries, and Technical provides arguments, results and diffs when present. Thinking uses separate disclosure logic and may be missing from the model. | Maintain a compact activity timeline with accessible disclosure. Keep failures and waiting approvals prominent, and preserve payload copy/download limits and same scoped targets. |
| Settings and dialogs | Modal cards and nested pages provide focus boundaries and searchable deep links. Many pages hide native or unsupported fields. | Reuse shared primitives and semantics. Clarify active profile/connection and field ownership. Disclose dependent controls beside the prerequisite. Keep Esc and return focus behavior. |
| Workspace and responsiveness | Files, Review, Terminal and previews are independently docked panes. Narrow windows use overlay/compact behavior. | Keep user-controlled sizes with a readable default. Align the compact entry actions with the normal layout, and test keyboard reveal, resize and focus across three widths. |
| Accessibility | Keybindings, disclosure, reduced motion, theme/font scaling and ARIA affordances already exist. Native host differences need live coverage. | Test tab order, keyboard-only interaction, visible focus, screen-reader labeling, 200% UI scale, high contrast and reduced motion on real hosts. |

## 3. Map the protected roster to existing UI identities

| elnox agent | UI relationship | Guardrail |
| --- | --- | --- |
| Fenko | Home profile and default conversation context. Display descriptive role in the profile overview. | Permanent protected home. Avoid delete, rename, set-as-default or gateway reassignment actions that contradict its receipt contract. |
| scout | Explicit research profile to select from the rail or roster. | Preserve per-profile model/tools and permission gates. Selecting it does not start a session automatically. |
| echo | Explicit coding profile. Existing workspace/file/review capabilities can follow the selected profile when admitted. | Keep project, terminal and Git permissions scoped. |
| null | Explicit reasoning and planning profile. Can share the type system and distinguish through role text and ordinary profile identity. | No special access to reasoning text or delegation controls. |

The inherited Profiles list describes persistent profiles. Agent Activity describes runtime children. Bot Mode is a separately negotiated collaboration UI. Preserve these distinctions when using the word “agent.” Profile selection must not implicitly launch every agent, delegate work or transfer permissions. No separate mascot or logo is needed for each roster member.

## 4. Map identity and review readiness

Inventory product-owned title, local window and tray icons, startup/failure copy, empty-chat splash, wordmark and visuals in `apps/desktop/{assets,public,src}`, packaging identity, desktop help text, and localization. Preserve the license, attribution, service/provider identities and official Nous surfaces. The product app icon remains pending. The historical image references are evidence of existing rendering and have no implication for icon selection.

Use captured states as design review input. Prioritize (1) native Windows/Linux owned start and transcript contracts, (2) shell/theme/navigation presentation, (3) pane, tool and settings parity, and (4) gated contribution and platform details. Confirm native Windows and macOS behavior independently before calling a component available there. The independent [upstream comparison](UPSTREAM_DESKTOP_COMPARISON.md) shows later implementation options, without adding them to the current product scope.
