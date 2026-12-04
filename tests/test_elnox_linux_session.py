"""Exercise the checked Linux command in a PTY against a synthetic provider."""

import asyncio
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, contextmanager, suppress
import errno
import hashlib
import json
import os
from pathlib import Path
import runpy
import select
import shutil
import signal
import stat
import struct
import subprocess
import sys
import sysconfig
from threading import Event
import time

import psutil
import pytest

from tests.e2e.core.terminal._vt import Screen
from tests.acp_adapter.test_gateway_sessions import ACPPeer
from tests.fakes.fake_llm_provider import FakeLLMServer, Text
from tests.gateway.test_normal_runtime_boot import control
from tests.waiting import async_wait_until, wait_until

if sys.platform == "linux":
    import fcntl
    import termios

    from tests.e2e.core.terminal._pty import session_members


pytestmark = pytest.mark.platforms("linux")
_SOURCE = Path(__file__).resolve().parents[1]
_PROVISIONER = _SOURCE / "docs/internal/fixtures/packaged_bootstrap.py"
_MODEL = "fake-model"
_PERSONA = "Selected elnox worker persona"
_FOREIGN_PERSONA = "Foreign Hermes persona"
_PROJECT_CANARY = "Unrelated ancestor project instructions"
_PROMPTS = ("First fixture question", "Second fixture question")
_REPLIES = ("The first fixture reply.", "The second fixture reply.")
_ROWS, _COLS = 45, 140
_PTY_LEADER = (
    "import fcntl, os, sys, termios\n"
    "fcntl.ioctl(0, termios.TIOCSCTTY, 0)\n"
    "os.execv(sys.argv[1], sys.argv[1:])\n"
)


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _inventory(root: Path) -> dict:
    inventory = {}
    for path in root.rglob("*"):
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            content = str(path.readlink())
        else:
            content = _digest(path) if stat.S_ISREG(mode) else None
        inventory[path.relative_to(root)] = (mode, content)
    return inventory


def _user_text(content: str) -> str:
    # The engine adds its first-contact note to the wire request only.
    return content.split("\n\n[System note: ", 1)[0]


@pytest.fixture
def release_provider():
    release = Event()
    try:
        yield release
    finally:
        release.set()


@pytest.fixture
def provider(request, release_provider):
    answers = iter(_REPLIES)
    mode = getattr(request, "param", None)

    def respond(_request):
        answer = next(answers, "Unexpected turn.")
        if answer == _REPLIES[0] and mode == "stalled":
            release_provider.wait(timeout=40)
        if answer == _REPLIES[0] and mode == "streaming":
            return Text(answer * 30, delay_per_chunk=0.15, chunk_chars=1)
        return Text(answer)

    # The fake server dispatches requests without tools to its auxiliary responder.
    with FakeLLMServer(aux=respond,
                       api_key="elnox-disposable") as server:
        yield server


