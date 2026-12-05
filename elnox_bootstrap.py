"""elnox startup admission for CLI, ACP, gateway and desktop.

Run with the trusted interpreter and -I -S -B. The installer is responsible
for provisioning the fixed receipt alongside this entry point.
"""

import argparse
import ast
from contextlib import contextmanager
import ctypes as c
from ctypes import wintypes as w
import errno
import hashlib
from dataclasses import asdict, replace
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import subprocess
import sys
from types import ModuleType, SimpleNamespace


RECEIPT = ".elnox-install.json"
MAX_RECEIPT_BYTES = 64 * 1024
MAX_RESOLVER_BYTES = 128 * 1024
_DEFAULT_AGENTS_RECORD = ".elnox-default-agents.json"
AGENT_ROSTER = (
    ("fenko", "Fenko", "Permanent home assistant and orchestrator"),
    ("scout", "scout", "Research specialist"),
    ("echo", "echo", "Coding, implementation, and debugging"),
    ("null", "null", "Complex reasoning, system architecture, and project planning"),
)
HOME_AGENT = AGENT_ROSTER[0][0]
LEGACY_AGENT_ROSTER = ("morphy", "echo", "scout", "forge")
_DISABLED_AGENT = ".elnox-disabled"
WINDOWS_DESKTOP_LOCK = ".elnox-desktop.lock"


def specialist_soul(display, role):
    return f"You are {display}, an assistant in elnox. Your role is {role[0].lower() + role[1:]}.\n".encode()


class BootstrapRefusal(ValueError):
    """Startup could not establish ownership."""


class WindowsReceiptError(OSError):
    pass


# Standard and file read/execute rights. Any other allow bit is treated as
# potentially mutating, including DELETE_CHILD and generic write.
_READ_EXECUTE = 0xA01200A9
_TRUSTED_OS_SIDS = frozenset({"S-1-5-18", "S-1-5-32-544"})
_OWNER_RIGHTS_SID = "S-1-3-4"
_FILE_ATTRIBUTE_DIRECTORY = 0x10
_FILE_ATTRIBUTE_REPARSE_POINT = 0x400
_FILE_READ_ATTRIBUTES = 0x80
_READ_CONTROL = 0x20000
_GENERIC_READ = 0x80000000
_OPEN_EXISTING = 3
_SHARE_READ = 1
_SHARE_WRITE = 2
_OPEN_DIRECTORY_OR_REPARSE_POINT = 0x02200000
_FILE_ID_INFO = 18
_SID = re.compile(r"S-1-(?:[0-9]+-)*[0-9]+")


def _verify_windows_acl(owner, principal, aces):
    """Enforce the cooperative installation policy on a decoded DACL."""
    if owner != principal or not _SID.fullmatch(principal):
        raise WindowsReceiptError("object owner SID differs from the launch principal")
    if aces is None:
        raise WindowsReceiptError("missing or null DACL")
    for kind, mask, sid in aces:
        if kind not in {0, 1} or not _SID.fullmatch(sid):
            raise WindowsReceiptError("unsupported DACL entry")
        # The OWNER RIGHTS ACE applies to the object's owner, which we just
        # matched to the launch principal. CPython uses it for mkdir(0o700).
        if kind == 0 and sid not in _TRUSTED_OS_SIDS and sid not in {principal, _OWNER_RIGHTS_SID} and mask & ~_READ_EXECUTE:
            raise WindowsReceiptError("DACL grants write access to a foreign SID")


def _validate_windows_handle_path(requested, final, attributes, *, directory, links):
    path = PureWindowsPath(requested)
    target = PureWindowsPath(final.removeprefix("\\\\?\\"))
    if (not path.is_absolute() or path.drive.startswith("\\\\") or ".." in path.parts
            or target != path or attributes & _FILE_ATTRIBUTE_REPARSE_POINT):
        raise WindowsReceiptError("redirected, nonlocal or reparse-point path")
    if bool(attributes & _FILE_ATTRIBUTE_DIRECTORY) != directory or (not directory and links != 1):
        raise WindowsReceiptError("unexpected object type or hard-linked file")


class _FileInformation(c.Structure):
    _fields_ = [
        ("attributes", w.DWORD), ("creation", w.FILETIME), ("access", w.FILETIME),
        ("modified", w.FILETIME), ("volume", w.DWORD), ("size_hi", w.DWORD),
        ("size_lo", w.DWORD), ("links", w.DWORD), ("index_hi", w.DWORD), ("index_lo", w.DWORD),
    ]


class _FileId(c.Structure):
    _fields_ = [("volume", c.c_uint64), ("identifier", c.c_ubyte * 16)]


class _Overlapped(c.Structure):
    _fields_ = [("internal", c.c_size_t), ("internal_high", c.c_size_t),
                ("offset", w.DWORD), ("offset_high", w.DWORD), ("event", w.HANDLE)]


class _Acl(c.Structure):
    _fields_ = [
        ("revision", w.BYTE), ("reserved", w.BYTE), ("size", w.WORD),
        ("count", w.WORD), ("reserved2", w.WORD),
    ]


class _Ace(c.Structure):
    _fields_ = [("kind", w.BYTE), ("flags", w.BYTE), ("size", w.WORD), ("mask", w.DWORD)]


def _bind(dll, name, result, *parameters):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = parameters
    return function


def _require(success):
    if not success:
        raise c.WinError(c.get_last_error())


