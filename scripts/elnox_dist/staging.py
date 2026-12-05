"""Create a disposable source stage outside the recognized installation roots."""

from contextlib import contextmanager
import os
from pathlib import Path
import shutil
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

        _check_prefix(WindowsReceipt(), path, Path(__file__).resolve().parents[2], _peer_roots(protected))
    else:
        from scripts.install_elnox import _check_peer_boundaries, _read_only_peer_roots

        _check_peer_boundaries(path, _read_only_peer_roots(os.getuid(), protected))


@contextmanager
def private_stage(protected: list[Path]):
    parent = _temporary_parent()
    path = parent / f"elnox-source-{uuid4().hex}"
    _check_stage(path, protected)
    parent_id = parent.stat()
    path.mkdir(mode=0o700)
    identity = path.lstat()
    try:
        if not os.path.samestat(parent_id, parent.stat()) or path != path.resolve(strict=True):
            raise DistributionRefusal("source staging parent changed during creation")
        yield path
    finally:
        if path.exists() and os.path.samestat(parent_id, parent.stat()) and os.path.samestat(identity, path.lstat()):
            shutil.rmtree(path)
