"""Login shells in the image keep elnox' own dirs on PATH.

Debian's ``/etc/profile`` resets PATH for every login shell, so without
``/etc/profile.d/elnox.sh`` a ``bash -l`` (``docker exec <c> bash -l``, ssh, the
terminal tool's background ``bash -lic``) lost ``/opt/elnox/bin`` and bare
``elnox`` exited 127 (#56634).
"""
from __future__ import annotations

import subprocess


def test_login_shell_resolves_elnox_to_the_image_shim(built_image: str) -> None:
    r = subprocess.run(
        ["docker", "run", "--rm", "-u", "elnox", "--entrypoint", "bash", built_image,
         "-lc", 'echo "elnox=$(command -v elnox)"; echo "path=$PATH"'],
        capture_output=True, text=True, timeout=60, check=False,
    )
    assert r.returncode == 0, r.stderr
    lines = dict(line.split("=", 1) for line in r.stdout.splitlines() if "=" in line)
    assert lines["elnox"] == "/opt/elnox/bin/elnox"
    entries = lines["path"].split(":")
    assert entries.index("/opt/elnox/bin") < entries.index("/opt/elnox/.venv/bin")
    assert entries.count("/opt/elnox/bin") == 1
