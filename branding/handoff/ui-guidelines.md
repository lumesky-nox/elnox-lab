# Alt 2 visual specification

## Review status

The owner brief establishes the lowercase product name **elnox** and **Fenko** as the permanent assistant. Meridian, Mineral, the outlined wordmark, and every layout below are for owner review. Agents use ordinary Lucide symbols. The F in conversation mockups is a temporary text tile whose dimensions leave room for the eventual approved Fenko asset.

## Color and surfaces

[Token source](../design-system/tokens/elnox.tokens.json) · [CSS](../design-system/tokens/elnox.tokens.css) · [Palette board](../previews/palettes.png)

Choose **Mineral**. Its green-gray neutrals recede around long chat content, and its green accent can identify a primary action or focus without turning every toolbar green. **Slate** pairs well with a denser technical workspace but reads cooler across the large transcript. **Parchment** gives long-form text a warmer tone, with less visual separation between the accent and warning family.

| Role | Dark | Light |
|---|---|---|
| App | `#171A18` | `#F8F9F6` |
| Sidebar | `#131613` | `#EFF2ED` |
| Surface | `#1C201D` | `#FFFFFF` |
| Elevated | `#222722` | `#FFFFFF` |
| Hover | `#262C27` | `#E9EEE8` |
| Active | `#303831` | `#D9E3DA` |
| Selected | `#29352D` | `#E0EBE1` |
| Text | `#EEF2ED` | `#171D18` |
| Secondary | `#C0CAC1` | `#414E43` |
| Muted | `#A0ADA2` | `#526154` |
| Accent | `#B8DEC3` | `#24563D` |
| Accent hover | `#C9EAD2` | `#19452F` |
| Accent active | `#A3D1AF` | `#103522` |
| On accent | `#15261A` | `#FFFFFF` |
| Border | `#353E36` | `#CCD6CC` |
| Control border | `#6D7D6E` | `#7A8A7B` |
| Focus | `#C1EDCD` | `#206E46` |
| Error | `#FFB7AD` | `#9A2925` |
| Warning | `#F3CE88` | `#775007` |
| Success | `#ABDFB7` | `#246442` |
| Information | `#ABCDE7` | `#255E83` |

Use `app` for the canvas, `sidebar` for navigation and quiet code surfaces, `surface` for fields and composer, and `elevated` with the overlay shadow for menus and dialogs. In light mode use the tokenized hairline and shadow to communicate floating depth. Use `control-border` when a boundary is needed to recognize a field, checkbox, or switch. Use `border` for visual grouping and separators. Keep disabled controls visually quiet, with textual feedback when the reason matters.

## Type, rhythm and shape

Use Geist Variable for UI and Geist Mono for code. Apply the system stacks from the token file where font coverage or platform settings require a fallback. Prefer regular body copy and medium control labels. Use sentence case. The lowercase outlined wordmark uses Geist SemiBold with custom tracking and is an independent artwork file.

| Role | Size / line | Weight |
|---|---|---:|
| Wordmark reference | 22 / 28 | 600 |
| Page heading | 28 / 36 | 600 |
| Section heading | 18 / 26 | 600 |
| Panel heading | 15 / 22 | 600 |
| Conversation text | 15 / 25 | 400 |
| Body | 14 / 22 | 400 |
| Buttons, inputs and labels | 13 / 20 for labels, 14 / 22 for entry text | 500 labels, 400 entry |
| Metadata and status | 12 / 18 | 400 |
| Code and monospace | 13 / 21 | 400 |

Use 4 px increments. Use 4–8 px for inline grouping, 12–16 px for controls and rows, 20–24 px for panel padding, 28–32 px for sections, and 32–48 px for page gutters. Use 4 px for small details, 8 px for controls, and 12 px for larger containers. Use a 1 px hairline for structural separation and a 2 px focus ring with a 2 px offset. Reserve the single elevation token for floating surfaces.

## Components and states

Default touch or pointer targets are 36 px high, with 32 px in compact toolbars and a 24 px interactive minimum. Keep height and width stable across loading and completion.