class WindowsReceipt:
    def __init__(self):
        kernel = c.WinDLL("kernel32", use_last_error=True)
        security = c.WinDLL("advapi32", use_last_error=True)
        pointer = c.c_void_p
        out = c.POINTER(pointer)
        u32 = w.DWORD
        handle = w.HANDLE
        self.close = _bind(kernel, "CloseHandle", w.BOOL, handle)
        self.free = _bind(kernel, "LocalFree", pointer, pointer)
        self.create = _bind(kernel, "CreateFileW", handle, w.LPCWSTR, u32, u32, pointer, u32, u32, handle)
        self.info = _bind(kernel, "GetFileInformationByHandle", w.BOOL, handle, c.POINTER(_FileInformation))
        self.file_id = _bind(kernel, "GetFileInformationByHandleEx", w.BOOL, handle, c.c_int, pointer, u32)
        self.path = _bind(kernel, "GetFinalPathNameByHandleW", u32, handle, w.LPWSTR, u32, u32)
        self.read = _bind(kernel, "ReadFile", w.BOOL, handle, pointer, u32, c.POINTER(u32), pointer)
        self.file_type = _bind(kernel, "GetFileType", u32, handle)
        self.lock = _bind(kernel, "LockFileEx", w.BOOL, handle, u32, u32, u32, u32, c.POINTER(_Overlapped))
        self.security = _bind(security, "GetSecurityInfo", u32, handle, c.c_int, u32, out, out, out, out, out)
        self.get_ace = _bind(security, "GetAce", w.BOOL, pointer, u32, out)
        self.sid_string = _bind(security, "ConvertSidToStringSidW", w.BOOL, pointer, out)
        self.sid_length = _bind(security, "GetLengthSid", u32, pointer)
        self.principal = self._principal(kernel, security)

    def _sid(self, sid):
        text = c.c_void_p()
        _require(self.sid_string(sid, c.byref(text)))
        try:
            return c.wstring_at(text)
        finally:
            self.free(text)

    def _principal(self, kernel, security):
        current = _bind(kernel, "GetCurrentProcess", w.HANDLE)
        current_thread = _bind(kernel, "GetCurrentThread", w.HANDLE)
        open_thread = _bind(security, "OpenThreadToken", w.BOOL, w.HANDLE, w.DWORD, w.BOOL,
                            c.POINTER(w.HANDLE))
        token = w.HANDLE()
        if open_thread(current_thread(), 8, True, c.byref(token)):
            self.close(token)
            raise WindowsReceiptError("impersonated launch principal")
        if c.get_last_error() != 1008:  # ERROR_NO_TOKEN
            raise c.WinError(c.get_last_error())
        open_token = _bind(security, "OpenProcessToken", w.BOOL, w.HANDLE, w.DWORD, c.POINTER(w.HANDLE))
        query = _bind(security, "GetTokenInformation", w.BOOL, w.HANDLE, c.c_int, c.c_void_p, w.DWORD,
                      c.POINTER(w.DWORD))
        _require(open_token(current(), 8, c.byref(token)))
        try:
            elevated, size = w.DWORD(), w.DWORD()
            _require(query(token, 20, c.byref(elevated), c.sizeof(elevated), c.byref(size)))
            if elevated.value:
                raise WindowsReceiptError("elevated Windows launch is outside per-user admission")
            if query(token, 1, None, 0, c.byref(size)) or c.get_last_error() != 122:
                raise WindowsReceiptError("unable to size Windows TokenUser")
            if not c.sizeof(c.c_void_p) <= size.value <= 65536:
                raise WindowsReceiptError("unexpected Windows TokenUser size")
            user = c.create_string_buffer(size.value)
            _require(query(token, 1, user, len(user), c.byref(size)))
            return self._sid(c.cast(user, c.POINTER(c.c_void_p))[0])
        finally:
            self.close(token)

    def _aces(self, acl):
        if not acl:
            return None
        result = []
        header = _Acl.from_address(acl.value)
        for index in range(header.count):
            entry = c.c_void_p()
            _require(self.get_ace(acl, index, c.byref(entry)))
            if entry.value is None or not (
                acl.value + c.sizeof(_Acl) <= entry.value <= acl.value + header.size - c.sizeof(_Ace)
            ):
                raise WindowsReceiptError("invalid DACL entry bounds")
            ace = _Ace.from_address(entry.value)
            sid = entry.value + c.sizeof(_Ace)
            if (ace.kind not in {0, 1} or ace.size < c.sizeof(_Ace) + 8
                    or entry.value + ace.size > acl.value + header.size):
                raise WindowsReceiptError("unsupported DACL entry")
            sid_size = self.sid_length(sid)
            if not 8 <= sid_size <= ace.size - c.sizeof(_Ace):
                raise WindowsReceiptError("invalid DACL SID")
            result.append((ace.kind, ace.mask, self._sid(sid)))
        return result

    def _verify_security(self, handle):
        owner, acl, descriptor = (c.c_void_p() for _ in range(3))
        error = self.security(handle, 1, 5, c.byref(owner), None, c.byref(acl), None, c.byref(descriptor))
        if error:
            raise c.WinError(error)
        try:
            if not owner:
                raise WindowsReceiptError("security descriptor is missing an owner SID")
            _verify_windows_acl(self._sid(owner), self.principal, self._aces(acl))
        finally:
            self.free(descriptor)

    def check_components(self, path):
        path = Path(path)
        _validate_windows_handle_path(str(path), str(path), _FILE_ATTRIBUTE_DIRECTORY, directory=True, links=1)
        for component in (*reversed(path.parents), path):
            try:
                info = component.lstat()
            except FileNotFoundError:
                return
            if getattr(info, "st_file_attributes", 0) & _FILE_ATTRIBUTE_REPARSE_POINT:
                raise WindowsReceiptError("reparse point in installation path")

    @contextmanager
    def checked(self, path, *, directory, owned=True, share_write=False):
        # OPEN_REPARSE_POINT protects the leaf. The normalized final path and
        # ancestor inspection also reject redirects above that leaf.
        path = Path(path)
        _validate_windows_handle_path(str(path), str(path), _FILE_ATTRIBUTE_DIRECTORY if directory else 0,
                             directory=directory, links=1)
        self.check_components(path)
        access = _FILE_READ_ATTRIBUTES | (_READ_CONTROL if owned else 0)
        if not directory:
            access |= _GENERIC_READ
        sharing = _SHARE_READ | (_SHARE_WRITE if share_write else 0)
        handle = self.create(str(path), access, sharing, None, _OPEN_EXISTING,
                             _OPEN_DIRECTORY_OR_REPARSE_POINT, None)
        _require(handle not in {None, c.c_void_p(-1).value})
        try:
            yield handle, self.checked_identity(handle, path, directory=directory, owned=owned)
        finally:
            self.close(handle)

    def checked_identity(self, handle, path, *, directory=False, owned=True):
        info = _FileInformation()
        _require(self.info(handle, c.byref(info)))
        final = c.create_unicode_buffer(32768)
        length = self.path(handle, final, len(final), 0)
        if not 0 < length < len(final):
            raise WindowsReceiptError("cannot determine final handle path")
        _validate_windows_handle_path(str(path), final.value, info.attributes,
                                     directory=directory, links=info.links)
        if owned:
            self._verify_security(handle)
        identity = _FileId()
        _require(self.file_id(handle, _FILE_ID_INFO, c.byref(identity), c.sizeof(identity)))
        index = int.from_bytes(identity.identifier, "little")
        if not index:
            raise WindowsReceiptError("missing native file identity")
        return identity.volume, index

    def read_record(self, path, limit):
        with self.checked(path, directory=False) as (handle, _):
            buffer, size = c.create_string_buffer(limit + 1), w.DWORD()
            _require(self.read(handle, buffer, len(buffer), c.byref(size), None))
            if size.value > limit:
                raise WindowsReceiptError(f"{path.name} exceeds its size limit")
            return buffer.raw[:size.value]

    @contextmanager
    def exclusive_lease(self, path, expected, label):
        with self.checked(path, directory=False) as (handle, identity):
            if list(identity) != expected or any(type(number) is not int for number in expected):
                raise WindowsReceiptError(f"Windows {label} lease file differs from its receipt")
            offset = _Overlapped()
            flags = 3  # LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY
            if not self.lock(handle, flags, 0, 1, 0, c.byref(offset)):
                error = c.get_last_error()
                if error == 33:  # ERROR_LOCK_VIOLATION
                    raise WindowsReceiptError(f"the enrolled Windows {label} is already leased")
                raise c.WinError(error)
            yield  # CloseHandle releases this process's byte-range lock.


def _file_id(info: os.stat_result) -> tuple[int, int]:
    if not info.st_ino:
        raise BootstrapRefusal("filesystem did not report a stable file identity")
    return info.st_dev, info.st_ino


def _verify_owner(info: os.stat_result, uid: int, label: str) -> None:
    if info.st_uid != uid or info.st_mode & 0o022:
        raise BootstrapRefusal(f"{label} must be owned by the launch principal and protected from peer writes")


def _verify_darwin_acl(fd: int) -> None:
    if sys.platform != "darwin":
        return
    libc = c.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
    get_acl = _bind(libc, "acl_get_fd", c.c_void_p, c.c_int)
    valid = _bind(libc, "acl_valid", c.c_int, c.c_void_p)
    first = _bind(libc, "acl_get_entry", c.c_int, c.c_void_p, c.c_int, c.POINTER(c.c_void_p))
    free = _bind(libc, "acl_free", c.c_int, c.c_void_p)

    c.set_errno(0)
    acl = get_acl(fd)
    if not acl:
        if c.get_errno() == errno.ENOENT:
            return
        raise BootstrapRefusal("unable to establish macOS extended ACL state")
    try:
        if valid(acl) != 0:
            raise BootstrapRefusal("invalid macOS extended ACL")
        entry = c.c_void_p()
        c.set_errno(0)
        # Darwin's ACL API accepts index 0 and reports EINVAL on an empty ACL.
        if first(acl, 0, c.byref(entry)) != -1 or c.get_errno() != errno.EINVAL:
            raise BootstrapRefusal("macOS extended ACLs require separate ownership review")
    finally:
        free(acl)


