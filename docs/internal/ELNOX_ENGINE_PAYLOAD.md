# elnox Python application payload

## Reviewed inputs and artifact

| Input | Verified value |
| --- | --- |
| Distribution starting commit | `e81f6649831048a2a5f612348c1b2449a063075c` |
| Application source | `lumesky-nox/elnox-lab` at `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca` |
| Source tree | `31fe14fd27dce582b298f36628b9b539c2cc1b5c` |
| Integration head observed during verification | `630193229c8ec80c6f0b4e875ea34a6d27164050`. Later Windows SQLite maintenance commits require separate review before repinning. |
| Format and compatibility | `elnox-engine-payload-v1`, product `elnox`, reviewed Hermes-derived `0.23.6` |
| ZIP SHA-256 | `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32` |
| Manifest SHA-256 | `8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc` |
| Engine stamp SHA-256 | `756e95b7527846fd613f6d5e03c320b0458f67604dc1a552e6f06afe0c8c1b68` |

Two builds in separate output directories, one using a checkout with no
worktree files, yielded identical ZIP and manifest bytes. The verified
manifest enumerates 7,448 payload files and 88,602,021 uncompressed bytes
with path, SHA-256, size and executable mode per file. The ZIP occupies
33,655,674 bytes. The standalone verification and optional Git comparison
both passed. Scratch artifacts for this run are
`/workspace/work/elnox-engine-payload/{engine.zip,verified-manifest.json,wheel-evidence.json}`.

The engine stamp uses the existing reviewed upstream import and release
commit from [UPSTREAM.md](UPSTREAM.md). It binds source commit and time,
uses external update stewardship, and carries the baseline read by
`requires_hermes`. The archive has no installer entry point, receipt,
release information or signing authorization.

## Application inventory

The manifest's `files` map is the exact inventory. These are the code and
resource groups it covers.

| Location | Reason |
| --- | --- |
| `hermes_cli/`, root application modules, `hermes_agent/`, `hermes_platform/`, `acp_adapter/` | Inherited console dispatch, compatibility modules, startup helpers, profile selection, product ownership and ACP entry points. |
| `hermes_cli/plugins*`, `hermes_cli/plugin*`, `hermes_cli/agent_plugins.py`, `hermes_cli/default_plugins*`, `hermes_cli/desktop_plugin_install.py` | CLI operations, catalog and recall checks, registration, compatibility, permissions, credential routing, default setup, Portable Agent Plugins, and the Python Desktop plugin installer and host. |
| `plugins/`, `plugin-catalog/` | Bundled plugin implementations, SDK, storage API, manifests, shipped vendor fixtures and notices. All 2,789 tracked catalog files are present, including the README and `removed.yaml`. The inherited parser loads 2,787 entries. |
| `pm/`, `pyproject.toml`, `uv.lock` | Runtime and dependency lock inputs, worker, package configuration, extras and package resource locations. |
| `agent/`, `gateway/`, `cron/`, `persistence/`, `session_rules/`, `tui_gateway/`, `tools/`, `providers/`, `terminal_backends/`, `browser/`, `bots/`, `approval/`, `speech/`, `utils/` | Inherited agent, gateway, Cron, Kanban, tool and service implementations. The package includes their tracked templates, schemas, assets and the reviewed wake-word model data. |
| `locales/`, `skills/`, `optional-skills/`, `optional-mcps/`, `starter-profiles/`, `scripts/whatsapp-bridge/` | Localized strings, tracked skill and MCP resources, profile templates and bridge source. Optional feature provisioning remains under inherited policy. |
| `LICENSE`, `docs/internal/UPSTREAM.md`, plugin notices, `README.md`, `SOUL.md`, configuration examples | Original licensing and attribution, project metadata, and configuration guidance consumed by the application. |

The builder reads Git objects directly and rejects symlinks, path aliases,
non-regular entries, unexpected binary content and executable files that
lack a supported script interpreter directive. Four reviewed tracked files
without such a directive are materialized as data. Native elnox launcher
code, Desktop/Web/TUI clients, Git checkout metadata, developer tooling,
third-party dependencies and user profile state stay outside the archive.

## Linux x64 dependency pairing

