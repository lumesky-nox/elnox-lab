"""Lease an explicitly enrolled Windows Fenko SQLite store."""

from contextlib import ExitStack, closing, contextmanager
import ctypes as c
from ctypes import wintypes as w
import json
import os
from pathlib import Path, PureWindowsPath
import re
import sqlite3
import sys
from threading import Lock


_OWNER = ".elnox-session-store.json"
_LOCK = ".elnox-session-store.lock"
_DATABASE = "state.db"
_MAINTENANCE = ".elnox-sqlite-maintenance"
_SIDECARS = frozenset({"state.db-wal", "state.db-shm", "state.db-journal",
                       "state.db.quarantine.lock", "state.db.fts_rebuild.lock"})
_HEADER = b"SQLite format 3\0"
_INVALID_HANDLE = c.c_void_p(-1).value
_OPEN_REPARSE_POINT = 0x00200000
_CREATE_NEW, _OPEN_EXISTING = 1, 3
_CREATE_FILE = b"CreateFileW"
_VFS_LOCK = Lock()
_VFS_CALLBACK = None


class _WindowsVfs(c.Structure):
    # sqlite3_vfs through the version 3 system-call methods.
    _fields_ = [("version", c.c_int), ("szOsFile", c.c_int), ("mxPathname", c.c_int),
                ("pNext", c.c_void_p), ("name", c.c_char_p), ("pAppData", c.c_void_p),
                ("io_methods", c.c_void_p * 13), ("set_system_call", c.c_void_p),
                ("get_system_call", c.c_void_p)]


def _windows_vfs(kernel):
    # Use the DLL already imported by _sqlite3. Loading a new copy would guard
    # a different VFS table from the one CPython's connections actually use.
    kernel.GetModuleHandleW.argtypes = [w.LPCWSTR]
    kernel.GetModuleHandleW.restype = w.HMODULE
    kernel.GetModuleFileNameW.argtypes = [w.HMODULE, w.LPWSTR, w.DWORD]
    kernel.GetModuleFileNameW.restype = w.DWORD
    module = kernel.GetModuleHandleW("sqlite3.dll")
    path = c.create_unicode_buffer(32768)
    length = kernel.GetModuleFileNameW(module, path, len(path)) if module else 0
    expected = Path(sys.base_prefix) / "DLLs/sqlite3.dll"
    if not 0 < length < len(path) or Path(path.value) != expected:
        raise ValueError("Windows canonical store requires SQLite from its interpreter DLL directory")
    find = c.CDLL("sqlite3.dll", handle=module).sqlite3_vfs_find
    find.argtypes = [c.c_char_p]
    find.restype = c.POINTER(_WindowsVfs)
    vfs = find(None)
    if not vfs or vfs.contents.version < 3 or vfs.contents.name not in {b"win32", b"win32-longpath"}:
        raise ValueError("Windows canonical store requires SQLite's Windows VFS system-call API")
    if not vfs.contents.set_system_call or not vfs.contents.get_system_call:
        raise ValueError("Windows SQLite VFS cannot guard its native sidecar opens")
    return vfs


class _SidecarOpens:
    def __init__(self, windows, expected, pins, kernel, original, *, forbidden):
        self.windows = windows
        self.expected = expected
        self.paths = {PureWindowsPath(path): path for path in expected}
        self.forbidden = frozenset(PureWindowsPath(path) for path in forbidden)
        self.pins = pins
        self.original = original
        self.opened = set()
        self.refusal = None
        self.lock = Lock()
        kernel.GetCurrentProcess.restype = w.HANDLE
        self.owner = kernel.GetCurrentProcess()
        self.duplicate = kernel.DuplicateHandle
        self.duplicate.argtypes = [w.HANDLE, w.HANDLE, w.HANDLE, c.POINTER(w.HANDLE), w.DWORD, w.BOOL, w.DWORD]
        self.duplicate.restype = w.BOOL

    def create(self, name, access, sharing, security, disposition, flags, template):
        requested = PureWindowsPath(name.removeprefix("\\\\?\\")) if name else None
        path = self.paths.get(requested)
        rollback_journal = requested in self.forbidden
        if path is None and not rollback_journal:
            return self.original(name, access, sharing, security, disposition, flags, template)
        with self.lock:
            if self.refusal is None:
                try:
                    if rollback_journal:
                        raise ValueError(f"Windows canonical store refused a rollback journal open: {requested.name}")
                    return self._verified_open(path, access, sharing, security, flags, template)
                except BaseException as exc:  # health: allow BLE001 -- re-raised after returning from the C callback
                    # ctypes cannot propagate an exception through SQLite's C frame.
                    self.refusal = exc
            c.set_last_error(5)  # ERROR_ACCESS_DENIED. Do not let SQLite retry as an unguarded open.
            return _INVALID_HANDLE

    def _verified_open(self, path, access, sharing, security, flags, template):
        expected = self.expected[path]
        if sharing & 4 or flags & 0x04000000:  # FILE_SHARE_DELETE | FILE_FLAG_DELETE_ON_CLOSE
            raise ValueError("SQLite requested delete sharing or delete-on-close for the Windows canonical store")
        handle = self.original(str(path), access, sharing, security, _CREATE_NEW if expected is None else _OPEN_EXISTING,
                               flags | _OPEN_REPARSE_POINT, template)
        if handle in {None, _INVALID_HANDLE}:
            raise c.WinError(c.get_last_error())
        try:
            identity = self.windows.checked_identity(handle, path)
            if expected is None:
                owned = w.HANDLE()
                if not self.duplicate(self.owner, handle, self.owner, c.byref(owned), 0, False, 2):  # SAME_ACCESS
                    raise c.WinError(c.get_last_error())
                self.pins.callback(self.windows.close, owned.value)
                self.expected[path] = identity
            elif identity != expected:
                raise ValueError(f"Windows canonical {path.name} identity changed before SQLite could use it")
            self.opened.add(path)
            return handle
        except BaseException:
            self.windows.close(handle)
            raise


