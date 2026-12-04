"""Retained Linux session storage for an admitted Hermes profile.

The profile's private ``state.db`` remains compatible with inherited persistence.
The receipt and leases only cover storage. They confer no gateway or attachment
authority. Production gateways still need an independently verified lifecycle.
"""

from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
from uuid import uuid4


_DATABASE = "state.db"
_OWNER = ".elnox-session-store.json"
_LOCK = ".elnox-session-store.lock"
_STAGE = re.compile(r"\.elnox-session-db-[a-f0-9]{32}")
_SIDECARS = ("state.db-wal", "state.db-shm", "state.db-journal")
_SQLITE_HEADER = b"SQLite format 3\x00"


def _write_new(directory, name, data):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(name, flags, 0o600, dir_fd=directory), "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
        return os.fstat(stream.fileno())


def _valid_id(value):
    return (isinstance(value, list) and len(value) == 2
            and all(type(number) is int and number >= 0 for number in value) and value[1] != 0)


class _SessionStore:
    def __init__(self, context, api, directory):
        self.context = context
        self.api = api
        self.directory = directory
        self.uid = os.getuid()
        self.home = Path(context["profile_home"])
        self.database = self.home / _DATABASE
        info = os.fstat(directory)
        if info.st_mode & 0o077:
            raise api.refusal("retained sessions require a private profile directory")
        self.identity = {
            "version": 1,
            **context["identity"],
            "data_root": str(context["data_root"]),
            "data_identity": list(dict(context["directory_ids"])["data_root"]),
            "profile_identity": list(api.file_id(info)),
        }

    def _revalidate_profile(self):
        live = self.api.admit(self.context["profile"])
        keys = ("identity", "data_root", "profile_home", "directory_ids")
        if any(live[key] != self.context[key] for key in keys):
            raise self.api.refusal("installation or profile changed during retained session access")
        if os.fstat(self.directory).st_mode & 0o077:
            raise self.api.refusal("retained sessions require a private profile directory")

    def _file(self, name, *, private=True):
        info = self.api.entry_stat(self.directory, name)
        if info is not None and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != self.uid
                                 or info.st_mode & (0o077 if private else 0o022)):
            raise self.api.refusal(f"unsafe retained session file: {name}")
        return info

    def _database_files(self):
        files = {}
        for name in os.listdir(self.directory):
            if name == _DATABASE or name in _SIDECARS:
                files[name] = self._file(name)
            elif name.startswith(_DATABASE + "."):
                files[name] = self._file(name, private=False)
            elif name.startswith(_DATABASE + "-"):
                raise self.api.refusal(f"unrecognized retained session sidecar: {name}")
        return files

    def _read_owner(self):
        try:
            raw = self.api.read_record(self.directory, _OWNER, self.uid, 4096, private=True)
        except FileNotFoundError:
            return None
        try:
            record = json.loads(raw, object_pairs_hook=self.api.unique_record)
        except ValueError as exc:
            raise self.api.refusal("malformed retained session ownership record") from exc
        if not isinstance(record, dict):
            raise self.api.refusal("malformed retained session ownership record")
        stage, database_id, lock_id = (record.pop(key, None) for key in ("stage", "database", "lock"))
        if (record != self.identity or type(record["version"]) is not int
                or not _valid_id(record["data_identity"]) or not _valid_id(record["profile_identity"])
                or not _valid_id(database_id) or not _valid_id(lock_id)
                or not isinstance(stage, str) or not _STAGE.fullmatch(stage)):
            raise self.api.refusal("retained session ownership record does not match the installation and profile")
        return stage, tuple(database_id), tuple(lock_id)

    def _verify_database(self, name, database_id, *, header=False):
        info = self._file(name)
        if info is None or self.api.file_id(info) != database_id:
            raise self.api.refusal("retained session database was removed or replaced")
        if header:
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(name, flags, dir_fd=self.directory), "rb") as stream:
                current = os.fstat(stream.fileno())
                if (self.api.file_id(current) != database_id or current.st_nlink != 1
                        or current.st_uid != self.uid or current.st_mode & 0o077
                        or current.st_size < 100 or stream.read(16) != _SQLITE_HEADER):
                    raise self.api.refusal("retained session database header is invalid")

    def _verify_lock(self, expected):
        info = self._file(_LOCK)
        if info is None or info.st_size or self.api.file_id(info) != expected:
            raise self.api.refusal("retained session store lock was removed or replaced")

    def _snapshot(self, *, header=False):
        self._revalidate_profile()
        files = self._database_files()
        owner = self._read_owner()
        if owner is None:
            if files:
                raise self.api.refusal("existing session database or sidecars have no ownership record")
            return "absent", owner
        stage, database_id, lock_id = owner
        self._verify_lock(lock_id)
        if _DATABASE in files:
            if self.api.entry_stat(self.directory, stage) is not None:
                raise self.api.refusal("retained session store has conflicting database publications")
            self._verify_database(_DATABASE, database_id, header=header)
            return "ready", owner
        if files:
            raise self.api.refusal("retained session database is missing and sidecars remain")
        self._verify_database(stage, database_id, header=header)
        return "pending", owner

    @contextmanager
    def lease(self, *, write=False, create=False):
        import fcntl

        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        try:
            fd = os.open(_LOCK, flags, dir_fd=self.directory)
        except FileNotFoundError:
            status, _ = self._snapshot()
            if status == "absent" and not create:
                yield None
                return
            if status == "absent":
                try:
                    _write_new(self.directory, _LOCK, b"")
                except FileExistsError:
                    pass  # Another caller created the lock. Open and verify it below.
            fd = os.open(_LOCK, flags, dir_fd=self.directory)
        try:
            lock_id = self.api.file_id(os.fstat(fd))
            self._verify_lock(lock_id)
            try:
                fcntl.flock(fd, (fcntl.LOCK_EX if write else fcntl.LOCK_SH) | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise self.api.refusal("retained session store is in use") from exc
            self._verify_lock(lock_id)
            yield lock_id
        finally:
            os.close(fd)

    def _sqlite(self, name):
        # mode=rw prevents SQLite from creating a missing file. Anchor the name
        # to the leased directory and check it before and after SQLite opens it.
        path = Path(f"/proc/self/fd/{self.directory}") / name
        return closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True))

    def _enroll(self, lock_id):
        stage = ".elnox-session-db-" + uuid4().hex
        database_id = self.api.file_id(_write_new(self.directory, stage, b""))
        self._verify_database(stage, database_id)
        with self._sqlite(stage) as connection:
            connection.execute("PRAGMA user_version = 0")  # Create a valid SQLite header on the pinned inode.
        with os.fdopen(os.open(stage, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.directory), "rb") as stream:
            os.fsync(stream.fileno())
        self._verify_database(stage, database_id, header=True)
        temp = ".elnox-session-receipt-" + uuid4().hex
        record = {**self.identity, "stage": stage, "database": list(database_id), "lock": list(lock_id)}
        _write_new(self.directory, temp, json.dumps(record).encode())
        if self._snapshot() != ("absent", None):
            raise self.api.refusal("retained session ownership changed during enrollment")
        self._verify_lock(lock_id)
        self.api.rename_exclusive(self.directory, temp, _OWNER)
        os.fsync(self.directory)

    def ready(self, lock_id, *, create):
        status, owner = self._snapshot(header=True)
        if status == "absent":
            if not create:
                raise self.api.refusal("no retained session store is enrolled for this profile")
            self._enroll(lock_id)
            status, owner = self._snapshot(header=True)
        if status == "pending":
            self._verify_lock(lock_id)
            self.api.rename_exclusive(self.directory, owner[0], _DATABASE)
            os.fsync(self.directory)
        self._verify_lock(lock_id)
        self.verify_ready(owner)
        try:
            with self._sqlite(_DATABASE) as connection:
                if connection.execute("PRAGMA quick_check(1)").fetchone() != ("ok",):
                    raise self.api.refusal("retained session database failed SQLite integrity verification")
        except sqlite3.Error as exc:
            raise self.api.refusal("retained session database could not be recovered by SQLite") from exc
        self.verify_ready(owner)
        return owner

    def verify_ready(self, owner):
        if self._snapshot() != ("ready", owner):
            raise self.api.refusal("retained session ownership changed during access")