- CPython `3.14.9+20261021` was extracted from the independently hashed
  `pm/lock.json` Linux x64 archive,
  `dfa4c5a40c47f338f41658017be550c72247c391e6bfb1fa4da03ebc8451abdf`.
  uv `0.13.5` matched its pinned archive
  `f68d291c75783122dad58ab77def0e13f3233f358731db5d6d7e8715603b928f`.
- `uv export --locked --offline --no-default-groups --no-emit-project`
  resolved the shipped root lock without development groups or optional
  extras. Requirements export SHA-256 is
  `9e7f9d82b4b015b4dc796460cfd4b291c93e624c740fde691040a342984dd3e4`.
  All 75 compatible wheels were obtained by their exact reviewed URLs,
  checked for size and digest, and installed using
  `uv pip sync --offline --no-index --only-binary :all: --require-hashes`.
  The exact filenames, sizes and hashes are in the local wheel evidence
  file, SHA-256 `bf6ab8ec15bfda8002d409d323e9628dd55fa8c7c4697bb6edffa86bc21c1d35`.
  Per-wheel `.dist-info`, package data, packaged licenses and notices were
  retained. This exercise did not approve a release SBOM or license review.
- The separate `pm/uv.lock` also exported with the pinned interpreter and
  installed without network from those verified wheels. Its four packages
  are packaging 26.3, ruamel-yaml 0.18.16, tomli-w 1.2.0 and truststore 0.10.5.
- Pinned Python imported the required stdlib modules, including
  `sqlite3` (SQLite 3.53.1), `ssl` (OpenSSL 3.5.9), `ctypes`,
  `subprocess`, `multiprocessing` and `venv`. SQLite executed a JSON
  query and the plugin storage test exercised a real database.
- The Linux x64 host used glibc 2.41 and Git 2.56.1. ELF dependency checks
  resolved all examined interpreter and wheel shared libraries on that
  host. The graph includes `libpython3.14`, bundled Tcl/Tk and wheel
  libraries, and host glibc/loader, libgcc, libstdc++ and zlib. Reviewed
  wheel native modules include cryptography, ruamel YAML, psutil,
  Pydantic, Pillow/HEIF, HTTP and file-watching accelerators, among
  others. Retain wheel-relative library paths and admit native files
  explicitly rather than inheriting a developer environment. Other
  Linux host baselines were outside this run.
- The CLI detected missing managed `ffmpeg`, `node`, `npm`, `pnpm` and
  `ripgrep` in the minimal rehearsal. Those tools and feature-specific
  extras, clients and services require their own qualification. Git was
  host-provided and restricted to the local file protocol for the fixture.

## Verification and activation handoff

From an empty working directory, the pinned interpreter loaded only the
staged application, verified wheel directory and its own standard
library. The unmodified inherited main parser found the bundled catalog
entry `accent-picker`. The lifecycle harness used the same main parser,
mapped the catalog query to the local fixture, and pointed dependency
worker discovery at the verified interpreter and uv with an independently
isolated offline fixture project. Real Git, install scanning, plugin
admission, capability registration and storage ran in that harness.
The Portable Agent Plugin manager, Desktop installer and host,
credential router and storage module also imported from the staged tree.

- `security-guidance` was discovered as bundled and registered two hooks
  when explicitly enabled. The plugin catalog loaded 2,787 entries and
  the packaged removed-entry list.
- The local `extensions/parity-proof` catalog pin
  `3a62f5f5554ce3067f80af4dcb22f7847f6a6b47` installed disabled and
  registered one tool after explicit enable. Updating to pin
  `5be6c77bdd80305f19ad6d755c8338a331de763a` retained the Fenko database.
  Disable and removal removed the implementation and preserved that
  database. Scout had no Fenko plugin state. A separate stock Hermes
  profile and the staged application fingerprints were unchanged by
  the elnox lifecycle.
- Default-plugin setup respected lazy-install refusal and preserved the
  explicitly disabled fixture on repeated runs. Inherited bookkeeping
  may write the settled marker. The test kept catalog and dependency
  access offline without using provider credentials.
- The inherited manager refused an unavailable exact Git SHA, an
  escaping subdirectory, a compatibility floor above `0.23.6`, and a
  local fixture matching the shipped `or-picker` recall. The offline
  resolver refused a missing dependency and plugin activation remained
  disabled. The inherited CLI surfaces that last refusal as
  `DependencyConflict`.
