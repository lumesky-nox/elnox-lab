"""Lease an explicitly enrolled Windows Fenko SQLite store."""

from contextlib import ExitStack, closing, contextmanager
import ctypes as c
from ctypes import wintypes as w
import json
from pathlib import Path
import re
import sqlite3


_OWNER = ".elnox-session-store.json"
_LOCK = ".elnox-session-store.lock"
_DATABASE = "state.db"
_SIDECARS = frozenset({"state.db-wal", "state.db-shm", "state.db-journal",
                       "state.db.quarantine.lock", "state.db.fts_rebuild.lock"})
_HEADER = b"SQLite format 3\0"


def _valid_id(identity):
    return (isinstance(identity, list) and len(identity) == 2
            and all(type(number) is int and number >= 0 for number in identity) and identity[1] != 0)


def _checked_record(windows, home, expected, unique_record):
    raw = windows.read_record(home / _OWNER, 4096)
    record = json.loads(raw, object_pairs_hook=unique_record)
    if not isinstance(record, dict):
        raise ValueError("invalid Windows retained session receipt")
    stage = record.pop("stage", None)
    database, lock = record.pop("database", None), record.pop("lock", None)
    if (record != expected or type(record["version"]) is not int or not _valid_id(database) or not _valid_id(lock)
            or not isinstance(stage, str) or not re.fullmatch(r"\.elnox-session-db-[a-f0-9]{32}", stage)):
        raise ValueError("Windows retained session ownership receipt differs from the admitted profile")
    if any(path.name.casefold() == stage for path in home.iterdir()):
        raise ValueError("Windows retained session store has a pending publication")
    return database, lock


def _check_sidecars(windows, home):
    for path in home.iterdir():
        name = path.name.casefold()
        if name in _SIDECARS:
            with windows.checked(path, directory=False):
                continue
        if name.startswith((_DATABASE + "-", _DATABASE + ".")):
            raise ValueError("unrecognized Windows retained session sidecar")


def _check_header(windows, handle):
    header, count = c.create_string_buffer(len(_HEADER)), w.DWORD()
    if not windows.read(handle, header, len(header), c.byref(count), None):
        raise c.WinError(c.get_last_error())
    if count.value != len(_HEADER) or header.raw != _HEADER:
        raise ValueError("Windows retained session database header is invalid")


@contextmanager
def pin_canonical_wal(windows, database, initialize):
    """Pin crash-left sidecars before the engine opens and fresh sidecars before serving.

    The caller holds the retained-store lease and closes SQLite after these pins are released.
    """
    journal, wal, shm = (database.with_name(database.name + suffix) for suffix in ("-journal", "-wal", "-shm"))
    if journal.exists() or journal.is_symlink():
        raise ValueError("Windows canonical authority requires the enrolled WAL store")
    sidecars = (wal, shm)
    existing = [path for path in sidecars if path.exists() or path.is_symlink()]
    if len(existing) == 1:
        raise ValueError("Windows canonical authority requires a complete crash-left WAL pair")
    with ExitStack() as pins:
        before = {path: pins.enter_context(windows.checked(path, directory=False, share_write=True))[1]
                  for path in existing}
        initialize(sidecars if existing else ())
        for path in sidecars:
            _, identity = pins.enter_context(windows.checked(path, directory=False, share_write=True))
            if path in before and identity != before[path]:
                raise ValueError("Windows canonical WAL identity changed during SQLite open")
        yield sidecars


@contextmanager
def open_store(windows, context, unique_record, admit):
    """Keep the verified database pinned against deletion while SQLite uses it.

    The receipt must already enroll the database and its separate byte-range
    lock. The caller closes SQLite and its sidecars before leaving this lease.
    """
    identity = context["identity"]
    if identity["product"] != "elnox" or identity["principal"] != windows.principal or context["profile"] != "fenko":
        raise ValueError("Windows retained sessions require admitted Fenko")
    data = Path(context["data_root"])
    home = Path(context["profile_home"])
    ids = dict(context["directory_ids"])
    with (windows.checked(data, directory=True) as (_, data_id),
          windows.checked(home.parent, directory=True),
          windows.checked(home, directory=True) as (_, home_id),
          windows.checked(home / _OWNER, directory=False)):
        if (home != data / "profiles/fenko" or data_id != tuple(ids["data_root"])
                or home_id != tuple(ids["profile_home"]) or admit() != context):
            raise ValueError("Windows retained session root changed during admission")
        expected = {"version": 1, **identity, "data_root": str(data),
                    "data_identity": list(data_id), "profile_identity": list(home_id)}
        database_id, lock_id = _checked_record(windows, home, expected, unique_record)
        database = home / _DATABASE
        with (windows.exclusive_lease(home / _LOCK, lock_id, "retained session store"),
              windows.checked(database, directory=False, share_write=True) as (handle, live_id)):
            if list(live_id) != database_id:
                raise ValueError("Windows retained session database was replaced")
            _check_header(windows, handle)
            _check_sidecars(windows, home)
            try:
                yield database
            finally:
                _check_sidecars(windows, home)
                if admit() != context:
                    raise ValueError("Windows retained session profile changed during access")


def probe(windows, context, unique_record, admit):
    with open_store(windows, context, unique_record, admit) as path:
        # mode=rw forbids SQLite from creating a missing file and exercises
        # reopening it while the verified native handle refuses replacement.
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as connection:
            if connection.execute("PRAGMA quick_check(1)").fetchone() != ("ok",):
                raise ValueError("Windows retained session database failed SQLite integrity checks")
    return {"profile": context["profile"], "storage": "ready"}
