"""Create a disposable source stage outside the recognized installation roots."""

from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import stat
import sys
from uuid import uuid4

from .source import DistributionRefusal


def _temporary_parent() -> Path:
    # tempfile.gettempdir probes with writes before returning its selection.
    chosen = next((os.environ[key] for key in ("TMPDIR", "TEMP", "TMP") if os.environ.get(key)), None)
    default = Path.home() / "AppData/Local/Temp" if sys.platform == "win32" else Path(os.sep) / "tmp"
    candidate = Path(chosen) if chosen else default
    if not candidate.is_absolute():
        raise DistributionRefusal("source staging requires an absolute temporary directory")
    return candidate.resolve(strict=True)


def _check_stage(path: Path, protected: list[Path]) -> None:
    if sys.platform == "win32":
        from elnox_bootstrap import WindowsReceipt
        from scripts.install_elnox_windows import _check_prefix, _peer_roots

        windows = WindowsReceipt()
        with windows.checked(path.parent, directory=True):
            _check_prefix(windows, path, Path(__file__).resolve().parents[2], _peer_roots(protected))
    else:
        from scripts.install_elnox import _check_peer_boundaries, _read_only_peer_roots

        uid = os.getuid()  # windows-footgun: ok — Windows uses the receipt and ACL branch above
        _check_peer_boundaries(path, _read_only_peer_roots(uid, protected))
        for ancestor in path.parents:
            if ancestor == ancestor.parent:
                continue  # Replacing the filesystem root requires OS-level authority.
            info = ancestor.lstat()
            mode = info.st_mode
            if (not stat.S_ISDIR(mode) or info.st_uid not in {0, uid}
                    or (mode & 0o022 and not mode & stat.S_ISVTX)):
                raise DistributionRefusal("source staging directory is writable by another principal")


@contextmanager
def private_stage(protected: list[Path]):
    parent = _temporary_parent()
    path = parent / f"elnox-source-{uuid4().hex}"
    parent_id = parent.stat()
    _check_stage(path, protected)
    path.mkdir(mode=0o700)
    identity = path.lstat()
    try:
        if not os.path.samestat(parent_id, parent.stat()) or path != path.resolve(strict=True):
            raise DistributionRefusal("source staging parent changed during creation")
        yield path
    finally:
        if path.exists() and os.path.samestat(parent_id, parent.stat()) and os.path.samestat(identity, path.lstat()):
            shutil.rmtree(path)
