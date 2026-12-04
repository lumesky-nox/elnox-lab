# Desktop visual-state coverage

This ledger is pinned to `1527b04536eaa252f440ee302a81bc7f6ce59211`. **Native** means a captured or asserted real Electron window from hosted CI. **Passed DOM/store** identifies tested logic in the focused suite. **Existing test** points to coverage available in the repository; it was reviewed and was outside that run. **Source** identifies a state from implementation. Named variants are audit checkpoints, and a test named on a row may cover only some variants. See [matrix](FEATURE_VISIBILITY_MATRIX.md) for feature IDs and gates.

The matrix has **52 state families and 321 named variants**. Each row has a remaining capture or fixture target. The two verified Linux captures illustrate the owned Desktop's first reply and subsequent restored conversation.

## Rendered references

| Visual reference | Scope and provenance |
| --- | --- |
| [Fenko first reply](screenshots/fenko-first.png) | Actual sandboxed Linux Electron window, owned elnox runtime and scripted mock provider, 800 × 573. |
| [Fenko restored conversation](screenshots/fenko-resume.png) | Same disposable session after Electron and gateway restart with a contextual mock reply, 800 × 573. |
| [Source profile launch menu](../../../apps/desktop/pr-assets/profile-launch-menu.png) | Tracked inherited screenshot, 616 × 600. Historical visual reference for profile actions. |
| [Source session grouping](../../../apps/desktop/pr-assets/session-source-folders.png) | Tracked inherited macOS screenshot, 1,247 × 794. Historical evidence for source folders, sidebar and classic chrome. The image predates the primary elnox pin. |

The two Fenko PNGs are original captures from the [native Linux action artifact](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/artifacts/15857992265) produced at `b46839a236d2d3807393f5bf1c4b0ddc9cb573b3`. Relevant Desktop and owned runtime paths are unchanged between that implementation and the audit pin. The pinned Windows run verifies a real sandboxed probe window and does not show Fenko. Fresh local Chromium refused the sandbox helper and the namespace probe failed on a read-only UID map. The Cloud host did not supply the user's Windows desktop. Native screenshots of the inherited full-shell settings, capabilities and tool-panes remain capture targets. [Windows run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817507)

## State matrix

