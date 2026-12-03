# External catalog and skill sources

Baseline a6d60eda. Parsed each plugin-catalog/*.yaml mapping except removed.yaml (the removal list). 2,787 entries name 2,641 distinct literal repo values. 2,787 have a 40-character hexadecimal pin and 769 specify a nonempty subdir. These counts measure manifest declarations. Runtime validation and actual installation are separate.

| Nous repository | Catalog entries | Distinct SHAs | Subdirectories at the reviewed pins |
| --- | ---: | ---: | --- |
| https://github.com/NousResearch/hermes-labs-plugins | 10 | 6 | byterover, dingtalk, github-copilot, inbox, patsnap, retaindb, telegram-business, wecom, workflow-record, yuanbao |
| https://github.com/NousResearch/hermes-nvidia | 2 | 1 | nvidia-app, nvidia-broadcast |
| https://github.com/NousResearch/hermes-official-plugins | 26 | 11 | accent-picker, advanced-delegation, agent-importers, blender, bubblewrap, camofox, claude-subscription-directsdk, elevenlabs-music, elevenlabs-sound-effects, feishu, google-meet, hermes-security, homeassistant, langfuse, mcp-serve, memory-wiki, meshy, qqbot, rea, singularity, snyk, spotify, teams-pipeline, touchdesigner, weixin, xchat |

The official collection supplies tool, desktop, platform and provider adapters. The labs entries carry community tier, and the NVIDIA integrations carry verified tier. Keep the original repo, sha, subdir and tier together. hermes_cli/plugin_catalog.py:140,173–221 builds the install identifier and validates metadata. hermes_cli/plugins_cmd_catalog.py:313–341 applies compatibility and removal checks and supplies the reviewed pin. Lines 665–705 fetch a pinned preview and resolve its subdirectory. The source catalog can be refreshed or read from cache (hermes_cli/plugin_catalog.py:387–438,485–552). qqbot.yaml and weixin.yaml specify a default installation version floor of 0.24.0, above the audited baseline. A declaration alone does not establish startup traffic.

Read-only GitHub repository metadata returned public, unarchived and MIT for all three named Nous plugin repositories on 2026-12-03. Top-level metadata covers default-branch license detection. Review each license and notice at the exact pin before independent redistribution, including nested assets and SDK terms. Only one plugin catalog mapping provides a top-level license field. The optional housemate declaration illustrates why package reporting matters: it identifies downloaded wake models with separate noncommercial terms.

## Skills and provider catalogs

Read all 185 SKILL.md frontmatters under skills/ and optional-skills/ and 96 plugin.yaml mappings under plugins/. Three skill homepage fields identify NousResearch/hermes-agent; optional-skills/creative/kanban-video-orchestrator/SKILL.md credits NousResearch/kanban-video-pipeline. A credit is provenance, not a download instruction. None of the 96 plugin.yaml mappings contained a github.com or raw.githubusercontent.com URL naming NousResearch. This check excludes prose bodies, dynamic requests and user-supplied sources.

tools/skills_hub_official.py:34–48,79–136,197–255 checks the repo-shipped optional-skills tree and supports a live NousResearch/hermes-agent fallback. Keep the distinction between locally reviewed bytes and the live issuer. The central index uses a six-hour freshness interval and stale-cache fallback (tools/skills_hub_search.py:27–65). An index hit describes content; its bundle origin and trust are resolved separately (tools/skills_hub_official.py:358–388).

tools/skills_hub_github.py:204–248 defines default GitHub taps plus user-configured taps. OpenAI uses separate curated/system subdirectories. Anthropic, Hugging Face, NVIDIA, W&B, Qdrant, Pinecone, Notion and Shopify each expose skills directories; Airtable has a nested plugin path. gstack uses the root. Two science collections have flat and per-category paths. These sources support optional discovery and install. GitHubSource.fetch (289–325) resolves the revision before fetching, records it for a complete tree and leaves it empty when completeness is uncertain. Well-known domain sources validate relative paths and require SKILL.md (tools/skills_hub_sources.py:39–95).

## Ownership and remaining verification

The three external plugin repositories and vendor skills can retain their original URLs, attribution and pins. No second repository is necessary for source development. elnox-lab can carry distinct manifests and vendored optional skills if future changes require them. Publishing independent plugin code or a live catalog would require an owner-authorized destination, pin review, licensing checks, and a process for removing retired or unsafe entries. No additional repository was created.

Unverified areas include availability and licenses of individual community pins, license exceptions in pinned subtrees, live index behavior and per-OS compatibility. No plugin or skill was installed for this inspection.

## Owner checklist reconciliation at v0.23.6

The 185 skill frontmatters declare 176 MIT and nine Apache-2.0 licenses. Those declarations apply to the respective work and do not clear third-party models, media, code, or services used by a skill. Of 66 optional MCP manifests, 66 specify HTTP transport, including one local Unreal service. Globalping's source link points to its Git repository and its configured service URL points to mcp.globalping.dev. Each can be used independently of elnox repository ownership.

The plugin version predicate excludes athena, hermes-tag, microsoft365 and telesec on this release. The separate default-install threshold applies to qqbot and weixin. The local weight manifest references eight Hugging Face repositories across five models. Ten of 19 file declarations use the default main revision. Compatibility filtering, code pinning and weight redistribution rights require separate checks.

A tracked-source URL scan also surfaced the dashboard OAuth contract, example plugin repository, optional Sprites backend, Atropos learning material and the archived Holographic adapter handoff. The remote configuration fixtures pin a separate gateway-gateway commit using a repo slug in vendor/SOURCE.json. Read-only GitHub contents checks returned HTTP 404 for that commit's root LICENSE and the documented nous-account-service contract path. The responses leave access and rights unresolved. The resulting owner decisions, destinations and source paths are in [OWNER_ACTIONS.md](OWNER_ACTIONS.md).


## License and notice evidence at catalog revisions

On 2026-12-03, unauthenticated GitHub requests returned complete recursive trees for all 18 distinct repository/revision pairs named by the 38 Nous entries. All 38 selected directories existed. The check searched root and selected-subtree filenames for license, licence, copying, notice, copyright, attribution and third-party indicators. Downloaded notice and license bytes matched their Git blob IDs. Three unrelated Python test filenames also matched the search and were excluded from the notice counts.

| Repository | Revisions checked | Root license at the pin | Plugin-directory LICENSE files at selected pins |
| --- | ---: | --- | --- |
| hermes-official-plugins | 11 | All 11 contained the same 2026 Nous Research MIT text | 25 MIT, one Apache-2.0. All 26 selected directories had a LICENSE. |
| hermes-labs-plugins | 6 | All six contained the same 2026 Nous Research MIT text | Eight MIT. The byterover and retaindb directories had no separately named license or notice file in their selected subtrees. |
| hermes-nvidia | 1 | No license or notice file in the pinned tree | Both plugin.json files declare MIT. The later default-branch LICENSE returned by GitHub contains the 2026 Nous Research MIT text. |

Two findings affect a curated distribution.

- The pinned hermes-security subtree includes an Apache-2.0 LICENSE, NOTICE, an Apache-licensed fixture and a third-party notice describing modified OpenAI material and its provenance record. Its standards attribution identifies adapted OWASP Top 10:2025 and ASVS 5.0.0 JSON data as CC BY-SA 4.0. Review the selected payload with these files and keep file-specific attribution, modification and data-license notices with any redistributed material. [Pinned third-party notices](https://github.com/NousResearch/hermes-official-plugins/blob/f814c83d070944b376f16b20379867d64cef3d4b/hermes-security/THIRD_PARTY_NOTICES.md) · [Pinned standards attribution](https://github.com/NousResearch/hermes-official-plugins/blob/f814c83d070944b376f16b20379867d64cef3d4b/hermes-security/references/standards-attribution.md)
- Both NVIDIA adapters describe a separately installed Windows application. Before repackaging these exact revisions, reconcile the MIT declarations with the missing pinned license text and record the applicable notice and scope for the chosen payload. Distribution of the NVIDIA applications themselves requires separate review. [Pinned NVIDIA App manifest](https://github.com/NousResearch/hermes-nvidia/blob/de75692b479dc88b95e428a9cb25091d3fb0e327/nvidia-app/plugin.json) · [Pinned Broadcast manifest](https://github.com/NousResearch/hermes-nvidia/blob/de75692b479dc88b95e428a9cb25091d3fb0e327/nvidia-broadcast/plugin.json) · [Default-branch license](https://github.com/NousResearch/hermes-nvidia/blob/main/LICENSE)

### Revisions examined

Each link identifies the full pinned Git tree. The corresponding local catalog YAML records the subdirectory used by each entry.

- **hermes-labs-plugins** [12f341ee](https://github.com/NousResearch/hermes-labs-plugins/tree/12f341eeec7de7dda9d31f7d064cd700c779207a) · [45304387](https://github.com/NousResearch/hermes-labs-plugins/tree/45304387f577db8073f67cbe9597e661100b44bb) · [7d46f6da](https://github.com/NousResearch/hermes-labs-plugins/tree/7d46f6daf8cd37b300b79d9286a8f82a94f3e904) · [9ab596a4](https://github.com/NousResearch/hermes-labs-plugins/tree/9ab596a4bf468598147b2545653811f64414abce) · [a6c7854f](https://github.com/NousResearch/hermes-labs-plugins/tree/a6c7854f6fbd8ec8109199d5ded0c9c871c069d6) · [f9fd3a3f](https://github.com/NousResearch/hermes-labs-plugins/tree/f9fd3a3f3990369e7a8b01eccc7fd2eba9f10bc7)
- **hermes-nvidia** [de75692b](https://github.com/NousResearch/hermes-nvidia/tree/de75692b479dc88b95e428a9cb25091d3fb0e327)
- **hermes-official-plugins** [1e326ddd](https://github.com/NousResearch/hermes-official-plugins/tree/1e326ddd28ae261821d7714d106fe114999a0bba) · [38452528](https://github.com/NousResearch/hermes-official-plugins/tree/38452528e1d9dc5fa4e09c2ca66efbe9431257c1) · [5704038b](https://github.com/NousResearch/hermes-official-plugins/tree/5704038b05eb6ff476036b2eef03c02aed6a91c6) · [5797795f](https://github.com/NousResearch/hermes-official-plugins/tree/5797795f57ed95bc14d55c1c4361d390b4de33f7) · [610da681](https://github.com/NousResearch/hermes-official-plugins/tree/610da681bc9d1ce86b7ce600ace33d3e614d09c9) · [6620f7ca](https://github.com/NousResearch/hermes-official-plugins/tree/6620f7ca295d86cc622e9dc4d5817fd5a695297f) · [80025332](https://github.com/NousResearch/hermes-official-plugins/tree/80025332933bf84fb3c7b68f369d9fe59a771e98) · [abec9e82](https://github.com/NousResearch/hermes-official-plugins/tree/abec9e822a23089943dd1d476a104bf746f19f86) · [d491bd91](https://github.com/NousResearch/hermes-official-plugins/tree/d491bd91ef74d7e8791b1dda7d9600ca1a26add5) · [e7a218f2](https://github.com/NousResearch/hermes-official-plugins/tree/e7a218f26db88426ab3e7376f0e000b6e356f5e7) · [f814c83d](https://github.com/NousResearch/hermes-official-plugins/tree/f814c83d070944b376f16b20379867d64cef3d4b)

The common root MIT blob at the 17 official/labs revisions was `5700b997827973cb0eb6d84a2782bb08a5872434`. Nested MIT texts include 2025 notices and a 2026 notice naming Nous Research and contributors. Preserve the original files for each selected plugin. This filename and targeted content review leaves inline source headers, SDKs, remotely acquired assets, models, service agreements and the remaining community catalog outside its coverage. It establishes source evidence for the owner's distribution review. No plugin was installed.
