# Plugin distribution and first-install compatibility

The distribution branch started at
`b170b008e454fd1a949ec3acd95b21938eb6efca`. The latest integration reference
at the start of testing was `053d0fbb68449f422c12b9cc450d3824add672cb`.
The isolated inherited elnox payload came from that exact Git snapshot.
The stock Hermes peer came from upstream v0.23.6 commit
`a6d60eda2aa6d0bf59189a79647ca8e35600a141`, tree
`2ff79868c0292a25e97655bb836fc5d36c1839a8`.

## Discovery, installation and loading

| Surface | Source and executable path |
| --- | --- |
| Bundled backend plugins | The sealed source snapshot carries `plugins/` and its manifests. `hermes_cli.plugins.PluginManager` and the loader discover entries, apply manifest, profile and enablement gates, then call `register(ctx)` through the inherited SDK. Named provider and platform categories retain their specialized discovery and activation. |
| Backend directory and Git installs | `hermes_cli.plugins_cmd` and `plugins_cmd_install` use `<profile>/plugins`. They inspect the source, check the revision and selected subdirectory, validate the manifest, enforce catalog removal and scan rules, then publish through the PM transaction. Install metadata is recorded outside the plugin tree. Enable/disable state is profile configuration. `plugins/plugin_storage.py` owns `<profile>/plugin-data`. |
| Curated catalog and official plugins | `hermes_cli.plugin_catalog` reads the published catalog when available and uses the pinned source snapshot of `plugin-catalog/*.yaml` and `removed.yaml` offline. Catalog listings select external Git sources, including the official NousResearch repository. Entries carry reviewed commit pins, sometimes with a monorepo subdirectory. Official and community entries use the same catalog provenance contract. Explicit third-party Git installations have separate source metadata. |
| Portable Agent Plugins | `hermes_cli.agent_plugins` validates `plugin.json` and resolves declared capabilities and MCP resources through the inherited portable package path. These are distinct from native `plugin.yaml` modules. |
| Desktop-only and mixed packages | Electron's `desktop-plugin-install.ts` stages the Desktop entry. The browser-hosted route delegates to `hermes_cli.desktop_plugin_install` on the host. Both use the application-level `desktop-plugins/` root and preserve the mixed package pairing contract. Desktop discovery loads the entry and its SDK contributions separately from backend Python registration. |
| Default plugins | `default_plugins` and `default_plugins_ensure` apply the existing reviewed policy, fetch permission, per-home markers, locks and backoff. Profile setup and inherited backend launch can invoke those paths. |

## Linux x64 acceptance

- Installed the existing source ZIP into private, disposable prefixes in
  both installation orders. The installed launcher reports the elnox
  baseline version and rejects `elnox plugins` at its operation parser.
  The source ZIP is a bootstrap. The pinned diagnostic runtime ZIP
  carries CPython, declared wheels and notices. Both omit the inherited
  plugin implementation and catalog by design. The verified partial
  Desktop package still reports `missing-required-artifact`.
- Used the inherited sealed-source snapshot recipe to stage the actual
  application code and catalog outside the development checkout. The
  probe imported that payload, bound Fenko and Scout to their independently
  owned elnox profile directories, and used the real loader, installer,
  scanners and PM publication with offline prepared dependencies. This
  exercised the plugin manager separately from the installed launcher.
- The bundled `security-guidance` plugin was discovered and loaded after
  explicit enablement. Its two hooks registered. The local catalog fixture
  selected the monorepo subdirectory at
  `3a62f5f5554ce3067f80af4dcb22f7847f6a6b47`, recorded catalog provenance
  and stayed disabled. Explicit CLI enable registered its tool. The
  reviewed catalog pin moved to
  `5be6c77bdd80305f19ad6d755c8338a331de763a` through the inherited update
  command. Disable and removal removed the active plugin and code while
  preserving its profile SQLite database. The same local Git source
  installed directly with its exact revision in an elnox profile and used
  custom Git metadata.