| ID | Area | Variants to compare | Existing evidence | Remaining capture or fixture |
| --- | --- | --- | --- | --- |
| V01 | Owned Linux startup | admission ∙ connecting ∙ ready ∙ foreign refusal ∙ second launch refused | Native window and chat fixtures | Connecting and refusal capture |
| V02 | Owned Fenko | empty ∙ first reply ∙ streaming ∙ restored ∙ contextual follow-up ∙ disconnected ∙ cancelled | Native reply/restore, passed `elnox-entry.test.tsx` covers DOM stream/history/disconnect | Empty and live cancellation capture |
| V03 | Windows owned startup | sandboxed probe ∙ contention ∙ launcher death ∙ clean reopen | Native Windows CI | Capture the probe as distinct from full shell |
| V04 | Primary workspace | initial full shell ∙ secondary window ∙ browser pop-out ∙ native HUD | Source and existing window/route tests | Native multi-window and focus return |
| V05 | Simple and Advanced | fresh Advanced ∙ fresh Simple ∙ temporary reveal ∙ restore on switch ∙ retain separate layout | Passed `interface-mode.test.ts` | Paired screenshots with same demo state |
| V06 | Sidebar, tabs and pane tree | expanded ∙ collapsed ∙ side swapped ∙ floating ∙ narrow drawers ∙ tab overflow ∙ edit | Source, tree/tab and titlebar tests | Narrow/normal/wide screenshots and keyboard interaction |
| V07 | Status and profile rail | default visible ∙ Simple hidden ∙ free-tier exception ∙ multiple-profile exception ∙ busy/unread | Passed status preferences, existing status bar tests | One- and multi-profile pairs, sign-in prompt without auth |
| V08 | Palette and Find | closed ∙ grouped results ∙ no match ∙ deep-link highlight ∙ find match ∙ find no match | Passed settings search, existing native find fixture | Focus traversal, Esc, high scale |
| V09 | Context menu | disabled item ∙ nested submenu ∙ selection ∙ Escape ∙ focus return | Source and existing context tests | Keyboard-only and macOS/Windows differences |
| V10 | Empty, restored and long conversation | first empty ∙ saved active ∙ archived ∙ large history ∙ scrolled away ∙ unread completion | Native owned restore, existing `large-session-resume.spec.ts` and `messages-below-position.spec.ts` | Full-window comparison and narrow transcript |
| V11 | Active text turn | waiting ∙ streaming ∙ complete ∙ interrupted ∙ retry ∙ stop ∙ queued ∙ paused ∙ steer ∙ regenerate | Existing `chat.spec.ts`, `queue-turn-boundary.spec.ts`, `core/interrupted-reply.spec.ts` | Scripted mock stills before and after settle, duplicate-tail check |
| V12 | Rich reply | prose ∙ formatted table ∙ code overflow ∙ math ∙ Mermaid render ∙ unsafe or invalid fence fallback ∙ copied | Existing `markdown-overflow.spec.ts`, source | Light and dark on same data; capture wide tables, Mermaid success and source fallback |
| V13 | Attachments | empty picker ∙ multiple selections ∙ pending image ∙ resolved thumbnail ∙ bad format ∙ file missing ∙ reopened image | Existing `image-attachment-resume.spec.ts`, `attachments.test.tsx` | Native picker, large attachment, error without private paths |
| V14 | Thinking | waiting ∙ live text ∙ collapsed duration ∙ expanded ∙ multiple phases ∙ historical reasoning | Passed tool view preferences; Alt 2 reasoning fixtures | Replay provider-style events with product/technical pair |
| V15 | Tool activity | pending ∙ running ∙ completed ∙ failed ∙ cancelled ∙ grouped ∙ expanded payload ∙ redacted ∙ truncated | Passed tool view store; Alt 2 tool fixtures | Capture same event history in Product and Technical |
| V16 | Changed files | plain summary ∙ inline diff ∙ code hidden ∙ Review pane ∙ no Git state | Source and Alt 2 rich fixtures | Render synthetic changes and context menu in disposable repo |
| V17 | Clarification | single choice ∙ multi-choice ∙ text ∙ Skip ∙ partial lock ∙ expired ∙ resumed | Passed prompt overlays; existing `batch-clarify.spec.ts` and Alt 2 ask fixtures | Focus/Esc, pinned request and active-session change |
| V18 | Approval and protected input | allow/deny options ∙ expired ∙ dismissed ∙ masked secret input ∙ unlock ∙ login save ∙ code request | Passed prompt overlay cases; existing vault tests and Alt 2 fixtures | Synthetic only, ensure expiry and masked content visible as designed |
| V19 | Delegation | queued ∙ running ∙ thinking ∙ nested tools ∙ completed ∙ stopped ∙ failed ∙ interrupted | Existing sidebar state E2E and Alt 2 child fixtures | Compare Agent Activity, transcript and Bot group surfaces |
| V20 | Background work | live dot ∙ completion while away ∙ unread ∙ persisted completion ∙ silent process | Existing `sidebar-states.spec.ts` and `unread-dot-restart.spec.ts` | Tie screenshots to source and parent session |
| V21 | Model and effort | loading ∙ searchable ∙ hidden model ∙ invalid selection ∙ compatible effort ∙ unavailable quota | Passed model picker; existing visibility tests | Fixture advertises two models; effort needs compatible data |
| V22 | Usage and context | no telemetry ∙ populated ∙ prompt cache ∙ limit warning ∙ compressed lineage | Source and existing `core/lineage-compaction-prompt.spec.ts` | Fixture per status readout and popover |
| V23 | Files and preview | no project ∙ loading ∙ folder tree ∙ file selected ∙ missing ∙ restricted ∙ file popped out | Source and existing preview tree/route tests | Screenshot synthetic HTML, source file, image and error |
| V24 | Terminal | closed ∙ initial ∙ multiple ∙ live output ∙ PTY failure ∙ exit ∙ revived | Existing terminal store, gateway and agent-stream tests | Read-only PTY fixtures or trusted scratch process; no agent command approval |
| V25 | Review | no repo ∙ clean ∙ unstaged change ∙ staged change ∙ diff selected ∙ failure | Source and existing review/git tests | Synthetic repo with one staged and one unstaged text diff |
| V26 | Preview browser | empty address ∙ local page ∙ back/fwd ∙ loading ∙ webview error ∙ popup ∙ annotation | Existing preview native harness and tests | Isolated local file, no external navigation |
| V27 | Profiles | loading ∙ empty ∙ several ∙ main selected ∙ named user ∙ menu ∙ create/rename validation ∙ deletion confirmation | Passed profiles DOM; tracked profile-launch image | Fenko/scout/echo/null roster preview with guarded actions |
| V28 | Bots and Group Chat | empty bot area ∙ team roster ∙ Screen unavailable ∙ mixed gateways ∙ active conversation ∙ owner failure | Existing `group-room-native.spec.ts`, `group-member-backend-failure.spec.ts`, `new-bot-config-on-disk.spec.ts` | Capture synthetic room and Screen unavailable without privileges |
| V29 | Starmap | loading ∙ empty graph ∙ graph ∙ playback ∙ share dialog ∙ error | Source and existing Starmap tests | Synthetic nodes only, no real memory graph |
| V30 | Artifacts and embeds | empty list ∙ populated list ∙ file preview ∙ version switch ∙ unavailable renderer ∙ error | Source and Alt 2 rich fixtures | File/HTML local fixture with guest hardening unchanged |
| V31 | Skills and plugins | no results ∙ catalog empty ∙ installed ∙ bundled disabled ∙ version update ∙ error ∙ settings contribution | Passed registry/loader; existing `catalog-desktop-plugin-install.spec.ts` | Capture bundled entries and synthetic catalog with consent only |
| V32 | MCP and connectors | no server ∙ local configured ∙ blocked ∙ failed probe ∙ log detail ∙ hosted signed-out ∙ account mock | Source and MCP editor/store tests | Synthetic connector states, no real OAuth or commands |
| V33 | Toolsets | empty ∙ loaded ∙ enabled ∙ disabled ∙ per-profile ∙ incompatible | Source and existing toolset tests | Capture scope selector, detail and disabled reason |
| V34 | Scheduled Jobs and Inbox | empty jobs ∙ draft schedule ∙ paused ∙ next run ∙ run success ∙ failed ∙ queued cancellation ∙ unread result | Passed cron and inbox fixtures | No-delivery test schedule, playback plus inbox badge pair |
| V35 | Messaging and webhooks | empty ∙ configured in fixture ∙ restart required ∙ refused ∙ expired account ∙ inactive listener | Source and existing webhook REST tests | Route selection/demo rows with output that stays local |
| V36 | Command Center and import | empty ∙ usage populated ∙ selected session ∙ maintenance confirmation ∙ import progress ∙ parse failure | Existing command-center tests | Fixture only, decline all mutations |
| V37 | Settings chrome | default Model ∙ Appearance subsections ∙ field search ∙ legacy deep link ∙ scoped profile ∙ hidden native page | Passed routes/subpages/settings search | Screenshot complete left nav and narrow child-page dropdown |
| V38 | Appearance settings | theme choices ∙ scale ∙ font preview ∙ material gate ∙ file toggle ∙ tool preferences ∙ pet preview | Passed extra-slot test, source settings manifest | Light/dark, standard/narrow, most relevant layout controls |
| V39 | Provider settings | unconfigured ∙ catalog loaded ∙ mock endpoint ∙ redacted key ∙ local runtime missing ∙ unsupported model/hardware | Passed picker; source providers | Mock sign-in and empty runtime states, no secrets |
| V40 | Gateway and backups | local ∙ remote disconnected ∙ paired/unpaired ∙ unsupported keychain ∙ managed update ∙ restore confirmation | Existing connection and update fixtures | Inspect screenshots without issuing destructive actions |
| V41 | Billing and account | signed-out ∙ loading ∙ free ∙ paid ∙ plans available ∙ payment error | Existing billing simulator tests | Local dev fixture, zero external requests |
| V42 | Voice and capture | permission absent ∙ denied ∙ device missing ∙ microphone active ∙ transcription error ∙ capture support | Source and existing voice/capture fixtures | Permission UI mock and OS support labels |
| V43 | Keyboard and accessibility | default bindings ∙ collision ∙ disabled ∙ keyboard focus ∙ reduced motion ∙ large font | Existing keybind/haptics tests | Keyboard-only pass and high contrast checked on Windows |
| V44 | First launch | welcome ∙ local missing ∙ known boot progress ∙ no provider ∙ skip ∙ ready | Existing `onboarding.spec.ts`, `core/onboarding-first-chat.spec.ts`, fake boot | Visual walkthrough with no-provider and planned mock paths |
| V45 | Auth and connection recovery | offline ∙ connecting ∙ auth expired ∙ retrying ∙ reconnect ∙ exhausted | Passed boot-failure overlay, existing reconnect/remote OAuth fixtures | Native full-shell capture under simulated failure |
| V46 | Update and shutdown | available ∙ preparing ∙ restart ∙ error ∙ version skew ∙ close during work ∙ clean release | Existing updater fixtures and native Linux/Windows lifecycle | Read-only screenshot and mock updater, no install action |
| V47 | Tray, native windows and OS integration | Windows chrome ∙ macOS controls ∙ Linux chrome ∙ tray ∙ global shortcut unavailable ∙ file picker | Source and native window tests | Cross-platform captures; verify feature explicitly on each OS |
| V48 | Inherited vs owned renderer | full inherited shell ∙ owned Linux Fenko ∙ owned Windows probe ∙ macOS startup gated | Passed entry DOM and native Linux/Windows runs | Labels on all screenshots to avoid conflating these entry points |
| V49 | Draft and history editing | unsent restored ∙ Undo ∙ branch draft ∙ rewind confirmation ∙ refreshed transcript | Existing session action and draft tests | Verify scope survives a session change |
| V50 | Native notice bars and window closing | no notices ∙ transient notice ∙ acceptance required ∙ work active on close ∙ close declined | Source and existing controller/close tests | Mock the notice origin and decline the tab close |
| V51 | Local preview control | console open ∙ read-only browsing ∙ profile consent ∙ vault locked ∙ plugin request denied | Existing preview pane, vault and consent tests | Use synthetic tab and fake owner only |
| V52 | Pet and presence | no pet ∙ local preview ∙ generation pending ∙ generation failure ∙ keep-awake indicator | Source and selected pet tests | Render synthetic states without external generation |

