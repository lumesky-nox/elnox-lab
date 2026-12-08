# Hermes Agent v1.0.0 dependency audit

Audited **only `main`** of `lumesky-nox/elnox-lab` at commit `b1ce75c4ff938ea3667f351e22728c381bcb5367` and tree `92b4218df357eb66aac9c2b5184ef212bf77b39c`. The tree is the official Hermes Agent v1.0.0 source snapshot. All changes on the audit branch are documentation or inventories in this folder.

## Answers in brief

- A usable model endpoint is required for chat. The source supports pre-provisioned local inference and separately configured non-Nous providers. The first-run guest, Portal-backed inference, managed tools, or other hosted feature can still depend on Nous when selected.
- Two variants of the stable prompt direct the model to official documentation. The skill-aware variant can load the bundled `hermes-agent` help skill, which asks the model to fetch the public `llms.txt` index for general capability questions. Local references also exist. An individual conversation's request history was not observed. [Self-documentation trace](nous/self-knowledge-and-docs.md)
- The greatest release coupling sits in bootstrap origins, channel metadata, digest-pinned artifacts, publisher infrastructure and native signing. Moving a clone remote alone does not replace these surfaces. [Updates and downloads](infrastructure/updates-and-downloads.md)
- The report ranks ten separation decisions and describes which services can be omitted, replaced, or left optional. [Priorities](findings/independence-assessment.md) · [Required versus optional](findings/required-vs-optional.md)

## Inventory

[CSV](inventory.csv) and [JSON](inventory.json) contain the same **32,156 rows**. Each row captures its category, role, source, loading path, consumers, network and account conditions, evidence, confidence and coupling notes. The inventory has **23 reviewed Nous-related service groups**, and **854 Nous-related rows** when references and overlaps are included. There are **52 core-required rows** and **956 feature-required or optional rows**.

A row represents an observation at a defined scope. Package resolutions, target-specific downloads, option groups, source registrations and URL literals use different units. The counts are not a count of simultaneous runtime requirements. Excluding **24,128** network-literal observations leaves **8,028** declarations, relationships, registration evidence and reviewed service records. A single URL or package can occur in different categories for legitimate reasons.

| Category | Rows |
|---|---:|
| AI providers | 36 |
| Build/distribution | 256 |
| Executable references | 84 |
| External tools | 11 |
| Import candidates | 229 |
| Internal relationships | 5 |
| JavaScript direct | 295 |
| JavaScript locked | 2,905 |
| MCP integrations | 3 |
| Managed artifacts | 164 |
| Native packages | 22 |
| Network literals | 24,128 |
| Nous services | 23 |
| OS package selections | 64 |
| Platform | 24 |
| Plugin catalog | 2,971 |
| Provider overlays | 40 |
| Python direct | 184 |
| Python locked | 343 |
| Shipped plugins | 95 |
| Skills | 185 |
| Tool modules | 38 |
| Tool registrations | 51 |

| Classification | Rows |
|---|---:|
| Build/distribution only | 5,788 |
| Catalog only | 10,704 |
| Core required | 52 |
| Development only | 2,321 |
| Feature required | 725 |
| Historical/reference only | 6,878 |
| Internal | 152 |
| Optional | 231 |
| Unverified | 5,305 |

## Reports

| Area | Reports |
|---|---|
| Nous | [Portal and auth](nous/portal-and-auth.md), [cloud and services](nous/cloud-and-services.md), [self-knowledge and docs](nous/self-knowledge-and-docs.md), [external endpoints](nous/external-endpoints.md) |
| Packages | [Python](packages/python.md), [JavaScript](packages/javascript.md), [native and platform](packages/native-and-platform.md) |
| Plugins and skills | [Bundled](plugins/bundled.md), [optional](plugins/optional.md), [catalog](plugins/catalog.md) |
| Tools | [Built-in](tools/built-in.md), [external](tools/external.md), [MCP](tools/mcp-integrations.md) |
| Providers | [AI providers](providers/ai-providers.md) |
| Infrastructure | [Network services](infrastructure/network-services.md), [updates and downloads](infrastructure/updates-and-downloads.md), [build and distribution](infrastructure/build-and-distribution.md) |
| Findings | [Mode requirements](findings/required-vs-optional.md), [independence assessment](findings/independence-assessment.md), [future decisions](findings/future-recommendations.md) |

## Evidence and limitations

Static inspection covered tracked manifests, package locks, native and CI definitions, source registries, local/catalog manifests, call sites and literals. Package and lock source locations identify declarations. Curated service records tie important endpoints to actual caller functions. Rows labeled **Unverified** include candidate URL, import and lock evidence where the observed artifact alone cannot establish runtime necessity. Inventory literals omit URL credentials, query values and fragments. For repeated URLs, the row includes the occurrence count and up to ten evidence locations. Opaque binaries, active installations, arbitrary model-chosen targets, installed user plugins, remotely discovered services and actual network behavior cannot be enumerated from the checkout. The four manifest-level anchors listed in the JSON point at the entire referenced catalog manifest.

No application, tests, builds, or installers ran. No application dependencies were installed. The audit did not query service endpoints to check their current health or credentials.
