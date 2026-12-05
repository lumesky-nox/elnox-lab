"""Exercise canonical Fenko persistence in the trusted native fixture."""

import argparse
import asyncio
from contextlib import ExitStack, closing, contextmanager, nullcontext, redirect_stdout
import ctypes as c
from ctypes import wintypes as w
from dataclasses import asdict
from datetime import UTC, datetime
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4


CONVERSATION = (("user", "Fenko Windows storage fixture"), ("assistant", "Retained canonical reply"))
_RECOVERY_STARTED = "started-before-owner-loss"
_RECOVERY_FOLLOWER = "queued-before-owner-loss"
_RECOVERY_CANCEL = "cancel-after-owner-loss"
_RECOVERY_MARKER = {"active_turn_token": "interrupted-turn",
                    "active_turn_started_at": "2026-01-01T00:00:00+00:00"}
_LOCAL_PRINCIPAL = "elnox-local-recovery-fixture"
_LOCAL_REQUEST = "before-owner-loss"
_LIVE_REQUEST = "active-live-authority"
_PROVIDER_REQUEST = "trusted-text-provider"
_LEGACY_COLUMNS = ("billing_mode", "prompt_cache_clock")
_MAINTENANCE_SESSION = "windows-maintenance-evidence"


def _assert_replacement_refused(paths):
    for path in paths:
        try:
            path.rename(path.with_suffix(".displaced"))
        except PermissionError:
            continue
        raise RuntimeError(f"live {path.name} could be replaced during canonical persistence")


@contextmanager
def _open_canonical_writer(windows, database, scope, pin_wal, *, before_open=None):
    from persistence_assembly import open_leased_sqlite_writer

    with ExitStack() as resources:
        store = None

        def initialize(existing):
            nonlocal store
            if before_open is not None:
                before_open(existing)
            store = resources.enter_context(open_leased_sqlite_writer(scope, database))

        with pin_wal(windows, database, initialize, close=resources.close) as sidecars:
            yield store, sidecars


def _write(windows, database, session_id, pin_wal):
    from persistence_assembly import profile_scope

    scope = profile_scope(home=database.parent)
    with _open_canonical_writer(windows, database, scope, pin_wal) as (store, sidecars):
        _assert_replacement_refused(sidecars)
        identities = _sidecar_identities(windows, database)
        _checkpoint_with_reader(store, database, session_id)
        if _sidecar_identities(windows, database) != identities:
            raise RuntimeError("Windows changed a pinned sidecar during PASSIVE checkpoint")
    return {"session_id": session_id, "rows": len(CONVERSATION), "sidecars": identities}


def _sidecar_identities(windows, database):
    identities = {}
    for suffix in ("-wal", "-shm"):
        path = database.with_name(database.name + suffix)
        with windows.checked(path, directory=False, share_write=True) as (_, identity):
            identities[path.name] = list(identity)
    return identities


def _checkpoint_with_reader(store, database, session_id):
    uri = database.as_uri()
    checkpoint = "PRAGMA wal_checkpoint(PASSIVE)"
    with closing(sqlite3.connect(f"{uri}?mode=rw", uri=True)) as writer:
        with closing(sqlite3.connect(f"{uri}?mode=ro", uri=True)) as reader:
            reader.execute("BEGIN")
            before = reader.execute("SELECT COUNT(*) FROM messages").fetchone()
            _write_transcript(store, session_id)
            busy, logged, copied = writer.execute(checkpoint).fetchone()
            if busy or not 0 <= copied < logged or reader.execute("SELECT COUNT(*) FROM messages").fetchone() != before:
                raise RuntimeError("Windows PASSIVE checkpoint did not stop at the active reader's snapshot")
        busy, logged, copied = writer.execute(checkpoint).fetchone()
        if busy or not 0 < logged == copied:
            raise RuntimeError("Windows PASSIVE checkpoint did not finish after the reader closed")


def _write_transcript(store, session_id, *, subject=None):
    from persistence.conversation.sessions import NewSession

    store.sessions.create(NewSession(session_id, "local", profile_name="fenko", user_id=subject))
    _append_fixture_transcript(store, session_id)
    store.sessions.end(session_id, "desktop_close")


def _append_fixture_transcript(store, session_id):
    from persistence.conversation.messages import NewMessage

    batch = store.messages.append_batch(session_id, (
        NewMessage(*CONVERSATION[0]), NewMessage(*CONVERSATION[1], finish_reason="stop"),
    ))
    if batch.inserted != len(CONVERSATION):
        raise RuntimeError("canonical writer did not commit both transcript rows")


def _restore(database, session_id):
    from persistence_assembly import open_persistence_reader

    with open_persistence_reader(database, check_drift=True) as reader:
        session = reader.sessions.get(session_id)
        if session is None or (session.session_id, session.profile_name, session.end_reason) != (
                session_id, "fenko", "desktop_close"):
            raise RuntimeError("canonical reader restored an unexpected Fenko session")
        transcript = reader.messages.read_resume_conversations(session_id)
        for rows in (transcript.model, transcript.display):
            if tuple((row.role, row.content) for row in rows) != CONVERSATION:
                raise RuntimeError("canonical resume changed the ordered transcript")
    return {"session_id": session_id, "profile": "fenko", "rows": len(CONVERSATION)}


