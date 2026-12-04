# Rebrand status

The CLI, TUI, desktop, web and default persona branding slices are implemented. A receipt-checked Linux fixture exposes the first independent elnox commands. The runtime handoff, native identity and distribution still follow the ownership and verification requirements below. Preserve attribution, independent installation paths, plugin contracts and Nous integration identifiers.

### Audit-driven sequencing

Keep registered tool names, plugin entry-point groups, provider/model IDs and service endpoints stable while exercising renderer copy and help text through each client. Track separate changes for CLI parsing, prompts (snapshot and token surface), and version status. Resolve source update channels against fixture remotes before connecting any installer. Preserve release provenance and nested notices. Product roots, service identity, credential and data ownership, and subprocess selectors must follow COINSTALL_ARCHITECTURE.md. Use the isolated baseline in TEST_RESULTS.md for revision-to-revision comparisons.

### Concrete edit surfaces to review

| Surface | Edit candidates and necessary checks |
|---|---|
| Desktop | apps/desktop/product-identity.cjs feeds build-time identity. electron/product-identity.ts:34–46 selects userData before the singleton lock. electron/main.ts:753–773,1776–1794 contains lock, display name and Windows app identity. Review display copy independently; apply the selected ownership contract before allocating identifiers. |
| Web and TUI | web/index.html:10 sets the browser title. web/src/i18n and apps/desktop/src/i18n contain localized product copy. ui-tui/src/entry.tsx uses both display logs and a private @hermes/ink import. Keep the workspace dependency resolution and test translations for more than English. |
| Agent identity | SOUL.md, agent/prompt_builder.py fallback and agent/system_prompt.py's help-skill predicate all participate in identity selection. Distinguish installed defaults from custom profile content. Retain the audited prompt-cache behavior and run the prompt-surface snapshot check after changes. |
| Packaging | pyproject.toml:606–609 declares three commands. The project name also occurs in extra-to-extra dependencies. A distribution rename must preserve lock resolution and avoid installing an executable over an existing Hermes command. |
| Native releases | See DISTRIBUTION.md for the Rust bootstrap, GUI packaging, storage and signing. Hold installer registration and live updates until coexistence and owner-controlled feed requirements are met. |

## Release-tree inventory and migration order

At the upstream release, `git ls-files -z` lists 28,401 paths. A case-insensitive scan for `hermes|nousresearch|nous-research` matched 4,252 path names and 17,186 text files (`git grep -I -i -l -z -E 'hermes|nousresearch|nous-research' HEAD --`). Their union contains 17,529 distinct paths, including tests (6,678), apps (3,065) and plugin-catalog (2,751). Count each file once. These are search candidates. The scan misses binary contents, computed names and marks such as the separate word “Nous”. A mechanical replacement would alter third-party catalog metadata, tests that pin external contracts and provenance.

| Coupled surfaces | What must agree before a migration |
| --- | --- |
| OS protocol and its producers | `apps/shared/src/catalog-install.ts` generates skill and plugin install URLs with a literal scheme. `apps/desktop/electron/deep-link-protocol.ts` extracts accepted schemes and registers the OS handler during launch. Test link generation, argv dispatch and the receiving confirmation UI together. Keep registration disabled during developer tests via the existing skip flag. |
| Desktop variants and channels | `apps/desktop/product-identity.cjs` maps stable, light, bundled, Store, canary, commit and stamped channel builds. Store intentionally shares the bundled runtime identity while its MSIX identity differs. Stable identity can leave Electron userData at its default. Exercise the complete variant matrix including staged channel requests, singleton ownership, launcher name and feed. Independent publisher and account identities require owner selection. |
| Linux launchers | `hermes_cli/linux_desktop_entry.py` defines the app ID and a legacy desktop entry, selects an executable from multiple installations, and installs icons and aliases. A visible name change leaves shell launcher, desktop ID, icon theme, existing pins and checkout selection to reconcile. |
| Removal and repair | `hermes_cli/uninstall.py` inspects shell PATH lines, wrapper contents, service names, Windows PATH markers and XDG locations. Its macOS desktop-leftovers sweep includes names containing “hermes” under five Library subdirectories. Validate selection against two synthetic install manifests before authorizing either uninstaller. Include interrupted upgrades and rollback in the same matrix. |
| External callers and artifacts | The `hermes-acp` executable and the identically spelled default toolset in `acp_adapter/session.py` serve different callers. Inventory editor configs, `hermes_cli/version_info.py:hermes_user_agent`, container paths and supervisor config in Dockerfile, environment names, generated gateway contracts, localized READMEs, website translations, discovery manifests and nested notices. Preserve historical IDs in stored sessions and upstream credits. |

