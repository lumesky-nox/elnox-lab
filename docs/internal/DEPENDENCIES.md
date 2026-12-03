# Dependency inventory

Release tree includes uv.lock, pm/uv.lock, pnpm-lock.yaml and package-lock.json under website, scripts/whatsapp-bridge and plugins/platforms/photon/sidecar. flake.lock also exists. Further dependency classification, endpoint inspection and runtime verification are pending.

## Baseline manifests and acquisition boundaries

At v0.23.6 the Python project declares 47 base requirements and 56 optional groups. The root uv.lock records 338 package records including platform-conditioned alternatives. These counts describe resolution scope. The installed subset depends on the selected extras and platform. pyproject.toml declares optional provider, transport, speech, computer-use and platform SDKs separately. The uv lock pins git sources for NousResearch/misaki and giampaolo/psutil. Preserve those revision pins and upstream ownership. A separate copy of either repository has no demonstrated requirement.

The JavaScript workspace uses the root pnpm lock and its dependency-build allowlist. Website, WhatsApp bridge and Photon sidecar have separate npm locks. Dockerfile:8,47 pins Debian by digest; its later stages separately build Python, frontend and webapp payloads. flake.lock records the Nix input graph. CI and deployment workflows have their own action revisions. Neither a lock entry nor a catalog listing proves that the corresponding code runs at startup.

### Managed toolchain sources

Extracted from pm/lock.json across all listed platform artifacts. Hostnames below are download destinations, not runtime telemetry. The installer also uses the configured digest-keyed mirror in pm/artifact-mirror.json and setup-hermes.sh:59–63. Keep checksum validation independent of product identity.

| Package | Pinned version | Download hosts |
|---|---|---|
| bws | 2.0.0 | github.com |
| chromium | 1254+158.0.8127.88 | cdn.playwright.dev |
| cua-driver | 0.52.0 | github.com |
| dmgbuild | 1.2.5+75c8a6c | github.com |
| ffmpeg | 9.0.1 | ffmpeg.martin-riedl.de, github.com, packages.termux.dev |
| gh | 2.97.0 | github.com |
| git | 2.56.1+1 | github.com |
| iron-proxy | 0.39.0 | github.com, raw.githubusercontent.com |
| just | 1.59.0 | github.com |
| llamacpp-cpu | 12144 | archive.ubuntu.com, download.visualstudio.microsoft.com, github.com, ports.ubuntu.com |
| llamacpp-cuda | 12144 | archive.ubuntu.com, download.visualstudio.microsoft.com, github.com, ports.ubuntu.com |
| llamacpp-hip | 12144 | archive.ubuntu.com, download.visualstudio.microsoft.com, github.com |
| llamacpp-metal | 12144 | github.com |
| llamacpp-vulkan | 12144 | archive.ubuntu.com, download.visualstudio.microsoft.com, github.com, ports.ubuntu.com |
| node | 26.12.1 | nodejs.org, packages.termux.dev, unofficial-builds.nodejs.org |
| npm | 12.2.2 | registry.npmjs.org |
| pnpm | 12.15.0 | registry.npmjs.org |
| python | 3.14.9+20261021 | github.com, packages.termux.dev |
| ripgrep | 15.2.0 | github.com |
| termux-docker | sha256:c14ffb703abf44f2d3bf7fdffdcc50df7d1454d09c705be190e0342a0b47f303 | termux |
| uv | 0.13.5 | github.com, packages.termux.dev |
| whispercpp-cpu | b5130 | download.visualstudio.microsoft.com, github.com |

### Optional catalogs, third-party rights and owner actions

- skills.sh, ClawHub, LobeHub and browse.sh are external discovery services. The corresponding clients construct repository, sitemap, detail and API URLs from selected entries (tools/skills_hub_skillssh.py:24–29,270; tools/skills_hub_clawhub.py:66; tools/skills_hub_sources.py:279,332,361). Preserve external source identity. User-entered URLs and plugin manifests expand the endpoint set at runtime.
- plugin-catalog YAML entries name third-party repositories and revisions. Treat a catalog pointer separately from bundled source or license permission to redistribute a plugin's optional assets. For example, housemate.yaml explicitly identifies non-commercial wake-word weights downloaded by that external plugin. Review each selected component before any curated distribution.
- Root LICENSE is MIT, copyright Nous Research. plugins/security-guidance/NOTICE identifies Apache-2.0 material from Anthropic. Preserve nested notices, skill attribution and credits; do not relicense those assets through root package branding.
- Retain the official upstream source URL as provenance. For branded self-help and versioned catalog material, elnox-lab already has the relevant source and can hold independently maintained copies, subject to the embedded notices. There is no demonstrated need for another GitHub repository. When the lab becomes private, public installations cannot depend on unauthenticated access to it.
- Native update distribution is a distinct requirement. The desktop workflow expects owner-controlled artifact storage, a public delivery URL, and release credentials (.github/workflows/desktop-bundled-release.yml:316–319,349–353). When releases are authorized the owner must select hosting, arrange platform signing identities and grant the release job scoped access. Do not point independent product updates at original upstream binaries. Local source builds do not require publication.

Coverage includes the named manifests, selected acquisition clients and deployment wiring. Effective service usage for every third-party plugin and every platform-specific installer has not been measured.

[External catalog inventory](EXTERNAL_SOURCES.md) includes counts and revision/subdirectory contracts for the supplied plugin and skill manifests, the three distinct Nous plugin repositories used there, and limits of top-level license metadata. [Distribution audit](DISTRIBUTION.md) identifies publisher- and OS-specific requirements.

A release-tree parse of the 48 workflow YAML files and 12 local action manifests found 192 local `uses` declarations (36 distinct strings) and 266 external declarations (27 distinct strings), all of the latter using 40-character hexadecimal refs. This covers YAML action references only. Shell downloads, images and called actions' own dependencies need separate provenance. The release tree contains 18 tracked files with basename LICENSE, LICENSE.txt or NOTICE. The auteur and ip-as-logo optional skills retain their source repository, snapshot, holder and MIT text. PortableGit staging explicitly preserves license-named files within its narrowly trimmed subdirectories (`scripts/bundles/native.py:trim_portable_git`). Two simulated target layouts passed the focused fixture in BASELINE_EXECUTION.md. Final distributable contents still require artifact-level notice review.