@pytest.fixture
def package(tmp_path, provider):
    node = shutil.which("node")
    if not node or not (_SOURCE / "ui-tui/dist/entry.js").is_file():
        message = "the packaged Linux session requires Node on PATH and a prebuilt ui-tui/dist/entry.js"
        if os.environ.get("HERMES_E2E_REQUIRE_TUI") == "1":
            pytest.fail(message)
        pytest.skip(message)
    parent = tmp_path / "coinstall fixture"
    parent.mkdir()
    provision = runpy.run_path(str(_PROVISIONER))["provision_session"]
    bundle = provision(
        parent, node=Path(node).resolve(), dependencies=Path(sysconfig.get_path("purelib")).resolve(),
        provider_port=provider.port, model=_MODEL,
    )
    peer = parent / "hermes-peer"
    (bundle / ".git").mkdir()
    (bundle / "AGENTS.md").write_text(_PROJECT_CANARY, encoding="utf-8")
    worker = bundle / ".elnox" / "profiles" / "worker"
    (worker / "SOUL.md").write_text(_PERSONA, encoding="utf-8")
    (bundle / ".elnox" / "active_profile").write_text("default\n", encoding="utf-8")
    (peer / "profiles" / "worker").mkdir(parents=True)
    (peer / "profiles" / "worker" / "SOUL.md").write_text(_FOREIGN_PERSONA, encoding="utf-8")
    (peer / "active_profile").write_text("foreign-worker\n", encoding="utf-8")
    (peer / "sitecustomize.py").write_text(
        "from pathlib import Path\nPath(__file__).with_name('foreign-python-started').touch()\n",
        encoding="utf-8",
    )
    foreign_node = peer / "foreign-start.cjs"
    foreign_node.write_text(
        "require('fs').writeFileSync(__dirname + '/foreign-node-started', 'started')\n", encoding="utf-8",
    )
    with FakeLLMServer(record_get=True) as foreign:
        env = {
            "HOME": str(peer),
            "PATH": str(peer),
            "TERM": "xterm-256color",
            "HERMES_HOME": str(peer),
            "HERMES_RUNTIME_DIR": str(peer / "runtime"),
            "HERMES_PROFILE": "foreign-worker",
            "ELNOX_HOME": str(peer),
            "OPENAI_API_KEY": "foreign-fixture-key",
            "OPENAI_BASE_URL": foreign.base_url,
            "HERMES_TUI_GATEWAY_URL": f"ws://127.0.0.1:{foreign.port}/api/ws",
            "PYTHONPATH": str(peer),
            "NODE_OPTIONS": f'--require="{foreign_node}"',
            "HTTPS_PROXY": foreign.base_url,
            "HTTP_PROXY": foreign.base_url,
        }
        before = _inventory(peer), _inventory(bundle / ".elnox")
        try:
            yield bundle, peer, env
        finally:
            assert not foreign.requests
            assert before == (_inventory(peer), _inventory(bundle / ".elnox"))
            assert not list((bundle / "runtime").iterdir())


class _Terminal:
    def __init__(self, master, proc):
        self.master = master
        self.proc = proc
        self.screen = Screen(_ROWS, _COLS)
        self.raw = bytearray()

    def visible(self) -> str:
        return "\n".join(self.screen.display())

    def _read_until(self, done: Callable[[], bool], what: str) -> None:
        deadline = time.monotonic() + 25
        while not done():
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not select.select([self.master], [], [], remaining)[0]:
                break
            try:
                data = os.read(self.master, 65536)
            except OSError as exc:
                if exc.errno != errno.EIO:
                    raise
                break  # Linux PTY EOF after the slave closes
            if not data:
                break
            self.raw.extend(data)
            self.screen.feed(data)
        assert done(), f"waiting for {what}\n{self.visible()}\nlast PTY bytes: {self.raw[-750:]!r}"

    def wait_for(self, *values: str) -> None:
        self._read_until(lambda: all(value in self.visible() for value in values), str(values))

    def submit(self, prompt: str) -> None:
        os.write(self.master, prompt.encode())
        self.wait_for(prompt)
        os.write(self.master, b"\r")

    def exit(self) -> None:
        os.write(self.master, b"\x03")
        self._read_until(
            lambda: self.raw.rfind(b"\x1b[?1049l") > self.raw.rfind(b"\x1b[?1049h"),
            "restoration of the main terminal screen",
        )
        assert self.proc.wait(timeout=15) == 0
        wait_until(lambda: not session_members(self.proc.pid), what="packaged TUI process tree exit")


@contextmanager
def _terminal(argv, cwd, env):
    master, slave = os.openpty()
    try:
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", _ROWS, _COLS, 0, 0))
        proc = subprocess.Popen(
            [sys.executable, "-I", "-S", "-B", "-c", _PTY_LEADER, *argv],
            stdin=slave, stdout=slave, stderr=slave, env=env, cwd=cwd, start_new_session=True,
        )
    except BaseException:
        os.close(master)
        raise
    finally:
        os.close(slave)
    try:
        yield _Terminal(master, proc)
    finally:
        if proc.poll() is None or session_members(proc.pid):
            with suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGKILL)
            for pid in session_members(proc.pid):
                with suppress(ProcessLookupError):
                    os.kill(pid, signal.SIGKILL)
            proc.wait(timeout=10)
        os.close(master)