@contextmanager
def _pinned_fixture_connection(windows, database, pin_wal):
    with ExitStack() as handles:
        connection = None

        def initialize(_existing):
            nonlocal connection
            connection = handles.enter_context(closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)))
            connection.execute("SELECT count(*) FROM sqlite_schema").fetchone()

        with pin_wal(windows, database, initialize, close=handles.close):
            yield connection


def _storage_ids(windows, database):
    with windows.checked(database, directory=False, share_write=True) as (_, identity):
        return {database.name: list(identity), **_sidecar_identities(windows, database)}


def _turn_snapshot(store, session_id):
    rows = store.admissions.list(session_id=session_id, pending_only=False)
    completed = [row for row in rows if row.request_id == "durable"]
    if len(completed) != 1 or (completed[0].status, completed[0].outcome) != ("terminal", "completed"):
        raise RuntimeError("storage recovery did not retain one terminal canonical admission")
    row = completed[0]
    result = store.admissions.settled_result(admission_id=row.admission_id)
    history = store.messages.read_resume_conversations(session_id)
    for view in (history.model, history.display):
        if tuple((message.role, message.content) for message in view) != CONVERSATION:
            raise RuntimeError("storage recovery changed the committed transcript")
    return {"receipt": asdict(row), "result": result.result,
            "model": [message.as_openai_message() for message in history.model],
            "display": [message.as_openai_message() for message in history.display]}


def _seed_committed_turn(store, session_id, epoch):
    from persistence.authority.admissions import CompletedTextTurn
    from persistence.conversation.sessions import NewSession

    store.sessions.create(NewSession(session_id, "local", profile_name="fenko", user_id=_LOCAL_PRINCIPAL))
    admitted, _ = store.admissions.admit(epoch=epoch, principal_id=_LOCAL_PRINCIPAL, session_id=session_id,
                                         request_id="durable", payload={"text": CONVERSATION[0][1]})
    claim = store.admissions.claim(epoch=epoch, session_id=session_id)
    store.admissions.settle(epoch=epoch, admission_id=admitted.admission_id, generation=claim.generation,
                            outcome="completed", result={"result": {"final_response": CONVERSATION[1][1]}},
                            completion=CompletedTextTurn(session_id, claim.transcript_mark, CONVERSATION[1][1]))


def _seed_storage_interruption(windows, database, scope, pin_wal, session_id):
    from persistence.sqlite._schema_ddl import SCHEMA_VERSION

    with _open_canonical_writer(windows, database, scope, pin_wal) as (store, _):
        epoch = store.runtime.begin_epoch(instance_id=uuid4().hex)
        _seed_committed_turn(store, session_id, epoch)
        snapshot = _turn_snapshot(store, session_id)
    with _pinned_fixture_connection(windows, database, pin_wal) as connection, connection:
        # Model an earlier declared schema while retaining a real canonical receipt in the same database.
        for column in _LEGACY_COLUMNS:
            connection.execute(f'ALTER TABLE sessions DROP COLUMN "{column}"')
        connection.execute("UPDATE schema_version SET version = ?", (SCHEMA_VERSION - 1,))
    return {"epoch": epoch, "turn": snapshot, "ids": _storage_ids(windows, database),
            "legacy_version": SCHEMA_VERSION - 1}


def _pause_storage_owner(stage, state=None):
    marker = {"interrupted": stage}
    if state is not None:
        marker["state"] = state
    print(json.dumps(marker), flush=True)
    sys.stdin.buffer.read(1)
    os._exit(87)  # The supervisor must terminate the process rather than releasing the boundary.


def _interrupt_schema_migration(windows, database, scope, pin_wal, stage):
    from persistence.sqlite import _holder

    column = _LEGACY_COLUMNS[stage == "migration-between"]
    target = f'ALTER TABLE "sessions" ADD COLUMN "{column}" '
    initialize_schema = _holder._init_schema

    def observe_schema(holder):
        def trace(statement):
            if statement.startswith(target):
                _pause_storage_owner(stage)

        holder._conn.set_trace_callback(trace)
        try:
            initialize_schema(holder)
        finally:
            holder._conn.set_trace_callback(None)

    with patch.object(_holder, "_init_schema", observe_schema):
        with _open_canonical_writer(windows, database, scope, pin_wal):
            raise RuntimeError(f"canonical schema reconciliation missed {target}")


@contextmanager
def _observe_database_write(windows, database, windows_vfs, stage):
    """Pause after the real VFS writes a page at the requested boundary."""
    vfs = windows_vfs(c.WinDLL("kernel32", use_last_error=True))
    pointer = type(vfs)
    get = c.CFUNCTYPE(c.c_void_p, pointer, c.c_char_p)(vfs.contents.get_system_call)
    set_call = c.CFUNCTYPE(c.c_int, pointer, c.c_char_p, c.c_void_p)(vfs.contents.set_system_call)
    name = b"WriteFile"
    previous = get(vfs, name)
    if not previous:
        raise RuntimeError("the admitted SQLite VFS does not expose its native WriteFile")
    signature = c.WINFUNCTYPE(w.BOOL, w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p,
                              use_last_error=True)
    write = signature(previous)
    path = c.create_unicode_buffer(32768)

    @signature
    def observe(handle, buffer, size, written, overlapped):
        result = write(handle, buffer, size, written, overlapped)
        error = c.get_last_error()
        if result and written and written[0] == size and size:
            length = windows.path(handle, path, len(path), 0)
            if 0 < length < len(path) and Path(path.value.removeprefix("\\\\?\\")) == database:
                _pause_storage_owner(stage)
        c.set_last_error(error)
        return result

    if set_call(vfs, name, c.cast(observe, c.c_void_p)):
        raise RuntimeError("the admitted SQLite VFS refused checkpoint observation")
    try:
        yield
    finally:
        if set_call(vfs, name, previous):
            raise RuntimeError("the admitted SQLite VFS did not restore WriteFile")


