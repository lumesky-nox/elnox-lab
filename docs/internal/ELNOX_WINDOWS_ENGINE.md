# elnox Windows x64 engine qualification

The reviewed Windows x64 application and runtime pairing passed in a disposable
Windows Server 2025 environment under a standard user. The distribution tools
build and verify the two archives independently. Installed admission and launch
remain owned by Main and Alt 1.

## Artifact identity

| Item | Reviewed value |
| --- | --- |
| Starting distribution SHA | `bc5f4e8f0279965ad2f8c109792439b2e99f58aa` |
| Earlier application packaging milestone | `3752686b53bd1381d3fda284068aec30623c9dc0` |
| Final Windows qualification implementation | `3993d8ed4128b9937ca2583b74e15f41d101535c`. The distribution tip also carries this handoff. |
| Application source commit | `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca` |
| Application source tree | `31fe14fd27dce582b298f36628b9b539c2cc1b5c` |
| Engine baseline and stamp | `0.23.6`; `install-stamp.json` SHA-256 `756e95b7527846fd613f6d5e03c320b0458f67604dc1a552e6f06afe0c8c1b68` |
| Application format | `elnox-engine-payload-v1` |
| Application ZIP SHA-256 | `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32` |
| Application manifest SHA-256 | `8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc` |
| Windows runtime format and target | `elnox-application-runtime-v1`, `win32-x64` |
| Runtime ZIP SHA-256 | `1d00c099db769bc6bc83393fdb456d900ad1f491672c8616a54b74c0c20c516b` |
| Runtime manifest SHA-256 | `57a820c5eba717d577d7e8af84519df82e829aeab2ab4e6ce76bd82436eaf7f7` |
| Interpreter | python-build-standalone CPython `3.14.9+20261021`, AMD64, ABI `cp314`, extension suffix `.cp314-win_amd64.pyd` |
| CPython input archive SHA-256 | `60739023ce2d9dee1dfde665c73bc61735cd8ecc5e0277345f1dc0ba6c0fc9ba` |
| Reviewed wheel inventory SHA-256 | `bc3fe2ed5d98d6d3180003a7b5f24eca7248a616c82a995b3ca28ff3a568417c` |

The pinned source is reachable from the integration head observed during this
review, `0dfebbb01db03d039ae4b326a734b0e70c27d47f`. Any pairing built from a
different source, tree, stamp, dependency lock or native input needs a new
review and independently retained pins. The earlier install/source format
`elnox-source-v1` and interpreter diagnostic format `elnox-runtime-v1`
remain separately verified. The latter's Windows CPython 3.13.17 evidence
belongs to its own diagnostic configuration.

For the distribution revision carrying this handoff, run
`git log -1 --format=%H -- docs/internal/ELNOX_WINDOWS_ENGINE.md` from the
reviewed distribution branch.

The application manifest records the owned files, source and stamp. The
Windows manifest binds those identities, archive and manifest hashes to
CPython, the SQLite replacement, the tool origins, the exact dependency
lock records and the native PE inventory. The runtime ZIP carries the
reviewed input archives. Staging derives the interpreter, application,
wheel inputs and uv from them. Offline wheel installation populates
`stage/site`. Both formats report activation and publication unavailable.

### Wheel and library provenance

The 85 wheels in [the reviewed inventory](../../scripts/elnox_winengine/wheels.json)
match filename, SHA-256 and size from PyPI entries in the pinned
application's `uv.lock` (`e46a7b030a9b4b7c3a5e2194fb77c69a70877a5539e7bb62d9a063ef5809e8be`).
The manifest also binds `pyproject.toml`, `pm/pyproject.toml`, `pm/uv.lock`
and `pm/lock.json`. The PM lock
(`e60f2254e1525e80450eb884e968c0f51bce6ce027530b9833a5d570819a7d8b`)
supplies the Python and uv artifact pins and records the application Git
tool origin. The native smoke exports the locked core requirements offline,
installs only hash-checked binaries and compares the resulting package name
and version pairs from installed metadata with every reviewed wheel. The
manifest records wheel origins and notice inventory, CPython's license,
SQLite's public-domain notice, and staged PE machine architecture, imports
and hashes. The licenses and metadata are retained in the selected inputs.

The smoke exercised native modules from aiohttp 3.14.5, pywin32 311,
pydantic-core 2.50.1, cryptography 50.0.2, psutil 7.2.2, pywinpty 3.1.2
and Nemo Relay 0.11.0, alongside the other imports listed in the
[smoke probe](../../scripts/elnox_winengine/acceptance.py). The interpreter
reported OpenSSL 3.5.9. The probe created a local TLS client context and
tested an in-process Fernet round trip.

