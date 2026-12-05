"""Offline maintenance for the diagnostic, receipt-enrolled Windows WAL store."""

from contextlib import ExitStack, closing, contextmanager
import ctypes as c
from ctypes import wintypes as w
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from uuid import uuid4


_LIMIT = 8192
_MEMBERS = ("state.db", "state.db-wal", "state.db-shm")


def _present(path):
    return os.path.lexists(path)


def _chunks(windows, handle):
    buffer, count = c.create_string_buffer(1024 * 1024), w.DWORD()
    while True:
        if not windows.read(handle, buffer, len(buffer), c.byref(count), None):
            raise c.WinError(c.get_last_error())
        if not count.value:
            return
        yield buffer.raw[:count.value]


def _write_record(windows, rename, path, payload):
    import msvcrt

    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(raw) > _LIMIT:
        raise ValueError("Windows maintenance record exceeds its limit")
    temp = path.with_name(f".{path.name}-{uuid4().hex}")
    with temp.open("x+b") as stream:
        identity = windows.checked_identity(msvcrt.get_osfhandle(stream.fileno()), temp)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    rename(windows, temp, path, identity, label="maintenance record")


def _record(windows, unique, path):
    record = json.loads(windows.read_record(path, _LIMIT), object_pairs_hook=unique)
    if not isinstance(record, dict):
        raise ValueError("invalid Windows maintenance record")
    return record


@contextmanager
def _files(windows, directory, *, share_write=False):
    with ExitStack() as pins:
        yield {name: pins.enter_context(windows.checked(directory / name, directory=False, share_write=share_write))
               for name in _MEMBERS}


def _copy_member(windows, source, destination):
    import msvcrt

    digest = sha256()
    with destination.open("x+b") as stream:
        identity = windows.checked_identity(msvcrt.get_osfhandle(stream.fileno()), destination)
        for chunk in _chunks(windows, source):
            stream.write(chunk)
            digest.update(chunk)
        stream.flush()
        os.fsync(stream.fileno())
    return {"id": list(identity), "sha256": digest.hexdigest()}


@contextmanager
def _connection(windows, pin_wal, database, original, *, writable=False):
    with ExitStack() as connections:
        connection = None

        def initialize(existing):
            nonlocal connection
            if len(existing) != 2:
                raise ValueError("Windows maintenance requires the complete retained WAL pair")
            mode = "rw" if writable else "ro"
            connection = connections.enter_context(closing(sqlite3.connect(
                database.as_uri() + f"?mode={mode}", uri=True, timeout=0, isolation_level=None)))
            if writable:
                connection.setconfig(sqlite3.SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE, True)
            connection.execute("PRAGMA temp_store=MEMORY")
            if connection.execute("PRAGMA journal_mode").fetchone() != ("wal",):
                raise ValueError("Windows maintenance requires SQLite WAL mode")
            connection.execute("SELECT count(*) FROM sqlite_schema").fetchone()

        with pin_wal(windows, database, initialize, close=connections.close, required_ids=original):
            yield connection


def _verify_epoch(connection, expected):
    row = connection.execute("SELECT epoch, instance_id FROM runtime_epoch WHERE singleton=1").fetchone()
    if row != expected:
        raise ValueError("stale Windows maintenance authority epoch or instance")


def _repair_schema(connection, home):
    from persistence.sqlite._schema import declared_schema_drift
    from persistence.sqlite._schema_ddl import SCHEMA_VERSION, fts_layout_current

    if connection.execute("SELECT version FROM schema_version LIMIT 2").fetchall() != [(SCHEMA_VERSION,)]:
        raise ValueError("unsupported Windows maintenance schema version")
    if declared_schema_drift(connection, home) or not fts_layout_current(connection.cursor()):
        raise ValueError("Windows maintenance requires the current canonical schema and FTS layout")
    if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("Windows maintenance cannot safely repair structural database damage")


