# JavaScript and TypeScript packages

The pnpm workspace provides the Electron desktop, shared frontend and RPC packages, Ink TUI and Webapp. Website, WhatsApp bridge, and Photon sidecar have their own package manifests and package-lock snapshots where tracked. Workspace links are first-party package relationships. Test fixtures and canary manifests are development inputs. [Workspace](../../pnpm-workspace.yaml) · [Root packages](../../package.json) · [pnpm resolutions](../../pnpm-lock.yaml)

| Surface | Dependency boundary |
|---|---|
| Desktop | Electron at packaging/launch, React/renderer libraries, state stores, editor and terminal components, native PTY. Workspace package `@hermes/shared` carries shared contracts. Electron and source build tooling serve distinct roles. [Desktop manifest](../../apps/desktop/package.json) · [Native staging](../../apps/desktop/scripts/stage-native-deps.mjs) |
| Webapp | Browser React/Vite frontend and a gateway/dashboard API. Vite and its dev tooling support builds. Running the built frontend does not require Electron. [Web manifest](../../web/package.json) · [Web surface guide](../../web/AGENTS.md) |
| Terminal UI | Ink workspace package and a Node process talking to the Python TUI gateway. Classic Python CLI and Ink select different frontends. [TUI manifest](../../ui-tui/package.json) · [Ink package](../../ui-tui/packages/hermes-ink/package.json) · [Gateway contract](../../tui_gateway/AGENTS.md) |
| Installer and website | Tauri bootstrap UI has its own Node build and Rust desktop shell. Docusaurus is the docs and catalog publishing build. [Bootstrap manifest](../../apps/bootstrap-installer/package.json) · [Website manifest](../../website/package.json) |
| Platform adapter sidecars | WhatsApp uses the Baileys bridge. Photon packages its sidecar separately. Installing other messaging adapters does not require those sidecars. [WhatsApp package](../../scripts/whatsapp-bridge/package.json) · [Photon package](../../plugins/platforms/photon/sidecar/package.json) |

Counts fragment by manifest and lock because platform selection, peer combinations and software layers differ. A lock row shows an available resolved package, with dev/optional flags where present. It does not prove execution from every frontend. The inventory distinguishes workspace links, direct dependencies, dev dependencies and registry resolutions. Package installation can target a mirror with matching integrity. Sovereign runtime dependencies such as model inference and browser cloud endpoints are separate.