Begin with independently reviewable display text and localized assets after baseline approval. Compare prompt snapshots, session resume, CLI/ACP discovery and catalog-generated links. Use the selected High design for product roots, startup, updates and cleanup. Use disposable side-by-side installations to check both launch orders and survivor behavior after removal before assigning OS-wide identities. Release signing and external endpoints require separately authorized owner infrastructure.

### Icon and translation inputs

The desktop, bootstrap installer, web favicon and documentation site share generated artwork. scripts/generate_icons.py:9–30 identifies separate black/white foreground vectors and platform backgrounds. Its output table at lines 56–90 includes native ICNS/ICO, MSIX scale variants and web assets. Despite the introductory comment in scripts/generate-icons.mjs, git ls-tree at the release confirms the desktop ICNS, bootstrap ICO, web favicon and master SVG are tracked. Change the canonical art and inspect the generated diff per consumer. Distinguish product art from Nous provider/service marks.

Desktop and TUI locale-key inventories serve plugin language packs. apps/desktop/scripts/i18n-keys.mjs loads the English TypeScript catalog with its aliases and flattens the keys; ui-tui/scripts/i18n-keys.ts derives its list from bundled English. Text-only changes should preserve lookup keys and placeholder arity in translated catalogs. Check generated key lists and rendered copy independently.

### First display-only slice

The dashboard tab title and the mobile header and desktop sidebar wordmarks now use elnox. Both visible wordmarks use the existing app.brand translation key. The 17 bundled locales supply the same lowercase product name. This slice is limited to dashboard display copy. The gateway controls, update labels, API fields, plugin keys and desktop package identities retain their existing contracts.

## Implemented major rebrand

| Surface | Implemented | Remaining |
| --- | --- | --- |
| CLI and ACP | Human version, banner, help and built-in skin copy. Receipt-checked Linux fixture executables expose inspection, one-shot text chat and limited text ACP sessions. Desktop reads either human version banner. | Canonical gateway attachment, persistent sessions, independent installed metadata and launchers. |
| TUI | Stock diamond artwork, wordmark, loading and connection copy, help and menus under the existing keys in 17 locales. Skin overrides stay authoritative. The Linux fixture starts the existing Ink bundle against a checked scratch runtime. | Production launch through the owning gateway and full supported capability sets. |
| Desktop and web | Window, menu, About, boot, settings, notifications and onboarding display names across nine desktop locales. Dashboard share copy in 17. Desktop channel labels can still come from the build configuration. | Production desktop startup and independent native identifiers, feeds, icons and installer verification. |
| Home persona | MORPHY in fresh stock profiles and home prompt fallback. Profile-local SOUL files and cached/restored prompts retain their authority. Unconfigured delegated assistants use neutral identity. Saved onboarding greetings remain recognized on resume. Five specialist distributions install locally on explicit opt-in. | Separately verify delegation and each profile's permitted tools before enabling an automatic workflow. |
| Documentation | Product README, original release attribution and disposable setup instructions. | Update install commands and product docs when the associated launch paths ship. |

See TEST_RESULTS.md for the scope of each check. The inherited provider IDs, plugin IDs, credentials, data schemas, service registrations and OS package identity are compatibility contracts.

### Optional specialist profiles

SCOUT synthesizes supplied sources, VECTOR plans the work, FORGE drafts changes, AXIOM reviews evidence and ECHO edits communications. Their local distributions use `hermes_cli/profile_distribution.py` and ship with empty toolsets. Names and model settings belong to their respective profiles. The focused install checks cover the explicit opt-in, cancellation, existing-name refusal, the default profile's state and model-setting preservation. A future delegation lane should use explicit grants and mock-provider tests for context limits, denied tools and session restoration. See the [starter profile guide](../../starter-profiles/README.md).