@contextmanager
def _guard_sidecar_opens(windows, expected, pins, *, forbidden=()):
    global _VFS_CALLBACK
    with _VFS_LOCK:
        if _VFS_CALLBACK is not None:
            raise ValueError("a previous Windows SQLite VFS guard could not be restored")
        kernel = c.WinDLL("kernel32", use_last_error=True)
        vfs = _windows_vfs(kernel)
        get = c.CFUNCTYPE(c.c_void_p, c.POINTER(_WindowsVfs), c.c_char_p)(vfs.contents.get_system_call)
        set_call = c.CFUNCTYPE(c.c_int, c.POINTER(_WindowsVfs), c.c_char_p, c.c_void_p)(vfs.contents.set_system_call)
        previous = get(vfs, _CREATE_FILE)
        if not previous:
            raise ValueError("Windows SQLite VFS does not expose CreateFileW")
        signature = c.WINFUNCTYPE(w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD, c.c_void_p, w.DWORD, w.DWORD, w.HANDLE,
                                  use_last_error=True)
        guard = _SidecarOpens(windows, expected, pins, kernel, signature(previous), forbidden=forbidden)
        callback = signature(guard.create)
        if set_call(vfs, _CREATE_FILE, c.cast(callback, c.c_void_p)):
            raise ValueError("Windows SQLite VFS refused to guard CreateFileW")
        _VFS_CALLBACK = callback
        try:
            yield guard
        finally:
            if set_call(vfs, _CREATE_FILE, previous):
                raise ValueError("Windows SQLite VFS could not restore its original CreateFileW")
            _VFS_CALLBACK = None
            if guard.refusal is not None:
                raise ValueError(f"Windows canonical sidecar open refused: {guard.refusal}") from guard.refusal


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


def _check_pinned_files(windows, expected):
    for path, expected_id in expected.items():
        with windows.checked(path, directory=False, share_write=True) as (_, identity):
            if identity != expected_id:
                raise ValueError(f"Windows canonical {path.name} identity changed during SQLite use")


@contextmanager
def pin_canonical_wal(windows, database, initialize, *, close=None, snapshot=None, required_ids=None):
    """Check the opened database, WAL and SHM handles before SQLite uses them.

    The caller owns a dedicated SQLite process and holds the store lease.
    The trusted writer supplies its close callback so checkpoints and SQLite
    shutdown run with the same native guard and pins as startup.
    """
    journal, wal, shm = (database.with_name(database.name + suffix) for suffix in ("-journal", "-wal", "-shm"))
    if journal.exists() or journal.is_symlink():
        raise ValueError("Windows canonical authority requires the enrolled WAL store")
    sidecars = (wal, shm)
    existing = tuple(path for path in sidecars if path.exists() or path.is_symlink())
    if len(existing) == 1:
        raise ValueError("Windows canonical authority requires a complete crash-left WAL pair")
    with ExitStack() as pins:
        _, database_id = pins.enter_context(windows.checked(database, directory=False, share_write=True))
        expected = {database: database_id, wal: None, shm: None}
        for path in existing:
            _, expected[path] = pins.enter_context(windows.checked(path, directory=False, share_write=True))
        if required_ids is not None and {path.name: list(identity) for path, identity in expected.items()
                                         if identity is not None} != required_ids:
            raise ValueError("Windows maintenance source identities differ before SQLite open")
        forbidden = [journal]
        if snapshot is not None:
            _, expected[snapshot] = pins.enter_context(windows.checked(snapshot, directory=False, share_write=True))
            for suffix in ("-journal", "-wal", "-shm"):
                sidecar = snapshot.with_name(snapshot.name + suffix)
                if sidecar.exists() or sidecar.is_symlink():
                    raise ValueError("Windows canonical backup staging has an unexpected sidecar")
                forbidden.append(sidecar)
        with _guard_sidecar_opens(windows, expected, pins, forbidden=forbidden) as guard:
            try:
                initialize(existing)
                if guard.refusal is not None or guard.opened != set(expected):
                    raise ValueError("Windows SQLite did not use guarded opens for the canonical database and sidecars")
                _check_pinned_files(windows, expected)
                yield sidecars
            finally:
                if close is not None:
                    close()
            if close is not None:
                _check_pinned_files(windows, expected)