def test_two_turns_in_packaged_terminal(package, provider):
    bundle, peer, env = package
    prompt_one, prompt_two = _PROMPTS
    reply_one, reply_two = _REPLIES
    with _terminal([str(bundle / "bin" / "elnox"), "-p", "worker", "tui"], peer, env) as terminal:
        terminal.wait_for("/help for commands")
        terminal.wait_for("─ ready │")
        assert terminal.screen.alt_active
        assert b"\x1b]0;elnox" in terminal.raw
        terminal.submit(prompt_one)
        terminal.wait_for(reply_one, "─ ready │")
        terminal.submit(prompt_two)
        terminal.wait_for(reply_two, "─ ready │")
        assert terminal.visible().count(reply_one) == terminal.visible().count(reply_two) == 1
        terminal.exit()

    assert len(provider.requests) == 2
    for request, history in zip(
        provider.requests,
        (
            [("user", prompt_one)],
            [("user", prompt_one), ("assistant", reply_one), ("user", prompt_two)],
        ),
        strict=True,
    ):
        assert request["path"] == "/v1/chat/completions"
        assert request["auth"] == "Bearer elnox-disposable"
        body = request["body"]
        assert body["model"] == _MODEL
        assert not body.get("tools")
        messages = body["messages"]
        assert all(not item.get("tool_calls") for item in messages)
        assert [
            (item["role"], _user_text(item["content"]) if item["role"] == "user" else item["content"])
            for item in messages if item["role"] != "system"
        ] == history
        persona = " ".join(item["content"] for item in messages if item["role"] == "system")
        assert _PERSONA in persona and _FOREIGN_PERSONA not in persona and _PROJECT_CANARY not in persona


def _owned_gateway_pid(parent, bundle):
    bootstrap = str(bundle / "code" / "elnox_bootstrap.py")
    gateways = []
    for child in psutil.Process(parent).children():
        with suppress(psutil.NoSuchProcess):
            args = child.cmdline()
            if bootstrap in args and "--owned-gateway" in args:
                gateways.append(child.pid)
    assert len(gateways) == 1
    return gateways[0]


def test_packaged_terminal_refuses_recovery_after_owned_gateway_crash(package, provider):
    bundle, peer, env = package
    with _terminal([str(bundle / "bin" / "elnox"), "-p", "worker", "tui"], peer, env) as terminal:
        terminal.wait_for("/help for commands")
        terminal.wait_for("─ ready │")
        parent = terminal.proc.pid
        gateway = _owned_gateway_pid(parent, bundle)

        fd = os.pidfd_open(gateway)
        try:
            signal.pidfd_send_signal(fd, signal.SIGKILL)
        finally:
            os.close(fd)

        refusal = b"owned canonical gateway exited during the terminal session"
        terminal._read_until(lambda: refusal in terminal.raw, "owned gateway crash refusal")
        assert terminal.proc.wait(timeout=15) == 1
        assert not Path(f"/proc/{gateway}").exists()
        wait_until(lambda: not session_members(parent), what="packaged TUI exit after gateway crash")
    assert not provider.requests