def _interrupt_checkpoint(windows, database, scope, pin_wal, session_id, windows_vfs):
    uri = database.as_uri()
    with _open_canonical_writer(windows, database, scope, pin_wal) as (store, _):
        epoch = store.runtime.current_epoch()
        admissions = store.admissions
        pending, _ = admissions.admit(epoch=epoch, principal_id=_LOCAL_PRINCIPAL, session_id=session_id,
                                      request_id="checkpoint-unknown", payload={"text": "still running"})
        claimed = admissions.claim(epoch=epoch, session_id=session_id)
        if claimed.admission_id != pending.admission_id:
            raise RuntimeError("checkpoint fixture did not claim the expected turn")
        with closing(sqlite3.connect(uri + "?mode=ro", uri=True)) as reader:
            reader.execute("BEGIN")
            reader.execute("SELECT count(*) FROM session_admissions").fetchone()
            admissions.admit(epoch=epoch, principal_id=_LOCAL_PRINCIPAL, session_id=session_id,
                             request_id="checkpoint-follower", payload={"text": "queued"})
            with closing(sqlite3.connect(uri + "?mode=rw", uri=True)) as writer:
                with _observe_database_write(windows, database, windows_vfs, "checkpoint-write"):
                    writer.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
    raise RuntimeError("PASSIVE checkpoint finished before the fixture observed a database write")


def _recover_storage_interruption(windows, database, scope, pin_wal, session_id):
    with _open_canonical_writer(windows, database, scope, pin_wal) as (store, _):
        snapshot = _turn_snapshot(store, session_id)
        epoch = store.runtime.begin_epoch(instance_id=uuid4().hex)
        recovered = store.admissions.recover(epoch=epoch)
        pending = [(row.request_id, row.status) for row in store.admissions.list(session_id=session_id)]
        with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as connection:
            if connection.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise RuntimeError("canonical store failed integrity check after owner death")
            busy, logged, copied = connection.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
            if busy or logged < 0 or logged != copied:
                raise RuntimeError("successor did not finish a real PASSIVE checkpoint")
    return {"epoch": epoch, "recovered": recovered, "pending": pending, "turn": snapshot,
            "ids": _storage_ids(windows, database)}


def _storage_interruption_stage(windows, database, store_api, session_id, stage):
    from persistence_assembly import profile_scope

    scope, pin_wal = profile_scope(home=database.parent), store_api["pin_canonical_wal"]
    if stage == "seed":
        return _seed_storage_interruption(windows, database, scope, pin_wal, session_id)
    if stage == "inspect":
        with _pinned_fixture_connection(windows, database, pin_wal) as connection:
            columns = {row[1] for row in connection.execute("PRAGMA table_info(sessions)")}
            version = connection.execute("SELECT version FROM schema_version").fetchone()[0]
        return {"columns": [name for name in _LEGACY_COLUMNS if name in columns],
                "version": version, "ids": _storage_ids(windows, database)}
    if stage in {"migration-before", "migration-between"}:
        _interrupt_schema_migration(windows, database, scope, pin_wal, stage)
    if stage == "checkpoint":
        _interrupt_checkpoint(windows, database, scope, pin_wal, session_id, store_api["_windows_vfs"])
    return _recover_storage_interruption(windows, database, scope, pin_wal, session_id)


def _maintenance_state(store, session_id):
    return {"turn": _turn_snapshot(store, session_id),
            "pending": [(row.request_id, row.status) for row in store.admissions.list(session_id=session_id)]}


def _seed_maintenance(windows, database, scope, pin_wal, session_id, *, damage_fts):
    instance = uuid4().hex
    with _open_canonical_writer(windows, database, scope, pin_wal) as (store, _):
        with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as connection:
            if connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() != (0, 0, 0):
                raise RuntimeError("could not checkpoint the empty maintenance seed")
        epoch = store.runtime.begin_epoch(instance_id=uuid4().hex)
        _seed_committed_turn(store, session_id, epoch)
        admissions = store.admissions
        for key, prompt in (("unknown", "unresolved"), ("follower", "queued")):
            admissions.admit(epoch=epoch, principal_id=_LOCAL_PRINCIPAL, session_id=session_id,
                             request_id=key, payload={"text": prompt})
            if key == "unknown":
                admissions.claim(epoch=epoch, session_id=session_id)
        epoch = store.runtime.begin_epoch(instance_id=instance)
        if admissions.recover(epoch=epoch) != 1:
            raise RuntimeError("maintenance seed did not establish an unresolved claim")
        if damage_fts:
            with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as connection, connection:
                connection.execute("INSERT INTO messages_fts(messages_fts) VALUES ('delete-all')")
        state = _maintenance_state(store, session_id)
        main_only = database.as_uri() + "?mode=ro&immutable=1"
        with closing(sqlite3.connect(main_only, uri=True)) as connection:
            if connection.execute("SELECT count(*) FROM messages").fetchone() != (0,):
                raise RuntimeError("maintenance seed did not leave the committed transcript solely in WAL")
        _pause_storage_owner("maintenance-seed", {**state, "epoch": epoch, "instance": instance,
                                                  "ids": _storage_ids(windows, database)})