class _RenameInfo(c.Structure):
    _fields_ = [("replace", w.BOOL), ("root", w.HANDLE), ("length", w.DWORD), ("name", w.WCHAR * 1)]


def _rename_checked(windows, stage, destination, expected, *, directory=False, label="backup"):
    access = 0x80010000  # GENERIC_READ | DELETE
    flags = _OPEN_REPARSE_POINT | (0x02000000 if directory else 0)  # FILE_FLAG_BACKUP_SEMANTICS
    handle = windows.create(str(stage), access, 1, None, _OPEN_EXISTING, flags, None)
    if handle in {None, _INVALID_HANDLE}:
        raise c.WinError(c.get_last_error())
    try:
        if windows.checked_identity(handle, stage, directory=directory) != expected:
            raise ValueError(f"Windows {label} stage changed before publication")
        name = str(destination).encode("utf-16-le")
        size = _RenameInfo.name.offset + len(name) + c.sizeof(w.WCHAR)
        buffer = c.create_string_buffer(max(size, c.sizeof(_RenameInfo)))
        request = _RenameInfo.from_buffer(buffer)
        request.length = len(name)
        c.memmove(c.addressof(buffer) + _RenameInfo.name.offset, name, len(name))
        rename = c.WinDLL("kernel32", use_last_error=True).SetFileInformationByHandle
        rename.argtypes = (w.HANDLE, c.c_int, c.c_void_p, w.DWORD)
        rename.restype = w.BOOL
        if not rename(handle, 3, buffer, size):  # FileRenameInfo
            raise c.WinError(c.get_last_error())
    finally:
        windows.close(handle)
    # A Windows handle opened before rename can still report its opening path.
    # Under the pinned directory and store lease, verify a fresh destination handle.
    with windows.checked(destination, directory=directory) as (_, identity):
        if identity != expected:
            raise ValueError(f"Windows published {label} identity differs from its checked stage")


def _publish_backup(windows, stage, destination, expected):
    _rename_checked(windows, stage, destination, expected)


def _copy_backup(windows, database, stage, expected_epoch):
    from persistence.sqlite.admin._backup import copy_wal_snapshot

    with ExitStack() as connections:
        source = destination = None

        def initialize(_existing):
            nonlocal source, destination
            source = connections.enter_context(closing(sqlite3.connect(
                database.as_uri() + "?mode=ro", uri=True, timeout=0)))
            if source.execute("SELECT epoch FROM runtime_epoch WHERE singleton=1").fetchone() != (expected_epoch,):
                raise ValueError("stale Windows backup authority epoch")
            destination = connections.enter_context(closing(sqlite3.connect(stage.as_uri() + "?mode=rw", uri=True)))
            if destination.execute("PRAGMA journal_mode=MEMORY").fetchone() != ("memory",):
                raise ValueError("Windows backup staging requires a memory rollback journal")

        with pin_canonical_wal(windows, database, initialize, close=connections.close, snapshot=stage):
            copy_wal_snapshot(source, destination)
            # The SQLite backup API copies the WAL format header into the staged database.
            # The completed snapshot already has every committed page in its main file.
            connections.close()
            with closing(sqlite3.connect(stage.as_uri() + "?mode=ro&immutable=1", uri=True)) as snapshot:
                if snapshot.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                    raise ValueError("Windows backup staging failed SQLite integrity checks")


def backup_canonical_store(windows, context, unique_record, admit, *, generation, epoch):
    """Publish a checked snapshot in a new diagnostic generation under the retained-store lease."""
    if not re.fullmatch(r"[a-f0-9]{32}", generation) or type(epoch) is not int or epoch < 1:
        raise ValueError("invalid Windows backup authority binding")
    root = Path(context["runtime_root"])
    with (open_store(windows, context, unique_record, admit) as database,
          windows.checked(root, directory=True) as (_, root_id)):
        if root_id != tuple(dict(context["directory_ids"])["runtime_root"]):
            raise ValueError("Windows backup runtime root differs from admission")
        directory = root / f"canonical-backup-{generation}"
        directory.mkdir(mode=0o700)
        with windows.checked(directory, directory=True):
            stage = directory / "snapshot.partial"
            destination = directory / "snapshot.sqlite3"
            handle = windows.create(str(stage), 0x80000000, 3, None, _CREATE_NEW, _OPEN_REPARSE_POINT, None)
            if handle in {None, _INVALID_HANDLE}:
                raise c.WinError(c.get_last_error())
            try:
                expected = windows.checked_identity(handle, stage)
                _copy_backup(windows, database, stage, epoch)
            finally:
                windows.close(handle)
            _publish_backup(windows, stage, destination, expected)
        return destination


def _check_maintenance_gate(windows, home):
    root = home / _MAINTENANCE
    if os.path.lexists(root):
        with windows.checked(root, directory=True):
            if any(os.path.lexists(root / name) for name in ("pending", "quarantined")):
                raise ValueError("Windows retained session store requires offline maintenance recovery")


@contextmanager
def open_store(windows, context, unique_record, admit, *, offline_maintenance=False):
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
            if not offline_maintenance:
                _check_maintenance_gate(windows, home)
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