@pytest.mark.parametrize(("provider", "stream_prefix"), [
    pytest.param("stalled", None, id="stalled"),
    pytest.param("streaming", _REPLIES[0], id="streaming"),
], indirect=["provider"])
def test_owned_gateway_stops_when_packaged_launcher_is_killed_mid_turn(
    package, provider, release_provider, stream_prefix,
):
    bundle, peer, env = package
    with _terminal([str(bundle / "bin" / "elnox"), "-p", "worker", "tui"], peer, env) as terminal:
        terminal.wait_for("/help for commands")
        terminal.wait_for("─ ready │")
        terminal.submit(_PROMPTS[0])
        wait_until(lambda: len(provider.requests) == 1, what="active model request", timeout=20)
        refused = subprocess.run(
            [bundle / "bin" / "elnox", "agent", "delete", "worker"],
            cwd=peer, env=env, capture_output=True, text=True, check=False, timeout=10,
        )
        assert refused.returncode == 1 and "active session" in refused.stderr
        if stream_prefix is not None:
            terminal.wait_for(stream_prefix)
        fd = os.pidfd_open(_owned_gateway_pid(terminal.proc.pid, bundle))
        try:
            terminal.proc.kill()
            assert terminal.proc.wait(timeout=15) == -signal.SIGKILL
            assert select.select([fd], [], [], 12)[0], "owned gateway outlived its launcher"
        finally:
            if not select.select([fd], [], [], 0)[0]:
                signal.pidfd_send_signal(fd, signal.SIGKILL)
            os.close(fd)
    scratch, = (bundle / "runtime").glob("elnox-session-*")
    release_provider.set()
    later = subprocess.run(
        [bundle / "bin" / "elnox", "-p", "worker", "chat", "--prompt", _PROMPTS[1]],
        cwd=peer, env=env, capture_output=True, text=True, check=False, timeout=45,
    )
    assert later.returncode == 0 and later.stdout.strip() == _REPLIES[1], later.stderr
    assert not scratch.exists()
    assert len(provider.requests) == 2
    users = [message for message in provider.requests[1]["body"]["messages"] if message["role"] == "user"]
    assert [_user_text(user["content"]) for user in users] == [_PROMPTS[1]]


def test_concurrent_text_launches_keep_profiles_and_transcripts_separate(package, provider):
    bundle, peer, env = package

    def chat(profile, prompt):
        return subprocess.run(
            [bundle / "bin" / "elnox", "-p", profile, "chat", "--prompt", prompt],
            cwd=peer, env=env, capture_output=True, text=True, check=False, timeout=45,
        )

    refused = chat("worker", f'@file:"{peer / "survivor"}"')
    assert refused.returncode == 1 and "Context references are unavailable" in refused.stderr
    assert not provider.requests

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(chat, profile, prompt)
                   for profile, prompt in zip(("worker", "default"), _PROMPTS, strict=True)]
        results = [future.result() for future in futures]
    assert all(result.returncode == 0 for result in results), [(r.returncode, r.stderr) for r in results]
    assert {result.stdout.strip() for result in results} == set(_REPLIES)

    personas = {}
    for record in provider.requests:
        messages = record["body"]["messages"]
        user = [_user_text(message["content"]) for message in messages if message["role"] == "user"]
        assert len(user) == 1 and not record["body"].get("tools")
        personas[user[0]] = "\n".join(message["content"] for message in messages if message["role"] == "system")
    assert len(provider.requests) == 2
    assert _PERSONA in personas[_PROMPTS[0]]
    assert "You are MORPHY" in personas[_PROMPTS[1]]
    assert all(_FOREIGN_PERSONA not in persona and _PROJECT_CANARY not in persona for persona in personas.values())


@contextmanager
def _live_hermes(root, provider):
    home = root / ".hermes" / "profiles" / "worker"
    home.mkdir(parents=True, mode=0o700)
    for directory in ("account", "tmp", "runtime", "state"):
        (root / directory).mkdir(mode=0o700)
    (home / "SOUL.md").write_text(_FOREIGN_PERSONA, encoding="utf-8")
    (home / "config.yaml").write_text(json.dumps({
        "gateway": {"multiplex_profiles": False},
        "model": {"provider": "custom", "default": "hermes-peer-model", "base_url": provider.base_url,
                  "key_env": "OPENAI_API_KEY"},
        "platform_toolsets": {"cli": []}, "updates": {"check": False}, "model_catalog": {"enabled": False},
        "models_dev": {"url": provider.base_url.removesuffix("/v1") + "/models-dev-offline"},
        "auxiliary": {"title_generation": {"enabled": False}},
    }), encoding="utf-8")
    env = {
        "HOME": str(root / "account"), "HERMES_HOME": str(home), "HERMES_RUNTIME_DIR": str(root / "runtime"),
        "XDG_RUNTIME_DIR": str(root / "runtime"), "XDG_STATE_HOME": str(root / "state"),
        "HERMES_SHARED_AUTH_DIR": str(root / "runtime"), "TMPDIR": str(root / "tmp"),
        "HERMES_DISABLE_LAZY_INSTALLS": "1", "HERMES_SKIP_PIP": "1",
        "PATH": "", "LANG": "C.UTF-8", "PYTHONPATH": str(_SOURCE), "PYTHONUNBUFFERED": "1",
        "OPENAI_API_KEY": "hermes-peer-only",
    }
    with (root / "hermes.log").open("w") as log, subprocess.Popen(
        [sys.executable, "-B", "-m", "gateway.run"], cwd=_SOURCE, env=env,
        stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
    ) as process:
        def ready():
            if process.poll() is not None:
                pytest.fail((root / "hermes.log").read_text(encoding="utf-8")[-3000:])
            try:
                identity = control(home, "identify")
            except (OSError, ValueError, AssertionError):
                return None
            return identity if identity.get("state") == "ready" else None

        try:
            yield home, wait_until(ready, timeout=45, what="the ordinary Hermes peer's canonical readiness")
            assert process.poll() is None
        finally:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