- Focused repository tests covered archive and manifest mutation, source
  revisions, stamp changes, missing modules and notices, removed list
  and SDK changes, dependency declarations, foreign stages, cancellation,
  concurrent staging and architecture refusal. The Linux suite reported
  211 passes and zero failures across nine files. The macOS-only lane
  was skipped on Linux. A final rerun after rejecting prefix and trailer
  bytes passed all 49 engine and diagnostic-runtime tests. Ruff,
  whitespace and the four focused
  repository-health checks passed. No hosted CI was run for this commit.
- Historical `elnox-source-v1` and `elnox-runtime-v1` artifacts verified
  with their existing pins. The historical Desktop candidate still
  verified as `missing-required-artifact` with activation unavailable.

Build and verify from the owning distribution tooling with trusted local
Python. Keep the ZIP SHA-256, manifest SHA-256 and source commit in
reviewed trust metadata and check them before admitting execution.

```sh
python -I -S -B scripts/elnox_distribution.py prepare-engine \
  --repo "$REVIEWED_CHECKOUT" --commit "$SOURCE_COMMIT" --output "$ENGINE_ZIP"
python -I -S -B scripts/elnox_distribution.py verify-engine \
  --package "$ENGINE_ZIP" --commit "$SOURCE_COMMIT" --manifest-sha256 "$ENGINE_MANIFEST_PIN"
```

Add `--repo "$REVIEWED_CHECKOUT"` for review-side comparison of the complete
inventory and source tree with the pinned Git objects. On Linux x64,
`stage-engine` accepts the same package, commit and manifest pin with
`--destination "$PRIVATE_PARENT/application"`. It requires an unused
destination in a private directory outside recognized installation roots.
It only materializes files for verification or a disposable test.

Alt 1 can place these verified files at
`<install-root>/generations/<admitted-generation>/application/`, subject
to the native owner's reviewed layout. Keep the ZIP-relative hierarchy,
`elnox-manifest.json` and `install-stamp.json` at the application root.
Use separate generation-owned roots for the verified interpreter and
wheel files. Before execution, bind the source, archive, manifest, file
inventory, stamp, target, interpreter, wheel and admitted native
library digests to the same generation. Enforce the existing ACL,
lease and receipt authority at the native boundary. Treat this proposed
directory layout as the handoff interface until the runtime owner
reviews it.

Set `HERMES_INSTALL_ROOT` to the admitted application root and
`HERMES_HOME` to an explicitly selected elnox-owned profile. The existing
roster is Fenko → scout → echo → null. For Linux verification, use
`python -I -S -B` with only the admitted application and wheel directories
added to the interpreter's standard-library path. Do not process ambient
`.pth` files or import a developer checkout. From that environment,
dispatch the inherited `plugins` arguments through
`hermes_cli.main:main`. The other declared entry points are
`agent.legacy_cli:main` and `acp_adapter.entry:main`. The harness tested
the first entry point.

Use inherited profile-relative `plugins/`, `plugin-data/`, catalog
cache and configuration. Keep shared Desktop plugin files under the
elnox product root and credential routing under the selected profile's
admitted authority. Preserve read-only bundled discovery, catalog
review and recall checks, exact pins, user consent and explicit disable.
With `HERMES_DISABLE_LAZY_INSTALLS=1`, first start may read shipped data
and preserve profile selections. Fetching defaults, external sources or
dependencies needs a separate policy decision and verified inputs. Do
not dispatch the legacy source updater or use the staging CLI to write
an installed receipt.

The Linux core pairing does not qualify Windows or macOS. Alt 1 owns
installed protected dispatch, receipt transitions, native library
admission and qualification of Windows CPython 3.13.17/SQLite 3.54.1
or another explicitly reviewed runtime. The current project metadata's
core markers target Python 3.14 and need separate Windows version/ABI
review. macOS arm64 and x64 require their own Python, wheel, shared
library and admission evidence. Main owns the approved Desktop build
and renderer/plugin-host integration. Signing, package identity, feed,
production credentials, permissions and publication remain separately
gated.