def _truncate_retained_pair(connection, database, checkpoint):
    wal = database.with_name(database.name + "-wal")
    probe = "windows_maintenance_read_probe"
    connection.execute("PRAGMA wal_autocheckpoint=0")
    connection.execute("INSERT INTO state_meta(key, value) VALUES (?, 'reader')", (probe,))
    connection.commit()
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as reader:
        reader.execute("BEGIN")
        if reader.execute("SELECT value FROM state_meta WHERE key=?", (probe,)).fetchone() != ("reader",):
            raise RuntimeError("the SQLite reader did not attach to the committed WAL snapshot")
        connection.execute("PRAGMA busy_timeout=0")
        if connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] != 1 or not wal.stat().st_size:
            raise RuntimeError("SQLite reset a WAL that an active reader still needed")
    connection.execute("DELETE FROM state_meta WHERE key=?", (probe,))
    connection.commit()
    if checkpoint(connection) != (0, 0, 0) or wal.stat().st_size:
        raise RuntimeError("SQLite did not reset the canonical WAL under its guarded lifecycle")


def _maintenance_checkpoint(windows, database, windows_vfs, boundary, connection):
    if boundary == "cleanup-before":
        _pause_storage_owner(boundary)
    observe = (_observe_database_write(windows, database, windows_vfs, boundary)
               if boundary == "cleanup-write" else nullcontext())
    with observe:
        result = connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    if result == (0, 0, 0) and boundary == "cleanup-reset":
        _pause_storage_owner(boundary)
    return result


def _inspect_maintenance(windows, database, scope, pin_wal, session_id, *, checkpoint=None):
    from persistence.sqlite.admin._windows_maintenance import _fts_healthy

    with _open_canonical_writer(windows, database, scope, pin_wal) as (store, _):
        health = _maintenance_state(store, session_id)
        with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as connection:
            connection.execute("BEGIN IMMEDIATE")
            health["fts_ok"] = _fts_healthy(connection)
            connection.rollback()
            if checkpoint is not None:
                _truncate_retained_pair(connection, database, checkpoint)
    return {**health, "ids": _storage_ids(windows, database)}


def _maintenance_interrupt(module, windows, store, context, boundary):
    if boundary is None:
        return nullcontext()
    if boundary == "invalid-repair":
        from persistence.sqlite._state import repair

        return patch.object(repair, "_strategy_rebuild_fts", lambda *_: None)
    if boundary == "repair-write":
        repair = module._repair_fts
        wal = Path(context["profile_home"]) / "state.db-wal"

        def interrupt(*args, **kwargs):
            with _observe_database_write(windows, wal, store["_windows_vfs"], boundary):
                repair(*args, **kwargs)

        return patch.object(module, "_repair_fts", interrupt)
    cells = {"before-plan": (module._Maintenance, "_prepare"), "planned": (module._Maintenance, "_prepare"),
             "first-file": (module, "_copy_member"), "staged": (module._Maintenance, "_copy_set"),
             "repair-committed": (module, "_repair_fts"), "published": (module._Maintenance, "_resume")}
    target, name = cells[boundary]
    original = getattr(target, name)

    def pause(*args, **kwargs):
        if boundary == "before-plan":
            _pause_storage_owner(boundary)
        result = original(*args, **kwargs)
        _pause_storage_owner(boundary)
        return result

    return patch.object(target, name, pause)


def _maintenance_fixture(windows, store, api, admit, context, args):
    from persistence import SessionId
    from persistence.sqlite.admin import _windows_maintenance as maintenance
    from persistence_assembly import profile_scope

    operation, request, epoch, instance, interruption = args
    source = Path(context["profile_home"])
    scope, session_id = profile_scope(home=source), SessionId(_MAINTENANCE_SESSION)
    unique, pin_wal = api["_unique_record"], store["pin_canonical_wal"]
    if operation in {"quarantine", "repair-fts"}:
        receipt = Path(context["code_root"]) / api["RECEIPT"]
        with _maintenance_interrupt(maintenance, windows, store, context, interruption):
            final = maintenance.maintain(windows, store, context, unique, admit, operation=operation, request=request,
                                         epoch=int(epoch), instance=instance, receipt=receipt)
        if interruption:
            raise RuntimeError("Windows maintenance did not reach the requested interruption")
        return {"published": final.name}
    if operation == "inspect-quarantine":
        directory = source / store["_MAINTENANCE"] / "quarantined"
        ready = json.loads(windows.read_record(directory / "ready.json", 8192))
        stage = directory / ready["name"]
        with TemporaryDirectory(dir=Path(context["runtime_root"])) as scratch:
            copy = Path(scratch) / "profiles/fenko"
            copy.mkdir(parents=True)
            with maintenance._files(windows, stage) as files:
                for name, (handle, _) in files.items():
                    maintenance._copy_member(windows, handle, copy / name)
            return {"archive": _inspect_maintenance(windows, copy / "state.db", profile_scope(home=copy),
                                                   pin_wal, session_id),
                    "original_ids": _storage_ids(windows, source / "state.db")}
    with store["open_store"](windows, context, unique, admit) as database:
        if operation in {"seed", "seed-repair"}:
            return _seed_maintenance(windows, database, scope, pin_wal, session_id, damage_fts=operation == "seed-repair")
        if operation == "wrong-version":
            with _pinned_fixture_connection(windows, database, pin_wal) as connection, connection:
                connection.execute("UPDATE schema_version SET version=2147483647")
            return {"unsupported": True}
        checkpoint = (partial(_maintenance_checkpoint, windows, database, store["_windows_vfs"], interruption)
                      if operation == "cleanup" else None)
        return _inspect_maintenance(windows, database, scope, pin_wal, session_id, checkpoint=checkpoint)


