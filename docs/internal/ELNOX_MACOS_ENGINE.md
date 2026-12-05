# elnox macOS engine qualification

The application source and both target reviews use the independently verified
application from the Windows engine qualification. Start from the distribution
checkpoint `161ff6c27d1c831792ea7b8354144f8b5e56e33e`. The read-only integration
reference observed at the start was `0dfebbb01db03d039ae4b326a734b0e70c27d47f`.

| Application input | Independently retained identity |
| --- | --- |
| Source commit | `3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca` |
| Source tree | `31fe14fd27dce582b298f36628b9b539c2cc1b5c` |
| Baseline | Inherited Hermes `0.23.6` |
| Engine stamp SHA-256 | `756e95b7527846fd613f6d5e03c320b0458f67604dc1a552e6f06afe0c8c1b68` |
| Application ZIP SHA-256 | `7cac542de88efb6a03a4c15666d36c4dddc37470c9c24d8fdee90e2d9c808f32` |
| Application manifest SHA-256 | `8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc` |

## Target comparison

| Input or result | Apple Silicon `darwin-arm64` | Intel `darwin-x64` |
| --- | --- | --- |
| Hosted lane | `macos-26` | `macos-15-intel` |
| Interpreter | python-build-standalone `3.14.9+20261021`, ARM64, `cp314`, `.cpython-314-darwin.so` | python-build-standalone `3.14.9+20261021`, x86_64, `cp314`, `.cpython-314-darwin.so` |
| Interpreter archive SHA-256 | `226d696642a8a53d03b4d5b255b1c319b1575a6d44bd723a953c9f507755e36a` | `600cf336dd007e7c72318214fd0708a56c555b516964175df4a748e4ff0487a2` |
| `python/bin/python3.14` SHA-256 | `32cf05f7a990fe21a7e7a09e82bd6fe647ba56ad7fac870229a709824a51c0dd` | `9d6306bdd0d7c79dae552d8c31f291e9221c62f7d96c8fc8de61e7a376c11f23` |
| `python/lib/libpython3.14.dylib` SHA-256 | `c2802b94e5d450b8ba4a2ab8c04f55a52269e56b5b5870bdd583739ab9be9dce` | `7b0865dcbb44f41b05fdaca179e08e4a4887556c239721dd44862e74e2780cfb` |
| Declared Mach-O deployment floor | macOS 11.0.0 | macOS 10.15.0 |
| Locked core wheels | 75, including Nemo Relay | 73 compatible and one unresolved requirement, `cryptography==50.0.2`. The upstream lock excludes Nemo Relay on Intel macOS. |
| Wheel review SHA-256 | `f70a7f4e717eb5f8dfc6292e45f198666a1cf2880391666df1bdf47c0263f4a3` | `5ed01e2ab8c6a00808a2f7918255027ea1a172bbb0269eee046dd76611b6fbac` |
| Mach-O inventory | 65 staged toolchain and locked wheel paths | 63 toolchain and compatible candidate wheel paths. The interpreter preflight only executes the toolchain. |
| Locked uv `0.13.5` archive SHA-256 | `743f85035a1996ecb350659e01cd9faea9709829be09b1b4b03c73eaf3c9cd73` | `b0f52b0e3945b4107d89024ea38e625683011fbfc05a0d98f9fa2d6dcee28c66` |
| Application runtime ZIP SHA-256 | `a4cccef08e251ae6f2791fccd33976e1e886deec1bb0c46a22d87fa83180d27c` | Full runtime refused |
| Application runtime manifest SHA-256 | `d635ec49af27738c61d6b27f54e0748e91d84a350f12ed812cfd4da03509c574` | Full runtime refused |
| Interpreter preflight manifest SHA-256 | Complete runtime manifest above | `08770f9f7b0e15b0f608152cf8ebfd34d97bb224571ac6b1372d84179c7f8250` |
| Native execution observed | macOS 26.7.2, 75 wheels installed offline, full plugin qualification | macOS 15.7.9, offline resolver refusal and interpreter preflight |

Both builds use the same `uv.lock` SHA-256
`e46a7b030a9b4b7c3a5e2194fb77c69a70877a5539e7bb62d9a063ef5809e8be`
and `pyproject.toml` SHA-256
`17b5cdec429544162e2bd8e39dad46d4932c2d48108d7e27c391150216a8e9f5`.
The artifact lock `pm/lock.json` SHA-256 is
`e60f2254e1525e80450eb884e968c0f51bce6ce027530b9833a5d570819a7d8b`.
`pm/uv.lock` SHA-256 is
`7cd886aebd40548efa8285f88e97394b74afca9df94cda6f12513219c8d6d03c`.
The manifests also bind `pm/pyproject.toml`, wheel filenames, byte counts,
hashes, versions and metadata. [ARM64 wheel review](../../scripts/elnox_macengine/darwin-arm64-wheels.json) · [Intel wheel review](../../scripts/elnox_macengine/darwin-x64-wheels.json)