def _fts_healthy(connection):
    from persistence.sqlite._state.repair import _FTS_TABLES

    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
    if "messages_fts" not in tables:
        raise ValueError("Windows maintenance requires the canonical message search index")
    for table in (name for name in _FTS_TABLES if name in tables):
        try:
            connection.execute(f"INSERT INTO {table}({table}, rank) VALUES ('integrity-check', 1)")
        except sqlite3.DatabaseError as exc:
            if exc.sqlite_errorcode not in (sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_CORRUPT_VTAB):
                raise
            return False
    return True


@contextmanager
def _fts_writes(connection):
    from persistence.sqlite._state.repair import _FTS_TABLES

    writable = {f"{table}{suffix}" for table in _FTS_TABLES
                for suffix in ("", "_config", "_data", "_docsize", "_idx")}
    mutations = {sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE}

    def authorize(action, table, _argument, database, _source):
        if action in mutations and (database != "main" or table not in writable):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    connection.set_authorizer(authorize)
    try:
        yield
    finally:
        connection.set_authorizer(None)


def _repair_fts(windows, pin_wal, database, epoch, original):
    from persistence.sqlite._state.repair import _strategy_rebuild_fts

    with _connection(windows, pin_wal, database, original, writable=True) as connection:
        connection.execute("PRAGMA synchronous=FULL")
        connection.execute("PRAGMA wal_autocheckpoint=0")
        connection.execute("BEGIN IMMEDIATE")
        try:
            _verify_epoch(connection, epoch)
            _repair_schema(connection, database.parent)
            with _fts_writes(connection):
                needs_repair = not _fts_healthy(connection)
                if needs_repair:
                    _strategy_rebuild_fts(connection, database.parent)
                    if not _fts_healthy(connection):
                        raise ValueError("Windows FTS repair failed content verification")
            if needs_repair:
                _repair_schema(connection, database.parent)
                connection.commit()
            else:
                connection.rollback()
        except (sqlite3.Error, ValueError):
            connection.rollback()
            raise