def _verify_backup_rename_refusals(windows, context, unique_record, admit, store_api):
    root = Path(context["runtime_root"])
    with (store_api["open_store"](windows, context, unique_record, admit),
          windows.checked(root, directory=True), TemporaryDirectory(dir=root) as temporary,
          windows.checked(Path(temporary), directory=True)):
        stage = Path(temporary) / "snapshot.partial"
        original = stage.with_suffix(".original")
        published = stage.with_suffix(".sqlite3")
        stage.write_bytes(b"validated SQLite staging fixture")
        with windows.checked(stage, directory=False) as (_, expected):
            pass
        stage.rename(original)
        stage.write_bytes(b"replacement staging fixture")
        try:
            store_api["_publish_backup"](windows, stage, published, expected)
        except ValueError as exc:
            if str(exc) != "Windows backup stage changed before publication":
                raise
        else:
            raise RuntimeError("native backup accepted a different staging file identity")
        if published.exists() or stage.read_bytes() != b"replacement staging fixture":
            raise RuntimeError("native backup changed files during staging identity refusal")
        stage.unlink()
        original.rename(stage)
        published.write_bytes(b"already published fixture")
        try:
            store_api["_publish_backup"](windows, stage, published, expected)
        except FileExistsError:
            pass
        else:
            raise RuntimeError("native backup replaced an existing publication")
        if (published.read_bytes() != b"already published fixture"
                or stage.read_bytes() != b"validated SQLite staging fixture"):
            raise RuntimeError("native backup changed files during a publication collision")


def _backup_fixture(windows, context, unique_record, admit, store_api, generation, epoch, interrupt):
    from persistence.sqlite.admin import _backup

    root = Path(context["runtime_root"]) / f"canonical-backup-{generation}"
    copy_wal_snapshot = _backup.copy_wal_snapshot

    def observe_copy(source, destination):
        with _observe_database_write(windows, root / "snapshot.partial", store_api["_windows_vfs"], "backup-write"):
            copy_wal_snapshot(source, destination)

    hook = patch.object(_backup, "copy_wal_snapshot", observe_copy) if interrupt else nullcontext()
    with hook:
        destination = store_api["backup_canonical_store"](windows, context, unique_record, admit,
                                                         generation=generation, epoch=epoch)
    if interrupt:
        raise RuntimeError("SQLite published the backup without reaching the physical write boundary")
    with windows.checked(destination, directory=False), closing(sqlite3.connect(
            destination.as_uri() + "?mode=ro&immutable=1", uri=True)) as snapshot:
        transcript = snapshot.execute("SELECT role, content FROM messages ORDER BY id").fetchall()
        receipt = snapshot.execute("SELECT request_id, status, outcome FROM session_admissions ORDER BY seq").fetchall()
        observed = snapshot.execute("SELECT epoch FROM runtime_epoch WHERE singleton=1").fetchone()
        if (tuple(transcript) != CONVERSATION or observed != (epoch,)
                or receipt != [("durable", "terminal", "completed"), ("checkpoint-unknown", "unknown", None),
                               ("checkpoint-follower", "queued", None)]):
            raise RuntimeError("the published SQLite backup changed the canonical transcript, receipt or queue")
    _verify_backup_rename_refusals(windows, context, unique_record, admit, store_api)
    print(json.dumps({"published": destination.name, "epoch": epoch, "native_rename_refusals": True}), flush=True)


@contextmanager
def _profile_ownership(windows, home):
    from gateway.runtime_ownership import process_ownership
    from hermes_dir_acl import process_is_elevated

    if process_is_elevated():
        raise RuntimeError("Windows canonical storage requires the standard-user fixture")
    lock_path = home / "gateway.lock"
    # The retained-store lease already pins the parent. Exclusive creation cannot open
    # an existing leaf; the native check pins its final path, type and owner before reserve writes.
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    with windows.checked(lock_path, directory=False, share_write=True):
        process_ownership.reserve([home])
        try:
            if not process_ownership.owns(home):
                raise RuntimeError("Windows canonical profile reservation was not acquired")
            yield
        finally:
            process_ownership.release(home)


async def _claim_live(owner, session_id):
    from gateway.session_contract import SessionRef

    authority = owner._authority
    return await authority._claim_next(SessionRef(authority.profile_id, session_id), authority.sessions[session_id])


