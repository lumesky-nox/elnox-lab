"""Start the receipt-bound Windows desktop probe without inherited startup."""

from contextlib import ExitStack
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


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
        # Keep the private inherited standard handles. Electron's default
        # console attachment can redirect them on Windows.
        env["ELECTRON_NO_ATTACH_CONSOLE"] = "1"
        _contain_launcher()
        with subprocess.Popen([executable], stdin=subprocess.PIPE, cwd=executable.parent, env=env) as child:
            attestation = {"context": context, "receipt_sha256": receipt_digest, "hold": hold,
                           "parent_pid": os.getpid(), "child_pid": child.pid}
            try:
                child.communicate(json.dumps(attestation, default=str).encode("ascii"), timeout=40)
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=10)
            return child.returncode