- The host Desktop installer staged the mixed package from the same
  inspected pin and recorded its pairing marker. It also staged the
  official Desktop-only Accent Picker at
  `80025332933bf84fb3c7b68f369d9fe59a771e98`. Only the Git transport was
  routed to a verified local copy of the official repository. The probe
  checked the installed entry and catalog origin with external plugin
  execution disabled. The pinned upstream tree carries a Nous Research
  MIT license at `accent-picker/LICENSE`. [Official pinned source](https://github.com/NousResearch/hermes-official-plugins/tree/80025332933bf84fb3c7b68f369d9fe59a771e98/accent-picker)
- Both stock Hermes homes kept the same files and bytes during elnox
  install, enable, approved update and removal. The comparison included
  installed code, Git metadata, configuration, a fixture credential,
  catalog cache and plugin SQLite database. Scout remained isolated from
  Fenko's plugin installation and data. The Desktop folder stayed
  intentionally shared across elnox profiles under the elnox application
  root. Repeat source setup preserved the elnox prefix and its plugin
  state. No real credentials were used.
- The inherited suites exercised exact and invalid revisions, corrupt
  manifests, removed entries, destination containment, sensitive URL
  redaction, interrupted updates, approved repins, failed/offline default
  installs, lazy-install opt-out, repeated and concurrent startup
  preparation, and preservation of explicit disable or removal choices.

## Engine compatibility input

The historical application stamp had an empty `baseVersion`. The inherited
runtime returned `unknown`, which is permissive for version comparisons.
`stage-engine-stamp` now stages a deterministic, commit-bound install
stamp for descendants of the reviewed upstream import. It exposes Hermes
engine version `0.23.6` through the existing stamp reader and
`requires_hermes` gate, and carries elnox product identity and external
update stewardship. Production updater, feed and signing decisions remain
gated. Existing Hermes manifests, SDK names, Cron and Kanban remain
intact. The probe consumed the staged metadata through the inherited
runtime reader and confirmed the compatible and incompatible gates. The
current catalog's `qqbot` and `weixin` default rules require `>=0.24.0`.
Neither was eligible on the reviewed `0.23.6` engine, and the lazy-install
opt-out denied fetches in the elnox fixture.
The stamp made for the tested integration revision had SHA-256
`1dd6a7ba504ada7d84fc1a5447e4b2f98d17306eed743f265a542d10a5dca16e`.

After reviewed integration, run the following with a trusted interpreter
and an existing private staging directory. Retain the returned hash
independently. The approved full application assembly should consume this
file through its existing prepared stamp input and bind it to the exact
source, package and receipt. The source and diagnostic package formats
stay unchanged.

```sh
python -I -S -B scripts/elnox_distribution.py stage-engine-stamp \
  --repo "$reviewed_checkout" --commit "$full_reviewed_sha" \
  --output "$staging/install-stamp.json"
```

The original Linux x64 source ZIP used manifest pin
`1ddf28da88bee9ca3aee580e2986ef3100163b8942e36b37a9124c1f32476917`.
The existing interpreter-only runtime and partial Desktop
manifest pins remain in the distribution handoff.

## Verification results

- Main Python run of the focused plugin, distribution and default-policy
  suites passed 386 tests with five skips and zero failures. After the
  final snapshot assertions, the two changed files' 11 tests passed on
  rerun. The additional Webapp and capability suites passed 38 tests.
  Release and updater gates passed 40 tests with seven skips. Ruff,
  repository health, blob-size, shim and line-ending checks passed.
- Native Electron installer and destination-root tests passed 94 with one
  skip. Browser installer and catalog store tests passed all 14. These
  exercise the installer and registration contracts independently of an
  installed `elnox desktop` session.
- The initial Python run hit offline PM fixture setup errors when the
  subprocess cache lacked locked wheels. Retrying with the pinned uv and
  a disposable cache seeded from the existing verified test workspace
  restored those tests. The lifecycle probe used the real PM worker and
  enabled scanner path against local repositories.

## Remaining acceptance and ownership

- **Alt 1** owns the installed CLI/backend route and first-run admission.
  Provide a receipt-bound full application payload with the inherited
  plugin modules, catalog/removed-list data, PM dependencies and tools.
  Route the existing plugin command and first-launch default-policy hooks
  through the admitted runtime with the selected elnox profile and
  application roots. The plugin lifecycle proof above applies to the
  isolated payload. Installed command parity and first native launch
  remain open. Verify product identity on actual outbound calls before
  enabling live service access. The harness was offline and retained
  inherited compatibility identifiers.
- **Desktop source owner** owns the end-to-end native and browser
  enrollment check. Once the native startup contract is approved,
  verify catalog discovery, install, pairing, SDK registration and
  removal through the inherited interface and its main/preload bridges.
  The official fixture also exposes a notice gap in the inherited
  Desktop subtree copy. The staged Accent Picker copy contains the
  entry and origin marker, while the license remains in the upstream
  package root. Preserve that exact notice when approving either
  installer path for a released package.
- **Distribution** owns the stamped source and package evidence. Keep
  the existing source and runtime pins, artifact and owner approval
  gates. Integrate these changes after the previous distribution
  handoff sequence and rerun the stamp, snapshot, plugin manager and
  installer checks from the selected combined revision.