def _rename_exclusive(parent, source, target):
    """Atomically publish an entry without replacing any existing name."""
    symbol, flags = ("renameatx_np", 4) if sys.platform == "darwin" else ("renameat2", 1)
    try:
        rename = _bind(c.CDLL(None, use_errno=True), symbol, c.c_int,
                       c.c_int, c.c_char_p, c.c_int, c.c_char_p, c.c_uint)
    except AttributeError as exc:
        raise BootstrapRefusal("this platform does not support no-replace publication") from exc
    if rename(parent, os.fsencode(source), parent, os.fsencode(target), flags):
        error = c.get_errno()
        raise OSError(error, os.strerror(error), target)


def _read_record(parent: int, name: str, uid: int, limit: int, *, private: bool = False) -> bytes:
    observed = os.stat(name, dir_fd=parent, follow_symlinks=False)
    if not stat.S_ISREG(observed.st_mode) or observed.st_nlink != 1:
        raise BootstrapRefusal(f"{name} must be a regular file with one link")
    _verify_owner(observed, uid, name)
    # The fd anchors the lookup to the directory that was inspected. Nonblocking
    # open lets us refuse a FIFO without waiting for a writer.
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=parent), "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise BootstrapRefusal(f"{name} must be a regular file with one link")
        _verify_owner(info, uid, name)
        if _file_id(info) != _file_id(observed):
            raise BootstrapRefusal(f"{name} was replaced before it was opened")
        if private and info.st_mode & 0o077:
            raise BootstrapRefusal(f"{name} must be private to the launch principal")
        _verify_darwin_acl(handle.fileno())
        content = handle.read(limit + 1)
    if len(content) > limit:
        raise BootstrapRefusal(f"{name} exceeds its size limit")
    return content


