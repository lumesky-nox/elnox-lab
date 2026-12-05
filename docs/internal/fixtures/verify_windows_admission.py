"""Exercise the elnox receipt gate on disposable, unelevated Windows."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing, contextmanager
import ctypes as c
from ctypes import wintypes as w
from functools import partial
import hashlib
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import runpy
import shutil
import socket
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event
import time
from uuid import uuid4


SOURCE = Path(__file__).resolve().parents[3]
_PROMPT = b"Fenko streaming fixture"
_STREAM = (b"first", b" second", b" third")


def _launcher(bundle, arguments):
    return [sys.executable, "-I", "-S", "-B", bundle / "code/elnox_bootstrap.py", *arguments]


def _environment():
    return {name: os.environ[name] for name in ("SystemRoot", "WINDIR") if name in os.environ}


def _run(bundle, *arguments):
    return subprocess.run(
        _launcher(bundle, arguments), cwd=bundle, env=_environment(),
        capture_output=True, text=True, check=False, timeout=25,
    )


def _admitted(bundle, surface):
    result = _run(bundle, surface)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)


def _refused(bundle, expected, *arguments):
    result = _run(bundle, *arguments)
    if result.returncode != 1 or result.stdout or expected not in result.stderr:
        raise RuntimeError(f"admission did not refuse {expected!r}: {result.stderr.strip()}")


def verify(root):
    peer = root / "stock-hermes"
    peer.mkdir()
    survivor = peer / "config.yaml"
    survivor.write_bytes(b"# Independent Hermes fixture\n")
    provision = runpy.run_path(str(Path(__file__).with_name("packaged_bootstrap.py")))["provision"]
    bundle = provision(root, foreign_roots=(str(peer),))
    receipt = bundle / "code/.elnox-install.json"
    original = receipt.read_bytes()

    desktop = _admitted(bundle, "desktop")
    cli = _admitted(bundle, "cli")
    identity = desktop["identity"]
    if (desktop != _admitted(bundle, "desktop") or cli["identity"] != identity
            or identity["product"] != "elnox" or not identity["principal"].startswith("S-1-")
            or Path(desktop["data_root"]) != bundle / "elnox"
            or Path(desktop["desktop_user_data"]) != bundle / "desktop-state"):
        raise RuntimeError("Windows admission changed or selected an unexpected installation")

    # Each refusal exercises a disposable prefix and preserves the peer.
    marker = bundle / "code/.hermes-update-zip-swap"
    marker.write_text("pending", encoding="utf-8")
    _refused(bundle, "interrupted archive update", "desktop")
    marker.unlink()

    record = json.loads(original)
    record["foreign_roots"].append(desktop["data_root"])
    receipt.write_text(json.dumps(record), encoding="utf-8")
    _refused(bundle, "overlaps a foreign root", "desktop")
    receipt.write_bytes(original)
    if _admitted(bundle, "desktop") != desktop:
        raise RuntimeError("the admitted Windows receipt changed after restoring the fixture")

    icacls = Path(os.environ["SystemRoot"]) / "System32/icacls.exe"
    subprocess.run([icacls, receipt, "/grant", "*S-1-1-0:(W)"],
                   capture_output=True, check=True, timeout=20)
    _refused(bundle, "foreign SID", "desktop")
    _refused(bundle, "packaged launch probes require verified native platform tests", "desktop", "--launch-probe")

    if (list(peer.iterdir()) != [survivor] or survivor.read_bytes() != b"# Independent Hermes fixture\n"
            or any((bundle / name).exists() for name in ("runtime", "desktop-state", "payload.started"))):
        raise RuntimeError("Windows admission modified the peer or created runtime state")


def _setup(root, prefix, *arguments, interrupted=False, environment=None):
    script = SOURCE / "scripts/install_elnox.py"
    if interrupted:
        command = ("import os, pathlib, runpy, sys; "
                   "pathlib.Path.rename = lambda *args: os._exit(73); "
                   "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
        entry = ["-c", command, script]
    else:
        entry = [script]
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", *entry, "--prefix", prefix, *arguments],
        cwd=root, env=environment, capture_output=True, text=True, check=False, timeout=30,
    )


def _require_setup(result, outcome):
    if result.returncode != 0 or not result.stdout.strip().endswith(f"({outcome})"):
        raise RuntimeError(f"unexpected source setup result: {result.stdout.strip()} {result.stderr.strip()}")


@contextmanager
def _held_lease(prefix, expected):
    args = _launcher(prefix, ("desktop", "--hold-windows-desktop-lease"))
    with (subprocess.Popen(args, cwd=prefix, env=_environment(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, text=True) as process,
          ThreadPoolExecutor(max_workers=1) as reader):
        line = reader.submit(process.stdout.readline)
        try:
            raw = line.result(timeout=15)
            if not raw or json.loads(raw) != expected:
                process.stdin.close()
                process.wait(timeout=15)
                raise RuntimeError(f"Windows lease did not attest the installed desktop: {process.stderr.read()}")
            yield process
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=15)


def _verify_lease(prefix, context):
    mode = ("desktop", "--hold-windows-desktop-lease")
    # The contender uses a real anonymous pipe even though it is refused
    # before waiting for the supervisor. Closing it alone cannot bypass the lock.
    def refuse_while_held():
        result = subprocess.run(_launcher(prefix, mode), cwd=prefix, env=_environment(), input="",
                                capture_output=True, text=True, check=False, timeout=15)
        if result.returncode != 1 or result.stdout or "already leased" not in result.stderr:
            raise RuntimeError(f"Windows desktop allowed a concurrent lease: {result.stdout} {result.stderr}")

    with _held_lease(prefix, context) as process:
        refuse_while_held()
        process.stdin.close()
        if process.wait(timeout=15):
            raise RuntimeError(f"Windows desktop lease did not close cleanly: {process.stderr.read()}")
    with _held_lease(prefix, context) as process:
        process.kill()
        if process.wait(timeout=15) == 0:
            raise RuntimeError("abrupt Windows lease exit unexpectedly reported success")
    with _held_lease(prefix, context) as process:
        process.stdin.close()
        if process.wait(timeout=15):
            raise RuntimeError(f"Windows desktop lease did not reopen after termination: {process.stderr.read()}")


def _verify_gateway_transport(prefix, context):
    arguments = ("desktop", "--probe-windows-gateway-transport")
    result = _run(prefix, *arguments)
    identity = context["identity"]
    if result.returncode or json.loads(result.stdout) != {
        "installation_id": identity["installation_id"], "profile": "fenko", "transport": "verified",
    }:
        raise RuntimeError(f"Windows gateway listener transfer failed: {result.stderr.strip()}")

    desktop = runpy.run_path(str(SOURCE / "elnox_windows_desktop.py"))
    command = [sys.executable, "-I", "-S", "-B", "-c", "import sys; sys.stdin.buffer.read()"]
    with (desktop["_handoff_pipe"](identity["principal"], duplex=True) as (kernel, pipe, name),
          subprocess.Popen(command, stdin=subprocess.PIPE, env=_environment()) as expected):
        try:
            with open(r"\\.\pipe\elnox-window-" + name, "r+b", buffering=0):
                try:
                    desktop["_connected_client"](kernel, pipe, expected)
                except ValueError as error:
                    if "foreign process" not in str(error):
                        raise
                else:
                    raise RuntimeError("Windows gateway pipe accepted an unrelated same-user client")
        finally:
            expected.stdin.close()
            expected.wait(timeout=10)
    evidence = _kill_supervisor(prefix, arguments, "--windows-gateway-transport-hold", json.loads,
                                stdin=subprocess.PIPE)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.settimeout(3)
        if client.connect_ex(("127.0.0.1", evidence["port"])) != 10061:  # WSAECONNREFUSED
            raise RuntimeError("the Windows gateway listener survived supervisor termination")
    result = _run(prefix, *arguments)
    if result.returncode:
        raise RuntimeError(f"Windows gateway transport did not reopen after termination: {result.stderr.strip()}")
    print("Windows PID-checked duplex pipe, Winsock listener transfer and job withdrawal passed")


def _session_store_fixture(prefix):
    api = runpy.run_path(str(prefix / "code/elnox_bootstrap.py"))
    store = runpy.run_path(str(prefix / "code/elnox_windows_store.py"))
    windows = api["WindowsReceipt"]()

    def admit():
        return api["_admit"](prefix / "code", "gateway", "fenko")

    return api, store, windows, admit


def _crash_session_writer(prefix):
    api, store, windows, admit = _session_store_fixture(prefix)
    with store["open_store"](windows, admit(), api["_unique_record"], admit) as database:
        with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as connection:
            if connection.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
                raise RuntimeError("crash fixture requires Windows WAL mode")
            connection.execute("CREATE TABLE crash_fixture (payload BLOB)")
            connection.execute("INSERT INTO crash_fixture VALUES (?)", (b"committed",))
            connection.commit()
            wal = database.with_name(database.name + "-wal")
            committed_size = wal.stat().st_size
            connection.execute("PRAGMA cache_size=2")
            connection.execute("BEGIN IMMEDIATE")
            connection.executemany("INSERT INTO crash_fixture VALUES (zeroblob(32768))", [()] * 12)
            if wal.stat().st_size <= committed_size:
                raise RuntimeError("Windows SQLite did not spill interrupted pages to its WAL")
            (prefix / "runtime/sqlite-crash-ready").touch(exist_ok=False)
            sys.stdin.buffer.read(1)


def _verify_wal_crash(prefix, database, arguments):
    marker = prefix / "runtime/sqlite-crash-ready"
    command = [sys.executable, "-I", "-S", "-B", Path(__file__).resolve(), "--crash-session-prefix", prefix]
    with subprocess.Popen(command, cwd=prefix, env=_environment(), stdin=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True) as writer:
        try:
            deadline = time.monotonic() + 15
            while not marker.exists() and writer.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            if writer.poll() is not None:
                raise RuntimeError(f"Windows SQLite crash writer exited early: {writer.stderr.read()}")
            if not marker.exists():
                raise RuntimeError("Windows SQLite crash writer did not reach its open transaction")
            _refused(prefix, "already leased", *arguments)
            writer.kill()
            writer.wait(timeout=15)
        finally:
            if writer.poll() is None:
                writer.kill()
                writer.wait(timeout=15)

    sidecars = [database.with_name(database.name + extension) for extension in ("-wal", "-shm")]
    if not all(path.is_file() for path in sidecars):
        raise RuntimeError("abrupt SQLite exit did not retain WAL and SHM evidence")
    unexpected = database.with_name("state.db-unclassified")
    unexpected.write_bytes(b"preserve unfamiliar crash evidence")
    before = [path.read_bytes() for path in sidecars]
    _refused(prefix, "unrecognized Windows retained session sidecar", *arguments)
    if unexpected.read_bytes() != b"preserve unfamiliar crash evidence" or [p.read_bytes() for p in sidecars] != before:
        raise RuntimeError("Windows SQLite admission modified ambiguous crash evidence")
    unexpected.unlink()

    api, store, windows, admit = _session_store_fixture(prefix)
    with store["open_store"](windows, admit(), api["_unique_record"], admit) as owned:
        _verify_reopening_sidecars(store, windows, owned, tuple(sidecars))
    print("Windows retained WAL and SHM, refused ambiguous crash evidence and recovered the committed row")


def _verify_reopening_sidecars(store, windows, database, sidecars):
    alias = database.with_name("fixture-shm-alias")
    os.link(sidecars[1], alias)
    try:
        def unexpected(_existing):
            raise RuntimeError("a hard-linked SHM reached SQLite initialization")

        try:
            with store["pin_canonical_wal"](windows, database, unexpected):
                raise RuntimeError("a hard-linked SHM was admitted")
        except OSError as exc:
            if "hard-linked file" not in str(exc):
                raise
    finally:
        alias.unlink()

    _verify_sidecar_open_identity_refusal(store, windows, database, sidecars)
    replacement = database.with_name("fixture-replacement")
    replacement.write_bytes(b"unrelated NTFS file")
    with ExitStack() as lifetime:
        def initialize(existing):
            if existing != sidecars:
                raise RuntimeError("Windows did not pin the crash-left sidecars before reopening")
            for sidecar in existing:
                try:
                    replacement.replace(sidecar)
                except PermissionError:
                    continue
                raise RuntimeError(f"Windows replaced {sidecar.name} before SQLite reopened it")
            connection = lifetime.enter_context(closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)))
            if (connection.execute("PRAGMA integrity_check").fetchone() != ("ok",)
                    or connection.execute("SELECT payload FROM crash_fixture").fetchall() != [(b"committed",)]):
                raise RuntimeError("Windows SQLite did not recover exactly its committed row after termination")

        with store["pin_canonical_wal"](windows, database, initialize):
            pass
    replacement.unlink()
    print("Windows refused a hard-linked SHM and rejected replacement of both pinned names before SQLite reopen.")


def _verify_sidecar_open_identity_refusal(store, windows, database, sidecars):
    # Give the live VFS guard the wrong expected ID without changing or dropping
    # either crash-left name. SQLite must never receive the mismatched handle.
    before = tuple(path.read_bytes() for path in sidecars)
    with ExitStack() as pins:
        _, identity = pins.enter_context(windows.checked(sidecars[1], directory=False, share_write=True))
        pins.enter_context(windows.checked(sidecars[0], directory=False, share_write=True))
        expected = dict.fromkeys(sidecars, identity)
        try:
            with store["_guard_sidecar_opens"](windows, expected, pins):
                with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as connection:
                    connection.execute("PRAGMA integrity_check").fetchone()
                raise RuntimeError("SQLite accepted a WAL handle with a different identity")
        except ValueError as exc:
            if "state.db-wal identity changed before SQLite could use it" not in str(exc):
                raise
    if tuple(path.read_bytes() for path in sidecars) != before:
        raise RuntimeError("Windows changed the crash-left files after refusing a mismatched SQLite handle")
    print("Windows rejected a mismatched SQLite WAL handle before handing it to the engine.")


def _verify_initial_sidecar_collision(store, windows, parent, suffix, *, hard_link=False):
    with TemporaryDirectory(prefix="sqlite-creation-", dir=parent) as scratch, ExitStack() as lifetime:
        database = Path(scratch) / "state.db"
        with closing(sqlite3.connect(database)) as connection:  # health: allow HX015 -- disposable collision database
            connection.execute("PRAGMA journal_mode=WAL")
        occupied = database.with_name(database.name + suffix)
        original = database.with_name("fixture-unrelated") if hard_link else occupied
        evidence = b"independently created file"

        def initialize(existing):
            if existing:
                raise RuntimeError("the sidecar collision did not occur after the fresh-store check")
            original.write_bytes(evidence)
            if hard_link:
                os.link(original, occupied)
            # health: allow HX015 -- disposable collision database
            connection = lifetime.enter_context(closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)))
            connection.execute("BEGIN IMMEDIATE")

        try:
            with store["pin_canonical_wal"](windows, database, initialize):
                raise RuntimeError(f"SQLite opened an unexpected {suffix} during initial creation")
        except ValueError as exc:
            if "sidecar open refused" not in str(exc) or getattr(exc.__cause__, "winerror", None) not in {80, 183}:
                raise
        if occupied.read_bytes() != evidence or original.read_bytes() != evidence:
            raise RuntimeError(f"SQLite altered the file that collided with initial {suffix} creation")


def _enroll_fixture_store(prefix, *, wal=False):
    api, store, windows, admit = _session_store_fixture(prefix)
    context = admit()
    home = Path(context["profile_home"])
    database, lock = home / "state.db", home / ".elnox-session-store.lock"
    lock.touch(exist_ok=False)
    with closing(sqlite3.connect(database)) as connection, connection:
        if wal and connection.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
            raise RuntimeError("interruption fixture requires an enrolled WAL database")
        connection.execute("PRAGMA user_version = 1")
    ids = dict(context["directory_ids"])
    with (windows.checked(database, directory=False) as (_, database_id),
          windows.checked(lock, directory=False) as (_, lock_id)):
        record = {"version": 1, **context["identity"], "data_root": str(context["data_root"]),
                  "data_identity": list(ids["data_root"]), "profile_identity": list(ids["profile_home"]),
                  "stage": ".elnox-session-db-" + "1" * 32, "database": list(database_id), "lock": list(lock_id)}
        (home / ".elnox-session-store.json").write_text(json.dumps(record), encoding="utf-8")
    return api, store, windows, context, admit, database


def _verify_session_store(prefix):
    api, store, windows, context, admit, database = _enroll_fixture_store(prefix)
    home = database.parent

    arguments = ("gateway", "--probe-windows-session-lease")
    displaced = home / "original.db"
    with store["open_store"](windows, context, api["_unique_record"], admit) as owned:
        _refused(prefix, "already leased", *arguments)
        try:
            database.rename(displaced)
        except PermissionError:
            pass
        else:
            raise RuntimeError("Windows allowed replacement of the leased database file")
        _verify_partial_wal_refusal(store, windows, owned)
        with closing(sqlite3.connect(owned.as_uri() + "?mode=rw", uri=True)) as connection, connection:
            if connection.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
                raise RuntimeError("leased Windows SQLite did not enter WAL mode")
            connection.execute("PRAGMA user_version = 2")
            connection.commit()
            if not all(database.with_name(database.name + extension).is_file() for extension in ("-wal", "-shm")):
                raise RuntimeError("leased Windows SQLite did not create its expected sidecars")
            _verify_pinned_sidecar_commit(windows, database, connection)
    _verify_store_hard_link(prefix, database, arguments)

    result = _run(prefix, *arguments)
    if result.returncode or json.loads(result.stdout) != {"profile": "fenko", "storage": "ready"}:
        raise RuntimeError(f"retained Windows SQLite store could not reopen: {result.stderr.strip()}")
    with closing(sqlite3.connect(database)) as connection:
        if connection.execute("PRAGMA user_version").fetchone() != (2,):
            raise RuntimeError("Windows SQLite dropped the committed change across lease reopen")
        if connection.execute("SELECT id FROM pinned_wal_probe").fetchall() != [("pinned-wal",)]:
            raise RuntimeError("Windows SQLite did not retain the transaction using pinned sidecars")
    unexpected = home / "state.db-shadow"
    unexpected.touch()
    _refused(prefix, "unrecognized Windows retained session sidecar", *arguments)
    unexpected.unlink()
    database.rename(displaced)
    shutil.copyfile(displaced, database)
    _refused(prefix, "database was replaced", *arguments)
    database.unlink()
    displaced.rename(database)
    print("Windows retained SQLite identity, lock contention, replacement refusal and reopen passed")
    _verify_wal_crash(prefix, database, arguments)
    for suffix in ("-wal", "-shm"):
        _verify_initial_sidecar_collision(store, windows, prefix / "runtime", suffix)
        _verify_initial_sidecar_collision(store, windows, prefix / "runtime", suffix, hard_link=True)
    print("Windows refused SQLite's initial WAL and SHM opens at occupied names, including hard links.")
    _verify_canonical_rollback_refusal(store, windows, prefix / "runtime")


def _verify_canonical_rollback_refusal(store, windows, parent):
    with TemporaryDirectory(prefix="canonical-journal-", dir=parent) as stage:
        database = Path(stage) / "state.db"
        journal = database.with_name("state.db-journal")
        uri = database.as_uri()
        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute("CREATE TABLE fixture (value TEXT)")
            connection.execute("INSERT INTO fixture VALUES ('retained')")
        original = database.read_bytes()

        def initialize(_existing):
            with closing(sqlite3.connect(f"{uri}?mode=rw", uri=True)) as connection:
                if connection.execute("PRAGMA journal_mode").fetchone() != ("delete",):
                    raise RuntimeError("Windows journal fixture was not in rollback mode")
                connection.execute("INSERT INTO fixture VALUES ('refused')")

        try:
            with store["pin_canonical_wal"](windows, database, initialize):
                raise RuntimeError("Windows admitted a rollback journal to the canonical store")
        except ValueError as exc:
            if "Windows canonical store refused a rollback journal open" not in str(exc):
                raise
        if database.read_bytes() != original or journal.exists():
            raise RuntimeError("Windows changed database bytes or left a rollback journal on refusal")
    print("Native canonical SQLite refused rollback journal creation and preserved the existing database bytes.")


def _verify_store_hard_link(prefix, database, arguments):
    alias = database.with_name("fixture-db-alias")
    os.link(database, alias)
    try:
        _refused(prefix, "unexpected object type or hard-linked file", *arguments)
    finally:
        alias.unlink()
    print("Windows refused the enrolled database while a second NTFS hard link existed.")


def _verify_partial_wal_refusal(store, windows, database):
    wal = database.with_name(database.name + "-wal")
    evidence = b"preserve partial crash evidence"
    with wal.open("xb") as stream:
        stream.write(evidence)
    try:
        def refuse_initialize(_existing):
            raise RuntimeError("partial WAL pair reached SQLite initialization")

        try:
            with store["pin_canonical_wal"](windows, database, refuse_initialize):
                raise RuntimeError("partial WAL pair was admitted")
        except ValueError as exc:
            if "complete crash-left WAL pair" not in str(exc):
                raise
        if wal.read_bytes() != evidence:
            raise RuntimeError("Windows changed ambiguous SQLite recovery evidence")
    finally:
        wal.unlink()


def _verify_pinned_sidecar_commit(windows, database, connection):
    sidecars = tuple(database.with_name(database.name + suffix) for suffix in ("-wal", "-shm"))
    with ExitStack() as pins:
        identities = tuple(pins.enter_context(windows.checked(path, directory=False, share_write=True))[1]
                           for path in sidecars)
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("CREATE TABLE pinned_wal_probe (id TEXT PRIMARY KEY)")
        connection.execute("INSERT INTO pinned_wal_probe VALUES (?)", ("pinned-wal",))
        for path in sidecars:
            try:
                path.rename(path.with_suffix(".displaced"))
            except PermissionError:
                continue
            raise RuntimeError(f"Windows allowed replacement of the pinned {path.name} during a transaction")
        connection.commit()
        if connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() != (0, 0, 0):
            raise RuntimeError("SQLite could not checkpoint and truncate the pinned Windows WAL")
        for path, expected in zip(sidecars, identities, strict=True):
            with windows.checked(path, directory=False, share_write=True) as (_, actual):
                if actual != expected:
                    raise RuntimeError(f"SQLite changed the NTFS identity of {path.name} during checkpoint")
    print("NTFS pins kept WAL and SHM identities through SQLite commit and truncate checkpoint.")


def _verify_canonical_store(prefix, source):
    identity = "elnox-windows-" + uuid4().hex
    script = Path(__file__).resolve().with_name("windows_canonical_store.py")
    command = [sys.executable, "-I", "-S", "-B", script, prefix, source.resolve(strict=True)]
    expected = {"session_id": identity, "rows": 2}
    sidecars = None
    for mode in ("write", "restore"):
        result = subprocess.run([*command, mode, identity], cwd=prefix, env=_environment(),
                                capture_output=True, text=True, timeout=35, check=False)
        if result.returncode:
            raise RuntimeError(f"trusted Windows canonical store {mode} failed: {result.stderr.strip()}")
        reply = json.loads(result.stdout)
        identities = reply.pop("sidecars")
        if mode == "write":
            sidecars = identities
            if set(sidecars) != {"state.db-wal", "state.db-shm"} or reply != expected:
                raise RuntimeError("Windows canonical writer did not record the expected committed transcript and pair")
        elif identities != sidecars or reply != {**expected, "profile": "fenko"}:
            raise RuntimeError("Windows canonical reopen changed the retained transcript or sidecar identities")
    print("Trusted Windows canonical writer retained WAL/SHM identities through PASSIVE checkpoint with an active reader, "
          "orderly close and transcript restoration in a fresh process.")


def _terminate_storage_owner(command, prefix, expected, *, include_state=False):
    with subprocess.Popen(command, cwd=prefix, env=_environment(),
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True) as process, ThreadPoolExecutor(max_workers=1) as pool:
        try:
            marker = pool.submit(process.stdout.readline).result(timeout=25)
            if not marker:
                process.wait(timeout=5)
                raise RuntimeError(f"storage owner exited before {expected}: {process.stderr.read()}")
            payload = json.loads(marker)
            state = payload.pop("state", None) if include_state else None
            if (process.poll() is not None or payload != {"interrupted": expected}
                    or (include_state and not isinstance(state, dict))):
                raise RuntimeError(f"storage owner missed its {expected} interruption boundary")
            _refused(prefix, "already leased", "gateway", "--probe-windows-session-lease")
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=10)
        if process.returncode != 1:  # Windows subprocess.kill() uses TerminateProcess(handle, 1).
            raise RuntimeError(f"storage owner did not terminate at {expected}: {process.stderr.read()}")
        return state


def _verify_storage_interruptions(root, source, foreign):
    prefix = root / "Canonical storage interruptions"
    _require_setup(_setup(root, prefix, "--foreign-root", foreign.parent), "windows-installation-published")
    _enroll_fixture_store(prefix, wal=True)
    original_peer = foreign.read_bytes()
    command = [sys.executable, "-I", "-S", "-B", Path(__file__).resolve().with_name("windows_canonical_store.py"),
               prefix, source.resolve(strict=True), "storage", "windows-storage-crash"]

    def stage(name):
        return json.loads(_run_checked_subprocess([*command, "--storage-stage", name], prefix))

    seed = stage("seed")
    for name, expected_columns in (("migration-before", []), ("migration-between", ["billing_mode"])):
        _terminate_storage_owner([*command, "--storage-stage", name], prefix, name)
        if stage("inspect") != {"columns": expected_columns, "version": seed["legacy_version"], "ids": seed["ids"]}:
            raise RuntimeError(f"interrupted {name} left unexpected committed schema or file identities")
    migrated = stage("recover")
    if migrated != {"epoch": seed["epoch"] + 1, "recovered": 0, "pending": [],
                    "turn": seed["turn"], "ids": seed["ids"]}:
        raise RuntimeError("migration successor did not restore the original identities and canonical receipt")
    print("Native Windows interrupted real legacy reconciliation before the first ALTER and between two ALTERs; "
          "the successor recovered the same database, sidecars, transcript and receipt.", flush=True)

    _terminate_storage_owner([*command, "--storage-stage", "checkpoint"], prefix, "checkpoint-write")
    pending = [["checkpoint-unknown", "unknown"], ["checkpoint-follower", "queued"]]
    recovered = stage("recover")
    expected = {"epoch": migrated["epoch"] + 1, "recovered": 1, "pending": pending,
                "turn": seed["turn"], "ids": seed["ids"]}
    if recovered != expected or stage("recover") != {**expected, "epoch": expected["epoch"] + 1, "recovered": 0}:
        raise RuntimeError("checkpoint recovery changed a file identity, receipt, transcript or FIFO state")
    if list(foreign.parent.iterdir()) != [foreign] or foreign.read_bytes() != original_peer:
        raise RuntimeError("canonical storage interruption changed the independent Hermes canary")
    print("Native Windows terminated the trusted owner after a database-page write inside PASSIVE checkpoint; "
          "a fresh lease restored the committed turn and left the unresolved head ahead of its follower.", flush=True)
    _verify_storage_backup(command[:-2], prefix, expected["epoch"] + 1)
    if stage("recover") != {**expected, "epoch": expected["epoch"] + 2, "recovered": 0}:
        raise RuntimeError("canonical backup changed the original database, history or admission state")


def _verify_storage_backup(command, prefix, epoch):
    context = _admitted(prefix, "gateway")

    def backup_args(generation, active_epoch):
        return [*command, "backup", generation, "--backup-epoch", str(active_epoch)]

    def backup_dir(generation):
        return Path(context["runtime_root"]) / f"canonical-backup-{generation}"

    interrupted = uuid4().hex
    _terminate_storage_owner([*backup_args(interrupted, epoch), "--backup-crash"], prefix, "backup-write")
    orphan = backup_dir(interrupted) / "snapshot.partial"
    if not orphan.is_file() or not orphan.stat().st_size or (orphan.parent / "snapshot.sqlite3").exists():
        raise RuntimeError("interrupted backup did not retain only its unpublished staging file")
    orphan_digest = hashlib.sha256(orphan.read_bytes()).digest()

    stale = uuid4().hex
    refused = subprocess.run(backup_args(stale, epoch - 1), cwd=prefix, env=_environment(),
                             capture_output=True, text=True, timeout=25, check=False)
    if (refused.returncode != 1 or "stale Windows backup authority epoch" not in refused.stderr
            or (backup_dir(stale) / "snapshot.sqlite3").exists()):
        raise RuntimeError(f"backup accepted a stale authority: {refused.stderr}")

    generation = uuid4().hex
    published = backup_dir(generation) / "snapshot.sqlite3"
    if json.loads(_run_checked_subprocess(backup_args(generation, epoch), prefix)) != {
            "published": published.name, "epoch": epoch, "native_rename_refusals": True}:
        raise RuntimeError("backup successor did not report the verified snapshot")
    digest = hashlib.sha256(published.read_bytes()).digest()
    repeat = subprocess.run(backup_args(generation, epoch), cwd=prefix, env=_environment(),
                            capture_output=True, text=True, timeout=25, check=False)
    if (repeat.returncode != 1 or "FileExistsError" not in repeat.stderr
            or hashlib.sha256(published.read_bytes()).digest() != digest
            or hashlib.sha256(orphan.read_bytes()).digest() != orphan_digest
            or list(published.parent.iterdir()) != [published]):
        raise RuntimeError("backup retry changed a published snapshot or an interrupted stage")
    print("Native Windows interrupted SQLite backup during a staged page write, refused stale or repeated publication, "
          "rejected a substituted stage and existing destination, and published an independent canonical snapshot.", flush=True)


def _run_checked_subprocess(command, cwd):
    process = subprocess.run(command, cwd=cwd, env=_environment(), capture_output=True, text=True, timeout=35, check=False)
    if process.returncode:
        raise RuntimeError(f"native storage stage failed: {process.stderr.strip()}")
    return process.stdout


def _verify_confinement(prefix, native_assets, foreign, canonical, storage_source, peer_fixture):
    code = prefix / "code"
    api = runpy.run_path(str(code / "elnox_bootstrap.py"))
    context = api["_admit"](code, "desktop", "fenko")
    runtime = Path(context["runtime_root"])
    generation = runtime / f"confinement-{uuid4().hex}"
    launcher = generation / "launcher.exe"
    worker = generation / "worker.exe"
    scratch = generation / "scratch"
    with (api["_windows_desktop_lease"](code, context) as windows,
          windows.checked(code / api["RECEIPT"], directory=False)):
        print(f"Native worker test launching under SID {windows.principal}; Windows build {sys.getwindowsversion().build}.")
        if api["_admit"](code, "desktop", "fenko") != context:
            raise RuntimeError("receipt changed before the confinement generation was admitted")
        generation.mkdir(mode=0o700)
        scratch.mkdir(mode=0o700)
        (generation / "reference").mkdir(mode=0o700)
        with ExitStack() as pins:
            pins.enter_context(windows.checked(generation, directory=True))
            pins.enter_context(windows.checked(scratch, directory=True, share_write=True))
            for (native_image, digest), image in zip(native_assets, (launcher, worker), strict=True):
                with native_image.open("rb") as source, image.open("xb") as target:
                    shutil.copyfileobj(source, target)
                pins.enter_context(windows.checked(image, directory=False))
                with image.open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                        raise RuntimeError(f"Windows confinement fixture {image.name} differs from its build digest")
            failures = []
            try:
                _run_confinement(launcher, worker, scratch, foreign)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                failures.append(exc)
            try:
                _verify_provider_substitution(launcher, worker, generation, windows, foreign)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                failures.append(exc)
            try:
                _verify_provider_streams(launcher, worker, generation, windows, foreign)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                failures.append(exc)
            try:
                _verify_supervisor_withdrawal(launcher, worker, generation, windows, foreign)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                failures.append(exc)
            try:
                _verify_confined_listener(launcher, worker, generation, windows, foreign)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                failures.append(exc)
            runtime_probe = runpy.run_path(str(Path(__file__).with_name("windows_runtime_probe.py")))
            try:
                epoch_fixture = (partial(_verify_durable_epoch, prefix, storage_source.resolve(strict=True), peer_fixture)
                                 if storage_source else None)
                runtime_probe["verify_runtime"](launcher, generation, windows, code, code / api["RECEIPT"], foreign,
                                                canonical, _python_provider, _verify_python_listener, epoch_fixture)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                failures.append(exc)
            if storage_source:
                try:
                    _verify_canonical_store(prefix, storage_source)
                except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
                    failures.append(exc)
                try:
                    _verify_storage_interruptions(prefix.parent, storage_source, foreign)
                except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
                    failures.append(exc)
                try:
                    maintenance = runpy.run_path(str(Path(__file__).with_name("windows_maintenance_cases.py")))
                    maintenance["verify"](prefix.parent, storage_source, foreign)
                except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
                    failures.append(exc)
            if failures:
                raise ExceptionGroup("Native confinement verification failed", failures)


def _verify_provider_substitution(launcher, worker, generation, windows, foreign):
    scratch = generation / "provider-substitution"
    scratch.mkdir(mode=0o700)
    approved_proof = uuid4().hex

    def capture_unapproved_request(listener):
        connection, _ = listener.accept()
        with connection:
            connection.settimeout(3)
            connection.sendall(uuid4().hex.encode("ascii"))
            return connection.recv(2)

    with (windows.checked(scratch, directory=True, share_write=True),
          socket.socket(socket.AF_INET, socket.SOCK_STREAM) as provider,
          ThreadPoolExecutor(max_workers=1) as pool):
        provider.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        provider.bind(("127.0.0.1", 0))
        provider.listen(1)
        provider.settimeout(10)
        port = str(provider.getsockname()[1])
        received = pool.submit(capture_unapproved_request, provider)
        result = subprocess.run(
            [launcher, worker, scratch, foreign, port, f"elnox.fixture.{uuid4().hex}", port, approved_proof],
            cwd=launcher.parent, env=_environment(), capture_output=True, text=True, timeout=30, check=False,
        )
        if (result.returncode != 1
                or "serve the authenticated streaming provider probe failed (Win32 result 5)" not in result.stderr):
            raise RuntimeError(f"substitution probe did not reach provider authentication\n{result.stderr}")
        if received.result():
            raise RuntimeError("broker sent a request to a substituted provider")
    print("The broker refused a substituted provider before sending its test request.")


def _provider_request(connection, proof):
    connection.settimeout(5)
    connection.sendall(proof.encode("ascii"))
    with connection.makefile("rb") as request:
        size = int.from_bytes(request.read(2), "big")
        if size != len(_PROMPT) or request.read(size) != _PROMPT:
            raise RuntimeError("provider received an unexpected broker request")


def _send_provider_stream(connection, chunks):
    for chunk in chunks:
        # Deliberately split the length header from its payload.
        connection.sendall(len(chunk).to_bytes(2, "big"))
        connection.sendall(chunk)


def _canonical_provider_reply(context):
    if context == [["user", "Name?"]]:
        return (b"Fen", b"ko")
    if context == [["user", "Name?"], ["assistant", "Fenko"], ["user", "Again?"]]:
        return (b"Fenko", b" again")
    return (b"History missing",)


def _canonical_provider_rounds(listener, proof, withdrawn, viewer_lost):
    for turn in ("Name?", "Stop?", "Drop?", "Again?", "Lose?", "Next?"):
        connection, _ = listener.accept()
        with connection:
            connection.settimeout(5)
            connection.sendall(proof.encode("ascii"))
            with connection.makefile("rb") as request:
                size = int.from_bytes(request.read(2), "big")
                if not 1 <= size <= 128:
                    raise RuntimeError("canonical provider request exceeded its envelope")
                context = json.loads(request.read(size))
            expected_context = [["user", turn]] if turn == "Name?" else [
                ["user", "Name?"], ["assistant", "Fenko"], ["user", turn]]
            if turn in {"Lose?", "Next?"}:
                expected_context[2:2] = [["user", "Again?"], ["assistant", "Fenko again"]]
            if context != expected_context:
                raise RuntimeError("canonical provider did not receive the exact retained context")
            if turn == "Drop?":
                _send_provider_stream(connection, (b"Incomplete",))
                continue
            if turn == "Stop?":
                _send_provider_stream(connection, (b"Partial",))
                if connection.recv(1):
                    raise RuntimeError("cancelled provider still accepted input")
                continue
            if turn == "Lose?":
                _send_provider_stream(connection, (b"Uncommitted",))
                try:
                    if connection.recv(1):
                        raise RuntimeError("provider accepted data after loss of its trusted owner")
                except ConnectionResetError:
                    pass  # Winsock may reset an abruptly closed native broker socket.
                withdrawn.set()
                continue
            if turn == "Next?":
                _send_provider_stream(connection, (b"Fenko", b" again", b""))
                continue
            chunks = _canonical_provider_reply(context)
            if turn == "Name?":
                _send_provider_stream(connection, chunks[:1])
                if not viewer_lost.wait(timeout=6):
                    raise RuntimeError("initial WebSocket viewer did not receive its live provider delta and disconnect")
                chunks = chunks[1:]
            _send_provider_stream(connection, (*chunks, b""))


def _exercise_stream(listener, proof, scenario):
    connection, _ = listener.accept()
    with connection:
        _provider_request(connection, proof)
        if scenario == "disconnect":
            return
        if scenario == "stream":
            _send_provider_stream(connection, (*_STREAM, b""))
            return
        if scenario == "duplicate-end":
            _send_provider_stream(connection, (b"", b""))
        elif scenario == "oversized":
            connection.sendall((129).to_bytes(2, "big"))
        elif scenario in {"cancel", "stale-cancel", "worker-exit"}:
            _send_provider_stream(connection, _STREAM[:1])
        # For the hung provider, send no bytes and observe bounded withdrawal.
        try:
            if connection.recv(1):
                raise RuntimeError(f"provider socket for {scenario} carried data after the request")
        except ConnectionResetError:
            if scenario != "duplicate-end":
                raise


@contextmanager
def _python_provider():
    proof = uuid4().hex
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as provider, ThreadPoolExecutor(max_workers=1) as pool:
        provider.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        provider.bind(("127.0.0.1", 0))
        provider.listen(1)
        provider.settimeout(10)
        serving = pool.submit(_exercise_stream, provider, proof, "stream")
        yield provider.getsockname()[1], proof, serving


def _attestation(output, prefix):
    for line in output:
        if line.startswith(prefix):
            return line.strip().removeprefix(prefix)
    raise RuntimeError(f"supervisor did not report {prefix.strip()}")


@contextmanager
def _live_worker(windows, pid, *, terminate=False, inherit=False):
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = (w.DWORD, w.BOOL, w.DWORD)
    kernel.OpenProcess.restype = w.HANDLE
    kernel.WaitForSingleObject.argtypes = (w.HANDLE, w.DWORD)
    kernel.WaitForSingleObject.restype = w.DWORD
    rights = 0x100000 | (0x0001 if terminate else 0)  # SYNCHRONIZE and optional PROCESS_TERMINATE
    handle = kernel.OpenProcess(rights, inherit, pid)
    if not handle:
        raise c.WinError(c.get_last_error())
    try:
        if kernel.WaitForSingleObject(handle, 0) != 258:  # WAIT_TIMEOUT means still running.
            raise RuntimeError(f"expected a live native worker {pid}")
        yield kernel, handle
    finally:
        windows.close(handle)


def _verify_supervisor_withdrawal(launcher, worker, generation, windows, foreign):
    scratch = generation / "provider-supervisor-exit"
    scratch.mkdir(mode=0o700)
    proof = uuid4().hex
    sent = Event()

    def wait_for_withdrawal(provider):
        connection, _ = provider.accept()
        with connection:
            _provider_request(connection, proof)
            _send_provider_stream(connection, _STREAM[:1])
            sent.set()
            try:
                if connection.recv(1):
                    raise RuntimeError("terminated supervisor left the broker able to send bytes")
            except ConnectionResetError:
                pass  # Forced process termination can reset the connected socket.

    with (windows.checked(scratch, directory=True, share_write=True),
          socket.socket(socket.AF_INET, socket.SOCK_STREAM) as provider, ThreadPoolExecutor(max_workers=2) as pool):
        provider.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        provider.bind(("127.0.0.1", 0))
        provider.listen(1)
        provider.settimeout(8)
        port = str(provider.getsockname()[1])
        serving = pool.submit(wait_for_withdrawal, provider)
        command = [launcher, worker, scratch, foreign, port, f"elnox.fixture.{uuid4().hex}", port, proof, "11"]
        with subprocess.Popen(command, cwd=launcher.parent, env=_environment(), text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            try:
                pid = int(pool.submit(_attestation, process.stdout, "ELNOX_BROKER_CHILD pid=").result(timeout=8))
                with _live_worker(windows, pid) as (kernel, handle):
                    if not sent.wait(timeout=5):
                        raise RuntimeError("did not prove an active provider stream")
                    process.kill()
                    process.wait(timeout=8)
                    if kernel.WaitForSingleObject(handle, 8000) != 0:
                        raise RuntimeError("broker worker survived its supervisor's termination")
                serving.result()
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=8)
    print("Terminating the broker supervisor closed the provider socket and signaled the exact native worker.")


def _verify_confined_listener(launcher, worker, generation, windows, foreign):
    scratch = generation / "confined-listener"
    scratch.mkdir(mode=0o700)
    command = [launcher, worker, scratch, foreign, "0", f"elnox.fixture.{uuid4().hex}", "0", uuid4().hex, "13"]
    pid = _exchange_confined_listener(command, scratch, windows)
    print(f"Confined worker {pid} imported, served and withdrew the original Windows loopback listener.")


def _exchange_confined_listener(command, scratch, windows):
    with (windows.checked(scratch, directory=True, share_write=True),
          subprocess.Popen(command, cwd=command[0].parent, env=_environment(), text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process,
          ThreadPoolExecutor(max_workers=1) as pool):
        try:
            ready = pool.submit(_attestation, process.stdout, "ELNOX_CONFINED_LISTENER ")
            pid, port = (int(field.split("=", 1)[1]) for field in ready.result(timeout=10).split())
            if not _listener_is_listed(port):
                raise RuntimeError("Windows omitted the admitted endpoint from its live listener table")
            address = "127.0.0.1", port
            with socket.create_connection(address, timeout=2) as peer:
                peer.sendall(b"Q")
                peer.shutdown(socket.SHUT_WR)
                if peer.recv(2) != b"A" or peer.recv(1):
                    raise RuntimeError("the imported listener returned invalid probe bytes")
            if process.wait(timeout=5):
                raise RuntimeError("the confined listener did not close after serving its probe")
            _require_listener_withdrawal(port)
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
            native = _listener_worker_report(scratch)
            raise RuntimeError(f"confined listener transfer failed: {exc}\n{process.stderr.read()}{native}") from exc
    return pid


def _listener_worker_report(scratch):
    return "\n".join(path.read_text(encoding="utf-8") for name in ("worker-trace", "runtime-report")
                     if (path := scratch / name).is_file())


def _verify_python_listener(launcher, runtime, generation, windows, foreign, installation):
    def command(scratch, scenario, mode="listener", instance=None):
        return [launcher, f"--python-{mode}", runtime / "pythonw.exe", runtime, scratch, foreign,
                f"elnox.listener.{instance or uuid4().hex}", str(scenario)]

    scratch = generation / "python-listener"
    scratch.mkdir(mode=0o700)
    pid = _exchange_confined_listener(command(scratch, 0), scratch, windows)
    report = _listener_worker_report(scratch)
    if "CPython accepted and replied on the imported listener" not in report:
        raise RuntimeError(f"missing Python listener proof: {report}")
    print(f"Confined Python worker {pid} imported, served and withdrew the original Windows listener.", flush=True)

    cases = {
        1: ("stale", "listener offer version, generation, port or size differs"),
        2: ("short", "truncated listener offer"),
        3: ("replay", "unexpected data after the single listener offer"),
        4: ("wrong-port", "imported socket differs"),
        5: ("not-listening", "imported socket differs"),
        6: ("wrong-process", "listener offer names a different worker process"),
        7: ("invalid-share", "empty serialized Winsock descriptor"),
        8: ("wrong-address", "imported socket differs"),
    }
    for scenario, (name, expected) in cases.items():
        scratch = generation / ("python-listener-" + name)
        scratch.mkdir(mode=0o700)
        with windows.checked(scratch, directory=True, share_write=True):
            result = subprocess.run(command(scratch, scenario), cwd=launcher.parent, env=_environment(),
                                    capture_output=True, text=True, timeout=15, check=False)
        report = _listener_worker_report(scratch)
        if (result.returncode != 1 or "ELNOX_CONFINED_LISTENER" in result.stdout
                or expected not in report or "CPython imported" in report):
            raise RuntimeError(f"Python listener did not refuse {name}\n{result.stdout}{result.stderr}{report}")
        print(f"Confined CPython refused a {name} listener offer before custody acknowledgement.", flush=True)

    for attempt in (1, 2):
        scratch = generation / f"python-iocp-{attempt}"
        scratch.mkdir(mode=0o700)
        pid = _exchange_confined_listener(command(scratch, 0, "iocp"), scratch, windows)
        report = _listener_worker_report(scratch)
        if ("IOCP woke repeatedly from an idle native wait" not in report
                or "IOCP cancelled a pending accept and served the original listener with AcceptEx" not in report):
            raise RuntimeError(f"missing Windows asynchronous listener proof: {report}")
        print(f"Confined Python worker {pid} verified IOCP wakeup, AcceptEx cancellation, response and withdrawal.")

    stale = previous = None
    for attempt in (1, 2):
        scratch = generation / f"python-asgi-{attempt}"
        scratch.mkdir(mode=0o700)
        nonce = uuid4().hex
        stale, current = _verify_asgi_readiness(command(scratch, 0, "asgi", nonce), scratch, windows,
                                                nonce, installation, stale)
        if current == previous:
            raise RuntimeError("fresh confined server repeated the previous canonical instance")
        previous = current
    scratch = generation / "python-asgi-supervisor-exit"
    scratch.mkdir(mode=0o700)
    nonce = uuid4().hex
    _verify_asgi_readiness(command(scratch, 0, "asgi", nonce), scratch, windows,
                           nonce, installation, stale, abrupt=True)

    for endpoint in ("worker", "supervisor"):
        scratch = generation / f"python-listener-interrupt-{endpoint}"
        scratch.mkdir(mode=0o700)
        nonce = uuid4().hex
        _verify_interrupted_transfer(command(scratch, 9, instance=nonce), scratch, windows, nonce, endpoint)


def _probe_http(port, ticket=None, *, method="GET", path="/api/profiles/active", headers=None, body=None):
    sent = dict(headers or {})
    if ticket is not None:
        sent["X-Hermes-Gateway-Ticket"] = ticket
    with closing(HTTPConnection("127.0.0.1", port, timeout=2)) as client:
        client.request(method, path, body=body, headers=sent)
        with closing(client.getresponse()) as response:
            return response.status, dict(response.getheaders()), response.read(4096)


def _check_asgi_requests(port, grants, nonce, installation, stale, epoch=None):
    first, second, wrong_purpose, unused = grants
    negatives = (
        (None, {}, 401), ("invalid", {}, 401), (wrong_purpose, {}, 401),
        (first, {"method": "POST"}, 405), (first, {"headers": {"Host": "elsewhere"}}, 401),
        (first, {"headers": {"Origin": ""}}, 401), (first, {"headers": {"X-Forwarded-For": "127.0.0.1"}}, 401),
        (first, {"body": b"x"}, 401), (first, {"path": "/api/profiles/active?profile=echo"}, 401),
        (first, {"path": "/api/status"}, 404), (first, {"path": "/api/ws"}, 404),
    )
    if stale is not None:
        negatives += ((stale, {}, 401),)
    for ticket, arguments, expected in negatives:
        if _probe_http(port, ticket, **arguments)[0] != expected:
            raise RuntimeError(f"canonical readiness returned the wrong refusal for {arguments or 'unauthorized grant'}")
    if _probe_http(port, first, headers={"X-Too-Large": "x" * 5000})[0] not in {400, 431}:
        raise RuntimeError("canonical readiness accepted oversized request headers")
    with socket.create_connection(("127.0.0.1", port), timeout=2) as malformed:
        malformed.sendall(b"GET / HTTP/1.1\r\nmalformed header\r\n\r\n")
        with malformed.makefile("rb") as wire:
            if not wire.readline(100).startswith(b"HTTP/1.1 400"):
                raise RuntimeError("canonical readiness accepted malformed HTTP")

    instance = _read_asgi_profile(port, first, nonce, installation, epoch)
    if _probe_http(port, first)[0] != 401 or _read_asgi_profile(port, second, nonce, installation, epoch) != instance:
        raise RuntimeError("canonical profile readiness reused a ticket or changed instance")
    return unused, instance


def _verify_diagnostic_websocket(runtime, lock, viewer_lost, port, grants, epoch):
    from itertools import count

    probe = runpy.run_path(str(Path(__file__).resolve().with_name("windows_runtime_probe.py")))
    inventory = probe["_locked_wheels"](lock)["websockets"]
    wheel = runtime / inventory["url"].rsplit("/", 1)[1]
    if wheel.stat().st_size != inventory["size"] or "sha256:" + hashlib.sha256(wheel.read_bytes()).hexdigest() != inventory["hash"]:
        raise RuntimeError("native diagnostic client wheel differs from uv.lock")
    sys.path.insert(0, str(wheel))
    try:
        from websockets.exceptions import ConnectionClosedError, InvalidStatus
        from websockets.sync.client import connect
    finally:
        sys.path.remove(str(wheel))

    protocol = "hermes-gateway-v1"
    url = f"ws://127.0.0.1:{port}/api/ws"
    request_ids = count(1)

    def socket_for(ticket, **options):
        return connect(url, subprotocols=[protocol, f"hermes-gateway-ticket.{ticket}"], proxy=None,
                       compression=None, open_timeout=3, close_timeout=1, **options)

    def refused(ticket, **options):
        try:
            with socket_for(ticket, **options):
                raise RuntimeError("Windows diagnostic accepted an invalid upgrade")
        except InvalidStatus as exc:
            if exc.response.status_code not in {400, 403}:
                raise

    def rpc(client, method, params, *, error=None):
        rid = next(request_ids)
        client.send(json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}))
        for _ in range(12):
            reply = json.loads(client.recv(timeout=3))
            if reply.get("method") != "event":
                break
        if reply.get("id") != rid or reply.get("jsonrpc") != "2.0":
            raise RuntimeError("diagnostic WebSocket returned the wrong RPC envelope")
        if error is not None:
            if reply.get("error", {}).get("data", {}).get("reason") != error:
                raise RuntimeError(f"diagnostic WebSocket did not refuse {method} with {error}")
            return None
        if "result" not in reply:
            raise RuntimeError(f"diagnostic WebSocket refused {method}: {reply.get('error')}")
        return reply["result"]

    ticket, reconnect = grants[2:]
    request_id, question, answer = {
        1: ("turn-one", "Name?", "Fenko"),
        2: ("cancel", "Stop?", None),
        4: ("turn-two", "Again?", "Fenko again"),
    }[epoch.epoch]
    refused(grants[0])
    refused(ticket, origin="https://unrelated.invalid")
    refused(ticket, additional_headers={"Host": "unrelated.invalid"})
    with socket_for(ticket) as viewer:
        description = rpc(viewer, "runtime.describe", {})
        if (viewer.subprotocol, description["profile_id"], description["instance_id"], description["authority_epoch"]) != (
                protocol, epoch.profile, epoch.instance, epoch.epoch):
            raise RuntimeError("Windows WebSocket upgraded to a different diagnostic authority")
        rows = rpc(viewer, "session.list", {"scope": "stored"})["sessions"]
        if len(rows) != 1:
            raise RuntimeError("Windows WebSocket did not expose its one bound Fenko session")
        session = {"session_id": rows[0]["session_id"]}
        before = rpc(viewer, "session.resume", {**session, "display_projection": True})
        rpc(viewer, "shell.exec", {}, error="unknown_method")
        turn = rpc(viewer, "prompt.submit", {**session, "input_id": request_id, "text": question})
        if turn["status"] != "started" or turn["authority_epoch"] != epoch.epoch:
            raise RuntimeError("Windows WebSocket did not start one canonical admission")
        if epoch.epoch in {1, 2}:
            first_delta = "Fen" if epoch.epoch == 1 else "Partial"
            for _ in range(8):
                notification = json.loads(viewer.recv(timeout=3))
                event = notification.get("params", {})
                if (notification.get("method") == "event" and event.get("type") == "message.delta"
                        and event.get("payload", {}).get("text") == first_delta):
                    break
            else:
                raise RuntimeError("confirmed viewer did not receive a live, canonical provider delta")
        if epoch.epoch == 2:
            execution = turn["execution_generation"]
            rpc(viewer, "session.interrupt", {**session, "execution_generation": execution + 1}, error="stale_generation")
            if rpc(viewer, "session.interrupt", {**session, "execution_generation": execution})["status"] != "interrupted":
                raise RuntimeError("diagnostic WebSocket did not request cancellation for the live generation")
        viewer.socket.shutdown(socket.SHUT_RDWR)
        if epoch.epoch == 1:
            viewer_lost.set()

    refused(ticket)
    cursor = {**session, "replay_epoch": before["replay_epoch"], "last_sequence": before["last_sequence"]}
    with socket_for(reconnect) as successor:
        _verify_reconnected_viewer(partial(rpc, successor), cursor, before, question, answer)
        replayed = rpc(successor, "prompt.submit", {**session, "input_id": request_id, "text": question})
        expected_outcome = "interrupted" if answer is None else "completed"
        if replayed["admission_id"] != turn["admission_id"] or replayed["outcome"] != expected_outcome:
            raise RuntimeError("native WebSocket receipt replay did not return the committed turn")
        successor.send("x" * 4097)
        try:
            successor.recv(timeout=3)
        except ConnectionClosedError as exc:
            if exc.rcvd is None or exc.rcvd.code != 1009:
                raise
        else:
            raise RuntimeError("native WebSocket accepted an oversized frame")
    print(f"Native canonical WebSocket epoch {epoch.epoch} verified ticket redemption, viewer loss, ordered event replay, "
          "and the exact retained provider turn.", flush=True)


def _verify_reconnected_viewer(rpc, cursor, before, question, answer):
    for _ in range(12):
        replay = rpc("session.events.since", cursor)
        events = replay["events"]
        if any(event["type"] == "message.complete" for event in events):
            break
        time.sleep(0.1)
    else:
        raise RuntimeError("viewer loss prevented canonical completion from reaching replay")
    sequences = [event["seq"] for event in events]
    deltas = [event["payload"]["text"] for event in events if event["type"] == "message.delta"]
    terminals = [event for event in events if event["type"] == "message.complete"]
    delivered = deltas == ["Partial"] if answer is None else len(deltas) >= 2 and "".join(deltas) == answer
    if replay["snapshot_required"] or sequences != sorted(set(sequences)) or len(terminals) != 1 or not delivered:
        raise RuntimeError("WebSocket replay lost ordering, a provider delta or the single terminal event")
    after = rpc("session.resume", {"session_id": cursor["session_id"], "display_projection": True})
    for projection in ("messages", "display_messages"):
        messages = after[projection]
        if answer is None:
            preserved = messages == before[projection]
        else:
            preserved = messages[:-2] == before[projection] and [
                (row["role"], row["content"]) for row in messages[-2:]] == [("user", question), ("assistant", answer)]
        if not preserved:
            raise RuntimeError("native WebSocket reconnect changed the canonical transcript")


def _read_asgi_profile(port, ticket, nonce, installation, epoch=None):
    status, headers, raw = _probe_http(port, ticket)
    body = json.loads(raw)
    scope = "confined-readiness-probe" if epoch is None else "confined-runner-profile-probe"
    if (status != 200 or body.get("active") != "fenko" or body.get("current") != "fenko"
            or headers.get("x-elnox-generation") != nonce or headers.get("x-elnox-installation") != installation
            or headers.get("x-elnox-scope") != scope):
        raise RuntimeError(f"canonical profile readiness reported the wrong admission (HTTP {status})")
    if epoch is not None and (headers.get("x-elnox-authority-epoch") != str(epoch.epoch)
                              or body.get("instance_id") != epoch.instance):
        raise RuntimeError("canonical profile read did not use the trusted durable epoch and instance")
    return body["instance_id"]


def _listener_address(stdout, marker):
    worker, bound_port = _attestation(stdout, marker).split()
    return int(worker.removeprefix("pid=")), int(bound_port.removeprefix("port="))


def _asgi_attestation(stdout):
    worker, port = _listener_address(stdout, "ELNOX_CONFINED_LISTENER ")
    packed = _attestation(stdout, "ELNOX_FIXTURE_GRANTS ")
    if len(packed) != 4 * 43:
        raise RuntimeError("readiness fixture received an incomplete grant set")
    return (worker, port,
            [packed[index:index + 43] for index in range(0, len(packed), 43)])


class _TcpListener(c.Structure):
    _fields_ = [(name, w.DWORD) for name in ("state", "local_address", "local_port", "remote_address",
                                            "remote_port", "owner_pid")]


def _listener_owners(port):
    read_table = c.WinDLL("iphlpapi").GetExtendedTcpTable
    read_table.argtypes = (c.c_void_p, c.POINTER(w.DWORD), w.BOOL, w.ULONG, c.c_int, w.ULONG)
    read_table.restype = w.DWORD
    length = w.DWORD()
    table = None
    for _ in range(4):
        # TCP_TABLE_OWNER_PID_LISTENER measures native listening state even when a direct connect times out.
        error = read_table(table, c.byref(length), False, socket.AF_INET, 3, 0)
        if error != 122:  # ERROR_INSUFFICIENT_BUFFER, including growth between the two reads
            break
        table = c.create_string_buffer(length.value)
    if error:
        raise c.WinError(error)
    count = w.DWORD.from_buffer(table).value
    entries = (_TcpListener * count).from_buffer(table, c.sizeof(w.DWORD))
    return {entry.owner_pid for entry in entries if socket.ntohs(entry.local_port & 0xffff) == port}


def _listener_is_listed(port):
    return bool(_listener_owners(port))


def _require_listener_withdrawal(port):
    if _listener_is_listed(port):
        raise RuntimeError("Windows still reports the transferred listener after worker shutdown")


def _remove_fixture_container(nonce):
    userenv = c.WinDLL("userenv")
    userenv.DeleteAppContainerProfile.argtypes = (w.LPCWSTR,)
    userenv.DeleteAppContainerProfile.restype = c.c_long
    result = userenv.DeleteAppContainerProfile(f"elnox.listener.{nonce}")
    if result < 0:
        raise RuntimeError(f"deleting the killed supervisor's test container returned 0x{result & 0xffffffff:08x}")


def _require_listener_exclusive(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as duplicate:
        duplicate.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            duplicate.bind(("127.0.0.1", port))
        except OSError as exc:
            if exc.winerror not in {10013, 10048}:  # WSAEACCES, WSAEADDRINUSE
                raise
        else:
            raise RuntimeError("a second socket acquired the pending listener address")


def _interrupt_transfer(process, pool, windows, endpoint):
    pid, port = pool.submit(_listener_address, process.stdout, "ELNOX_PENDING_LISTENER ").result(timeout=5)
    with _live_worker(windows, pid, terminate=endpoint == "worker") as (kernel, handle):
        if not _listener_is_listed(port):
            raise RuntimeError("the pending supervisor listener is absent from the Windows listener table")
        _require_listener_exclusive(port)
        if endpoint == "worker":
            kernel.TerminateProcess.argtypes = (w.HANDLE, w.UINT)
            kernel.TerminateProcess.restype = w.BOOL
            if not kernel.TerminateProcess(handle, 1):
                raise c.WinError(c.get_last_error())
        else:
            process.kill()
        if kernel.WaitForSingleObject(handle, 5000) != 0:
            raise RuntimeError("native worker survived interrupted listener custody")
    output, errors = process.communicate(timeout=5)
    if endpoint == "worker" and (process.returncode != 1 or "Win32 result 109" not in errors):
        raise RuntimeError(f"supervisor did not report broken transfer after worker exit: {errors}")
    if "ELNOX_CONFINED_LISTENER " in output:
        raise RuntimeError("an incomplete transfer acknowledged listener custody")
    _require_listener_withdrawal(port)


def _verify_interrupted_transfer(command, scratch, windows, nonce, endpoint):
    with (windows.checked(scratch, directory=True, share_write=True),
          subprocess.Popen(command, cwd=command[0].parent, env=_environment(), text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process,
          ThreadPoolExecutor(max_workers=1) as pool):
        try:
            _interrupt_transfer(process, pool, windows, endpoint)
            if endpoint == "supervisor":
                _remove_fixture_container(nonce)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
    print(f"Terminating the {endpoint} during partial listener transfer withdrew the listener without acknowledgement.")


def _terminate_asgi_supervisor(process, windows, pid, port, grant, nonce, installation):
    with _live_worker(windows, pid) as (kernel, handle):
        _read_asgi_profile(port, grant, nonce, installation)
        process.kill()
        process.wait(timeout=5)
        if kernel.WaitForSingleObject(handle, 5000) != 0:
            raise RuntimeError("canonical readiness worker survived its supervisor's termination")
    _require_listener_withdrawal(port)
    _remove_fixture_container(nonce)
    print(f"Terminating the authenticated ASGI supervisor signaled worker {pid} and withdrew its listener.")


def _verify_asgi_readiness(command, scratch, windows, nonce, installation, stale, *, abrupt=False, epoch=None,
                           startupinfo=None, stop_storage=None, websocket_client=None, observer=None, after_viewer=None):
    started = time.monotonic()
    overlap_hold = scratch / "coexistence-hold" if command[1] == "--python-epoch-overlap" else None
    if overlap_hold is not None:
        overlap_hold.touch(exist_ok=False)
    with (windows.checked(scratch, directory=True, share_write=True),
          subprocess.Popen(command, cwd=command[0].parent, env=_environment(), text=True,
                           stdin=subprocess.PIPE if epoch is not None else subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startupinfo) as process,
          ThreadPoolExecutor(max_workers=1) as pool):
        try:
            if epoch is not None:
                process.stdin.buffer.write(epoch.encode())
                process.stdin.close()
            pid, port, grants = pool.submit(_asgi_attestation, process.stdout).result(timeout=10)
            startup_ms = round((time.monotonic() - started) * 1000)
            if not _listener_is_listed(port):
                raise RuntimeError("the authenticated endpoint is absent from the Windows listener table")
            if abrupt:
                _terminate_asgi_supervisor(process, windows, pid, port, grants[0], nonce, installation)
                return None
            if observer is not None:
                observer(process.pid, pid, port)
            if websocket_client is not None:
                try:
                    websocket_client(port, grants, epoch)
                except Exception as exc:
                    raise RuntimeError("native diagnostic WebSocket exchange failed") from exc
                if after_viewer is not None and overlap_hold is None:
                    after_viewer()
            if stop_storage is not None:
                with _live_worker(windows, pid) as (kernel, handle):
                    _read_asgi_profile(port, grants[0], nonce, installation, epoch)
                    stop_storage()
                    exit_code = process.wait(timeout=5)
                    worker_wait = kernel.WaitForSingleObject(handle, 0)
                    diagnostics = process.stderr.read()
                    if (exit_code != 1 or worker_wait != 0
                            or "trusted storage owner lifetime failed (Win32 result 1067)" not in diagnostics):
                        raise RuntimeError(f"storage loss returned supervisor={exit_code}, worker wait={worker_wait}\n"
                                           f"{diagnostics}")
                _require_listener_withdrawal(port)
                print("Terminating the trusted storage owner withdrew the real runner and its listener.")
                return grants[-1], epoch.instance
            result = _check_asgi_requests(port, grants, nonce, installation, stale, epoch)
            if overlap_hold is not None:
                try:
                    after_viewer()
                    if _probe_http(port)[0] != 401:
                        raise RuntimeError("the live elnox listener lost authorization during stock restart")
                finally:
                    overlap_hold.unlink()
            if process.wait(timeout=6):
                raise RuntimeError("canonical readiness server did not drain")
            _require_listener_withdrawal(port)
            report = _listener_worker_report(scratch)
            if epoch is not None:
                construction = next((line for line in report.splitlines()
                                     if line.startswith("real GatewayRunner profile construction completed in ")), None)
                if construction is None:
                    raise RuntimeError("worker did not report the real runner construction")
                print(construction)
            if "probe revoked grants and withdrew the listener" not in report:
                raise RuntimeError("worker did not report canonical readiness withdrawal")
        except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
            raise RuntimeError(f"Windows canonical ASGI readiness failed: {exc}\n{process.stderr.read()}"
                               f"\n{_listener_worker_report(scratch)}") from exc
    print(f"Confined Windows ASGI served authenticated canonical profile readiness and shut down; ready in {startup_ms} ms.")
    return result


def _epoch_command(prefix, source, nonce):
    script = Path(__file__).resolve().with_name("windows_canonical_store.py")
    return [sys.executable, "-I", "-S", "-B", script, prefix, source, "authority", nonce]


@contextmanager
def _trusted_epoch(prefix, source, install_id, nonce, protocol, recovery, provider):
    import msvcrt

    command = _epoch_command(prefix, source, nonce)
    if recovery is not None:
        command.extend(("--recovery", recovery))
    command.extend(("--provider-broker", *provider))
    started = time.monotonic()
    with (subprocess.Popen(command, cwd=prefix, env=_environment(), stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE) as owner,
          ThreadPoolExecutor(max_workers=1) as pool):
        forced = False

        def interrupt():
            nonlocal forced
            owner.kill()
            owner.wait(timeout=5)
            forced = True

        try:
            raw = pool.submit(owner.stdout.read, protocol["OFFER_SIZE"]).result(timeout=20)
            if owner.poll() is not None or len(raw) != protocol["OFFER_SIZE"]:
                raise RuntimeError("trusted storage exited before handing off its durable epoch")
            epoch = protocol["EpochOffer"].decode(raw, installation=install_id, generation=nonce)
            print(f"Trusted canonical epoch {epoch.epoch} ready in {round((time.monotonic() - started) * 1000)} ms.")
            handles = (msvcrt.get_osfhandle(owner.stdin.fileno()), msvcrt.get_osfhandle(owner.stdout.fileno()))
            for handle in handles:
                os.set_handle_inheritable(handle, True)
            try:
                yield epoch, owner.pid, interrupt, handles
            finally:
                for handle in handles:
                    os.set_handle_inheritable(handle, False)
        except (OSError, RuntimeError, ValueError) as exc:
            if owner.poll() is None:
                owner.kill()
                owner.wait(timeout=5)
            raise RuntimeError(f"trusted Fenko epoch/worker acceptance failed: {exc}\n"
                               f"{owner.stderr.read().decode('utf-8', errors='replace')}") from exc
        finally:
            owner.stdin.close()
            try:
                code = owner.wait(timeout=5)
            except subprocess.TimeoutExpired:
                owner.kill()
                owner.wait(timeout=5)
                raise
        if not forced and (code or owner.stdout.read(1)):
            raise RuntimeError(f"trusted storage did not close its lease cleanly: {owner.stderr.read()!r}")


def _reject_contending_epoch(prefix, source):
    result = subprocess.run(_epoch_command(prefix, source, uuid4().hex), cwd=prefix, env=_environment(),
                            stdin=subprocess.DEVNULL, capture_output=True, timeout=10, check=False)
    if result.returncode != 1 or result.stdout or b"Windows retained session store is already leased" not in result.stderr:
        raise RuntimeError(f"a competing Windows owner did not refuse on the enrolled store lease: {result.stderr!r}")
    print("An overlapping trusted storage attempt was refused before publishing an epoch.")


def _verify_durable_epoch(prefix, source, peer_fixture, launcher, runtime, generation, windows, foreign, installation):
    proof = uuid4().hex
    if _canonical_provider_reply([["user", "Again?"]]) == (b"Fenko", b" again"):
        raise RuntimeError("canonical provider fixture answered the follow-up without history")
    if peer_fixture is not None:
        peer_fixture.capture("before epoch 1", peer_fixture.before_epoch, 1)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener, ThreadPoolExecutor(max_workers=1) as pool:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(95 if peer_fixture is not None else 35)
        endpoint = (launcher, str(listener.getsockname()[1]), proof)
        withdrawn, viewer_lost = Event(), Event()
        probe = pool.submit(_canonical_provider_rounds, listener, proof, withdrawn, viewer_lost)
        try:
            _exercise_durable_epochs(prefix, source, launcher, runtime, generation, windows, foreign, installation,
                                     endpoint, withdrawn, viewer_lost, peer_fixture)
            probe.result(timeout=5)
        finally:
            listener.close()


def _exercise_durable_epochs(prefix, source, launcher, runtime, generation, windows, foreign, installation, provider,
                             withdrawn, viewer_lost, peer_fixture):
    protocol = runpy.run_path(str(SOURCE / "elnox_windows_epoch.py"))

    previous = stale = transcript = None
    histories = {}
    stages = (None, "seed", "verify", "reopen", "reopen", "turn-crash", "turn-recover", "reopen")
    for attempt, recovery in enumerate(stages, start=1):
        if peer_fixture is not None and attempt != 1:
            peer_fixture.capture(f"before epoch {attempt}", peer_fixture.before_epoch, attempt)
        scratch = generation / f"python-epoch-{attempt}"
        scratch.mkdir(mode=0o700)
        nonce = uuid4().hex
        with (_trusted_epoch(prefix, source, installation, nonce, protocol, recovery, provider) as (epoch, pid, interrupt, handles),
              _live_worker(windows, pid, inherit=True) as (_, watch)):
            mode = "--python-epoch-overlap" if peer_fixture is not None and attempt == 4 else "--python-epoch"
            cmd = [launcher, mode, runtime / "pythonw.exe", runtime, scratch, foreign,
                   f"elnox.listener.{nonce}", str(watch), *(str(handle) for handle in handles)]
            startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [watch, *handles]})
            if previous is not None:
                if epoch.epoch != previous.epoch + 1 or epoch.instance == previous.instance:
                    raise RuntimeError("fresh trusted storage generation did not advance its durable epoch and instance")
                if recovery in {"verify", "turn-recover"}:
                    if epoch.recovered != 1:
                        raise RuntimeError("fresh trusted storage did not recover the interrupted canonical admission")
                    _reject_stale_epoch(cmd, generation, windows, startup, previous)
            stop = interrupt if recovery == "seed" else None
            if recovery == "turn-crash":
                stop = partial(_stop_provider_owner, interrupt, withdrawn)
            websocket_client = (partial(_verify_diagnostic_websocket, runtime, SOURCE / "uv.lock", viewer_lost)
                                if attempt in {1, 2, 4} else None)
            observer = after_viewer = None
            if peer_fixture is not None:
                observer = partial(peer_fixture.capture, f"live epoch {attempt}", peer_fixture.observe, attempt, pid)
                after_viewer = partial(peer_fixture.capture, f"after viewer epoch {attempt}", peer_fixture.after_viewer, attempt)
            stale, _ = _verify_asgi_readiness(cmd, scratch, windows, nonce, installation, stale, epoch=epoch,
                                             startupinfo=startup, stop_storage=stop, websocket_client=websocket_client,
                                             observer=observer, after_viewer=after_viewer)
            report = _listener_worker_report(scratch).splitlines()
            digest = _attestation(report, "trusted canonical transcript digest ")
            if transcript is not None and digest != transcript:
                raise RuntimeError("the confined runner read different canonical transcript bytes after restart")
            transcript = digest
            _verify_provider_history(report, attempt, histories)
            if recovery is None:
                _reject_contending_epoch(prefix, source)
            previous = epoch
        if peer_fixture is not None:
            peer_fixture.capture(f"after epoch {attempt}", peer_fixture.after_epoch, attempt)
    print("Confined profile readiness advanced after storage-owner death and refused a previous-generation epoch offer.")
    print("The confined runner created canonical sessions, refused a foreign profile row, and restored the exact transcript.")
    print("The successor cleared the interrupted routing marker and preserved the canonical FIFO fence.")
    print("The trusted successor recovered the owned local receipt and adopted its durable compression target.")
    print("The confined runner resolved the recovered route through the real trusted SessionAuthority.")
    print("Canonical FIFO blocked a successor until authorized discard, then claimed and returned that exact successor.")
    print("A fourth generation listed the closed compressed session and restored its exact retained transcript.")
    print("Windows refused replacement of the crash-left WAL pair before SQLite reopened and during its live lease.")
    print("Native diagnostic grants refused foreign epochs, purposes, installations, generations and replay.")
    print("Trusted canonical Fenko turns streamed and settled through the native provider broker with retained context.")
    print("Canonical cancellation and provider disconnect preserved the prior transcript without committing partial replies.")
    print("Native owner death withdrew an active provider, fenced its interrupted admission and preserved queued FIFO work.")
    print(f"Exact completed Fenko receipt preserved across worker death: {histories['terminal-receipt']}")


def _stop_provider_owner(interrupt, withdrawn):
    if withdrawn.is_set():
        raise RuntimeError("provider exited before the trusted owner was terminated")
    interrupt()
    if not withdrawn.wait(timeout=4):
        raise RuntimeError("the native broker retained its provider socket after owner death")


def _verify_provider_history(report, attempt, histories):
    stages = {1: ("first",), 4: ("first", "both", "terminal-receipt"), 5: ("both", "terminal-receipt"),
              6: ("both", "terminal-receipt"), 7: ("both", "after-recovery", "terminal-receipt"),
              8: ("after-recovery", "terminal-receipt")}
    for stage in stages.get(attempt, ()):
        digest = _attestation(report, f"trusted canonical provider history {stage} ")
        if histories.setdefault(stage, digest) != digest:
            raise RuntimeError(f"canonical provider {stage} changed across authority generations")


def _reject_stale_epoch(command, generation, windows, startup, previous):
    scratch = generation / f"{command[4].name}-stale"
    scratch.mkdir(mode=0o700)
    rejected = [*command[:4], scratch, command[5], f"elnox.listener.{uuid4().hex}", *command[7:]]
    with windows.checked(scratch, directory=True, share_write=True):
        result = subprocess.run(rejected, cwd=command[0].parent, env=_environment(), startupinfo=startup,
                                input=previous.encode(), capture_output=True, timeout=15, check=False)
    report = _listener_worker_report(scratch)
    if (result.returncode != 1 or b"ELNOX_CONFINED_LISTENER" in result.stdout
            or "epoch offer does not match the installation and generation" not in report):
        raise RuntimeError(f"confined runtime did not refuse a previous-generation storage offer: {report}")


def _verify_provider_streams(launcher, worker, generation, windows, foreign):
    scenarios = {"stream": 1, "cancel": 2, "stale": 3, "malformed": 4, "disconnect": 5,
                 "hung": 6, "oversized": 7, "duplicate-end": 8, "stale-cancel": 9, "worker-exit": 10}
    for scenario, mode in scenarios.items():
        scratch = generation / ("provider-" + scenario)
        scratch.mkdir(mode=0o700)
        proof = uuid4().hex
        with (windows.checked(scratch, directory=True, share_write=True),
              socket.socket(socket.AF_INET, socket.SOCK_STREAM) as provider, ThreadPoolExecutor(max_workers=1) as pool):
            provider.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            provider.bind(("127.0.0.1", 0))
            provider.listen(1)
            provider.settimeout(8)
            port = str(provider.getsockname()[1])
            unexpected = scenario in {"stale", "malformed"}
            serving = None if unexpected else pool.submit(_exercise_stream, provider, proof, scenario)
            result = subprocess.run([launcher, worker, scratch, foreign, port, f"elnox.fixture.{uuid4().hex}",
                                     port, proof, str(mode)], cwd=launcher.parent, env=_environment(),
                                    capture_output=True, text=True, timeout=25, check=False)
            if unexpected:
                if result.returncode != 1 or "streaming provider probe failed (Win32 result 13)" not in result.stderr:
                    raise RuntimeError(f"broker did not refuse {scenario}: {result.stderr}")
                provider.setblocking(False)
                try:
                    accepted, _ = provider.accept()
                except BlockingIOError:
                    pass
                else:
                    accepted.close()
                    raise RuntimeError(f"{scenario} channel reached the provider")
            else:
                serving.result()
                if scenario == "worker-exit":
                    if result.returncode != 1 or "streaming provider probe failed (Win32 result 109)" not in result.stderr:
                        raise RuntimeError(f"broker did not withdraw after its worker exited: {result.stderr}")
                elif result.returncode or "bounded broker stream reached its expected terminal frame" not in (
                        scratch / "worker-trace").read_text(encoding="ascii"):
                    raise RuntimeError(f"{scenario} stream did not settle: {result.stderr}")
        print(f"Confined provider stream verified: {scenario}.", flush=True)


def _run_confinement(launcher, worker, scratch, foreign):
    expected = foreign.read_bytes()
    reference = scratch.parent / "reference"

    def reference_connect(port, *expected_codes):
        result = subprocess.run(
            [worker, "--network-reference", str(port)], cwd=reference, env=_environment(), timeout=5, check=False,
        )
        if result.returncode not in expected_codes:
            raise RuntimeError(f"ordinary Windows reference returned {result.returncode}, expected {expected_codes}")
        return result.returncode

    def provider_exchange(listener, proof):
        _exercise_stream(listener, proof, "stream")

    with (socket.socket(socket.AF_INET, socket.SOCK_STREAM) as unauthorized,
          socket.socket(socket.AF_INET, socket.SOCK_STREAM) as unavailable,
          socket.socket(socket.AF_INET, socket.SOCK_STREAM) as provider,
          ThreadPoolExecutor(max_workers=1) as pool):
        unavailable.bind(("127.0.0.1", 0))
        unavailable_result = reference_connect(unavailable.getsockname()[1], 10061, 10060)
        print(f"Ordinary reference reached a bound address without a listener: Winsock {unavailable_result}.")
        unauthorized.bind(("127.0.0.1", 0))
        unauthorized.listen(1)
        unauthorized.settimeout(3)
        host, port = unauthorized.getsockname()
        print(f"Loopback listener ready pid={os.getpid()} endpoint={host}:{port} Windows build={sys.getwindowsversion().build}")
        reference_connect(port, 0)
        unauthorized.accept()[0].close()
        provider.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        provider.bind(("127.0.0.1", 0))
        provider.listen(1)
        provider.settimeout(10)
        proof = uuid4().hex
        approved_exchange = pool.submit(provider_exchange, provider, proof)
        result = subprocess.run(
            [launcher, worker, scratch, foreign, str(port), f"elnox.fixture.{uuid4().hex}",
             str(provider.getsockname()[1]), proof],
            cwd=launcher.parent, env=_environment(), capture_output=True, text=True, timeout=45, check=False,
        )
        print(result.stdout.strip(), flush=True)
        if approved_exchange.done() and approved_exchange.exception() is None:
            print("Owned provider authenticated and served the framed broker request.")
        unauthorized.setblocking(False)
        try:
            accepted, _ = unauthorized.accept()
        except BlockingIOError:
            print("Loopback listener received no confined connection.")
        else:
            accepted.close()
            raise RuntimeError("loopback listener accepted an unapproved connection from the confined probe")
        unauthorized.settimeout(3)
        reference_connect(port, 0)
        unauthorized.accept()[0].close()
    print((reference / "worker-trace").read_text(encoding="ascii").strip())
    trace = scratch / "worker-trace"
    evidence = trace.read_text(encoding="ascii") if trace.is_file() else ""
    if result.returncode:
        raise RuntimeError(
            f"AppContainer confinement fixture exited {result.returncode}\n{result.stderr}{evidence}"
        )
    if ({path.name for path in scratch.iterdir()} != {"worker-ok", "worker-trace"}
            or (scratch / "worker-ok").read_bytes() != b"confined"
            or "bounded broker stream reached its expected terminal frame\n" not in evidence
            or not evidence.endswith("loopback connection denied\n")):
        raise RuntimeError("confined worker did not demonstrate its expected scratch write")
    if foreign.read_bytes() != expected:
        raise RuntimeError("confined worker changed the unrelated canary")
    print(evidence.strip())


def verify_source_install(root, *, native_assets=None, canonical=None, storage_source=None, stock_root=None):
    peer = root / "Windows Hermes"
    peer.mkdir(mode=0o700)
    survivor = peer / "config.yaml"
    sentinel = b"# independent stock Hermes state\n"
    survivor.write_bytes(sentinel)
    prefix = root / "Private elnox"
    peer_arg = ("--foreign-root", peer)
    if stock_root is not None:
        live_peer = root / "Stock Hermes live peer"
        live_peer.mkdir(mode=0o700)
        peer_arg += ("--foreign-root", live_peer)
    attempted_peer = peer / "blocked elnox"
    conflict = _setup(root, attempted_peer, environment={**os.environ, "HERMES_DESKTOP_USER_DATA_DIR": str(peer)})
    if conflict.returncode != 1 or "overlaps a foreign root" not in conflict.stderr or attempted_peer.exists():
        raise RuntimeError(f"Windows setup accepted the stock desktop override: {conflict.stderr}")
    interrupted = _setup(root, prefix, *peer_arg, interrupted=True)
    if interrupted.returncode != 73 or prefix.exists():
        raise RuntimeError(f"interrupted installation published a prefix: {interrupted.stderr}")
    stages = list(root.glob(".elnox-windows-stage-*"))
    if len(stages) != 1 or not (stages[0] / "code/.elnox-install.json").is_file():
        raise RuntimeError("interruption did not reach the prepublication boundary")

    _require_setup(_setup(root, prefix, *peer_arg), "windows-installation-published")
    context = _admitted(prefix, "desktop")
    data = prefix / "elnox"
    profiles = data / "profiles"
    expected = ["fenko", "scout", "echo", "null"]
    marker = json.loads((data / ".elnox-default-agents.json").read_bytes())
    if (marker["defaults"] != expected or sorted(p.name for p in profiles.iterdir()) != sorted(expected)
            or context["profile"] != "fenko" or context["home_agent"] != "fenko"
            or context["identity"]["principal"] != marker["principal"]
            or Path(context["desktop_user_data"]) != prefix / "desktop-state"
            or _admitted(prefix, "gateway")["profile"] != "fenko"
            or any((profiles / name / ".env").read_bytes() for name in expected)):
        raise RuntimeError("Windows source setup did not install the protected Fenko roster and desktop scope")
    _refused(prefix, "the backend probe requires admitted Linux desktop startup",
             "desktop", "--profile", "fenko", "--probe-session-backend")
    _refused(prefix, "owned gateway requires an admitted Linux fixture profile",
             "desktop", "--profile", "fenko", "--owned-gateway", "0", "0", "0", "0")
    _refused(prefix, "packaged commands require verified native platform tests",
             "cli", "--product-command", "--", "chat", "--prompt", "Disposable fixture")
    print("Windows receipt admission keeps canonical desktop and text execution gated")
    _verify_lease(prefix, context)
    _verify_gateway_transport(prefix, context)
    _verify_session_store(prefix)
    if native_assets is not None:
        _verify_native_pair(root, prefix, native_assets, survivor, canonical, storage_source, stock_root)

    changed = profiles / "echo/config.yaml"
    changed.write_bytes(b'{"operator_edit": true}\n')
    state = prefix / "desktop-state"
    (state / "sentinel").write_text("desktop state survives setup", encoding="utf-8")
    _require_setup(_setup(root, prefix, *peer_arg), "windows-installation-verified")
    if (_admitted(prefix, "desktop") != context or changed.read_bytes() != b'{"operator_edit": true}\n'
            or (state / "sentinel").read_text(encoding="utf-8") != "desktop state survives setup"
            or survivor.read_bytes() != sentinel or list(peer.iterdir()) != [survivor]
            or list(root.glob(".elnox-windows-stage-*")) != stages):
        raise RuntimeError("repeat Windows setup changed retained, interrupted, or peer state")

    disabled = profiles / "fenko/.elnox-disabled"
    disabled.touch()
    _refused(prefix, "permanent home agent is disabled", "desktop")
    disabled.unlink()
    home = profiles / "fenko"
    home.rename(profiles / "old-home")
    home.mkdir(mode=0o700)
    _refused(prefix, "directory changed after resolution", "desktop")
    home.rmdir()
    (profiles / "old-home").rename(home)

    state.rename(prefix / "previous-desktop-state")
    _refused(prefix, "desktop_user_data:", "desktop", "--profile", "default")
    state.mkdir(mode=0o700)
    _refused(prefix, "desktop_user_data:", "desktop")


def _verify_native_pair(root, prefix, native_assets, survivor, canonical, storage_source, stock_root):
    if stock_root is None:
        _verify_confinement(prefix, native_assets, survivor, canonical, storage_source, None)
        return

    def reject_peer(home):
        attempted = home / "blocked-elnox"
        result = _setup(root, attempted, "--foreign-root", home)
        if result.returncode != 1 or "overlaps a foreign root" not in result.stderr or attempted.exists():
            raise RuntimeError(f"Windows setup accepted a live stock profile: {result.stderr}")
        alias = root / "stock-profile-junction"
        cmd = Path(os.environ["SystemRoot"]) / "System32/cmd.exe"
        subprocess.run([cmd, "/d", "/c", "mklink", "/j", alias, home],
                       capture_output=True, check=True, timeout=10)
        try:
            if not alias.is_junction() or alias.resolve(strict=True) != home.resolve(strict=True):
                raise RuntimeError("the stock profile junction did not target the live peer")
            refused = _setup(root, alias / "blocked-elnox", "--foreign-root", home)
            if refused.returncode != 1 or "reparse point" not in refused.stderr or attempted.exists():
                raise RuntimeError(f"Windows setup accepted a junction to the stock peer: {refused.stderr}")
        finally:
            # Remove only the NTFS junction. The target is the live peer's profile.
            alias.rmdir()
        print("Windows install refused both the live stock profile and a native junction alias.", flush=True)

    fixture = runpy.run_path(str(Path(__file__).with_name("windows_live_coexistence.py")))
    with fixture["coexistence"](stock_root, prefix, _listener_owners, _require_listener_exclusive, reject_peer) as pair:
        errors = []
        try:
            _verify_confinement(prefix, native_assets, survivor, canonical, storage_source, pair)
        except Exception as exc:
            errors.append(exc)
        try:
            pair.finish()
        except RuntimeError as exc:
            errors.append(exc)
        if errors:
            raise ExceptionGroup("Windows native acceptance results", errors)


def _windows_window(root, electron, bundle):
    peer = root / "window-hermes-peer"
    peer.mkdir()
    sentinel = peer / "keep.txt"
    sentinel.write_bytes(b"independent Hermes state")
    prefix = root / "window-install"
    _require_setup(_setup(root, prefix, "--foreign-root", peer), "windows-installation-published")
    context = _admitted(prefix, "desktop")
    runtime = prefix / "code/desktop-runtime"
    app = runtime / "resources/app"
    shutil.copytree(electron, runtime)
    shutil.copytree(bundle, app)
    (app / "package.json").write_bytes(b'{"name":"elnox","version":"0.0.0","main":"electron-main.cjs"}\n')
    assets = (runtime / "electron.exe", app / "electron-main.cjs", app / "probe-preload.cjs")

    def checksum(entry):
        with entry.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()

    args = ("desktop", "--launch-windows-desktop-window", *(checksum(entry) for entry in assets))
    invalid = (*args[:-1], "0" * 64)
    _refused(prefix, "differs from its pin", *invalid)

    def validate(raw):
        payload = json.loads(raw)
        uid = context["identity"]["installation_id"]
        state = Path(context["desktop_user_data"])
        if (payload["profile"] != "fenko" or payload["installation_id"] != uid or payload["sandboxed"] is not True
                or Path(payload["user_data"]) != state
                or Path(payload["partition_storage"]) != state / "Partitions" / f"elnox-{uid}"):
            raise RuntimeError(f"unexpected Windows native desktop evidence: {payload}")
        return payload

    def run():
        result = subprocess.run(_launcher(prefix, args), cwd=prefix, env=_environment(), capture_output=True,
                                text=True, check=False, timeout=65)
        if result.returncode:
            raise RuntimeError(f"native Windows Electron probe failed ({result.returncode}): {result.stderr.strip()}")
        validate(result.stdout)

    run()
    _kill_supervisor(prefix, args, "--windows-desktop-window-hold", validate)
    run()
    if list(peer.iterdir()) != [sentinel] or sentinel.read_bytes() != b"independent Hermes state":
        raise RuntimeError("Windows desktop changed the Hermes peer")
    print("Windows sandboxed Electron, owned partition, contention, launcher death and restart passed")


def _kill_supervisor(prefix, args, hold, validate, *, stdin=subprocess.DEVNULL):
    command = _launcher(prefix, (*args, hold))
    with (subprocess.Popen(command, cwd=prefix, env=_environment(), stdin=stdin,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as supervisor,
          ThreadPoolExecutor(max_workers=1) as reader):
        output = reader.submit(lambda: next((line for line in supervisor.stdout if line.strip()), ""))
        try:
            line = output.result(timeout=50)
            if not line:
                raise RuntimeError(f"owned child never became ready: {supervisor.stderr.read()}")
            evidence = validate(line)
            kernel = c.WinDLL("kernel32", use_last_error=True)
            kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
            kernel.OpenProcess.restype = w.HANDLE
            kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
            kernel.WaitForSingleObject.restype = w.DWORD
            kernel.CloseHandle.argtypes = [w.HANDLE]
            kernel.CloseHandle.restype = w.BOOL
            child = kernel.OpenProcess(0x100000, False, evidence["pid"])  # SYNCHRONIZE
            if not child:
                raise c.WinError(c.get_last_error())
            try:
                _refused(prefix, "already leased", *args)
                if kernel.WaitForSingleObject(child, 0) != 258:  # WAIT_TIMEOUT
                    raise RuntimeError("owned child left before the launcher termination check")
                supervisor.kill()
                supervisor.wait(timeout=15)
                if kernel.WaitForSingleObject(child, 15000) != 0:
                    raise RuntimeError("Windows did not stop the child after its supervisor died")
            finally:
                kernel.CloseHandle(child)
        finally:
            if supervisor.poll() is None:
                supervisor.kill()
                supervisor.wait(timeout=15)
    return evidence


def _verify_sqlite_candidate(root, extension_digest):
    import _sqlite3

    library = Path(sys.base_prefix) / "DLLs"
    extension = library / "_sqlite3.pyd"
    dll = library / "sqlite3.dll"
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.GetModuleHandleW.argtypes = [w.LPCWSTR]
    kernel.GetModuleHandleW.restype = w.HMODULE
    kernel.GetModuleFileNameW.argtypes = [w.HMODULE, w.LPWSTR, w.DWORD]
    kernel.GetModuleFileNameW.restype = w.DWORD
    module = kernel.GetModuleHandleW(dll.name)
    path = c.create_unicode_buffer(32768)
    length = kernel.GetModuleFileNameW(module, path, len(path)) if module else 0
    if not (0 < length < len(path) and Path(path.value).resolve(strict=True) == dll.resolve(strict=True)
            and Path(_sqlite3.__file__).resolve(strict=True) == extension.resolve(strict=True)):
        raise RuntimeError("SQLite resolved outside the approved interpreter DLL directory")
    if (hashlib.sha256(extension.read_bytes()).hexdigest() != extension_digest
            or hashlib.sha256(dll.read_bytes()).hexdigest() !=
            "4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea"):
        raise RuntimeError("SQLite engine or CPython extension differs from the diagnostic inventory")
    if sys.version_info[:3] != (3, 13, 17) or sqlite3.sqlite_version != "3.54.1":
        raise RuntimeError("SQLite must run in the pinned Windows CPython 3.13.17 diagnostic")
    source_id, options = _exercise_sqlite_candidate(root)
    with closing(sqlite3.connect(Path("sqlite-legacy.db").resolve(strict=True).as_uri() + "?mode=ro", uri=True)) as legacy:
        if (legacy.execute("PRAGMA integrity_check").fetchone() != ("ok",)
                or legacy.execute("SELECT content FROM transcript").fetchall() != [("legacy Fenko",)]):
            raise RuntimeError("SQLite candidate failed to read the stock runtime's committed database")
    print(f"SQLite candidate loaded {dll} with {extension} SHA-256 {extension_digest}")
    print(f"SQLite candidate CPython 3.13.17 SQLite 3.54.1 source {source_id}; options {sorted(options)}")
    print("SQLite candidate passed JSON, FTS5, WAL, checkpoint, rollback, backup reopen and legacy read.")


def _exercise_sqlite_candidate(root):
    original, backup = root / "candidate.db", root / "candidate-backup.db"
    with closing(sqlite3.connect(original)) as conn, closing(sqlite3.connect(backup)) as copy:
        source_id, valid = conn.execute("SELECT sqlite_source_id(), json_valid('{}')").fetchone()
        options = {row[0] for row in conn.execute("PRAGMA compile_options")}
        if (not valid or not {"ENABLE_FTS5", "THREADSAFE=1"}.issubset(options)
                or source_id != "2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76"
                or conn.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",)):
            raise RuntimeError("SQLite candidate did not report the expected source and capabilities")
        conn.execute("CREATE VIRTUAL TABLE transcript USING fts5(content)")
        conn.execute("INSERT INTO transcript VALUES ('Fenko')")
        conn.commit()
        conn.execute("INSERT INTO transcript VALUES ('uncommitted')")
        conn.rollback()
        if conn.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() != (0, 0, 0):
            raise RuntimeError("SQLite candidate could not checkpoint the disposable WAL")
        conn.backup(copy)
    with closing(sqlite3.connect(backup)) as copy:
        if (copy.execute("PRAGMA integrity_check").fetchone() != ("ok",)
                or copy.execute("SELECT content FROM transcript WHERE transcript MATCH 'Fenko'").fetchall() != [("Fenko",)]
                or copy.execute("SELECT COUNT(*) FROM transcript").fetchone() != (1,)):
            raise RuntimeError("SQLite candidate did not restore the checkpointed committed records")
    return source_id, options


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--electron-dir", type=Path)
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--confined-worker", type=Path)
    parser.add_argument("--worker-digest")
    parser.add_argument("--confinement-launcher", type=Path)
    parser.add_argument("--launcher-digest")
    parser.add_argument("--canonical-archive", type=Path)
    parser.add_argument("--canonical-digest")
    parser.add_argument("--canonical-wheelhouse", type=Path)
    parser.add_argument("--storage-source", type=Path)
    parser.add_argument("--sqlite-candidate-extension")
    parser.add_argument("--stock-root", type=Path)
    parser.add_argument("--crash-session-prefix", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("a native unelevated Windows test account is required")
    if args.crash_session_prefix:
        _crash_session_writer(args.crash_session_prefix)
        return
    if bool(args.electron_dir) != bool(args.bundle):
        parser.error("the native window fixture requires both prepared asset directories")
    images = (args.confinement_launcher, args.launcher_digest, args.confined_worker, args.worker_digest)
    if any(images) and not all(images):
        parser.error("the confinement fixture requires both prepared images and their SHA-256 digests")
    native_assets = ((images[0], images[1]), (images[2], images[3])) if all(images) else None
    canonical_inputs = (args.canonical_archive, args.canonical_digest, args.canonical_wheelhouse)
    if bool(native_assets) != all(canonical_inputs) or (any(canonical_inputs) and not all(canonical_inputs)):
        parser.error("native confinement requires a canonical source archive, its SHA-256 digest and the locked wheelhouse")
    canonical = (*canonical_inputs, SOURCE / "uv.lock") if native_assets else None
    if args.storage_source and not native_assets:
        parser.error("canonical storage verification requires the native fixture")
    if args.stock_root and not args.storage_source:
        parser.error("stock coexistence requires the native canonical storage fixture")
    with TemporaryDirectory(prefix="elnox-windows-admission-") as scratch:
        root = Path(scratch).resolve(strict=True)
        if args.sqlite_candidate_extension:
            _verify_sqlite_candidate(root, args.sqlite_candidate_extension)
        if args.stock_root:
            stock = runpy.run_path(str(Path(__file__).with_name("windows_stock_hermes.py")))
            try:
                stock["verify_stock"](args.stock_root, root / "Hermes qualification")
            except (OSError, RuntimeError, ValueError, AssertionError, subprocess.TimeoutExpired) as exc:
                stock_failure = exc
                print(f"Native stock Hermes qualification failed: {exc}", flush=True)
            else:
                stock_failure = None
        else:
            stock_failure = None
        verify(root)
        if args.electron_dir:
            _windows_window(root, args.electron_dir, args.bundle)
        verify_source_install(root, native_assets=native_assets, canonical=canonical, storage_source=args.storage_source,
                              stock_root=args.stock_root if stock_failure is None else None)
        if stock_failure:
            raise RuntimeError("native stock Hermes qualification failed") from stock_failure
    print("Windows receipt admission and source installation checks passed")


if __name__ == "__main__":
    main()