@contextmanager
def _store(context, api):
    if sys.platform != "linux" or not {"data_root", "profile_home"}.issubset(dict(context["directory_ids"])):
        raise api.refusal("retained sessions require an admitted Linux data root and profile")
    if context["identity"]["product"] != "elnox" or context["identity"]["principal"] != f"uid:{os.getuid()}":
        raise api.refusal("retained sessions require the admitted elnox installation and principal")
    with api.lease_profile(context) as directory:
        yield _SessionStore(context, api, directory)


def inspect_store(context, api):
    """Report the storage admission state without creating or recovering files."""
    with _store(context, api) as store, store.lease() as lock_id:
        status = store._snapshot(header=True)[0] if lock_id is not None else "absent"
        return {"profile": context["profile"], "storage": status}


@contextmanager
def open_store(context, api, *, create=False):
    """Lease and verify the inherited SQLite path for one retained storage owner.

    All database handles must close before leaving this context. Pass ``create``
    only for an explicit new enrollment. A previously committed enrollment can
    complete publication during a regular open. No runtime owner is created.
    """
    with _store(context, api) as store, store.lease(write=True, create=create) as lock_id:
        if lock_id is None:
            raise api.refusal("no retained session store is enrolled for this profile")
        owner = store.ready(lock_id, create=create)
        try:
            yield store.database
        finally:
            store.verify_ready(owner)
