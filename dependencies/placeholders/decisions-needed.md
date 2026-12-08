# Decisions needed in a later phase

- [ ] Official elnox documentation and support URLs. They replace informational links and establish where users should go for support.
- [ ] Official public plugin catalog and marketplace URL. Decide which entries, metadata and revocations the owned feed serves and who publishes it.
- [ ] Integration details for `lumesky-nox/elnox-plugins`. Verify compatibility, pins, dependencies, default policy and consent before wiring the repository.
- [ ] Installer downloads, update feeds and release artifact storage. Choose paths and ownership for installer and update manifests across supported platforms.
- [ ] Release signing and publication. Decide the identities and secrets for GitHub releases, macOS signing and notarization, Windows signing and store publication, Linux packaging, Docker and Python distribution.
- [ ] Saved Nous credentials, Cloud connections and UI. Decide how to retire old state and remaining compatibility code while preserving the gateway and SSH boundary. Existing profiles were left intact. Review already-registered Portal-backed Webapp clients before altering callback configuration.
- [ ] Google Gemini provider recovery. Assess the independent Gemini API-key path separately from obtaining an approved Google AI Ultra client identity.
- [ ] Hosted connector, MCP OAuth client identity and local runtime metadata. Decide which proprietary routes to retire and how the retained independent features should identify themselves and get metadata.
- [ ] Remote Config, diagnostics and shared metrics. A hosted replacement is optional. Decide separately whether any independently owned destinations are needed.
