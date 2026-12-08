# Distribution, update and publication

| Route | Phase 2 behavior | Remaining work |
|---|---|---|
| Desktop and native packaged bootstrap | The existing local script path remains. Downloading and executing upstream bootstrap scripts has been removed. | Decide what owned installer artifacts and verification metadata will be distributed. |
| Linux/macOS and Windows source bootstrap | Fresh installs now require `ELNOX_REPO_URL`. The upstream GitHub release APIs and default clone origin were removed. Canonical pinned vendor downloads keep digest validation. | Publish source install instructions and decide which explicit origin and release tags are supported. Some inherited documentation still advertises old upstream commands. |
| Source update | Upstream release and preview channel resolution was disabled. GitHub fork release lookup and an independent `main` ref still use the existing source logic. | The continuation refuses automatic Git synchronization with the upstream Hermes repository. Explicit non-Nous upstream configuration remains. Archive fallback, repair guidance, retained package feeds and release tooling still contain upstream references and require review. |
| Third-party input fallback | The runtime PM path and shell/PowerShell installers no longer fall back to the upstream R2 mirror. | Generated mirror entries and publisher tooling remain. Canonical sources or configured independent registries must be reachable. |
| Binary releases and publishing | No new signing, update feed, package namespace, artifact location or publication host was configured. | Decide ownership of MSIX/App Installer and Store, macOS signing/notarization, Linux AppImage and APT channels, package namespaces, artifact storage, publication credentials and signing keys. Some inherited deployment and update tooling still uses or describes upstream feeds and infrastructure. |

The registry lists each redirected informational link and the functional handoff that remains. The placeholder serves no binary, source checkout, update metadata or credentials.