def _unique_record(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise BootstrapRefusal("ownership record contains duplicate fields")
        result[key] = value
    return result


def _text(record: dict, key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise BootstrapRefusal(f"installation receipt requires {key}")
    return value


def _optional_text(record: dict, key: str) -> str | None:
    return None if record.get(key) is None else _text(record, key)


def _directory_inventory(record: dict) -> dict[Path, tuple[int, int]]:
    entries = record.get("directories")
    if not isinstance(entries, dict):
        raise BootstrapRefusal("installation receipt requires a directory inventory")
    result = {}
    for name, identity in entries.items():
        path = Path(name)
        if (not path.is_absolute() or ".." in path.parts or path in result
                or not isinstance(identity, list) or len(identity) != 2
                or any(type(number) is not int or number < 0 for number in identity)
                or identity[1] == 0):
            raise BootstrapRefusal("invalid directory inventory")
        result[path] = tuple(identity)
    return result


def _entry_stat(parent: int, name: str) -> os.stat_result | None:
    try:
        return os.stat(name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return None


def _refuse_pending_recovery(code_fd: int, uid: int) -> None:
    if _entry_stat(code_fd, ".hermes-update-zip-swap") is not None:
        raise BootstrapRefusal("interrupted archive update requires separate review")
    git = _entry_stat(code_fd, ".git")
    if git is None:
        return
    if not stat.S_ISDIR(git.st_mode):
        raise BootstrapRefusal("redirected or linked Git metadata is unsupported by read-only admission")
    git_fd = os.open(".git", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=code_fd)
    try:
        _verify_owner(os.fstat(git_fd), uid, "Git metadata")
        _verify_darwin_acl(git_fd)
        for marker in ("hermes-update-pull", "hermes-update-pull.claim",
                       "MERGE_HEAD", "rebase-merge", "rebase-apply"):
            if _entry_stat(git_fd, marker) is not None:
                raise BootstrapRefusal("pending checkout transaction requires separate review")
    finally:
        os.close(git_fd)


def _parse_installation(raw, code, principal, code_id):
    record = json.loads(raw, object_pairs_hook=_unique_record)
    if not isinstance(record, dict) or type(record.get("version")) is not int or record["version"] != 1:
        raise BootstrapRefusal("unsupported installation receipt version")
    if record.get("product") != "elnox" or record.get("principal") != principal:
        raise BootstrapRefusal("installation receipt belongs to a different product or principal")
    if "agent_roster_version" in record and (type(record["agent_roster_version"]) is not int
                                              or record["agent_roster_version"] != 2):
        raise BootstrapRefusal("unsupported installation agent roster version")
    if Path(_text(record, "code_root")) != code:
        raise BootstrapRefusal("installation receipt belongs to a different code root")
    inventory = _directory_inventory(record)
    if inventory.get(code) != code_id:
        raise BootstrapRefusal("installation receipt does not match the code directory identity")
    return record, inventory


def _verify_default_agents(raw, root, root_id, identity):
    record = json.loads(raw, object_pairs_hook=_unique_record)
    if not isinstance(record, dict) or type(record.get("version")) is not int or record["version"] not in (1, 2):
        raise BootstrapRefusal("unsupported default agent record version")
    if (record.get("product") != identity.product.value
            or record.get("installation_id") != identity.installation_id
            or record.get("principal") != identity.principal
            or record.get("data_root") != str(root)):
        raise BootstrapRefusal("default agent record belongs to a different installation or data root")
    data_id = record.get("data_identity")
    if (data_id != list(root_id) or any(type(number) is not int for number in data_id)):
        raise BootstrapRefusal("default agent record does not match the data directory identity")
    defaults = list(LEGACY_AGENT_ROSTER) if record["version"] == 1 else [row[0] for row in AGENT_ROSTER]
    if record.get("defaults") != defaults:
        raise BootstrapRefusal("default agent record has an invalid roster")
    if record["version"] == 2:
        file_id = record.get("home_identity")
        if (not isinstance(file_id, list) or len(file_id) != 2
                or any(type(value) is not int or value < 0 for value in file_id) or not file_id[1]):
            raise BootstrapRefusal("default agent record has an invalid home identity")
    return record


def _windows_pending_recovery(code, windows):
    try:
        (code / ".hermes-update-zip-swap").lstat()
    except FileNotFoundError:
        pass
    else:
        raise BootstrapRefusal("interrupted archive update requires separate review")
    git = code / ".git"
    try:
        git.lstat()
    except FileNotFoundError:
        return
    with windows.checked(git, directory=True):
        for marker in ("hermes-update-pull", "hermes-update-pull.claim",
                       "MERGE_HEAD", "rebase-merge", "rebase-apply"):
            try:
                (git / marker).lstat()
            except FileNotFoundError:
                continue
            raise BootstrapRefusal("pending checkout transaction requires separate review")


def _load_windows_installation(code, windows, principal):
    with windows.checked(code, directory=True) as (_, identity):
        raw = windows.read_record(code / RECEIPT, MAX_RECEIPT_BYTES)
        record, inventory = _parse_installation(raw, code, principal, identity)
        _windows_pending_recovery(code, windows)
        source = windows.read_record(code / "product_ownership.py", MAX_RESOLVER_BYTES)
        if "source_install_version" in record:
            if hashlib.sha256(source).hexdigest() != _text(record, "resolver_sha256"):
                raise BootstrapRefusal("ownership resolver differs from the installation receipt")
            entry = windows.read_record(code / "elnox_bootstrap.py", MAX_RESOLVER_BYTES)
            if hashlib.sha256(entry).hexdigest() != _text(record, "bootstrap_sha256"):
                raise BootstrapRefusal("bootstrap differs from the installation receipt")
    return record, inventory, source


def _load_installation(code: Path, uid: int) -> tuple[dict, dict[Path, tuple[int, int]], bytes]:
    code_fd = os.open(code, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(code_fd)
        _verify_owner(info, uid, "code root")
        _verify_darwin_acl(code_fd)
        raw = _read_record(code_fd, RECEIPT, uid, MAX_RECEIPT_BYTES)
        record, inventory = _parse_installation(raw, code, f"uid:{uid}", _file_id(info))
        _refuse_pending_recovery(code_fd, uid)
        source = _read_record(code_fd, "product_ownership.py", uid, MAX_RESOLVER_BYTES)
        if "source_install_version" in record and hashlib.sha256(source).hexdigest() != _text(record, "resolver_sha256"):
            raise BootstrapRefusal("ownership resolver differs from the installation receipt")
    finally:
        os.close(code_fd)
    return record, inventory, source


_PYTHON_PROBE_ENTRIES = {
    "cli": ("hermes_cli", "main.py"),
    "acp": ("acp_adapter", "entry.py"),
    "gateway": ("gateway", "run.py"),
}
_PROBE_NAME = "_elnox_admitted_probe"


def _open_probe_directory(location, uid, expected=None, *, parent=None):
    fd = os.open(location, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        info = os.fstat(fd)
        _verify_owner(info, uid, "launch probe directory")
        _verify_darwin_acl(fd)
        if expected is not None and _file_id(info) != expected:
            raise BootstrapRefusal("code root changed before the launch probe")
        return fd
    except BaseException:
        os.close(fd)
        raise


def _python_launch_probe(directory, surface, uid):
    package, filename = _PYTHON_PROBE_ENTRIES[surface]
    fd = _open_probe_directory(package, uid, parent=directory)
    try:
        source = _read_record(fd, filename, uid, 1024 * 1024)
    finally:
        os.close(fd)
    path = f"{package}/{filename}"
    tree = ast.parse(source, filename=path)
    statements = tree.body[1:] if ast.get_docstring(tree, clean=False) is not None else tree.body
    guard = ast.parse(f"if __name__ == {_PROBE_NAME!r}: raise SystemExit(0)").body[0]
    if not statements or ast.dump(statements[0]) != ast.dump(guard):
        raise BootstrapRefusal("Python entry point is missing its first-statement launch probe guard")
    try:
        exec(compile(tree, path, "exec"), {"__name__": _PROBE_NAME})
    except SystemExit as exc:
        if exc.code != 0:
            raise BootstrapRefusal("Python entry point rejected the launch probe") from exc
    else:
        raise BootstrapRefusal("Python entry point did not stop at the launch probe guard")
    return {"entry": path}


def _verify_elf_probe_file(handle, name, uid, digest, *, executable=False):
    info = os.fstat(handle.fileno())
    _verify_owner(info, uid, name)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or (executable and not info.st_mode & stat.S_IXUSR):
        raise BootstrapRefusal(f"{name} must be a protected single-link file of the expected type")
    if handle.read(4) != b"\x7fELF":
        raise BootstrapRefusal(f"{name} is not an ELF file")
    handle.seek(0)
    if not re.fullmatch("[0-9a-f]{64}", digest) or hashlib.file_digest(handle, "sha256").hexdigest() != digest:
        raise BootstrapRefusal(f"{name} differs from the installation receipt")


def _desktop_launch_probe(directory, receipt, uid):
    binary_digest = _text(receipt, "desktop_probe_sha256")
    library_digest = _text(receipt, "desktop_ffmpeg_sha256")
    runtime = _open_probe_directory("desktop-runtime", uid, parent=directory)
    try:
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open("libffmpeg.so", flags, dir_fd=runtime), "rb") as library:
            _verify_elf_probe_file(library, "Electron companion library", uid, library_digest)
        with os.fdopen(os.open("electron", flags, dir_fd=runtime), "rb") as executable:
            _verify_elf_probe_file(executable, "Electron executable", uid, binary_digest, executable=True)
            fd = executable.fileno()
            completed = subprocess.run(
                [f"/proc/self/fd/{fd}", "-p", "process.versions.electron"],
                env={"ELECTRON_RUN_AS_NODE": "1"}, pass_fds=(fd,),
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20, check=False,
            )
    finally:
        os.close(runtime)
    version = completed.stdout.strip()
    if completed.returncode != 0 or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][a-zA-Z0-9.-]+)?", version):
        raise BootstrapRefusal("Electron runtime version probe failed")
    return {"entry": "desktop-runtime/electron", "electron_version": version}


def _run_launch_probe(code, context, receipt, surface, uid):
    root_id = dict(context.directory_ids)["code_root"]
    fd = _open_probe_directory(code, uid, root_id)
    try:
        _refuse_pending_recovery(fd, uid)
        if surface == "desktop":
            return _desktop_launch_probe(fd, receipt, uid)
        return _python_launch_probe(fd, surface, uid)
    finally:
        os.close(fd)


def _verify_installed_desktop(context, record, inventory, *, require_desktop_state=False):
    """Require deterministic installed desktop roots before any GUI startup."""
    ids = dict(context.directory_ids)
    for field in ("data_root", "runtime_root", "desktop_user_data"):
        expected = Path(_text(record, field))
        if getattr(context, field) != expected:
            raise BootstrapRefusal(f"installed desktop {field} is redirected")
        live = ids.get(field)
        if field == "desktop_user_data" and live is None and not require_desktop_state:
            continue  # Admission does not allocate Electron userData.
        if live is None or live != inventory.get(expected):
            raise BootstrapRefusal(f"installed desktop {field} does not match an enrolled directory")


def _check_desktop_contents(parent, uid, device):
    with os.scandir(parent) as entries:
        for entry in entries:
            info = entry.stat(follow_symlinks=False)
            _verify_owner(info, uid, "desktop state entry")
            if info.st_dev != device:
                raise BootstrapRefusal("desktop state crosses an enrolled filesystem boundary")
            if stat.S_ISDIR(info.st_mode):
                child = _open_probe_directory(entry.name, uid, _file_id(info), parent=parent)
                try:
                    _check_desktop_contents(child, uid, device)
                finally:
                    os.close(child)
            elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise BootstrapRefusal("desktop state contains a linked or non-regular entry")
            elif sys.platform == "darwin":
                flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                with os.fdopen(os.open(entry.name, flags, dir_fd=parent), "rb") as handle:
                    current = os.fstat(handle.fileno())
                    _verify_owner(current, uid, "desktop state entry")
                    if _file_id(current) != _file_id(info) or current.st_nlink != 1:
                        raise BootstrapRefusal("desktop state file changed before inspection")
                    _verify_darwin_acl(handle.fileno())


def _check_window_singleton(fd, uid):
    import socket

    parent = os.getppid()
    for name in ("SingletonLock", "SingletonCookie", "SingletonSocket"):
        info = _entry_stat(fd, name)
        if info is None or not stat.S_ISLNK(info.st_mode) or info.st_uid != uid or info.st_nlink != 1:
            raise BootstrapRefusal("Electron did not publish the expected owned singleton entries")
    if (parent <= 1 or os.readlink("SingletonLock", dir_fd=fd) != f"{socket.gethostname()}-{parent}"
            or os.getppid() != parent):
        raise BootstrapRefusal("Electron singleton does not name the broker's live parent")


def _check_window_channel():
    import socket
    import struct

    parent = os.getppid()
    if not stat.S_ISSOCK(os.fstat(0).st_mode):
        raise BootstrapRefusal("the native window requires a private supervisor socket")
    with socket.socket(fileno=os.dup(0)) as channel:
        if (channel.family != socket.AF_UNIX or channel.type != socket.SOCK_STREAM
                or channel.getsockname() or channel.getpeername()):
            raise BootstrapRefusal("the native window requires an unnamed supervisor socket pair")
        peer = struct.Struct("3i")
        pid, uid, _ = peer.unpack(channel.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, peer.size))
    if parent <= 1 or pid != parent or uid != os.getuid() or os.getppid() != parent:
        raise BootstrapRefusal("the native supervisor socket does not belong to the broker's live parent")


def _lease_desktop_state(context, fd, *, from_window=False):
    import fcntl

    uid = os.getuid()
    state = Path(context["desktop_user_data"])
    expected = dict(context["directory_ids"]).get("desktop_user_data")
    info = os.fstat(fd)
    if (context.get("home_agent") != HOME_AGENT or expected is None or _file_id(info) != expected
            or not stat.S_ISDIR(info.st_mode) or info.st_uid != uid or info.st_mode & 0o077):
        raise BootstrapRefusal("native desktop state must be enrolled and private to the admitted installation")
    live = _open_probe_directory(state, uid, expected)
    try:
        if from_window:
            # A separate open must conflict first. The inherited description
            # must then own that same lock, rather than take an idle one.
            try:
                fcntl.flock(live, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                pass
            else:
                raise BootstrapRefusal("the native window did not retain its desktop state lease")
    finally:
        os.close(live)
    # The parent passes its open file description. Its descriptor keeps this
    # kernel lease even after the admission subprocess exits.
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        raise BootstrapRefusal("the enrolled desktop state is already leased") from exc
    if from_window:
        _check_window_singleton(fd, uid)
        return
    if any(_entry_stat(fd, name) is not None for name in ("SingletonLock", "SingletonCookie", "SingletonSocket")):
        raise BootstrapRefusal("unverified Electron singleton state requires separate review")
    _check_desktop_contents(fd, uid, info.st_dev)


@contextmanager
def _windows_desktop_lease(code, context):
    windows = WindowsReceipt()
    record, inventory, _ = _load_windows_installation(code, windows, windows.principal)
    if (record.get("windows_install_version") != 1 or context.get("home_agent") != HOME_AGENT
            or context["profile"] != HOME_AGENT or not isinstance(record.get("desktop_lease_identity"), list)):
        raise BootstrapRefusal("the Windows desktop lease requires source setup with the protected home roster")
    state, runtime = Path(context["desktop_user_data"]), Path(context["runtime_root"])
    with (windows.checked(state, directory=True) as (_, state_id),
          windows.checked(runtime, directory=True) as (_, runtime_id),
          windows.exclusive_lease(runtime / WINDOWS_DESKTOP_LOCK, record["desktop_lease_identity"], "desktop state")):
        if state_id != inventory.get(state) or runtime_id != inventory.get(runtime):
            raise BootstrapRefusal("Windows desktop or runtime directory changed before its lease")
        if _admit(code, "desktop", HOME_AGENT) != context:
            raise BootstrapRefusal("Windows installation changed during desktop lease acquisition")
        yield windows


def _hold_windows_desktop_lease(code, context):
    import msvcrt

    with _windows_desktop_lease(code, context) as windows:
        if windows.file_type(msvcrt.get_osfhandle(sys.stdin.fileno())) != 3:  # FILE_TYPE_PIPE
            raise BootstrapRefusal("the Windows desktop lease requires a supervisor pipe")
        print(json.dumps(context, default=str), flush=True)
        if sys.stdin.buffer.read(1):
            raise BootstrapRefusal("the Windows desktop lease accepts only supervisor shutdown by EOF")
    return 0


def _checked_windows_module(windows, code, record, name):
    filename = f"elnox_windows_{name}.py"
    key = {"desktop": "windows_desktop_launcher_sha256", "gateway": "windows_gateway_transport_sha256",
           "store": "windows_session_store_sha256"}[name]
    source = windows.read_record(code / filename, MAX_RESOLVER_BYTES)
    if hashlib.sha256(source).hexdigest() != _text(record, key):
        raise BootstrapRefusal(f"Windows {name} differs from the installation receipt")
    module = ModuleType(f"_elnox_windows_{name}")
    exec(compile(source, str(code / filename), "exec"), module.__dict__)
    return module


def _launch_windows_desktop_window(code, digests, hold):
    context = _admit(code, "desktop", None)
    with (_windows_desktop_lease(code, context) as windows,
          windows.checked(code / RECEIPT, directory=False)):
        raw = windows.read_record(code / RECEIPT, MAX_RECEIPT_BYTES)
        module = _checked_windows_module(windows, code, json.loads(raw), "desktop")
        return module.launch(windows, code, context, hashlib.sha256(raw).hexdigest(), digests, hold)


def _probe_windows_gateway_transport(code, args):
    child = args.windows_gateway_transport_child
    surface = "gateway" if child else "desktop"
    if sys.platform != "win32" or args.surface != surface or args.profile is not None:
        raise BootstrapRefusal("gateway transport probe needs native Windows home admission")
    context = _admit(code, surface, HOME_AGENT)
    if child:
        windows = WindowsReceipt()
        with windows.checked(code / RECEIPT, directory=False):
            record, _, _ = _load_windows_installation(code, windows, windows.principal)
            return _checked_windows_module(windows, code, record, "gateway").probe_child(context, child)
    with (_windows_desktop_lease(code, context) as windows,
          windows.checked(code / RECEIPT, directory=False)):
        record, _, _ = _load_windows_installation(code, windows, windows.principal)
        desktop = _checked_windows_module(windows, code, record, "desktop")
        return _checked_windows_module(windows, code, record, "gateway").probe_supervisor(
            code, context, desktop, hold=args.windows_gateway_transport_hold)


def _probe_windows_session_lease(code, args):
    if sys.platform != "win32" or args.surface != "gateway" or args.profile is not None:
        raise BootstrapRefusal("retained store probe needs native Windows home admission")
    context = _admit(code, "gateway", HOME_AGENT)
    windows = WindowsReceipt()
    with windows.checked(code / RECEIPT, directory=False):
        record, _, _ = _load_windows_installation(code, windows, windows.principal)
        store = _checked_windows_module(windows, code, record, "store")
        result = store.probe(windows, context, _unique_record, lambda: _admit(code, "gateway", HOME_AGENT))
        print(json.dumps(result))
    return 0


def _windows_desktop_command(code, args):
    if sys.platform != "win32" or args.surface != "desktop" or args.profile is not None:
        raise BootstrapRefusal("Windows desktop lease and window require native default-home desktop admission")
    if args.launch_windows_desktop_window is not None:
        return _launch_windows_desktop_window(code, args.launch_windows_desktop_window, args.windows_desktop_window_hold)
    if args.windows_desktop_window_hold:
        raise BootstrapRefusal("Windows probe hold requires a Windows desktop window")
    return _hold_windows_desktop_lease(code, _admit(code, "desktop", None))


def _desktop_state_command(code, context, args):
    broker_fd = (args.hold_desktop_window_backend if args.hold_desktop_window_backend is not None
                 else args.hold_desktop_backend)
    state_fd = args.lease_desktop_state if broker_fd is None else broker_fd
    if state_fd is None:
        return None
    minimum_fd = 3 if sys.platform == "darwin" else 4
    if (sys.platform not in {"linux", "darwin"} or args.surface != "desktop" or state_fd < minimum_fd
            or (broker_fd is not None and sys.platform != "linux")):
        raise BootstrapRefusal("desktop state leases require an admitted platform and desktop descriptor")
    from_window = args.hold_desktop_window_backend is not None
    _lease_desktop_state(context, state_fd, from_window=from_window)
    if broker_fd is None:
        return None
    if from_window:
        _check_window_channel()
        operation = "desktop-window-broker"
    else:
        if not stat.S_ISFIFO(os.fstat(0).st_mode):
            raise BootstrapRefusal("the owned desktop backend requires a private supervisor pipe")
        operation = "desktop-broker"
    return _launch_disposable_session(code, context, operation, None, surface="desktop")


def _admit(code: Path, surface: str, profile: str | None, *, launch_probe: bool = False) -> dict:
    if launch_probe and sys.platform != "linux":
        raise BootstrapRefusal("packaged launch probes require verified native platform tests")
    windows = WindowsReceipt() if sys.platform == "win32" else None
    if windows is not None:
        principal = windows.principal
        record, inventory, source = _load_windows_installation(code, windows, principal)
    elif sys.platform in {"linux", "darwin"}:
        uid = os.getuid()
        if uid != os.geteuid() or os.getgid() != os.getegid():
            raise BootstrapRefusal("launch principal changed across a privileged boundary")
        principal = f"uid:{uid}"
        record, inventory, source = _load_installation(code, uid)
    else:
        raise BootstrapRefusal("native receipt ownership verification is unavailable on this platform")

    # Load the one checked module from the verified fd snapshot. This keeps
    # checkout search paths and bytecode caches outside admission.
    resolver = ModuleType("product_ownership")
    resolver.__file__ = str(code / "product_ownership.py")
    sys.modules[resolver.__name__] = resolver
    exec(compile(source, resolver.__file__, "exec"), resolver.__dict__)

    identity = resolver.InstallIdentity(resolver.Product.ELNOX, _text(record, "installation_id"), principal)
    descriptor = resolver.InstallDescriptor(
        identity, resolver.Platform(sys.platform), _text(record, "account_data_base"), str(code),
        _text(record, "runtime_root"), _optional_text(record, "desktop_user_data"),
        _optional_text(record, "data_root"), _optional_text(record, "shared_auth_dir"),
    )
    modes = {"cli": resolver.LaunchMode.INTERACTIVE, "acp": resolver.LaunchMode.ACP,
             "gateway": resolver.LaunchMode.SUPERVISED, "desktop": resolver.LaunchMode.DESKTOP}
    foreign = record.get("foreign_roots")
    if not isinstance(foreign, list) or any(not isinstance(path, str) for path in foreign):
        raise BootstrapRefusal("installation receipt requires a foreign root inventory")

    @contextmanager
    def checked_directory(location, expected, *, parent=None):
        if windows is not None:
            with windows.checked(location, directory=True) as (_, live):
                if expected is not None and live != expected:
                    raise BootstrapRefusal("directory changed after resolution")
                yield None
        else:
            fd = os.open(location, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            try:
                info = os.fstat(fd)
                if expected is not None and _file_id(info) != expected:
                    raise BootstrapRefusal("directory changed after resolution")
                _verify_owner(info, uid, str(location))
                _verify_darwin_acl(fd)
                yield fd
            finally:
                os.close(fd)

    def optional_record(location, fd, name, limit, *, private=False):
        try:
            if windows is not None:
                return windows.read_record(location / name, limit)
            return _read_record(fd, name, uid, limit, private=private)
        except FileNotFoundError:
            return None

    def observe(path):
        if windows is not None:
            windows.check_components(path)
        evidence = resolver.observe_directory(path)
        canonical = Path(evidence.canonical)
        if windows is not None:
            if Path(path) != canonical:
                raise BootstrapRefusal("Windows directory redirected during observation")
            if evidence.exists:
                with windows.checked(canonical, directory=True, owned=False) as (_, live):
                    evidence = replace(evidence, file_id=live)
        if canonical not in inventory:
            return evidence
        if inventory[canonical] != evidence.file_id:
            raise BootstrapRefusal("enrolled directory no longer matches the receipt")
        with checked_directory(canonical, evidence.file_id):
            pass
        return replace(evidence, owner=identity)

    def resolve(selected=profile):
        return resolver.resolve_ownership(
            descriptor, principal=principal, mode=modes[surface], observe=observe,
            foreign_roots=tuple(foreign), explicit_profile=selected,
            pinned_profile=_optional_text(record, "gateway_profile") if surface == "gateway" else None,
        )

    def read_preferences(context):
        root = Path(context.data_root)
        seed, sticky = None, None
        if root not in inventory:
            if record.get("agent_roster_version") == 2:
                raise BootstrapRefusal("the protected agent roster requires an enrolled data root")
            return seed, sticky
        root_id = inventory[root]
        with checked_directory(root, root_id) as fd:
            raw = optional_record(root, fd, _DEFAULT_AGENTS_RECORD, MAX_RECEIPT_BYTES)
            if raw is not None:
                seed = _verify_default_agents(raw, root, root_id, identity)
                if seed["version"] == 2:
                    profiles = root / "profiles"
                    home = profiles / HOME_AGENT
                    profile_dir = profiles if windows else "profiles"
                    home_dir = home if windows else HOME_AGENT
                    with checked_directory(profile_dir, None, parent=fd) as profiles_fd:
                        with checked_directory(home_dir, tuple(seed["home_identity"]), parent=profiles_fd) as home_fd:
                            if optional_record(home, home_fd, _DISABLED_AGENT, 0, private=True) is not None:
                                raise BootstrapRefusal("the permanent home agent is disabled on disk")
                    return seed, None
            if record.get("agent_roster_version") == 2:
                raise BootstrapRefusal("the protected agent roster record is missing or outdated")
            if profile is None and (surface == "cli" or (seed and surface != "gateway")):
                raw = optional_record(root, fd, "active_profile", 256)
                if raw is not None:
                    sticky = raw.decode("utf-8-sig").strip()
        return seed, sticky

    def profile_disabled(context):
        root, home = Path(context.data_root), Path(context.profile_home)
        profile_id = dict(context.directory_ids).get("profile_home")
        if profile_id is None:
            raise BootstrapRefusal("named profile has no stable directory identity")
        with checked_directory(root, inventory[root]) as root_fd:
            if windows is not None:
                with checked_directory(home, profile_id) as fd:
                    return optional_record(home, fd, _DISABLED_AGENT, 0) is not None
            with checked_directory("profiles", None, parent=root_fd) as profiles_fd:
                with checked_directory(context.profile, profile_id, parent=profiles_fd) as fd:
                    return optional_record(home, fd, _DISABLED_AGENT, 0, private=True) is not None

    def select_profile(context):
        seed, sticky = read_preferences(context)
        if seed and seed["version"] == 2:
            if surface != "gateway":
                context = resolve(HOME_AGENT if profile in (None, "default") else profile)
            if context.profile == "default":
                raise BootstrapRefusal("the reserved default profile cannot run the managed gateway")
            if context.profile == HOME_AGENT and dict(context.directory_ids)["profile_home"] != tuple(seed["home_identity"]):
                raise BootstrapRefusal("the permanent home agent changed during admission")
            if context.profile != HOME_AGENT and profile_disabled(context):
                raise BootstrapRefusal(f"profile {context.profile!r} is disabled")
            return context, HOME_AGENT
        implicit_agent = seed and profile is None and surface != "gateway"
        selected = sticky or (LEGACY_AGENT_ROSTER[0] if implicit_agent else None)
        if selected:
            try:
                context = resolve(selected)
            except resolver.OwnershipRefusal as exc:
                # An inaccessible or redirected profile still refuses admission.
                if not (implicit_agent and exc.selector == "profile" and exc.reason == "required directory is missing"):
                    raise
        managed = seed or record.get("agent_management_sha256") is not None
        if managed and context.profile != "default" and profile_disabled(context):
            if not implicit_agent:
                raise BootstrapRefusal(f"profile {context.profile!r} is disabled")
            context = resolve("default")
        return context, None

    try:
        context, home_agent = select_profile(resolve())
    except resolver.OwnershipRefusal as exc:
        raise BootstrapRefusal(str(exc)) from exc

    for name, expected in context.directory_ids:
        with checked_directory(Path(getattr(context, name)), expected):
            pass
    if surface == "desktop" and "source_install_version" in record:
        _verify_installed_desktop(context, record, inventory, require_desktop_state=windows is not None)
    result = asdict(context)
    if home_agent is not None:
        result["home_agent"] = home_agent
    if launch_probe:
        result["launch_probe"] = _run_launch_probe(code, context, record, surface, uid)
    return result


def _load_session_module(code, fd, uid, receipt, module_name, digest_name):
    path = code / (module_name + ".py")
    source = _read_record(fd, path.name, uid, MAX_RESOLVER_BYTES)
    if hashlib.sha256(source).hexdigest() != receipt.get(digest_name):
        raise BootstrapRefusal(f"{path.name} differs from the installation receipt")
    module = ModuleType(module_name)
    module.__file__ = str(path)
    sys.modules[module_name] = module
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


@contextmanager
def _leased_profile(code, context, surface):
    import fcntl

    ids = dict(context["directory_ids"])
    profile = Path(context["profile_home"])
    profile_id = ids.get("profile_home")
    if profile_id is None:
        raise BootstrapRefusal("disposable session profile must be enrolled")
    fd = _open_probe_directory(profile, os.getuid(), tuple(profile_id))
    try:
        if context["profile"] != "default":
            try:
                fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise BootstrapRefusal("profile is being changed. Retry after the operation completes") from exc
        checked = _admit(code, surface, context["profile"])
        if dict(checked["directory_ids"]).get("profile_home") != profile_id:
            raise BootstrapRefusal("profile changed before the session acquired its lease")
        yield fd
    finally:
        os.close(fd)


def _desktop_launch_config(code, context):
    """Project the electron_flags stanza for the build-bound launch config reader."""
    with _leased_profile(code, context, "desktop") as profile_fd:
        try:
            data = _read_record(profile_fd, "config.yaml", os.getuid(), MAX_RESOLVER_BYTES)
        except FileNotFoundError:
            return ""
    lines = [line.removesuffix("\r") for line in data.decode("utf-8").split("\n")]
    start = next((index for index, line in enumerate(lines) if re.fullmatch(r"desktop:\s*(?:#.*)?", line)), None)
    if start is None:
        return ""
    flags = ["desktop:"]
    in_flags = False
    for line in lines[start + 1:]:
        if line and not line[0].isspace():
            break
        in_flags = line.startswith("  electron_flags:") or (in_flags and line.startswith("    - "))
        if in_flags:
            flags.append(line)
    return "\n".join(flags)


def _agent_command(code, argv):
    if sys.platform != "linux":
        raise BootstrapRefusal("agent management requires the verified Linux installation")
    context = _admit(code, "cli", "default")
    uid = os.getuid()
    fd = _open_probe_directory(code, uid, dict(context["directory_ids"])["code_root"])
    try:
        _refuse_pending_recovery(fd, uid)
        record, _ = _parse_installation(_read_record(fd, RECEIPT, uid, MAX_RECEIPT_BYTES),
                                        code, f"uid:{uid}", _file_id(os.fstat(fd)))
        worker = _load_session_module(code, fd, uid, record, "elnox_agents", "agent_management_sha256")
        api = SimpleNamespace(open_directory=_open_probe_directory, read_record=_read_record,
                              file_id=_file_id, entry_stat=_entry_stat, rename_exclusive=_rename_exclusive,
                              current_profile=lambda: _admit(code, "cli", None)["profile"],
                              admit=lambda: _admit(code, "cli", "default"), roster=AGENT_ROSTER)
        return worker.run(argv, context, api)
    finally:
        os.close(fd)


def _session_store_api(code, surface):
    return SimpleNamespace(lease_profile=lambda checked: _leased_profile(code, checked, surface),
                           admit=lambda profile: _admit(code, surface, profile), refusal=BootstrapRefusal,
                           read_record=_read_record, unique_record=_unique_record, entry_stat=_entry_stat,
                           file_id=_file_id, rename_exclusive=_rename_exclusive)


def _status_session_store(code, context):
    uid = os.getuid()
    fd = _open_probe_directory(code, uid, dict(context["directory_ids"])["code_root"])
    try:
        _refuse_pending_recovery(fd, uid)
        record, _ = _parse_installation(_read_record(fd, RECEIPT, uid, MAX_RECEIPT_BYTES),
                                        code, f"uid:{uid}", _file_id(os.fstat(fd)))
        worker = _load_session_module(code, fd, uid, record, "elnox_session_store", "session_store_sha256")
        print(json.dumps(worker.inspect_store(context, _session_store_api(code, "cli"))))
        return 0
    finally:
        os.close(fd)


def _retained_options(code, fd, profile_fd, uid, record, context, surface):
    store = _load_session_module(code, fd, uid, record, "elnox_session_store", "session_store_sha256")
    storage = store.open_store(context, _session_store_api(code, surface), create=surface != "desktop")
    try:
        config = _read_record(profile_fd, "config.yaml", uid, MAX_RESOLVER_BYTES)
    except FileNotFoundError:
        config = None
    return storage, config


def _desktop_bootstrap_source(fd, uid, record):
    source = _read_record(fd, "elnox_bootstrap.py", uid, MAX_RESOLVER_BYTES, private=True)
    if hashlib.sha256(source).hexdigest() != record.get("bootstrap_sha256"):
        raise BootstrapRefusal("desktop gateway bootstrap differs from the installation receipt")
    return source


def _session_soul(code_fd, profile_fd, uid, record, context):
    try:
        soul = _read_record(profile_fd, "SOUL.md", uid, MAX_RECEIPT_BYTES)
    except FileNotFoundError:
        soul = None
    home = context.get("home_agent")
    if not home or (soul and soul.strip()):
        return soul
    if context["profile"] == home:
        soul = _read_record(code_fd, "SOUL.md", uid, MAX_RECEIPT_BYTES, private=True)
        if hashlib.sha256(soul).hexdigest() != _text(record, "soul_sha256"):
            raise BootstrapRefusal("stock home persona differs from the installation receipt")
        return soul
    for name, display, role in AGENT_ROSTER:
        if context["profile"] == name:
            return specialist_soul(display, role)
    return b"You are an assistant in elnox.\n"


def _launch_disposable_session(code, context, operation, prompt, *, surface, child=None, resume=None):
    uid = os.getuid()
    ids = dict(context["directory_ids"])
    fd = _open_probe_directory(code, uid, tuple(ids["code_root"]))
    try:
        _refuse_pending_recovery(fd, uid)
        record, _ = _parse_installation(
            _read_record(fd, RECEIPT, uid, MAX_RECEIPT_BYTES),
            code, f"uid:{uid}", _file_id(os.fstat(fd)),
        )
        session = record.get("disposable_session")
        if not isinstance(session, dict) or "runtime_root" not in ids:
            raise BootstrapRefusal("this installation has no enrolled disposable session runtime")
        retained = session.get("retained") is True
        if retained and "source_install_version" not in record:
            raise BootstrapRefusal("retained sessions require a checked source installation")
        if surface == "desktop" and not retained:
            raise BootstrapRefusal("the desktop backend probe requires an enrolled retained runtime")
        if not retained and (resume is not None or operation == "sessions"):
            raise BootstrapRefusal("this installation has no enrolled retained session runtime")
        runtime = _open_probe_directory("session-runtime", uid, parent=fd)
        try:
            for directory in ("dependencies", "tui"):
                os.close(_open_probe_directory(directory, uid, parent=runtime))
            port, model = session.get("provider_port"), session.get("model")
            if type(port) is not int or not 1 <= port <= 65535:
                raise BootstrapRefusal("disposable session provider must use an enrolled loopback port")
            if not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,127}", model):
                raise BootstrapRefusal("disposable session requires an enrolled model name")
            worker_root = code / "session-runtime"
            if operation == "tui":
                flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                with os.fdopen(os.open("node", flags, dir_fd=runtime), "rb") as node:
                    _verify_elf_probe_file(node, "Node runtime", uid, _text(session, "node_sha256"), executable=True)
                tui = _open_probe_directory("tui", uid, parent=runtime)
                try:
                    entry = _read_record(tui, "entry.mjs", uid, 16 * 1024 * 1024)
                finally:
                    os.close(tui)
                if hashlib.sha256(entry).hexdigest() != session.get("tui_sha256"):
                    raise BootstrapRefusal("TUI bundle differs from the installation receipt")
            with _leased_profile(code, context, surface) as profile_fd:
                root = Path(context["runtime_root"])
                root_fd = _open_probe_directory(root, uid, tuple(ids["runtime_root"]))
                try:
                    _refuse_pending_recovery(fd, uid)
                    _load_session_module(code, fd, uid, session, "elnox_gateway", "gateway_sha256")
                    worker = _load_session_module(code, fd, uid, session, "elnox_session", "worker_sha256")
                    installation = _text(record, "installation_id")
                    if child is not None:
                        home_fd, listener_fd, lifetime_fd, generation = child
                        soul = _session_soul(fd, profile_fd, uid, record, context)
                        storage, config = (_retained_options(code, fd, profile_fd, uid, record, context, surface)
                                           if retained else (None, None))
                        return worker.run_gateway_child(code, worker_root, root_fd,
                                                        int(home_fd), int(listener_fd), int(lifetime_fd), generation,
                                                        port, model, soul, installation, storage, config,
                                                        context["profile"] if surface == "desktop" else None)
                    source = _desktop_bootstrap_source(fd, uid, record) if surface == "desktop" else None
                    return worker.run(code, worker_root, root_fd, operation, prompt, str(context["profile_home"]),
                                      surface=surface, profile_name=context["profile"], installation=installation,
                                      retained=retained, resume=resume, bootstrap_source=source)
                finally:
                    os.close(root_fd)
        finally:
            os.close(runtime)
    finally:
        os.close(fd)


def _product_command(code: Path, surface: str, argv: list[str]) -> int:
    """Run launcher-owned commands without entering inherited startup."""
    if surface == "cli" and argv[:1] == ["agent"]:
        return _agent_command(code, argv[1:])
    prog = "elnox-acp" if surface == "acp" else "elnox"
    parser = argparse.ArgumentParser(
        prog=prog, description="Inspect a verified elnox installation.",
        epilog=("Use 'elnox agent --help' for profile management. " if surface == "cli" else "")
        + "Interactive operations require an enrolled disposable Linux session.",
        add_help=False, allow_abbrev=False,
    )
    parser.add_argument("-p", "--profile", help="Select an installed profile")
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument("-h", "--help", dest="command", action="store_const", const="help",
                          help="Show launcher help")
    commands.add_argument("-V", "--version", dest="command", action="store_const", const="version",
                          help="Show the development build's upstream baseline")
    common = ("help", "version", "status")
    operations = (*common, "sessions-status", "sessions", "tui", "chat") if surface == "cli" else (*common, "session")
    commands.add_argument("operation", nargs="?", choices=operations,
                          help="Select an admitted launcher operation")
    if surface == "cli":
        parser.add_argument("--prompt", help="Text to send with the disposable chat command")
        parser.add_argument("--resume", help="Resume a retained session ID in chat or the TUI")
    args = parser.parse_args(argv)
    if sys.platform != "linux":
        raise BootstrapRefusal("packaged commands require verified native platform tests")
    context = _admit(code, surface, args.profile)
    operation = args.command or args.operation or "help"
    prompt = getattr(args, "prompt", None)
    resume = getattr(args, "resume", None)
    if resume is not None and (operation not in {"tui", "chat"} or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", resume)):
        parser.error("--resume requires chat or tui and a session ID")
    if operation == "chat":
        if not prompt or not prompt.strip() or len(prompt) > 32768:
            parser.error("chat requires --prompt with 1 to 32768 characters")
    elif prompt is not None:
        parser.error("--prompt requires chat")
    if operation in {"tui", "chat", "session", "sessions"}:
        return _launch_disposable_session(code, context, "acp" if operation == "session" else operation, prompt,
                                          surface=surface, resume=resume)
    if operation == "sessions-status":
        return _status_session_store(code, context)
    if operation == "version":
        print(f"{prog} development build (Hermes Agent v0.23.6 baseline)")
    elif operation == "status":
        print(json.dumps(context, default=str))
    else:
        parser.print_help()
    return 0


def main() -> int:
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        print("Run the elnox bootstrap with a trusted Python and -I -S -B.", file=sys.stderr)
        return 2
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=("cli", "acp", "gateway", "desktop"))
    parser.add_argument("--profile")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--launch-probe", action="store_true")
    mode.add_argument("--product-command", action="store_true")
    mode.add_argument("--owned-gateway", nargs=4, help=argparse.SUPPRESS)
    mode.add_argument("--probe-session-backend", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--read-desktop-launch-config", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--lease-desktop-state", type=int, help=argparse.SUPPRESS)
    mode.add_argument("--hold-desktop-backend", type=int, help=argparse.SUPPRESS)
    mode.add_argument("--hold-desktop-window-backend", type=int, help=argparse.SUPPRESS)
    mode.add_argument("--hold-windows-desktop-lease", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--launch-windows-desktop-window", nargs=3, metavar="SHA256", help=argparse.SUPPRESS)
    mode.add_argument("--probe-windows-gateway-transport", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--windows-gateway-transport-child", metavar="PIPE", help=argparse.SUPPRESS)
    mode.add_argument("--probe-windows-session-lease", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--windows-desktop-window-hold", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--windows-gateway-transport-hold", action="store_true", help=argparse.SUPPRESS)
    head, separator, tail = sys.argv[1:], False, []
    if "--" in head:
        split = head.index("--")
        head, separator, tail = head[:split], True, head[split + 1:]
    args = parser.parse_args(head)
    if args.windows_gateway_transport_hold and not args.probe_windows_gateway_transport:
        parser.error("Windows gateway hold requires a transport probe")
    if args.product_command and (args.surface not in {"cli", "acp"} or args.profile is not None):
        parser.error("use cli or acp with --product-command and pass profile selection after --")
    if separator and not args.product_command:
        parser.error("launcher arguments after -- require --product-command")
    try:
        entry = Path(__file__).absolute()
        code = entry.parent if sys.platform == "win32" else entry.resolve(strict=True).parent
        if args.product_command:
            return _product_command(code, args.surface, tail)
        if args.probe_session_backend:
            if sys.platform != "linux" or args.surface != "desktop":
                raise BootstrapRefusal("the backend probe requires admitted Linux desktop startup")
            context = _admit(code, "desktop", args.profile)
            return _launch_disposable_session(code, context, "desktop-probe", None, surface="desktop")
        if args.read_desktop_launch_config and (sys.platform != "linux" or args.surface != "desktop"):
            raise BootstrapRefusal("launch configuration requires admitted Linux desktop startup")
        if args.owned_gateway:
            if sys.platform != "linux" or args.surface not in {"cli", "acp", "desktop"} or args.profile is None:
                raise BootstrapRefusal("owned gateway requires an admitted Linux fixture profile")
            context = _admit(code, args.surface, args.profile)
            return _launch_disposable_session(code, context, "child", None, surface=args.surface,
                                              child=args.owned_gateway)
        if any((args.hold_windows_desktop_lease, args.launch_windows_desktop_window, args.windows_desktop_window_hold)):
            return _windows_desktop_command(code, args)
        if any((args.probe_windows_gateway_transport, args.windows_gateway_transport_child)):
            return _probe_windows_gateway_transport(code, args)
        if args.probe_windows_session_lease:
            return _probe_windows_session_lease(code, args)
        result = _admit(code, args.surface, args.profile, launch_probe=args.launch_probe)
        if args.read_desktop_launch_config:
            result["desktop_launch_yaml"] = _desktop_launch_config(code, result)
        desktop = _desktop_state_command(code, result, args)
        if desktop is not None:
            return desktop
    except (BootstrapRefusal, OSError, ValueError, ImportError, SyntaxError, subprocess.TimeoutExpired) as exc:
        print(f"elnox bootstrap refused: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
