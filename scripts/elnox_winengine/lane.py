"""Create private Windows fixtures and invoke separate admitted-input test processes."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys


def git(executable: Path, repo: Path, *args) -> str:
    return subprocess.check_output(
        [str(executable), "-C", str(repo), "-c", "core.autocrlf=false",
         "-c", "user.name=elnox fixture", "-c", "user.email=fixture@example.invalid", *args],
        encoding="utf-8", timeout=30).strip()


def fixture(executable: Path, scratch: Path) -> None:
    repo = scratch / "fixture"
    plugin = repo / "extensions/parity-proof"
    plugin.mkdir(parents=True)
    subprocess.run([str(executable), "init", "-b", "main", str(repo)], check=True, timeout=20)
    (repo / "outside.txt").write_bytes(b"outside the reviewed subdirectory\n")
    (plugin / "__init__.py").write_bytes(
        b'def register(ctx):\n'
        b'    ctx.register_tool(name="parity_fixture", toolset="parity-fixture",\n'
        b'                      schema={"name":"parity_fixture","description":"Fixture",'
        b'"parameters":{"type":"object","properties":{}}}, handler=lambda **kwargs: "fixture")\n')
    os.environ.update(GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    pins = {}
    for phase, version, name in (("first", "1.0.0", "parity-proof"), ("second", "1.0.1", "parity-proof"),
                                 ("missing", "1.0.2", "parity-proof"), ("removed", "1.0.2", "or-picker")):
        (plugin / "plugin.yaml").write_bytes(
            f"name: {name}\nversion: '{version}'\nrequires_hermes: '>=0.23.6'\n"
            "description: Disposable fixture\nprovides_tools: [parity_fixture]\n".encode())
        (plugin / "version.txt").write_bytes(version.encode())
        if phase == "missing":
            (plugin / "pyproject.toml").write_bytes(
                b'[project]\nname="parity-proof"\nversion="1.0.2"\n'
                b'dependencies=["elnox-local-fixture-package-absent==1.0.0"]\n')
        git(executable, repo, "add", ".")
        git(executable, repo, "commit", "-qm", phase)
        pins[phase] = git(executable, repo, "rev-parse", "HEAD")
    approved = json.loads(Path(__file__).with_name("fixture.json").read_bytes())
    if pins != approved:
        raise RuntimeError(f"local fixture commits differ from the review: {pins}")
    (scratch / "fixture-pins.json").write_text(json.dumps(pins), encoding="ascii")


def fingerprint(root: Path) -> str:
    sha = sha256()
    for file in sorted(path for path in root.rglob("*") if path.is_file()):
        sha.update(file.relative_to(root).as_posix().encode() + b"\0")
        sha.update(sha256(file.read_bytes()).digest())
    return sha.hexdigest()


def lane(stage: Path, scratch: Path, git_exe: Path, stock: Path) -> None:
    account = scratch / "account"
    temp = scratch / "temp"
    appdata, local = account / "Roaming", account / "Local"
    fenko, scout = (scratch / "product/profiles" / name for name in ("fenko", "scout"))
    peer = scratch / "stock-profile"
    for root in (temp, appdata, local, fenko, scout, peer):
        root.mkdir(parents=True)
    (fenko.parents[1] / "config.yaml").write_bytes(b"plugins: {}\n")
    (peer / "config.yaml").write_bytes(b"fixture: independent stock profile\n")
    (peer / ".env").write_bytes(b"ELNOX_TEST_SENTINEL=stock-peer\n")
    env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR", "COMSPEC", "SystemDrive", "ProgramData") if key in os.environ}
    env.update(PATH=str(git_exe.parent), HOME=str(account), USERPROFILE=str(account), APPDATA=str(appdata),
               LOCALAPPDATA=str(local), TEMP=str(temp), TMP=str(temp), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file", GIT_TERMINAL_PROMPT="0",
               UV_OFFLINE="1", UV_NO_INDEX="1", UV_NO_CACHE="1", HERMES_DISABLE_LAZY_INSTALLS="1")
    os.environ.clear()
    os.environ.update(env)
    fixture(git_exe, scratch)
    app = stage / "application"
    command = (str(stage / "python/python.exe"), "-I", "-S", "-B", "-X", "utf8",
               str(Path(__file__).with_name("acceptance.py")))

    def run(operation, *args):
        subprocess.run([*command, operation, *map(str, args)], cwd=scratch, check=True, timeout=180)

    run("prepare", stage, scratch)
    run("smoke", stage, scratch)
    run("plugins", stage, stock, peer, "stock-install", scratch)
    run("plugins", stage, stock, peer, "enable", scratch)
    original, app_original = fingerprint(peer), fingerprint(app)
    for action in ("bundled", "install", "enable", "update", "remove"):
        run("plugins", stage, app, fenko, action, scratch)
    run("plugins", stage, app, scout, "defaults", scratch)
    for action in ("wrong-sha", "bad-path", "incompatible", "removed", "missing-dep"):
        profile = scratch / "refusals" / action
        profile.mkdir(parents=True)
        run("plugins", stage, app, profile, action, scratch)
    if fingerprint(peer) != original or fingerprint(app) != app_original:
        raise RuntimeError("the elnox lifecycle changed the stock peer or application code")
    print("PROOF Windows stock peer and engine files remained byte-identical", flush=True)


if __name__ == "__main__":
    lane(*map(Path, sys.argv[1:]))
