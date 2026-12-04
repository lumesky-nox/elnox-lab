# Windows Desktop showcase

The audited source is elnox-development at `1527b04536eaa252f440ee302a81bc7f6ce59211`. It contains the inherited full shell plus a separately restricted elnox launcher. The Windows elnox install currently opens the native probe. For the full shell, use a test copy of stock Hermes Desktop or the inherited developer entry in a disposable Windows environment. The instructions below were checked against source. The user's Windows installation was outside this session's access.

## Identify the app and runtime

1. Open the existing Hermes Desktop window. In **Settings → About**, record the app version, channel/build suffix if shown, and connected gateway version if shown. Record only these fields. Settings is normally available from the gear or **Ctrl+,**.
2. Compare the package's identity in a standard-user PowerShell window. These read-only commands print app metadata. A semantic app version and the MSIX package version can use different numbering.

   ```powershell
   Get-AppxPackage |
     Where-Object { $_.Name -match '(?i)^(NousResearch.*Hermes|HermesDesktop)' } |
     Select-Object Name, Version, Architecture

   Get-Process -Name Hermes, HermesDesktop -ErrorAction SilentlyContinue |
     ForEach-Object {
       if ($_.Path) { (Get-Item -LiteralPath $_.Path).VersionInfo }
     } |
     Select-Object ProductName, ProductVersion, FileVersion
   ```

3. Record whether the binary uses the classic or redesigned shell and whether About shows a canary or a commit suffix. Use the build or source commit when known. The audit pin's source package uses a packaging placeholder. A version screenshot from another build does not prove an exact match to this lab tree.

## Reveal the inherited shell safely

Use a disposable Windows user/VM for changes. During inspection of the original installation, take read-only observations and avoid capturing real conversations, project names, machine names, account labels, authorization codes or credentials.