def _seed_recovery(owner, session_id, routing_scope):
    store, epoch = owner.store, owner.epoch.epoch
    admissions = store.admissions
    started, created = admissions.admit(epoch=epoch, principal_id=_LOCAL_PRINCIPAL, session_id=session_id,
                                         request_id=_RECOVERY_STARTED, payload={"text": _RECOVERY_STARTED})
    claimed, _ = asyncio.run(_claim_live(owner, session_id))
    if not created or not claimed or (claimed["admission_id"], claimed["status"], claimed["owner_epoch"]) != (
            started.admission_id, "started", epoch):
        raise RuntimeError("Windows live authority did not claim its canonical admission")
    for request in (_RECOVERY_FOLLOWER, _RECOVERY_CANCEL):
        follower, created = admissions.admit(epoch=epoch, principal_id=_LOCAL_PRINCIPAL, session_id=session_id,
                                              request_id=request, payload={"text": request})
        if not created or follower.status != "queued":
            raise RuntimeError("Windows recovery seed did not queue its canonical follower")
    route = owner._authority.sessions[session_id].route
    data = dict(_RECOVERY_MARKER, session_id=session_id, session_key=route,
                created_at=_RECOVERY_MARKER["active_turn_started_at"], updated_at=_RECOVERY_MARKER["active_turn_started_at"])
    store.routing.upsert_routing_entry(route, json.dumps(data), routing_scope=routing_scope)


def seed_local_receipt(store, epoch, home, *, request_id=_LOCAL_REQUEST, valid=True, subject=_LOCAL_PRINCIPAL,
                       compressed=True):
    from gateway.session import SessionEntry, build_session_key
    from gateway.session_local_recovery import standalone_local_source
    from gateway.session_policy import LocalSessionPolicy
    from persistence import SessionId
    from persistence.authority.bindings import NewSessionBinding, local_session_id
    from persistence.conversation.sessions import NewSession

    sid = local_session_id(str(home), subject, request_id)
    source = standalone_local_source(sid, subject)
    route = build_session_key(source)
    now = datetime(2026, 1, 1, tzinfo=UTC)
    entry = SessionEntry(route, sid, now, now, origin=source, platform=source.platform)
    terminal = json.dumps({"TERMINAL_CWD": str(home)})
    policy = LocalSessionPolicy("gui", "desktop", str(home), None, (), "{}", "{}", terminal)
    fields = asdict(policy)
    if not valid:
        fields["cwd"] = "relative"
    store.bindings.reserve(epoch=epoch, owner=None, binding=NewSessionBinding(
        str(home), subject, request_id, sid, route, entry.to_dict(), fields, "desktop"))
    if not compressed:
        return sid, None
    # Model an older writer that opened the next compression segment without advancing its receipt.
    child = SessionId(f"{sid}-child")
    store.sessions.create(NewSession(child, "local", parent_session_id=sid, profile_name="fenko",
                                     session_key=route, chat_id=sid, user_id=subject))
    store.sessions.end(sid, "compression")
    return sid, child


@contextmanager
def _require_recovery_refusal(reason):
    from persistence.core.errors import AuthorityRefusal

    try:
        yield
    except AuthorityRefusal as exc:
        if exc.reason != reason:
            raise
    else:
        raise RuntimeError(f"Windows recovery write did not refuse with {reason}")


def _verify_recovery(owner, session_id, routing_scope):
    store, epoch, recovered = owner.store, owner.epoch.epoch, owner.epoch.recovered
    session = store.sessions.get(session_id)
    admissions = store.admissions
    rows = admissions.list(session_id=session_id, pending_only=False)
    if recovered != 1 or session is None or session.message_count != 0 or len(rows) != 3:
        raise RuntimeError("Windows recovery did not preserve exactly one interrupted claim and its follower")
    head, follower, cancellable = rows
    prior_epoch = epoch - 1
    if (head.principal_id, head.request_id, head.status, head.owner_epoch, head.generation, head.outcome) != (
            _LOCAL_PRINCIPAL, _RECOVERY_STARTED, "unknown", prior_epoch, 1, None):
        raise RuntimeError("Windows recovery did not fence the prior owner's claim as unknown")
    if (follower.principal_id, follower.request_id, follower.status, follower.generation, follower.outcome) != (
            _LOCAL_PRINCIPAL, _RECOVERY_FOLLOWER, "queued", None, None):
        raise RuntimeError("Windows recovery did not preserve its queued follower")
    if (cancellable.request_id, cancellable.status) != (_RECOVERY_CANCEL, "queued"):
        raise RuntimeError("Windows recovery did not preserve its cancellable admission")

    with _require_recovery_refusal("stale_epoch"):
        admissions.resolve_unknown(epoch=prior_epoch, admission_id=head.admission_id, generation=head.generation)
    with _require_recovery_refusal("stale_epoch"):
        admissions.cancel(epoch=prior_epoch, admission_id=follower.admission_id)
    with _require_recovery_refusal("unknown_execution"):
        asyncio.run(_claim_live(owner, session_id))
    if (admissions.list(session_id=session_id, pending_only=False) != rows or store.sessions.get(session_id) != session
            or store.runtime.current_epoch() != epoch):
        raise RuntimeError("Windows recovery changed durable state after refusing a fenced write")
    route = owner._authority.sessions[session_id].route
    marker = json.loads(store.routing.load_routing_entries(routing_scope=routing_scope)[route])
    if (owner.recovery["interrupted_markers"] != 1 or marker.get("session_id") != session_id
            or marker.get("active_turn_token") is not None or marker.get("active_turn_started_at") is not None):
        raise RuntimeError("Windows recovery did not clear only the canonical interrupted routing marker")