| Component | Default | Hover, active, selected | Focus, disabled and loading |
|---|---|---|---|
| Primary button | Accent with on-accent text, radius 8 | Accent hover, then accent active | 2 px ring. Disabled fill and text. In flight keep width and show progress text or spinner with `aria-busy`. |
| Secondary / ghost | Control border on secondary. Clear surface on ghost. | Hover and active surfaces. Use selected fill plus `aria-pressed` for a persistent mode. | Same ring. Disable duplicate submissions during pending actions. |
| Destructive | Error-colored text. Use in a context menu, confirmation, or inline recovery area. | Hover and active surfaces, error text retained. | Explain the affected item and outcome in a dialog for irreversible actions. Restore focus to the trigger. |
| Text, search and select | 36 px, visible label, field boundary, 10–12 px inline padding. Input text 14 px. Search icon 16 px and accessible clear action. | Hover border or surface. Selected options use selected fill and a checkmark as appropriate. | Ring on keyboard focus. Invalid field uses error text and `aria-describedby`. Preserve entry on retry. |
| Dropdown / context menu | Elevated surface, one hairline and overlay shadow. Rows at least 32 px. | Hover/focus highlight. Persistent choices use an explicit checkmark. | Roving keyboard focus, Esc closes and restores focus. Keep disabled rows legible. |
| Tabs | Flat row, minimum 36 px. | On selection, use selected fill or a 2 px underline and text prominence. | `aria-selected`, arrow-key navigation and visible focus. Use automatic activation for locally available panels. |
| Switch / checkbox | 36 × 24 px switch and 16–18 px checkbox glyph. Expand clickable row where sensible. | On uses accent plus thumb position or a check. Use hover and active feedback on the target. | Label programmatically. Preserve focus. Announce optimistic failure and restore previous state. |
| Tooltip | 12 / 18 text, restrained overlay. | Shows near trigger after 500 ms on hover or focus. | Never hide essential instructions inside it. Esc dismisses. |
| Dialog | 12 px radius, overlay shadow, 24 px padding, clear title and concise action area. | Primary and secondary actions use their normal variants. | Trap focus, restore trigger, honor Esc when dismissible. Place error or progress inside the dialog. |
| Notification / status | Status symbol plus copy, in the UI region affected. Use toast for brief confirmation. | Recoverable errors carry one lightweight retry action. | Announce changes politely, with alerts reserved for actionable errors. Leave important failures present. |
| Progress | Determinate bar when measurable, text progress and a small spinner otherwise. | Expose the current stage and keep restart/cancel distinct if supported. | Use progressbar semantics. Reduced motion uses static status and immediate updates. |

## Desktop surfaces

- **Shell.** Begin with a 248 px sidebar, a 56 px workspace header, and a single canvas. Conversation history scrolls independently. Show compact secondary destinations in the sidebar footer. Below 900 px the reference layout collapses to a 56 px rail with an explicit expansion control. Ellipsize titles with full text available on focus or hover. Retain native window controls and drag insets. Use platform control placement, keyboard conventions, and system scaling.
- **Conversation.** Give the transcript and composer a shared 704 px content width plus gutters. Use flat message groups with a compact author row, 28 px text identifier and visible hierarchy. Give Markdown lists, links, block quotes and code recognizable structure. Keep code horizontally scrollable and its copy control discoverable. Put tool actions in expandable inline rows when the runtime supplies them. Preserve selection and scroll position while streaming. Auto-follow only when the reader is at the end, otherwise expose a jump-to-latest action.
- **Composer.** Keep the composer available below the scrolling transcript. Use Shift+Enter for a new line when Enter sends, gated on IME composition. Preserve drafts on connection loss and send failure. Show a retry path near the failure and retain explicit Stop during generation. Add an attachment affordance only where transport and attachment limits are confirmed.
- **Settings.** Use a small section list and consistent control alignment. Group flat rows with a clear label and short helper text. Reference the existing preference, route, and persistence logic. Keep provider and advanced settings discoverable within sections. Use empty, loading and saving feedback at the affected row or section.
- **Agents and workflows.** Keep Fenko as home. Use `scout` for research, `echo` for coding, and `null` for reasoning and planning, as supplied in the brief. Use shared role icons. Show workflow activity where users are working, as a short status line expandable into details. Gate specialist launch and workflow controls on the real profile/runtime capabilities.
- **Onboarding.** Use Welcome → Provider → Review. Explain what the selected provider receives before verification. Use the supported credential UI, accessible visibility toggle and provider-authoritative validation. Keep the entered value in the current form during an actionable failure. The mockup renders the provider step and its error state.

## Motion and accessibility

Use 100 ms hover, 160 ms panel, 140 ms dialog, and 180 ms determinate progress transitions with `cubic-bezier(.2,.7,.2,1)`. Panels keep their content anchored. Dialog fades can use up to 4 px of movement. Stream text in batches without opacity or position effects. Use a single polite announcement for generation start and end where practical. Respect OS reduced motion and offer immediate panel and progress updates. Never move keyboard focus when a background turn or tool starts.

Use Lucide at 16 px inline, 18 px for navigation and controls, and 24 px for empty states. Use a 1.75 stroke on the 24 px grid, centered in the target. Use secondary or muted foreground for supporting icons, primary foreground for selected navigation, on-accent for solid primary buttons, and disabled foreground for disabled controls. Name icon-only controls and keep decorative SVGs out of the accessibility tree.

Preserve keyboard traversal, focus restoration, scrollable long content, status labels alongside color, and high-contrast system mode. Keep prose at WCAG AA 4.5:1 and key control boundaries and focus at 3:1 against adjacent surfaces. Verify browser zoom at 200% and native high-DPI and screen-reader behavior before integration. See [verified color pairs](verification.md).