class _Maintenance:
    def __init__(self, windows, store, unique, database, root, binding):
        self.windows, self.unique, self.database = windows, unique, database
        self.rename, self.pin_wal = store["_rename_checked"], store["pin_canonical_wal"]
        self.binding = binding
        self.epoch = tuple(binding["authority"])
        self.root = root
        self.pending = root / "pending"
        self.final = root / binding["destination"]

    def _read(self, directory, name):
        return _record(self.windows, self.unique, directory / name)

    def _write(self, directory, name, record):
        _write_record(self.windows, self.rename, directory / name, record)

    def _prepare(self):
        with _connection(self.windows, self.pin_wal, self.database, self.binding["original"]) as connection:
            _verify_epoch(connection, self.epoch)
            if self.binding["operation"] == "repair-fts":
                _repair_schema(connection, self.database.parent)
        stage = self.root / f"prepare-{uuid4().hex}"
        stage.mkdir(mode=0o700)
        with self.windows.checked(stage, directory=True) as (_, identity):
            self._write(stage, "plan.json", {**self.binding, "directory": list(identity)})
        self.rename(self.windows, stage, self.pending, identity, directory=True, label="maintenance plan")

    def _copy_set(self, directory):
        name = f"capture-{uuid4().hex}"
        stage = directory / name
        stage.mkdir(mode=0o700)
        with self.windows.checked(stage, directory=True) as (_, identity), _files(self.windows, self.database.parent) as files:
            if _identities(files) != self.binding["original"]:
                raise ValueError("Windows maintenance source identities changed before staging")
            members = {member: _copy_member(self.windows, handle, stage / member) for member, (handle, _) in files.items()}
        self._write(directory, "ready.json", {"name": name, "directory": list(identity), "members": members})

    @contextmanager
    def _verified_capture(self, directory):
        with self.windows.checked(directory / "ready.json", directory=False):
            ready = self._read(directory, "ready.json")
            name = ready.get("name")
            if not isinstance(name, str) or not re.fullmatch(r"capture-[a-f0-9]{32}", name):
                raise ValueError("invalid Windows maintenance staging name")
            stage = directory / name
            with self.windows.checked(stage, directory=True) as (_, identity), _files(self.windows, stage) as files:
                if {path.name for path in stage.iterdir()} != set(_MEMBERS):
                    raise ValueError("Windows maintenance stage has unexpected files")
                members = {}
                for member, (handle, file_id) in files.items():
                    digest = sha256()
                    for chunk in _chunks(self.windows, handle):
                        digest.update(chunk)
                    members[member] = {"id": list(file_id), "sha256": digest.hexdigest()}
                if ready != {"name": name, "directory": list(identity), "members": members}:
                    raise ValueError("Windows maintenance staging identities or content changed")
                yield

    def _resume(self, directory, *, published):
        with (self.windows.checked(directory, directory=True) as (_, identity),
              self.windows.checked(directory / "plan.json", directory=False)):
            if self._read(directory, "plan.json") != {**self.binding, "directory": list(identity)}:
                raise ValueError("Windows maintenance plan differs from its admitted authority or file identities")
            with _connection(self.windows, self.pin_wal, self.database, self.binding["original"]) as connection:
                _verify_epoch(connection, self.epoch)
            done = directory / "done.json"
            if not _present(directory / "ready.json") and not (published or _present(done)):
                self._copy_set(directory)
            with self._verified_capture(directory):
                if published or _present(done):
                    if self._read(directory, "done.json") != {"operation": self.binding["operation"], "verified": True}:
                        raise ValueError("invalid Windows maintenance completion record")
                else:
                    if self.binding["operation"] == "repair-fts":
                        _repair_fts(self.windows, self.pin_wal, self.database, self.epoch, self.binding["original"])
                    self._write(directory, "done.json", {"operation": self.binding["operation"], "verified": True})
        if not published:
            self.rename(self.windows, directory, self.final, identity, directory=True, label="maintenance set")
        return self.final

    def run(self):
        if _present(self.final):
            if _present(self.pending):
                raise ValueError("Windows maintenance has both pending and published state")
            return self._resume(self.final, published=True)
        if _present(self.root / "quarantined"):
            raise ValueError("Windows retained store is quarantined")
        if not _present(self.pending):
            self._prepare()
        return self._resume(self.pending, published=False)


def _identities(files):
    return {name: list(identity) for name, (_, identity) in files.items()}


def maintain(windows, store, context, unique, admit, *, operation, request, epoch, instance, receipt):
    """Preserve an offline recovery set, then optionally rebuild derived FTS indexes."""
    if (operation not in {"quarantine", "repair-fts"} or not re.fullmatch(r"[a-f0-9]{32}", request)
            or type(epoch) is not int or epoch < 1 or not re.fullmatch(r"[a-f0-9]{32}", instance)):
        raise ValueError("invalid Windows maintenance request")
    if receipt != Path(context["code_root"]) / ".elnox-install.json":
        raise ValueError("Windows maintenance requires the admitted installation receipt")
    with (windows.checked(receipt, directory=False) as (_, receipt_id),
          store["open_store"](windows, context, unique, admit, offline_maintenance=True) as database):
        root = database.parent / store["_MAINTENANCE"]
        root.mkdir(mode=0o700, exist_ok=True)
        with (windows.checked(root, directory=True) as (_, root_id),
              windows.checked(database.parent / store["_LOCK"], directory=False) as (_, lease_id),
              _files(windows, database.parent, share_write=True) as files):
            binding = {"version": 1, "installation": context["identity"], "profile": context["profile"],
                       "receipt": {"id": list(receipt_id), "sha256": sha256(windows.read_record(receipt, 65536)).hexdigest()},
                       "authority": [epoch, instance], "lease": list(lease_id), "original": _identities(files),
                       "root": list(root_id), "operation": operation, "request": request,
                       "destination": "quarantined" if operation == "quarantine" else f"repair-{request}"}
            return _Maintenance(windows, store, unique, database, root, binding).run()