def _verify_successor_claim(owner, session_id):
    admissions, epoch = owner.store.admissions, owner.epoch.epoch
    head, follower, cancelled = admissions.list(session_id=session_id, pending_only=False)
    if (head.status, head.outcome, cancelled.status, cancelled.outcome) != (
            "terminal", "interrupted", "terminal", "cancelled"):
        raise RuntimeError("Windows authority did not durably settle the expected receipts")
    claimed, _ = asyncio.run(_claim_live(owner, session_id))
    if not claimed or (claimed["admission_id"], claimed["owner_epoch"], claimed["generation"]) != (
            follower.admission_id, epoch, head.generation + 1):
        raise RuntimeError("Windows live authority allowed the wrong successor after settlement")
    returned = admissions.return_claim(epoch=epoch, admission_id=follower.admission_id,
                                       generation=claimed["generation"], queued_owner_epoch=follower.owner_epoch)
    if (returned.status, returned.seq, returned.generation) != ("queued", follower.seq, None):
        raise RuntimeError("Windows live authority did not return its unexecuted diagnostic claim")


def _authority(windows, database, installation, generation, offer_output, pin_wal, recovery=None, provider=None):
    from elnox_windows_epoch import EpochOffer
    from elnox_windows_session_owner import SessionOwner, recover_storage
    from persistence import SessionId
    from persistence.authority.bindings import local_session_id
    from persistence.conversation.sessions import NewSession
    from persistence_assembly import profile_scope, store_location

    home = database.parent
    scope = profile_scope(home=home)
    if scope.name != EpochOffer.profile or scope.profile_dir != home or store_location(scope) != database:
        raise RuntimeError("Windows canonical storage scope differs from the enrolled Fenko profile")
    instance = uuid4().hex
    def check_startup_pair(existing):
        if recovery in {"verify", "turn-recover"} and len(existing) != 2:
            raise RuntimeError("Windows canonical crash did not retain both sidecars before reopening")
        _assert_replacement_refused(existing)

    with (_profile_ownership(windows, home),
          _open_canonical_writer(windows, database, scope, pin_wal, before_open=check_startup_pair) as (store, sidecars)):
        _assert_replacement_refused(sidecars)
        epoch = store.runtime.begin_epoch(instance_id=instance)
        recovered = store.admissions.recover(epoch=epoch)
        routing_scope = str(home / "sessions")
        verdict = recover_storage(store, epoch, routing_scope=routing_scope)
        transcript = SessionId(f"elnox-runtime-transcript-{installation}")
        if store.sessions.get(transcript) is None:
            _write_transcript(store, transcript, subject=_LOCAL_PRINCIPAL)
            store.sessions.create(NewSession(SessionId(f"elnox-runtime-foreign-{installation}"), "local",
                                             profile_name="scout"))
            store.sessions.create(NewSession(SessionId(f"elnox-runtime-other-owner-{installation}"), "local",
                                             profile_name="fenko", user_id="another-owner"))
        recovery_session = local_session_id(str(home), _LOCAL_PRINCIPAL, _LIVE_REQUEST)
        provider_session = local_session_id(str(home), _LOCAL_PRINCIPAL, _PROVIDER_REQUEST)
        if provider is not None and store.sessions.get(provider_session) is None:
            seed_local_receipt(store, epoch, home, request_id=_PROVIDER_REQUEST, compressed=False)
        if recovery == "seed":
            seed_local_receipt(store, epoch, home, request_id=_LIVE_REQUEST, compressed=False)
            _, child = seed_local_receipt(store, epoch, home)
            _append_fixture_transcript(store, child)
        elif recovery == "verify":
            sid = local_session_id(str(home), _LOCAL_PRINCIPAL, _LOCAL_REQUEST)
            if (verdict["local_receipts_recovered"], verdict["local_compressions_adopted"],
                    store.bindings.receipt(sid).current_target) != (2 + (provider is not None), 1, f"{sid}-child"):
                raise RuntimeError("Windows recovery did not advance the owned local receipt to its compression target")
        offer = EpochOffer(installation, generation, instance, epoch, recovered)
        owner = SessionOwner(store, offer, verdict)
        owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=routing_scope)
        if provider is not None:
            owner.bind_text_provider(provider_session, *provider)
        if recovery == "seed":
            _seed_recovery(owner, recovery_session, routing_scope)
        elif recovery == "verify":
            _verify_recovery(owner, recovery_session, routing_scope)
        offer_output.write(offer.encode())
        offer_output.flush()
        owner.serve(sys.stdin.buffer, offer_output)
        if recovery == "verify":
            _verify_successor_claim(owner, recovery_session)


@contextmanager
def _native_provider(launcher, port, proof, watch, nonce):
    from elnox_windows_provider import ProviderStream

    startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [watch]})
    command = [launcher, "--trusted-provider", str(port), proof, nonce, str(watch)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0,
                          startupinfo=startup, close_fds=True) as broker:
        try:
            yield ProviderStream(broker.stdin, broker.stdout, nonce)
        finally:
            broker.stdin.close()
            broker.stdout.close()
            try:
                broker.wait(timeout=5)
            except subprocess.TimeoutExpired:
                broker.kill()
                broker.wait(timeout=5)