The upstream `cryptography` release supplies macOS wheels only for ARM64.
The unchanged application lock carries the same set. The Intel preflight
exercises the native offline resolver and requires a failure naming the
missing version. Completing Intel requires a separately reviewed compatible
wheel and independent pin, or a separately reviewed application dependency
lock. Package preparation rejects the incomplete closure. [Published cryptography files](https://pypi.org/project/cryptography/50.0.2/#files)

## Loader, libraries and notices

The verifier reads load commands directly from pinned Mach-O bytes. It checks
the requested slice, type, deployment target, install name, RPATHs, bundled
resolution and OS-owned `/usr/lib` and `/System/Library` references. Bundled
references resolve to exact staged paths, including Tcl/Tk through
`python/lib/` and Pillow and HEIF under their package `.dylibs` directories.
The `/DLC/...` names in those wheels are dylib IDs. Their declared dependency
edges use relative loader paths. One locked Pillow JPEG library retains the
build-time RPATH `/Users/runner/work/Pillow/Pillow/build/deps/darwin/lib`.
The static verifier proves the library and its bundled descendants have no
`@rpath` edges. Native acceptance requires that exact path to be absent and
checks actual mapped images against the approved inventory and system roots.
An added or substituted native image is refused before importing it.

Both interpreter archives carry OpenSSL `3.5.9` and built-in SQLite `3.53.1`.
SQLite source ID is `2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9`.
The native probe checks `_sqlite3`'s built-in origin, the mapped image of the
initializer registered by CPython, dyld mappings, SQLite version and source ID, compile
options, JSON, FTS5, WAL with Darwin flush settings, checkpoint, backup,
rollback, migration and durable reopen. SQLite `3.53.1` meets the inherited
WAL-reset version requirement. Native persistence handoff still requires
the installed launcher's own file, process and receipt review.

The paired inputs retain the application's notices, PSF license
`b0e25a78cffb43f4d92de8b61ccfa1f1f98ecbc22330b54b5251e7b6ba010231`,
and the exact wheel metadata and embedded notices. The `fetch-use` and
`firecrawl-anydoc` wheels declare MIT in their metadata and carry no separate
notice file. Their redistribution notice review remains part of the release
inventory. The disposable process records existing toolchain signing state
and verifies the Apple `/usr/bin/git` launcher before using it. Production
Developer ID, hardened runtime, library validation, notarization and bundle
identity require separate review and authorization. No release identity is
assigned by these artifacts. [Hosted workflow](../../.github/workflows/elnox-macos-engine.yml)

## Native evidence

The ARM64 lane passed on macOS `26.7.2` in a native arm64 non-root process
at `34fcdd21c99944c94addc173cb2ded99d0140555`. It reproduced the application and
runtime pins, installed all 75 reviewed wheels offline and ran the inherited
main parser and plugin manager outside the checkout. The native probe recorded
34 bundled dyld paths during smoke testing, including the pinned interpreter,
Python extensions, Tcl/Tk and wheel libraries. All observed paths resolved to
the staged inventory or macOS system roots. The CPython executable and dylib
passed their existing ad-hoc signature checks. The pinned uv image passed its
existing Developer ID signature check. The runtime reported `cpython-314-darwin`,
OpenSSL 3.5.9 and the verified built-in SQLite 3.53.1. The archived native evidence
includes dyld paths and hashes, tool signature details and SQLite compile options.
[ARM64 native job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/job/145740627670) · [ARM64 verified ZIPs and evidence](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/artifacts/15942030795)

The ARM64 lane passed 13 plugin checks. Fenko discovered `security-guidance`
and registered its two hooks. The catalog fixture installed disabled at an exact
Git revision, registered its tool on explicit enable, updated to a reviewed
revision, then kept its SQLite data on disable and removal. Scout's repeated
default setup honored its disabled choice and refused lazy fetching. The stock
Hermes application installed and enabled the local fixture in its disposable
profile. Stock application and profile files, staged elnox files, and the inactive
elnox profile were fingerprinted before and after the other profile's lifecycle.
The fingerprints matched. The scope is CLI and file preservation in disposable
profiles. The harness supplies the local catalog and an isolated plugin-manager
fixture project, and binds its worker to the pinned interpreter and uv.

Plugin operations refused a wrong Git SHA, an escaping subdirectory, an
incompatible engine version, a recalled plugin and a missing offline dependency.
Packaging and staging refused another architecture, an altered wheel, a stale
application and a foreign product root. The native probe refused a substituted
Mach-O library and an additional Mach-O image before import.

The Intel lane passed on macOS `15.7.9` in a native x86_64 non-root process
at `34fcdd21c99944c94addc173cb2ded99d0140555`. The process reported
`cpython-314-darwin`, OpenSSL 3.5.9 and the SQLite 3.53.1 initializer in the
verified `python/bin/python3.14`. It loaded the staged Tcl/Tk and DBM Python
modules. JSON, FTS5, WAL, checkpoint, backup, rollback, migration and reopen
passed. The CPython executable and dylib were unsigned. The locked uv image
passed Apple code-signature verification. The native offline resolver
refused exactly `cryptography==50.0.2`. This preflight produced no complete
application runtime and did not run Intel plugin acceptance.
[Intel native job](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/job/145740627443) · [Intel evidence artifact](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522/artifacts/15942175857)

The focused Linux regression run passed 157 tests, with seven platform skips and
zero failures. It covered the macOS verifier, Windows and Linux engine packaging,
historical source and runtime formats, Desktop refusal, engine stamp, SQLite
qualification and installer behavior. Ruff, repository health and Git whitespace
checks passed. [Hosted macOS workflow run](https://github.com/lumesky-nox/elnox-lab/actions/runs/47541524522)

The hosted diagnostic downloads expire on December 12, 2026. The pins and
reproduction commands below remain in the branch.

## Reproduce the ARM64 archives

Use a trusted builder Python and a private absolute scratch directory outside
other product roots. Fetch the named Git revision before building. Acquisition
is the explicit network step. The builder and independent verifier then use
only local files. The two ZIPs and their manifest pins are checked separately.

```sh
set -eu
temp_root="$(cd "${TMPDIR:-/tmp}" && pwd -P)"
lane="$(mktemp -d "$temp_root/elnox-macos-reproduction.XXXXXXXX")"
commit=3e0db16ef73f236fb03ca2595e5f1f4dea0de0ca
app="$lane/elnox-engine-application.zip"
runtime="$lane/elnox-darwin-arm64-engine-runtime.zip"
app_pin=8ead47b94a871c892d09238afee60d4b6819317f51b4a0618f8b7c04b98a69cc
pin=d635ec49af27738c61d6b27f54e0748e91d84a350f12ed812cfd4da03509c574
zip_pin=a4cccef08e251ae6f2791fccd33976e1e886deec1bb0c46a22d87fa83180d27c
python -I -S -B scripts/elnox_distribution.py prepare-engine --repo . --commit "$commit" --output "$app"
python -I -S -B scripts/elnox_distribution.py verify-engine --repo . --commit "$commit" --manifest-sha256 "$app_pin" --package "$app"
python -I -S -B scripts/elnox_macos_engine.py acquire --application "$app" --target darwin-arm64 --inputs "$lane/inputs"
python -I -S -B scripts/elnox_macos_engine.py prepare --application "$app" --target darwin-arm64 --inputs "$lane/inputs" --package "$runtime"
python -I -S -B scripts/elnox_macos_engine.py verify --application "$app" --target darwin-arm64 --package "$runtime" --pin "$pin" --zip-pin "$zip_pin"
```

Use the hosted native workflow to reproduce the offline installation and the
plugin checks in fresh private directories outside the source working tree.
The workflow rebuilds the runtime twice and compares the ZIP bytes. Local
Linux verification independently reproduced the same ZIP and pins. Intel has
a separate interpreter preflight with its exact platform, toolchain, wheel
inventory and missing dependency. The format identifies its incomplete scope.

## Main's installed-launcher handoff

Use independent trusted pins for both ZIPs, both manifests, the source commit
and tree, and the `install-stamp.json` hash. Verify architecture and ABI before
extracting or running anything. At stage and again at use, validate ownership,
paths, byte hashes, the locked wheel and Mach-O inventories, the exact mapped
SQLite identity and the current receipt generation. Reject aliases, foreign
roots, unexpected loader paths, extra native code, a stale receipt, or a
changed input. Keep the interpreter and approved payload paths under the
installation's checked root. Intel admission requires a complete reviewed
runtime with its own independent pins.

Start the pinned interpreter with `-I -S -B`, a scrubbed environment and
explicit verified `application` and `site` import roots. Resolve
`hermes_cli.main:main` from that application and supply the admitted profile's
owned `HERMES_HOME`, `HERMES_INSTALL_ROOT` and `HERMES_BUNDLED_PLUGINS`.
Profile config, plugin installation and `plugin-data` SQLite paths stay inside
the admitted profile. Bind subprocesses to the same receipt and environment,
with explicit verified uv and an approved native Git prerequisite. Give each
profile owned cache, configuration, state and temporary roots. Strip inherited
Python, dyld, uv and Git overrides. Keep lazy installs and catalog network
fetch disabled until separately authorized. The JSON
artifact declares activation and publication unavailable. Main owns installed
receipt transitions, launchd and gateway startup. Signing, notarization,
bundle registration and Desktop distribution remain owner decisions.