async def _hermes_turn(home, identity):
    from hermes_cli.gateway_client import GatewayClient, gateway_ws_target
    from types import SimpleNamespace
    from websockets.asyncio.client import connect

    reply = control(home, "session-ticket", {
        "profile_id": str(home), "instance_id": identity["instance_id"], "purpose": "interactive",
    })
    url, protocols = gateway_ws_target(SimpleNamespace(api_origin=identity["api_origin"]), reply["ticket"])
    async with connect(url, subprotocols=protocols, proxy=None) as socket, GatewayClient(socket) as client:
        session = await client.rpc("session.create", source="cli", request_id="live-hermes-test")
        sid = session["session_id"]
        receipt = await client.rpc("prompt.submit", session_id=sid, input_id="live-hermes-input",
                                   text="Independent Hermes question")

        async def finished():
            result = await client.rpc("prompt.receipt", session_id=sid, admission_id=receipt["admission_id"])
            return result if result["status"] == "terminal" else None

        result = await async_wait_until(finished, timeout=40, what="the Hermes turn to settle")
        assert result["outcome"] == "completed"
        snapshot = await client.rpc("session.resume", session_id=sid)
        assert "Independent Hermes answer" in json.dumps(snapshot["messages"])


def test_live_hermes_and_checked_elnox_complete_overlapping_turns(package, provider):
    bundle, _peer, env = package
    hermes_started = Event()
    elnox_finished = Event()
    foreign_root = bundle.parent / "live-hermes"
    receipt_path = bundle / "code" / ".elnox-install.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    receipt["foreign_roots"].append(str(foreign_root))
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")

    def respond(_request):
        hermes_started.set()
        assert elnox_finished.wait(timeout=45)
        return Text("Independent Hermes answer")

    with FakeLLMServer(script=respond, aux=respond, api_key="hermes-peer-only") as peer_provider, _live_hermes(
        foreign_root, peer_provider,
    ) as (hermes_home, identity), ThreadPoolExecutor(max_workers=1) as pool:
        hermes = pool.submit(asyncio.run, _hermes_turn(hermes_home, identity))
        try:
            wait_until(lambda: hermes_started.is_set() or hermes.done(), timeout=30,
                       what="a Hermes provider request or an early peer failure")
            if not hermes_started.is_set():
                hermes.result()
                pytest.fail("Hermes never sent its turn to its own provider")
            result = subprocess.run(
                [bundle / "bin" / "elnox", "-p", "worker", "chat", "--prompt", _PROMPTS[0]],
                cwd=hermes_home, env={**env, "HERMES_HOME": str(hermes_home)},
                capture_output=True, text=True, check=False, timeout=45,
            )
            assert result.returncode == 0 and result.stdout.strip() == _REPLIES[0], result.stderr
            assert len(provider.requests) == 1
            assert control(hermes_home, "identify")["instance_id"] == identity["instance_id"]
        finally:
            elnox_finished.set()
        hermes.result(timeout=45)

    assert len(peer_provider.requests) == 1
    assert peer_provider.requests[0]["body"]["model"] == "hermes-peer-model"
    assert _PERSONA in json.dumps(provider.requests[0]["body"]["messages"])
    assert _FOREIGN_PERSONA in json.dumps(peer_provider.requests[0]["body"]["messages"])