def verify(prefix, source, mode, identity, *, offer_output=None, recovery=None, provider_broker=None,
           storage_stage=None, backup_epoch=None, backup_crash=False, maintenance=None):
    fixtures = runpy.run_path(str(Path(__file__).with_name("verify_windows_admission.py")))
    api, store, windows, admit = fixtures["_session_store_fixture"](prefix)
    context = admit()
    home = context["profile_home"]
    sys.path[:0] = [str(source), str(source / "dependencies")]
    if mode == "authority":
        from elnox_windows_epoch import validate_offer_identity

        installation = context["identity"]["installation_id"]
        validate_offer_identity(installation)
        validate_offer_identity(identity)
    runtime = Path(context["runtime_root"]) / "canonical-store-fixture"
    runtime.mkdir(mode=0o700, exist_ok=True)
    os.environ.update(USERPROFILE=str(runtime), APPDATA=str(runtime / "Roaming"),
                      LOCALAPPDATA=str(runtime / "Local"), TEMP=str(runtime), TMP=str(runtime),
                      HERMES_HOME=str(home), HERMES_RUNTIME_DIR=str(runtime), HERMES_SHARED_AUTH_DIR=str(runtime),
                      HERMES_DISABLE_LAZY_INSTALLS="1", HERMES_SKIP_PIP="1")
    from persistence import SessionId

    if mode == "maintenance":
        result = _maintenance_fixture(windows, store, api, admit, context, maintenance)
        print(json.dumps(result), flush=True)
        return
    if mode == "backup":
        _backup_fixture(windows, context, api["_unique_record"], admit, store, identity, backup_epoch, backup_crash)
        return

    with (store["open_store"](windows, context, api["_unique_record"], admit) as database, ExitStack() as tracked):
        pin_wal = store["pin_canonical_wal"]
        if mode == "authority":
            provider = None
            if provider_broker is not None:
                launcher, port, proof = provider_broker
                launcher = Path(launcher).resolve(strict=True)
                validate_offer_identity(proof)
                _, watch = tracked.enter_context(fixtures["_live_worker"](windows, os.getpid(), inherit=True))
                provider = (sha256(proof.encode("ascii")).hexdigest(), partial(_native_provider, launcher, int(port), proof, watch))
            _authority(windows, database, installation, identity, offer_output, pin_wal, recovery, provider)
            return
        session_id = SessionId(identity)
        if mode == "storage":
            with _profile_ownership(windows, database.parent):
                result = _storage_interruption_stage(windows, database, store, session_id, storage_stage)
        elif mode == "write":
            result = _write(windows, database, session_id, pin_wal)
        else:
            result = _restore(database, session_id)
            result["sidecars"] = _sidecar_identities(windows, database)
    print(json.dumps(result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("mode", choices=("write", "restore", "authority", "storage", "backup", "maintenance"))
    parser.add_argument("session_id")
    parser.add_argument("--recovery", choices=("seed", "verify", "reopen", "turn-crash", "turn-recover"))
    parser.add_argument("--provider-broker", nargs=3)
    parser.add_argument("--storage-stage", choices=("seed", "inspect", "migration-before", "migration-between",
                                                    "checkpoint", "recover"))
    parser.add_argument("--backup-epoch", type=int)
    parser.add_argument("--backup-crash", action="store_true")
    parser.add_argument("--maintenance", choices=("seed", "seed-repair", "inspect", "inspect-quarantine", "cleanup",
                                                  "quarantine", "repair-fts", "wrong-version"))
    parser.add_argument("--epoch", type=int)
    parser.add_argument("--instance")
    parser.add_argument("--interrupt", choices=("before-plan", "planned", "first-file", "staged", "repair-write",
                                                "repair-committed", "published", "invalid-repair", "cleanup-before",
                                                "cleanup-write", "cleanup-reset"))
    args = parser.parse_args()
    if (args.recovery or args.provider_broker) and args.mode != "authority":
        parser.error("recovery and provider brokering require authority mode")
    if (args.storage_stage is not None) != (args.mode == "storage"):
        parser.error("storage mode requires exactly one storage stage")
    if (args.backup_epoch is not None) != (args.mode == "backup") or (args.backup_crash and args.mode != "backup"):
        parser.error("backup mode requires an authority epoch")
    if (args.maintenance is not None) != (args.mode == "maintenance"):
        parser.error("maintenance mode requires an operation")
    if args.maintenance in {"quarantine", "repair-fts"} and (args.epoch is None or not args.instance):
        parser.error("mutating maintenance requires the exact epoch and instance")
    if sys.platform != "win32" or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        parser.error("use the native unelevated Windows fixture with -I -S -B")
    prefix, source = args.prefix.resolve(strict=True), args.source.resolve(strict=True)
    if args.mode == "authority":
        offer_output = sys.stdout.buffer
        with redirect_stdout(sys.stderr):
            verify(prefix, source, args.mode, args.session_id, offer_output=offer_output, recovery=args.recovery,
                   provider_broker=args.provider_broker)
    else:
        verify(prefix, source, args.mode, args.session_id, storage_stage=args.storage_stage,
               backup_epoch=args.backup_epoch, backup_crash=args.backup_crash,
               maintenance=(args.maintenance, args.session_id, args.epoch, args.instance, args.interrupt))


if __name__ == "__main__":
    main()