| Goal | Supported action on the audited source |
| --- | --- |
| Show Advanced chrome | **Settings → Appearance → Window & layout → Interface mode → Advanced**. The palette also searches for **Interface mode**. Record the original choice. |
| Show sidebar, files, terminal and review | **Ctrl+B** toggles Sessions, **Ctrl+J** toggles the right sidebar/Files, **Ctrl+backtick** toggles Terminal, **Ctrl+G** toggles Review. Use the titlebar Layout control for placements and use a dummy folder/Git repository. Open Terminal only in the disposable workspace. |
| Show status and profile rail | **Ctrl+Shift+S** toggles the status bar. Find **Toggle profile rail** in the palette or layout controls. A single profile can condense the rail. Use synthetic profiles to see all squares. |
| Show tabs and browser | **Ctrl+Alt+T** toggles the active zone's tab strip where applicable. **Ctrl+Shift+L** reveals the browser address entry. Use a blank page or the repository's static `apps/desktop/preview-demo.html` on a test filesystem. |
| Show technical details | **Settings → Appearance → Chat display → Tool Call Display**. Choose Technical with synthetic tool history. Review **Hide code diffs** and **Collapse thinking by default**. The conversation needs actual matching event data for these settings to have a visible effect. |
| Show hidden pages | **Ctrl+K** opens the palette. Search for **Profiles**, **Agent Activity**, **Artifacts**, **Scheduled Jobs**, **Starmap**, **Messaging**, and **Session Import**. Command Center opens with **Ctrl+.**. Inbox appears when the gateway advertises it. Browse Capabilities tabs for Skills, Plugins, Connectors and Toolsets. |
| Show settings deep links | Open **Ctrl+,**, expand the navigation groups and use settings search. Start with Appearance, Models, Workspace, Safety, Voice, Gateways, Providers, Notifications, Sessions and About. The exact nested names and route parameters are in the [feature matrix](FEATURE_VISIBILITY_MATRIX.md#settings). |
| Show bundled plugin surfaces | Inspect **Capabilities → Plugins**. Bot Mode comes bundled and defaults on. In the disposable app, Kanban and Radio are explicit bundled opt-ins. Use synthetic board data and inspect Radio before playback. Plugin-provided settings pages appear under **Settings → Plugins** when registered. |
| Restore | Switch back to the recorded interface mode, theme and individual preferences. Restore the previous pane positions if changed. Simple-mode reveals clear on mode switch or restart. Dispose of the test environment when finished. |

Shortcuts are defaults and can be re-bound in Settings. An older or newer Windows binary may expose different controls. A missing command from the installed build belongs in the version comparison rather than in a forced configuration change.

## Disposable full-shell source walkthrough

1. Use a fresh standard-user VM or Windows test account with no shared home, saved accounts, real credentials, browser profiles, host directories or Git credential helper state. Pin the source checkout to the audit branch and verify its first parent ancestry reaches the stated baseline. Install the development prerequisites using the repo's [Desktop README](../../../apps/desktop/README.md#development) and [build guide](../../../apps/desktop/BUILDING.md). The source path uses pinned Node/pnpm and the Hermes development runtime. Finish dependency setup before disconnecting from external network access for the showcase.
2. In PowerShell from the audit checkout, allow the inherited development app only in that isolated account. Supply a separate runtime home, Electron data directory and app name. Use the printed audit paths in the same terminal. Run the launcher from the checkout root.

   ```powershell
   $auditRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("elnox-ui-audit-" + [guid]::NewGuid())
   New-Item -ItemType Directory -Path $auditRoot | Out-Null
   $env:HERMES_HOME = Join-Path $auditRoot 'agent-home'
   $env:HERMES_DESKTOP_USER_DATA_DIR = Join-Path $auditRoot 'desktop-home'
   $env:HERMES_DESKTOP_APP_NAME = "Hermes UI Audit $(Split-Path $auditRoot -Leaf)"
   $env:HERMES_DESKTOP_HERMES_ROOT = (Get-Location).Path
   New-Item -ItemType Directory -Path $env:HERMES_HOME, $env:HERMES_DESKTOP_USER_DATA_DIR | Out-Null
   pnpm --dir apps/desktop run dev
   ```

   First capture the no-provider onboarding. On a fresh test VM without required prerequisites, use the documented fake boot dev interface for an onboarding screenshot. Avoid error-repair and update instructions aimed at the stock installation. If Electron reports sandbox initialization failure, stop that native run and prepare a host that supports the sandbox.

3. For synthetic chat and model choices, run the audit-only provider in a second VM terminal.

   ```powershell
   node docs/internal/desktop-ui-audit/fixtures/showcase-provider.mjs
   ```

   It prints an ephemeral `http://127.0.0.1:PORT/v1` endpoint. In the disposable full shell open **Settings → Providers → Custom endpoints** and add the displayed loopback endpoint. Use the inert string `showcase-only` if the UI requires a value. Choose `mock-model` or `mock-alternate`. Enter **Showcase rich** for the fixed Markdown/code sample, or **Showcase slow** to see a response stream long enough to test cancellation. The provider produces text only. Closing its terminal produces a disposable unavailable-provider case. Clear fixture state by shutting down the test app and discarding the private test roots or VM.

4. For reasoning, tools, child activity, approval, billing, update and permission states, use the existing event/DOM fixtures in [UI state coverage](UI_STATE_COVERAGE.md#fixture-entry-points-and-commands). Feed synthetic inputs into their matching renderer paths; an ordinary chat response cannot safely stand in for these events. The stock `dev:mock` and some Playwright launch helpers select weaker test settings. Use their documented data and screenshots as references. Keep Electron sandboxing and normal approvals in the review host. Keep remote access, permission grants, real sign-in, service actions, updater/install actions and untrusted plugin activation out of these captures.

The source test config supports multiple models and repeatable fake boot. The new audit-only provider is intentionally bounded to text, streaming and model enumeration. It reuses the wire contract but is independent of product boot and omits scripted tool calls. Runtime launch and UI setup on Windows remain operator verification steps for this audit branch.

## Screenshot checklist

Use roughly **1,280 × 800** for normal, **1,600 × 950** for wide, and **760 × 780** for narrow windows. Capture light and dark at the same scale. For each file record app/build or commit, OS, dimensions, theme, mode and whether the data was synthetic. Include native titlebar or tray only for OS-specific references. Mask sensitive content before sharing.

| Capture | Required content |
| --- | --- |
| 01–03 shell | Simple idle, Advanced idle and Advanced with Sessions/Files/Review/Terminal open using dummy data |
| 04–06 conversation | Empty, long/rich answer, streaming/Stop and separate restored follow-up |
| 07–10 action surfaces | Collapsed and expanded reasoning/tools, queued/failed turn, clarification and approval using mocked events |
| 11–13 workbench | File selection and preview, no-Git/changed-Git, terminal tabs and preview pop-out |
| 14–16 agent surfaces | Profile rail and context menu, runtime Agent Activity, Bot Mode and a synthetic room |
| 17–19 capability surfaces | Skills, bundled plugin toggles, mock MCP and Tools/Toolsets detail |
| 20–21 jobs | Jobs empty/populated with one disabled no-delivery sample, Inbox unread/read |
| 22–24 settings | Full navigation, Appearance pages, provider/gateway and permission-unavailable screens |
| 25–28 lifecycle | First launch, setup progress, disconnected/recovery overlay, toast/modal or updater fixture |
| 29–31 window behavior | Narrow overlay focus, wide pane arrangement, keyboard/OS chrome |

The [existing captures](UI_STATE_COVERAGE.md#rendered-references) already cover the native owned Linux first reply and resume case. Record a real Windows screenshot as either **stock/inherited full shell** or **owned Windows probe** so its scope survives later design review.
