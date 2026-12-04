"""Start the receipt-bound Windows desktop probe without inherited startup."""

from contextlib import ExitStack, contextmanager
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import time
from uuid import uuid4


class _BasicLimits(c.Structure):
    _fields_ = [
        ("process_time", c.c_longlong), ("job_time", c.c_longlong), ("flags", w.DWORD),
        ("minimum_working_set", c.c_size_t), ("maximum_working_set", c.c_size_t),
        ("active_processes", w.DWORD), ("affinity", c.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD),
    ]


class _JobLimits(c.Structure):
    _fields_ = [
        ("basic", _BasicLimits), ("io", c.c_ulonglong * 6), ("process_memory", c.c_size_t),
        ("job_memory", c.c_size_t), ("peak_process_memory", c.c_size_t), ("peak_job_memory", c.c_size_t),
    ]


class _SecurityAttributes(c.Structure):
    _fields_ = [("size", w.DWORD), ("descriptor", c.c_void_p), ("inherit", w.BOOL)]


@contextmanager
def _handoff_pipe(principal, *, duplex=False):
    kernel = c.WinDLL("kernel32", use_last_error=True)
    security = c.WinDLL("advapi32", use_last_error=True)
    sddl = security.ConvertStringSecurityDescriptorToSecurityDescriptorW
    sddl.argtypes = [w.LPCWSTR, w.DWORD, c.POINTER(c.c_void_p), c.c_void_p]
    sddl.restype = w.BOOL
    kernel.LocalFree.argtypes = [c.c_void_p]
    kernel.LocalFree.restype = c.c_void_p
    kernel.CreateNamedPipeW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.DWORD, w.DWORD, w.DWORD,
                                        w.DWORD, c.POINTER(_SecurityAttributes)]
    kernel.CreateNamedPipeW.restype = w.HANDLE
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.CloseHandle.restype = w.BOOL
    descriptor = c.c_void_p()
    if not sddl(f"D:P(A;;GA;;;{principal})", 1, c.byref(descriptor), None):
        raise c.WinError(c.get_last_error())
    name = uuid4().hex
    attributes = _SecurityAttributes(c.sizeof(_SecurityAttributes), descriptor, False)
    try:
        # First instance, nonblocking, local clients only.
        pipe = kernel.CreateNamedPipeW(r"\\.\pipe\elnox-window-" + name, 0x80003 if duplex else 0x80002,
                                       9, 1, 65540, 65540 if duplex else 0, 0, c.byref(attributes))
        if pipe in {None, c.c_void_p(-1).value}:
            raise c.WinError(c.get_last_error())
        try:
            yield kernel, pipe, name
        finally:
            kernel.CloseHandle(pipe)
    finally:
        kernel.LocalFree(descriptor)


def _connected_client(kernel, pipe, child):
    kernel.ConnectNamedPipe.argtypes = [w.HANDLE, c.c_void_p]
    kernel.ConnectNamedPipe.restype = w.BOOL
    kernel.GetNamedPipeClientProcessId.argtypes = [w.HANDLE, c.POINTER(w.DWORD)]
    kernel.GetNamedPipeClientProcessId.restype = w.BOOL
    deadline = time.monotonic() + 15
    while not kernel.ConnectNamedPipe(pipe, None):
        error = c.get_last_error()
        if error == 535:  # ERROR_PIPE_CONNECTED
            break
        if error != 536:  # ERROR_PIPE_LISTENING
            raise c.WinError(error)
        if child.poll() is not None or time.monotonic() >= deadline:
            raise ValueError("Windows Electron did not connect to its private launcher pipe")
        time.sleep(0.05)

    pid = w.DWORD()
    if not kernel.GetNamedPipeClientProcessId(pipe, c.byref(pid)):
        raise c.WinError(c.get_last_error())
    if pid.value != child.pid or child.poll() is not None:
        raise ValueError("Windows launcher pipe was opened by a foreign process")