@asynccontextmanager
async def _packaged_editor(package):
    bundle, peer, env = package
    profile = str(bundle / ".elnox" / "profiles" / "worker")
    log_path = bundle.parent / "acp-stderr.log"
    with log_path.open("w") as log:
        process = await asyncio.create_subprocess_exec(
            str(bundle / "bin" / "elnox-acp"), "-p", "worker", "session",
            cwd=peer, env=env, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=log,
        )
        editor = ACPPeer(process)
        try:
            yield editor, profile, peer
        finally:
            process.stdin.close()
            try:
                await asyncio.wait_for(process.wait(), 12)
            except TimeoutError:
                process.kill()
                await process.wait()
            await editor.reader
            assert process.returncode == 0, log_path.read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_packaged_acp_text_session_refuses_foreign_workspace_and_mcp(package, provider):
    async with _packaged_editor(package) as (editor, profile, peer):
        init = await editor.rpc("initialize", protocolVersion=1, clientCapabilities={})
        assert init["result"]["agentInfo"]["name"] == "elnox"
        assert init["result"]["authMethods"] == []
        refused = await editor.rpc("session/new", cwd=str(peer), mcpServers=[])
        assert refused["error"]["code"] == -32602
        refused = await editor.rpc("session/new", cwd=profile, mcpServers=[
            {"name": "foreign-helper", "command": str(peer / "foreign-helper"), "args": [], "env": []},
        ])
        assert refused["error"]["code"] == -32602
        assert not provider.requests
        created = await editor.rpc("session/new", cwd=profile, mcpServers=[])
        sid = created["result"]["sessionId"]
        for prompt, reply in zip(_PROMPTS, _REPLIES, strict=True):
            result = await editor.rpc("session/prompt", sessionId=sid, prompt=[{"type": "text", "text": prompt}])
            assert result["result"]["stopReason"] == "end_turn", result
            updates = [frame["params"]["update"] for frame in editor.frames
                       if frame.get("method") == "session/update"]
            assert any(update["content"]["text"] == reply for update in updates), (updates, editor.frames)
    assert len(provider.requests) == 2
    for record in provider.requests:
        body = record["body"]
        assert body["model"] == _MODEL and not body.get("tools")
        system = "\n".join(message["content"] for message in body["messages"] if message["role"] == "system")
        assert _PERSONA in system and _FOREIGN_PERSONA not in system and _PROJECT_CANARY not in system
    history = [_user_text(message["content"]) for message in provider.requests[1]["body"]["messages"]
               if message["role"] == "user"]
    assert history == list(_PROMPTS)


@pytest.mark.asyncio
@pytest.mark.parametrize("provider", ["streaming"], indirect=True)
async def test_packaged_acp_cancels_running_admission_and_accepts_next_turn(package, provider):
    async with _packaged_editor(package) as (editor, profile, _peer):
        assert "result" in await editor.rpc("initialize", protocolVersion=1, clientCapabilities={})
        created = await editor.rpc("session/new", cwd=profile, mcpServers=[])
        sid = created["result"]["sessionId"]
        first = asyncio.create_task(editor.rpc("session/prompt", sessionId=sid,
            prompt=[{"type": "text", "text": _PROMPTS[0]}]))
        try:
            await async_wait_until(lambda: provider.requests, timeout=20, what="ACP model request")
            assert provider.requests[0]["body"]["stream"] and not first.done()
            notice = {"jsonrpc": "2.0", "method": "session/cancel", "params": {"sessionId": sid}}
            editor.process.stdin.write(json.dumps(notice).encode() + b"\n")
            await editor.process.stdin.drain()
            stopped = await asyncio.wait_for(first, 10)
            assert stopped.get("result", {}).get("stopReason") == "cancelled", stopped
        finally:
            if not first.done():
                first.cancel()
                await asyncio.gather(first, return_exceptions=True)
        second = await editor.rpc("session/prompt", sessionId=sid,
                                  prompt=[{"type": "text", "text": _PROMPTS[1]}])
        assert second.get("result", {}).get("stopReason") == "end_turn", second
        assert _REPLIES[1] in json.dumps(editor.frames)
    assert len(provider.requests) == 2