The SQLite 3.54.1 DLL comes from the upstream x64 Windows archive
`sqlite-dll-win-x64-3540100.zip` (SHA-256
`f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971`).
The staged `python/DLLs/sqlite3.dll` SHA-256 is
`4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea`.
The pinned CPython archive supplies `python/DLLs/_sqlite3.pyd` (SHA-256
`757b83d0ddc38cd0d4edeb697b75acab094643c2cf5941df852c3e02bd63752d`).
Verification checks that the replacement exports the symbols required by that
extension. The native smoke checked the actual mapped DLL path, its hash,
and the SQLite-reported version, then exercised JSON, FTS5, WAL, checkpoint,
backup, schema migration and durable reopen with disposable databases.

## Rebuild and inspection

Use the reviewed distribution checkout and an absolute path to a trusted
builder Python. The Git checkout must contain the exact source commit. For
example, in PowerShell with `$python` set and `$lane` an absolute private
scratch root, use fresh outputs and treat every nonzero exit as fatal.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$source = '3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca'
$appPin = '8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc'
$runtimePin = '57a820c5eba717d577d7e8af84519df82e829aeab2ab4e6ce76bd82436eaf7f7'
$app = Join-Path $lane 'application.zip'
$runtime = Join-Path $lane 'windows-runtime.zip'
$inputs = Join-Path $lane 'inputs'
$stage = Join-Path $lane 'stage'
& $python -I -S -B scripts/elnox_distribution.py prepare-engine --repo . --commit $source --output $app
if ((Get-FileHash -Algorithm SHA256 $app).Hash -ine '7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32') { throw 'Application ZIP pin mismatch.' }
& $python -I -S -B scripts/elnox_distribution.py verify-engine --repo . --commit $source --manifest-sha256 $appPin --package $app
& $python -I -S -B scripts/elnox_windows_engine.py acquire --application $app --inputs $inputs
& $python -I -S -B scripts/elnox_windows_engine.py prepare --application $app --inputs $inputs --package $runtime
if ((Get-FileHash -Algorithm SHA256 $runtime).Hash -ine '1d00c099db769bc6bc83393fdb456d900ad1f491672c8616a54b74c0c20c516b') { throw 'Runtime ZIP pin mismatch.' }
& $python -I -S -B scripts/elnox_windows_engine.py verify --application $app --package $runtime --pin $runtimePin
New-Item -ItemType Directory -Path $stage
& $python -I -S -B scripts/elnox_windows_engine.py stage --application $app --package $runtime --pin $runtimePin --directory $stage
```

Acquisition retrieves only the reviewed inputs; preparation and verification
read local files. For already built archives, use the ZIP, manifest and
source checks before staging, and omit acquisition and preparation. The
Windows verifier enforces the application ZIP and manifest pins itself.
Its runtime `--pin` anchors the manifest and its verified inventory. The
separate runtime ZIP check also authenticates the container bytes. Keep
all pins in the review record or trusted release metadata outside the ZIPs.
The application was independently rebuilt again and verified against Git.
The hosted build independently compares the rebuilt Windows ZIP and
manifest to the exact runtime pins above.

Rehearsal staging requires an absolute, unaliased and empty directory that
the operator has already made private. It refuses recognized product or
peer roots and receipt-bearing ancestry. A trusted installer must also
check the actual configured product and foreign roots, including aliases
and reparse points. Use the [hosted workflow](../../.github/workflows/elnox-windows-engine.yml)
to reproduce native acceptance, including its standard-user ACLs, stock
source and host-module record.

## Native acceptance

The native job stages verified inputs and a stock source fixture, attempts
and refuses staging beneath a synthetic `.hermes` root, executes the core
and plugin probes under a disposable Windows local standard user, then
removes the account and scratch directories. The worker reads the staged
inputs and probes and writes only its offline wheel installation target and
scratch inside the lane. The configured interpreter runs with `-I -S -B`.
Its `python314._pth` contains only `Lib` and `DLLs`; the harness appends
explicit staged site, pywin32 and application locations. The native probe
sets Windows' default safe DLL directories and adds only the required
staged DLL directories. The plugin probes verify imported file provenance
against the context's application and runtime roots, with a path and digest
check for the specifically approved fixture plugin.

The native smoke enumerates mapped images by full path. Each staged image
must have the exact inventory entry and hash; duplicate names do not
collapse into a single result. The process mapped the qualified Python and
SSL libraries, the pinned SQLite DLL and wheel modules, plus legitimate OS
images. The OS allowance covers files directly under Windows' `System32`
and the Windows servicing store `WinSxS`. On the original runner Windows
also injected an AMSI provider at
`C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26100.4-0\MpOav.dll`
(SHA-256 `f4bf2fbdfef5fd081dfcc92cac458832040888c0c1c0e1905f38e0e3ca864c9b`).
Before the standard user starts, the administrator records only a valid
Microsoft Authenticode verdict from the Windows Defender platform area.
For this exception the audit requires the exact provider name, platform
path and observed hash from that protected record. The provider belongs to
the runner environment and is absent from the package. An unexpected
native image fails the probe.

| Area | Assertions |
| --- | --- |
| Bundled plugins | The inherited plugin manager and retained catalog load from the staged application. The catalog has at least 2,787 entries and the recall record includes `or-picker`. Bundled `security-guidance` registers two hooks. |
| Approved fixture lifecycle | Fenko installs an exact local mirror pin from a reviewed catalog fixture with `--no-enable`, explicitly enables it and registers its tool. The reviewed repin updates it with its profile DB intact. Removal retains the profile DB and removes the plugin installation. |
| Default policy | Scout remains independent and the lazy-fetch attempt is refused with `HERMES_DISABLE_LAZY_INSTALLS=1`. |
| Refusals | Wrong Git revision, escaping repository subdirectory, incompatible engine baseline, recalled `or-picker` and a missing offline dependency are all refused. |
| Peer ownership | Stock Hermes commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` has its own application source and synthetic profile. Its fixture install and enable establish the peer baseline. That profile and every staged elnox application file keep their byte fingerprints through the elnox lifecycle. |

