# Settings field reference

This index is extracted from the pinned renderer’s curated settings constants and searchable settings manifest. It inventories field identifiers, not default values or provider accounts. Runtime-owned fields can be missing, conditional or read-only according to backend metadata, host and profile. Use the [settings matrix](FEATURE_VISIBILITY_MATRIX.md#settings) for navigation and safe activation.

## Config settings from `constants.ts`

The route prefix is `/settings?tab=config:` followed by the ID shown below. Subpage matching uses field names and prefixes defined in `config-subpages.ts`. Built-in special components such as the primary model picker and terminal backend panel mount beside these keys in `config-settings.tsx`.

### Model · `model`

- `model_context_length`
- `fallback_providers`
- `delegation.model`
- `delegation.provider`
- `delegation.max_iterations`
- `delegation.max_concurrent_children`
- `delegation.child_timeout_seconds`
- `delegation.reasoning_effort`

### Chat · `chat`

- `display.personality`
- `timezone`
- `display.show_reasoning`
- `agent.image_input_mode`

### Appearance · `appearance`

Appearance has its own renderer-owned controls.

### Workspace · `workspace`

- `terminal.cwd`
- `desktop.repo_scan_enabled`
- `desktop.repo_scan_roots`
- `desktop.repo_scan_exclude_paths`
- `code_execution.mode`
- `terminal.persistent_shell`
- `terminal.env_passthrough`
- `file_read_max_chars`

### Safety · `safety`

- `approvals.mode`
- `approvals.timeout`
- `approvals.mcp_reload_confirm`
- `command_allowlist`
- `security.redact_secrets`
- `security.allow_private_urls`
- `checkpoints.enabled`

### Browser · `browser`

- `browser.use_real_profile`
- `browser.allow_private_urls`
- `browser.auto_local_for_private_urls`

### Memory & Context · `memory`

- `memory.memory_enabled`
- `memory.user_profile_enabled`
- `memory.memory_char_limit`
- `memory.user_char_limit`
- `memory.provider`
- `context.engine`
- `compression.enabled`
- `compression.threshold`
- `compression.codex_gpt55_autoraise`
- `compression.target_ratio`
- `compression.protect_last_n`
- `auxiliary.compression.timeout`

### Voice · `voice`

- `voice.voice_chat_mode`
- `voice.gpt_live.voice`
- `voice.gpt_live.instructions`
- `tts.provider`
- `stt.enabled`
- `stt.echo_transcripts`
- `stt.provider`
- `stt.streaming`
- `voice.auto_tts`
- `tts.edge.voice`
- `tts.openai.model`
- `tts.openai.voice`
- `tts.elevenlabs.voice_id`
- `tts.elevenlabs.model_id`
- `tts.xai.voice_id`
- `tts.xai.language`
- `tts.xai.speed`
- `tts.xai.auto_speech_tags`
- `tts.xai.optimize_streaming_latency`
- `tts.xai.sample_rate`
- `tts.xai.bit_rate`
- `tts.minimax.model`
- `tts.minimax.voice_id`
- `tts.mistral.model`
- `tts.mistral.voice_id`
- `tts.gemini.model`
- `tts.gemini.voice`
- `tts.neutts.model`
- `tts.neutts.device`
- `tts.kittentts.model`
- `tts.kittentts.voice`
- `tts.piper.voice`
- `tts.deepinfra.model`
- `tts.deepinfra.voice`
- `stt.local.model`
- `stt.local.language`
- `stt.openai.model`
- `stt.openai.streaming_model`
- `stt.groq.model`
- `stt.mistral.model`
- `stt.xai.model`
- `stt.deepinfra.model`
- `stt.elevenlabs.model_id`
- `stt.elevenlabs.language_code`
- `stt.elevenlabs.tag_audio_events`
- `stt.elevenlabs.diarize`
- `voice.max_recording_seconds`
- `voice.client_direct`

### Advanced · `advanced`

- `toolsets`
- `terminal.backend`
- `terminal.timeout`
- `terminal.docker_image`
- `terminal.singularity_image`
- `terminal.modal_image`
- `terminal.daytona_image`
- `tool_output.max_bytes`
- `tool_output.max_lines`
- `tool_output.max_line_length`
- `checkpoints.max_snapshots`
- `agent.max_turns`
- `agent.api_max_retries`
- `agent.service_tier`
- `agent.tool_use_enforcement`
- `updates.non_interactive_local_changes`

## Searchable renderer-owned controls

The manifest is a discovery and deep-link layer. Individual controls can have render-time restrictions, and some Settings bodies and plugin pages are assembled independently of it. Open these pages through Settings search instead of changing raw persistence keys.

- **appearance** · `language`, `introSplash`, `modelPricing`, `resumeLastSession`, `tips`, `tours`, `theme`, `uiScale`, `chatTextScale`, `chatFont`, `terminalFont`, `interfaceMode`, `sessionDensity`, `tabStrip`, `appActions`, `minimizeToTray`, `translucency`, `backdrop`, `fileBrowser`, `composerPopout`, `userBubble`, `textDirection`, `hideThreadTimeline`, `reactions`, `vibeHearts`, `toolView`, `hideCodeDiffs`, `reasoningCollapsed`, `embeds`, `pet`
- **chat** · `attachmentSize`
- **advanced** · `keepAwake`, `disableF12`, `quickEntry`, `quickEntryShortcut`
- **keybinds** · `hudModifier`, `screenshot`
- **notifications** · `enableAll`, `browserPermission`, `phonePresence`, `muteSounds`, `completionSound`
- **sessions** · `autoArchive`
- **gateway** · `connectionMode`, `keychainEncryption`, `diagnostics`
- **about** · `updates`

Notification kinds are additionally generated from `NATIVE_NOTIFICATION_KINDS`. The Settings data contract is scoped to the owning profile or gateway. Onboarding and platform-specific screens use their own gates.

## Renderer control conditions

- Window material/translucency checks supported platform and native host. Minimize to tray requires a native bridge function.
- HUD gesture, capture and Quick Entry depend on the documented native capability bridges. Screenshot permission recovery may require a restart. Windows does not use the macOS screen-permission prompt.
- Browser notification permission is for the browser-hosted renderer. Native desktop notification behavior depends on OS policy and app settings.
- Gateway Connection, Devices and Managed Updates are native-host groups. The credential encryption control additionally hides if OS storage support is unavailable. Cloud serving hides the local updates affordance where required.
- Provider-specific STT/TTS rows follow the selected backend. Cloud billing plans and subscription actions require the corresponding billing state. Known local-model platforms can expose a tile before any runtime or models are installed.
- Profile and gateway choices stay scoped. Settings links can bring the user to settings for a given owner or a typed field, and a changed connection cannot silently retarget a write.

Static index size: 106 curated config keys, 47 explicitly named renderer manifest entries, plus generated notification entries.