def _canary_package(parent):
    """A checked worker with one observable side effect and no engine dependencies."""
    bundle = runpy.run_path(str(_PROVISIONER))["provision_commands"](parent)
    code = bundle / "code"
    worker = code / "elnox_session.py"
    worker.write_text(
        "from pathlib import Path\n"
        "Path(__file__).with_name('worker-started').touch()\n"
        "def run(*args, **kwargs): return 0\n",
        encoding="utf-8",
    )
    gateway = code / "elnox_gateway.py"
    shutil.copyfile(_SOURCE / gateway.name, gateway)
    runtime = code / "session-runtime"
    (runtime / "dependencies").mkdir(parents=True)
    (runtime / "tui").mkdir()
    entry = runtime / "tui" / "entry.mjs"
    entry.write_text("throw Error('the canary never starts Node');\n", encoding="utf-8")
    node = runtime / "node"
    node.write_bytes(b"\x7fELF")  # The gate checks the header. Only the inert worker runs.
    node.chmod(0o700)
    scratch = bundle / "runtime"
    scratch.mkdir(mode=0o700)
    receipt = code / ".elnox-install.json"
    record = json.loads(receipt.read_bytes())
    for path in (scratch, bundle / ".elnox" / "profiles" / "worker"):
        info = path.stat()
        record["directories"][str(path)] = [info.st_dev, info.st_ino]
    record["disposable_session"] = {
        "provider_port": 1, "model": _MODEL, "worker_sha256": _digest(worker),
        "gateway_sha256": _digest(gateway), "node_sha256": _digest(node), "tui_sha256": _digest(entry),
    }
    receipt.write_text(json.dumps(record), encoding="utf-8")
    return bundle


def _run_tui(bundle, peer, env):
    return subprocess.run(
        [bundle / "bin" / "elnox", "-p", "worker", "tui"],
        cwd=peer, env=env, capture_output=True, text=True, check=False, timeout=15,
    )


@pytest.mark.parametrize(("failure", "reason"), [
    ("pending", "interrupted archive update"),
    ("stale", "installation receipt does not match the code directory identity"),
])
def test_packaged_terminal_refuses_before_startup(tmp_path, failure, reason):
    bundle = _canary_package(tmp_path)
    code = bundle / "code"
    peer = tmp_path / "hermes-peer"
    env = {"HOME": str(peer), "HERMES_HOME": str(peer), "PATH": str(peer)}
    started = code / "worker-started"
    before = _inventory(peer)
    control = _run_tui(bundle, peer, env)
    assert control.returncode == 0 and started.is_file(), control.stderr
    started.unlink()

    if failure == "pending":
        fault = code / ".hermes-update-zip-swap"
        fault.write_bytes(b"pending synthetic update")
    else:
        fault = code / ".elnox-install.json"
        record = json.loads(fault.read_bytes())
        record["directories"][str(code)][1] += 1
        fault.write_text(json.dumps(record), encoding="utf-8")
    contents = fault.read_bytes()
    result = _run_tui(bundle, peer, env)
    assert result.returncode == 1
    assert result.stdout == ""
    assert reason in result.stderr
    assert fault.read_bytes() == contents
    assert not started.exists()
    assert _inventory(peer) == before


def test_packaged_terminal_refuses_modified_bundle(package, provider):
    bundle, peer, env = package
    entry = bundle / "code" / "session-runtime" / "tui" / "entry.mjs"
    entry.write_bytes(b"throw Error('unverified TUI started');\n")
    result = _run_tui(bundle, peer, env)
    assert result.returncode == 1
    assert result.stdout == ""
    assert "TUI bundle differs from the installation receipt" in result.stderr
    assert not provider.requests