The plugin fixture supplies a pinned local catalog row and routes the
dependency worker through the qualified interpreter and uv against an
isolated fixture project. The reviewed fixture advances from
`40821b014d2769a56b7154501f12b2ac0d063ba8` to
`1cf0e96d7a04c42363f5e75517c77f97e057e0ac`.
Application-level socket guards and offline uv
and Git configuration constrain this lane. It uses uv `0.13.5` (archive
SHA-256 `a38b8d1902b7cfbc76b423ba1bb456f623f42064cdc72628b6075b89afd1019a`)
and a separately acquired PortableGit `2.56.1.windows.1` for local
subprocesses (archive SHA-256
`9dd04a608ceb5f6ab32a73709e0ecb159d211da71b697c45ff81f6dd0c6b49c7`).
The PATH is restricted to the qualified Git directory. Optional tool
warnings for ffmpeg, Node, npm, pnpm and ripgrep are outside the exercised
path. No real profiles or credentials are used. The stock check qualifies
plugin/profile isolation. Main's live gateway coexistence and WFP decision
are tracked independently. [Main's coexistence job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47523677840)

[Original passing Windows job at the starting revision](https://github.com/lumesky-nox/elnox-lab/actions/runs/47521727441/job/145679365970)
· [Final Windows qualification for the hardened audit](https://github.com/lumesky-nox/elnox-lab/actions/runs/47525614581/job/145691388182)

The first hardened run rebuilt and verified the pinned archives, then
failed during CPython startup. Directories created by Python with mode
`0700` on Windows needed explicit read access for the test user. The
follow-up grants that read access recursively and limits modification to
the site installation and scratch directories.
[Intermediate run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47524854453/job/145689011439)

Local distribution compatibility checks passed 159 tests, with seven
platform skips. They cover Windows input substitution, altered application
bytes, unexpected native modules, foreign staging roots and the earlier
source, runtime, stamp, SQLite and Desktop paths. The detached integration
rehearsal passed all 32 Windows-engine, application-payload and stamp
tests. The code-health ratchet,
whitespace and scoped Ruff checks passed. The full repository check still
reports pre-existing Windows footgun, scratch-path and Ruff findings
outside the changed code.

## Main and Alt 1 admission contract

1. Take both archives from the approved input channel. Compare their complete
   ZIP hashes and independently trusted manifest hashes with the review table.
   Validate the application inventory, exact Git commit/tree, product,
   baseline and stamp digest. Verify the runtime and its full input
   inventory, then require its application, source, stamp and lock records
   to match that application bundle.
2. Validate x64 AMD64 PE images, CPython 3.14.9 and the `cp314` pairing.
   Materialize and install only the reviewed wheel identities offline.
   Under the existing trusted receipt owner, record the immutable application,
   staged interpreter, wheel installation and native file inventory under the
   same installation ID and generation. Reject stale or revoked generations,
   foreign receipts, mismatched product roots, outside paths, reparse points,
   aliases, and altered or missing bytes before dispatch.
3. Keep generation files immutable to the launcher and profile user. Resolve
   the admitted executable and Python paths from that generation. Validate
   the staged `_pth`, set an explicit Python and DLL search policy, and bind
   loaded native images to the admitted generation or separately authorized
   OS library roots. Verify the unique mapped SQLite path, DLL hash and
   reported SQLite version in the installed process. Maintain the existing
   native owner and SQLite maintenance authority for backup, migration and
   persistent stores.
4. Launch the selected generation's interpreter with `-I -S -B`, set explicit
   generation-owned library paths, and dispatch the inherited
   `hermes_cli.main:main` with the `plugins` command. Set `HERMES_INSTALL_ROOT`
   to the admitted application, `HERMES_BUNDLED_PLUGINS` to that
   application's `plugins/`, and `HERMES_HOME` to the selected
   product-owned profile. Explicitly route home, app data, cache and temp
   locations under product-owned roots. Preserve independent Fenko, Scout
   and stock Hermes roots. Apply the admitted subprocess and environment
   policy before executing Git, uv or any optional helper.
5. Keep the bundled catalog and recall data read-only and generation-owned.
   Keep catalog caches, plugin files, data and consent in the selected
   product/profile authority. Start with `HERMES_DISABLE_LAZY_INSTALLS=1`;
   any approved fetch must honor catalog provenance, review, recall, exact
   pin and consent rules. Reject lookups that cross profile or generation.
   Use the protected native launcher and receipt lifecycle for admission or
   replacement. The rehearsal CLI has no receipt-writing authority.

Alt 2 supplies and independently verifies the distribution inputs. Main and
Alt 1 own receipt admission, native launch and installed lifecycle evidence.
The Desktop source owner supplies the approved build, connects the inherited
UI to the admitted runtime, and verifies the renderer/plugin bridge under
the selected product and profile.

### Commit review order

Recheck the integration head and patch equivalence before an authorized
integration. Review the missing stamp foundation and payload first, then
the six recovered Windows commits in order and the final loader audit.
Review this documentation as part of the distribution tip.

| Commit | Scope |
| --- | --- |
| `e81f6649831048a2a5f612348c1b2449a063075c` | Reviewed plugin engine stamp and compatibility fixture |
| `3752686b53bd1381d3fda284068aec30623c9dc0` | Application payload, verification CLI and tests |
| `aa01f9ed594d997ab25e83feb15c96cb4e08780e` | Pinned Windows runtime builder |
| `6630698d96805365916cafb35e9641b5e316369d` | Standard-user native qualification |
| `ff5c65cac4318c309a7befc4784ab13f8fce3419` | Isolated staged standard library |
| `94be05a3ebaa6ba3e74a81d12436d7065cbe49cd` | Wheel identity from installed metadata |
| `777bda0c42264a01eff76e57728c4cb9c577bf01` | Runner's Microsoft-signed Defender module |
| `bc5f4e8f0279965ad2f8c109792439b2e99f58aa` | Reviewed profile plugin import |
| `64d474405c9c39d8781e7d8f9dde31a30a88a56b` | Full-path module accounting and protected loader evidence |
| `99cd057ab6f28c789677283ef841283581a2a0da` | Explicit read access to private CPython directories for the qualification user |
| `3993d8ed4128b9937ca2583b74e15f41d101535c` | Direct System32 path requirement and byte-exact fixture read |

These implementation and test patches applied in order in a detached
rehearsal at `0dfebbb01db03d039ae4b326a734b0e70c27d47f`. The commits that
edit the shared distribution handoff need a documentation reconciliation
because integration has a different opening section. Preserve its current
content and add the Windows summary and artifact pins. Earlier Desktop
asset and release work remains governed by its own review sequence.

## Remaining release gates

The Windows evidence covers the isolated core and fixture lifecycle in the
listed environment. Installed `elnox plugins`, native receipt and generation
dispatch, the installed process's library and SQLite binding, production
catalog traffic and optional tools, and the approved Desktop renderer and
bridge require their own evidence. The lane does not qualify WFP network
confinement or an AppContainer, live gateways, other Windows configurations
or any macOS runtime. The historical Desktop candidate remains
`missing-required-artifact`. Production package identity, signing,
publication, inherited production updates and credentials remain gated.
The runtime preserves the upstream uv archive and its origin. The
release notice review needs to supply the applicable uv license and
copyright text if uv is redistributed with the installed product.