## Fixture entry points and commands

- **Owned native evidence.** The [CI fixture](../../../docs/internal/fixtures/verify_desktop_chat.py) captures only seeded text conversation and resume. Refer to [the native workflow](../../../.github/workflows/elnox-native-acceptance.yml) for sandbox-capable runner and build setup.
- **Inherited screenshot fixtures.** `apps/desktop/e2e/boot.spec.ts`, `chat.spec.ts`, `onboarding.spec.ts`, `boot-failure.spec.ts`, and `sidebar-states.spec.ts` call screenshot helpers. `e2e/visual-snapshot.ts` standardizes size and stores artifacts. Some E2E launches pass `--no-sandbox`. Use their state fixtures and assertions as references and preserve sandboxing in a new capture run.
- **Event fixtures.** [Alt 2's synthetic fixtures](https://github.com/lumesky-nox/elnox-lab/tree/0b6050b5c82e729690260901959fb89b4af83048/tests/fixtures/chat_response_surface) span several surfaces. Replay only the matching Desktop event paths in a fixture. No real tools, delegation, credentials or accounts are required to display these states.
- **Development inputs.** `preview-demo.html` is a static artifact preview input. It does not exercise the shell. Development billing simulation, fake boot and native preview/find harnesses are behavior-specific fixtures. The upstream Design System gallery does not exist in the pinned elnox tree.