def _send_handoff(kernel, pipe, child, attestation):
    _connected_client(kernel, pipe, child)
    kernel.WriteFile.argtypes = [w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p]
    kernel.WriteFile.restype = w.BOOL
    payload = json.dumps(attestation, default=str).encode("ascii")
    if not 0 < len(payload) <= 65536:
        raise ValueError("Windows desktop handoff exceeds its size limit")
    frame = struct.pack("<I", len(payload)) + payload
    written = w.DWORD()
    if not kernel.WriteFile(pipe, frame, len(frame), c.byref(written), None):
        raise c.WinError(c.get_last_error())
    if written.value != len(frame):
        raise ValueError("Windows desktop handoff was truncated")


def _contain_launcher():
    """Keep an unnamed kill-on-close job handle until this launcher exits."""
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.argtypes = [c.c_void_p, w.LPCWSTR]
    kernel.CreateJobObjectW.restype = w.HANDLE
    kernel.SetInformationJobObject.argtypes = [w.HANDLE, c.c_int, c.c_void_p, w.DWORD]
    kernel.SetInformationJobObject.restype = w.BOOL
    kernel.GetCurrentProcess.argtypes = []
    kernel.GetCurrentProcess.restype = w.HANDLE
    kernel.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    kernel.AssignProcessToJobObject.restype = w.BOOL
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.CloseHandle.restype = w.BOOL
    job = kernel.CreateJobObjectW(None, None)
    if not job:
        raise c.WinError(c.get_last_error())
    limits = _JobLimits()
    limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if (not kernel.SetInformationJobObject(job, 9, c.byref(limits), c.sizeof(limits))
            or not kernel.AssignProcessToJobObject(job, kernel.GetCurrentProcess())):
        error = c.get_last_error()
        kernel.CloseHandle(job)
        raise c.WinError(error)
    # The non-inheritable handle belongs only to this one-shot bootstrap.
    # Windows closes it when this process exits, including forced termination.


def _checked_assets(stack, windows, code, digests):
    runtime = code / "desktop-runtime"
    app = runtime / "resources/app"
    executable, main, preload = runtime / "electron.exe", app / "electron-main.cjs", app / "probe-preload.cjs"
    pins = dict(zip((executable, main, preload), digests, strict=True))
    if not all(re.fullmatch(r"[0-9a-f]{64}", pin) for pin in pins.values()):
        raise ValueError("Windows desktop probe requires three pinned SHA-256 digests")
    # Keep read-only handles open through exit. Inspect every runtime asset and
    # reject reparse points, hard links and foreign writers, including DLLs.
    for parent, directories, files in runtime.walk(follow_symlinks=False, on_error=_raise):
        stack.enter_context(windows.checked(parent, directory=True))
        for filename in files:
            entry = parent / filename
            stack.enter_context(windows.checked(entry, directory=False))
            if entry in pins:
                with entry.open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != pins.pop(entry):
                        raise ValueError(f"Windows desktop asset differs from its pin: {entry.name}")
        for child in directories:
            windows.check_components(parent / child)
    if pins:
        raise ValueError("Windows desktop probe is missing a pinned asset")
    manifest = b'{"name":"elnox","version":"0.0.0","main":"electron-main.cjs"}\n'
    if windows.read_record(app / "package.json", len(manifest)) != manifest:
        raise ValueError("Windows desktop probe has an unexpected app manifest")
    return executable


def _raise(error):
    raise error


def launch(windows, code, context, receipt_digest, digests, hold):
    state = Path(context["desktop_user_data"])
    with ExitStack() as stack:
        executable = _checked_assets(stack, windows, code, digests)
        # Avoid real home, Electron debugging and inherited Hermes overrides.
        env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
        env.update({key: str(state) for key in ("USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP")})
        # Keep standard output and diagnostics on the launcher's streams.
        env["ELECTRON_NO_ATTACH_CONSOLE"] = "1"
        _contain_launcher()
        with (_handoff_pipe(windows.principal) as (kernel, pipe, name),
              subprocess.Popen([executable, f"--elnox-native-handoff={name}"], stdin=subprocess.DEVNULL,
                               cwd=executable.parent, env=env) as child):
            try:
                attestation = {"context": context, "receipt_sha256": receipt_digest, "hold": hold,
                               "parent_pid": os.getpid(), "child_pid": child.pid}
                _send_handoff(kernel, pipe, child, attestation)
                return child.wait(timeout=40)
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=10)
