# Plugins, catalog and managed tools

- Plugin discovery now reads shipped catalog entries. Catalog loads exclude repos under the NousResearch GitHub organization, including the former default entry `hermes-mobile-app-connector`. This affects catalog browsing, catalog-based installation and recovery or automatic default installation. Bundled plugins, vendor entries retained in the catalog, local or explicit Git installation, the plugin loader and MCP remain. Previously cached upstream removals are preserved on updates alongside the shipped removals. A live feed no longer provides updated pins, entries or recalls. [Catalog resolver](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/elnox_cli/plugin_catalog.py)
- The hosted Skills Hub aggregator was detached from the discovery router. Independent catalogs and bundled optional skills remain. The hosted index client remains in source outside the active discovery router. Browser, web, image and other proxy-backed features may require direct vendor credentials. The continuation disconnected hosted connector dispatch and kept the existing independent MCP enable and authorize path. Legacy connector UI and compatibility helpers can still be present. [Skills router](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/skills_hub_search.py) · [Gateway resolver](https://github.com/lumesky-nox/elnox-lab/blob/e7c79fc2b6e1b2df876232a30f6830adf157f067/tools/managed_tool_gateway.py)
- The intended future repository, `lumesky-nox/elnox-plugins`, is recorded for reference. Before integration, verify each plugin's compatibility, pick exact revisions, review capabilities and installation consent, and decide who owns catalog publication, recalls, and default admission. No remote location was introduced for cloning or downloading plugins.

## Excluded independent capabilities

The existing catalog filter excludes 41 shipped entries whose GitHub repository is owned by NousResearch. This removes their catalog discovery, installation and default or recovery installation. A feature already supplied by an independently installed plugin is a separate case. There was no restoration of upstream downloads or integration of a replacement repository.

The excluded Google Gemini plugin is the pinned entry in [plugin-catalog/google.yaml](https://github.com/lumesky-nox/elnox-lab/blob/ce9d6d62c382b4db636e78a97170c9e8e352b1be/plugin-catalog/google.yaml). The catalog exclusion blocks both the independently keyed Gemini provider from that plugin and the Google AI Ultra sign-in offered by the same package. The plan flow also uses a Nous-registered Desktop client configuration. Phase 3 should evaluate separately whether an independent Gemini API-key integration is available and whether a Google-approved elnox registration can support the plan flow. The independently hosted Gemini media/live catalog entries are separate plugins.

The complete excluded entry list follows. It includes directly authenticated third-party features such as Google Meet, Home Assistant, Spotify, Langfuse, Feishu, DingTalk, Meshy, ElevenLabs, GitHub Copilot and the Claude subscription SDK.

- `plugin-catalog/accent-picker.yaml`
- `plugin-catalog/advanced-delegation.yaml`
- `plugin-catalog/agent-importers.yaml`
- `plugin-catalog/blender.yaml`
- `plugin-catalog/bubblewrap.yaml`
- `plugin-catalog/byterover.yaml`
- `plugin-catalog/camofox.yaml`
- `plugin-catalog/claude-subscription-directsdk.yaml`
- `plugin-catalog/dingtalk.yaml`
- `plugin-catalog/elevenlabs-music.yaml`
- `plugin-catalog/elevenlabs-sound-effects.yaml`
- `plugin-catalog/feishu.yaml`
- `plugin-catalog/github-copilot.yaml`
- `plugin-catalog/google-meet.yaml`
- `plugin-catalog/google.yaml`
- `plugin-catalog/hermes-memory-wiki.yaml`
- `plugin-catalog/hermes-mobile-app-connector.yaml`
- `plugin-catalog/hermes-security.yaml`
- `plugin-catalog/hermes-telegram-business.yaml`
- `plugin-catalog/homeassistant.yaml`
- `plugin-catalog/inbox.yaml`
- `plugin-catalog/langfuse.yaml`
- `plugin-catalog/mcp-serve.yaml`
- `plugin-catalog/meshy.yaml`
- `plugin-catalog/nvidia-app.yaml`
- `plugin-catalog/nvidia-broadcast.yaml`
- `plugin-catalog/openshell.yaml`
- `plugin-catalog/patsnap.yaml`
- `plugin-catalog/qqbot.yaml`
- `plugin-catalog/rea.yaml`
- `plugin-catalog/retaindb.yaml`
- `plugin-catalog/singularity.yaml`
- `plugin-catalog/snyk.yaml`
- `plugin-catalog/spotify.yaml`
- `plugin-catalog/teams-pipeline.yaml`
- `plugin-catalog/touchdesigner.yaml`
- `plugin-catalog/wecom.yaml`
- `plugin-catalog/weixin.yaml`
- `plugin-catalog/workflow-record.yaml`
- `plugin-catalog/xchat.yaml`
- `plugin-catalog/yuanbao.yaml`
