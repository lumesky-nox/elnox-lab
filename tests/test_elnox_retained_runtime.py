"""Run retained sessions through the installed Linux launcher and canonical gateway."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, closing, contextmanager
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import runpy
from select import select
import shutil
import subprocess
import sys
import sysconfig
from threading import Event
from urllib.parse import urlsplit

import pytest

from elnox_gateway import launch, scratch_generation
from elnox_session import _connect
from tests.acp_adapter.test_gateway_sessions import ACPPeer
from tests.fakes.fake_llm_provider import FakeLLMServer, Text
from tests.gateway.test_normal_runtime_boot import control
from tests.scripts.install.test_elnox_roster_migration import legacy_installer
from tests.test_elnox_linux_session import _hermes_turn, _live_hermes, _terminal, _user_text
from tests.waiting import async_wait_until, wait_until


pytestmark = pytest.mark.platforms("linux")
_SOURCE = Path(__file__).resolve().parents[1]


@contextmanager
def _installed(tmp_path, installer=None):
    node = shutil.which("node")
    if not node or not (_SOURCE / "ui-tui/dist/entry.js").is_file():
        if os.environ.get("HERMES_E2E_REQUIRE_TUI") == "1":
            pytest.fail("retained runtime tests require Node and a built TUI")
        pytest.skip("retained runtime tests require Node and a built TUI")
    provision = runpy.run_path(str(_SOURCE / "docs/internal/fixtures/packaged_bootstrap.py"))["provision_session"]
    def respond(request):
        users = [row["content"] for row in request["body"]["messages"] if row["role"] == "user"]
        if _user_text(users[-1]) == "Cancel this retained turn":
            return Text("Interrupted response " * 30, chunk_chars=1, delay_per_chunk=0.15)
        return Text("Retained fixture answer.")

    with FakeLLMServer(script=respond, aux=respond, api_key="elnox-disposable") as provider:
        prefix = provision(tmp_path, node=Path(node).resolve(), dependencies=Path(sysconfig.get_path("purelib")),
                           provider_port=provider.port, model="fixture-model", retained=True, installer=installer)
        peer = tmp_path / "hermes-peer"
        (peer / "untouched").write_text("synthetic Hermes")
        env = {"HOME": str(peer), "HERMES_HOME": str(peer), "TERM": "xterm-256color"}
        yield prefix, peer, env, provider
        assert list(peer.iterdir()) == [peer / "untouched"]
        assert (peer / "untouched").read_text() == "synthetic Hermes"
        assert not list((prefix / "runtime").iterdir())


@pytest.fixture
def installed(tmp_path):
    with _installed(tmp_path) as package:
        yield package


def _cli(installed, *args, text=None, check=True):
    prefix, peer, env, _ = installed
    result = subprocess.run([prefix / "bin" / "elnox", *args], cwd=peer, env=env, text=True, input=text,
                            capture_output=True, check=False, timeout=45)
    if check:
        assert result.returncode == 0, result.stderr
    return result


def _sessions(installed, name):
    return json.loads(_cli(installed, "-p", name, "sessions").stdout)["sessions"]


def _desktop_bundle(prefix, out):
    node = shutil.which("node")
    build = f'''
import {{ bundleElectronMain, electronOutputs }} from {json.dumps((_SOURCE / 'apps/desktop/scripts/bundle-electron-main.mjs').as_uri())};
import {{ join }} from 'node:path';
const [source, out, elnoxInstall, elnoxPython] = process.argv.slice(1);
await bundleElectronMain({{ source, out, elnoxInstall, elnoxPython }});
console.log(join(out, electronOutputs.main));
'''
    result = subprocess.run([node, "--input-type=module", "-e", build, str(_SOURCE), str(out),
                             str(prefix), str(Path(sys.executable).resolve())], cwd=_SOURCE, capture_output=True,
                            text=True, check=True, timeout=30)
    return node, result.stdout.splitlines()[-1]


def _enroll_desktop(prefix, peer, env):
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", _SOURCE / "scripts/install_elnox.py", "--prefix", prefix,
         "--enroll-desktop-state", "--foreign-root", peer],
        cwd=peer, env=env, text=True, capture_output=True, check=False, timeout=20,
    )
    assert result.returncode == 0, result.stderr


def test_installed_cli_restart_and_profile_lifecycle(installed):
    prefix, _, _, provider = installed
    assert _cli(installed, "chat", "--prompt", "Fenko first turn").stdout.strip() == "Retained fixture answer."
    row, = _sessions(installed, "fenko")
    sid = row["id"]
    _cli(installed, "chat", "--resume", sid, "--prompt", "Fenko second turn")
    assert [row["id"] for row in _sessions(installed, "fenko")] == [sid]
    assert [
        _user_text(message["content"]) for message in provider.requests[1]["body"]["messages"]
        if message["role"] == "user"
    ] == ["Fenko first turn", "Fenko second turn"]
    assert row["cwd"] == str(prefix / "runtime")

    assert _sessions(installed, "null") == []
    foreign = _cli(installed, "-p", "null", "chat", "--resume", sid, "--prompt", "foreign", check=False)
    assert foreign.returncode != 0 and len(provider.requests) == 2
    (prefix / ".elnox/profiles/null/SOUL.md").unlink()
    _cli(installed, "-p", "null", "chat", "--prompt", "null private turn")
    null_agent, = _sessions(installed, "null")
    assert null_agent["id"] != sid
    assert "You are null, an assistant in elnox." in json.dumps(provider.requests[-1]["body"]["messages"])

    settings = _cli(installed, "agent", "read", "scout", "config")
    digest = settings.stderr.strip().split()[-1]
    _cli(installed, "agent", "write", "scout", "config", "--if-sha256", digest,
         text='{"model":{"default":"scout-fixture-model"}}')
    _cli(installed, "-p", "scout", "chat", "--prompt", "scout independent turn")
    assert provider.requests[-1]["body"]["model"] == "scout-fixture-model"

    _cli(installed, "-p", "echo", "chat", "--prompt", "echo first turn")
    echo, = _sessions(installed, "echo")
    _cli(installed, "agent", "rename", "echo", "coder")
    _cli(installed, "-p", "coder", "chat", "--resume", echo["id"], "--prompt", "echo second turn")
    assert [row["id"] for row in _sessions(installed, "coder")] == [echo["id"]]
    assert [
        _user_text(message["content"]) for message in provider.requests[-1]["body"]["messages"]
        if message["role"] == "user"
    ] == ["echo first turn", "echo second turn"]
    _cli(installed, "agent", "disable", "coder")
    assert _cli(installed, "-p", "coder", "sessions", check=False).returncode != 0
    _cli(installed, "agent", "enable", "coder")
    assert [row["id"] for row in _sessions(installed, "coder")] == [echo["id"]]
    _cli(installed, "agent", "delete", "coder")
    assert _cli(installed, "-p", "coder", "sessions", check=False).returncode != 0


def test_legacy_gateway_sessions_resume_after_owned_roster_migration(tmp_path):
    with _installed(tmp_path, legacy_installer(tmp_path)) as package:
        prefix, peer, env, provider = package
        _cli(package, "-p", "echo", "chat", "--prompt", "Legacy reasoning turn")
        before, = _sessions(package, "echo")
        result = subprocess.run(
            [_SOURCE / "scripts/install-elnox", "--prefix", prefix, "--migrate-roster"],
            cwd=peer, env={**env, "PATH": os.environ["PATH"]}, text=True, capture_output=True, check=False, timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert _sessions(package, "echo") == []
        assert [row["id"] for row in _sessions(package, "null")] == [before["id"]]
        assert _cli(package, "-p", "null", "chat", "--resume", before["id"],
                    "--prompt", "Retained reasoning turn").stdout.strip() == "Retained fixture answer."
        assert [
            _user_text(message["content"]) for message in provider.requests[-1]["body"]["messages"]
            if message["role"] == "user"
        ] == ["Legacy reasoning turn", "Retained reasoning turn"]


def test_installed_tui_restores_exact_session(installed):
    prefix, peer, env, provider = installed
    command = [str(prefix / "bin" / "elnox"), "tui"]
    with _terminal(command, peer, env) as terminal:
        terminal.wait_for("/help for commands")
        terminal.wait_for("─ ready │")
        terminal.submit("Ink retained first turn")
        terminal.wait_for("Retained fixture answer.", "─ ready │")
        terminal.exit()
    row, = _sessions(installed, "fenko")
    with _terminal([*command, "--resume", row["id"]], peer, env) as terminal:
        terminal.wait_for("Ink retained first turn", "Retained fixture answer.", "─ ready │")
        terminal.submit("Ink retained second turn")
        terminal._read_until(lambda: terminal.visible().count("Retained fixture answer.") == 2,
                             "the restored and current Ink replies")
        terminal.wait_for("─ ready │")
        terminal.submit("Cancel this retained turn")
        terminal.wait_for("Interrupted response")
        os.write(terminal.master, b"\x03")
        terminal.wait_for("interrupted")
        terminal.wait_for("─ ready │")
        terminal.exit()
    assert [result["id"] for result in _sessions(installed, "fenko")] == [row["id"]]
    assert [
        _user_text(message["content"]) for message in provider.requests[1]["body"]["messages"]
        if message["role"] == "user"
    ] == ["Ink retained first turn", "Ink retained second turn"]


@asynccontextmanager
async def _editor(installed, name):
    prefix, peer, env, _ = installed
    proc = await asyncio.create_subprocess_exec(str(prefix / "bin" / "elnox-acp"), "-p", name, "session",
        cwd=peer, env=env, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE)
    editor = ACPPeer(proc)
    stderr = asyncio.create_task(proc.stderr.read())
    try:
        initialized = await editor.rpc("initialize", protocolVersion=1, clientCapabilities={})
        assert initialized["result"]["agentCapabilities"]["loadSession"]
        yield editor, str(prefix / ".elnox" / "profiles" / name)
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), 15)
        except TimeoutError:
            proc.kill()
            await proc.wait()
        await editor.reader
        assert proc.returncode == 0, (await stderr).decode(errors="replace")


@pytest.mark.asyncio
async def test_installed_acp_load_and_cancel_after_restart(installed):
    provider = installed[-1]
    async with _editor(installed, "null") as (editor, home):
        created = await editor.rpc("session/new", cwd=home, mcpServers=[])
        sid = created["result"]["sessionId"]
        prompt = await editor.rpc("session/prompt", sessionId=sid, prompt=[{"type": "text", "text": "ACP first turn"}])
        assert prompt["result"]["stopReason"] == "end_turn"
    async with _editor(installed, "null") as (editor, home):
        loaded = await editor.rpc("session/load", sessionId=sid, cwd=home, mcpServers=[])
        assert "result" in loaded, loaded
        assert "ACP first turn" in json.dumps(editor.frames)
        assert "Retained fixture answer." in json.dumps(editor.frames)
        pending = asyncio.create_task(editor.rpc("session/prompt", sessionId=sid,
            prompt=[{"type": "text", "text": "Cancel this retained turn"}]))
        try:
            await async_wait_until(lambda: len(provider.requests) == 2, timeout=20, what="ACP retained turn")
            editor.process.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "session/cancel",
                                       "params": {"sessionId": sid}}).encode() + b"\n")
            await editor.process.stdin.drain()
            assert (await asyncio.wait_for(pending, 10))["result"]["stopReason"] == "cancelled"
        finally:
            if not pending.done():
                pending.cancel()
                await asyncio.gather(pending, return_exceptions=True)
        result = await editor.rpc("session/prompt", sessionId=sid, prompt=[{"type": "text", "text": "ACP after cancel"}])
        assert result["result"]["stopReason"] == "end_turn"
    assert [row["id"] for row in _sessions(installed, "null")] == [sid]


def test_retained_elnox_and_hermes_complete_overlapping_turns(installed):
    prefix, peer, env, provider = installed
    foreign = peer.parent / "stock-hermes"
    receipt = prefix / "code/.elnox-install.json"
    record = json.loads(receipt.read_bytes())
    record["foreign_roots"].append(str(foreign))
    receipt.write_text(json.dumps(record))
    peer_started = Event()
    release = Event()

    def respond(_request):
        peer_started.set()
        assert release.wait(timeout=45)
        return Text("Independent Hermes answer")

    with (FakeLLMServer(script=respond, aux=respond, api_key="hermes-peer-only") as stock,
          _live_hermes(foreign, stock) as (home, identity), ThreadPoolExecutor(max_workers=1) as pool):
        turn = pool.submit(asyncio.run, _hermes_turn(home, identity))
        try:
            wait_until(lambda: peer_started.is_set() or turn.done(), what="Hermes active turn", timeout=30)
            assert peer_started.is_set()
            selected = (prefix, home, {**env, "HERMES_HOME": str(home)}, provider)
            _cli(selected, "chat", "--prompt", "Independent retained elnox turn")
            assert len(_sessions(selected, "fenko")) == 1
            assert control(home, "identify")["instance_id"] == identity["instance_id"]
        finally:
            release.set()
        turn.result(timeout=45)
    assert len(stock.requests) == len(provider.requests) == 1


def test_desktop_owned_http_routes_and_bundled_pre_main_probe(installed):
    prefix, peer, env, provider = installed
    _cli(installed, "chat", "--prompt", "Enrol Fenko's store")
    saved, = _sessions(installed, "fenko")
    record = json.loads((prefix / "code/.elnox-install.json").read_bytes())
    runtime = prefix / "runtime"

    def request(gateway, path, *, headers=None, method="GET", body=None):
        with closing(HTTPConnection("127.0.0.1", urlsplit(gateway.origin).port, timeout=8)) as http:
            http.request(method, path, body=body, headers=headers or {})
            response = http.getresponse()
            return response.status, response.read()

    async def retained_sessions(gateway):
        async with _connect(gateway) as connection:
            return await connection.request("session.list", scope="stored", picker=True)

    def native(gateway, purpose="native-http"):
        return {"X-Hermes-Gateway-Ticket": gateway.ticket(purpose)}

    root_fd = os.open(runtime, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with (scratch_generation(root_fd, record["installation_id"]) as (home, home_fd),
              launch(prefix / "code", "desktop", "fenko", home, home_fd, verify_exit=True) as gateway):
            active = "/api/profiles/active"
            readiness = "/api/status"
            assert request(gateway, "/api/health")[0] == 200
            assert request(gateway, active)[0] == 401
            assert request(gateway, readiness)[0] == 401
            assert request(gateway, readiness, headers=native(gateway, "interactive"))[0] == 401
            assert request(gateway, readiness, headers={"X-Hermes-Gateway-Ticket": "invalid"})[0] == 401
            active_ticket = native(gateway)
            status, body = request(gateway, active, headers=active_ticket)
            assert status == 200
            assert json.loads(body) == {"active": "fenko", "current": "fenko", "instance_id": gateway.identity[0]}
            assert request(gateway, readiness, headers=active_ticket)[0] == 401

            headers = native(gateway)
            for extra in ({"Origin": "https://browser.invalid"}, {"Origin": ""}, {"Host": "foreign.invalid"}):
                assert request(gateway, readiness, headers={**headers, **extra})[0] == 401
            assert request(gateway, readiness + "?profile=echo", headers=headers)[0] == 401
            assert request(gateway, readiness, headers=headers, body='{"profile":"echo"}')[0] == 401
            for method in ("POST", "PATCH", "DELETE", "HEAD"):
                assert request(gateway, readiness, headers=headers, method=method)[0] == 405
            assert request(gateway, active, headers=headers, method="POST")[0] == 405
            for path in ("/api/config", "/api/config/raw", "/api/env", "/api/profiles/echo", "/api/sessions"):
                assert request(gateway, path, headers=headers)[0] == 404

            status, body = request(gateway, readiness, headers=headers)
            assert status == 200
            assert json.loads(body) == {
                "version": json.loads(request(gateway, "/api/health")[1])["version"],
                "auth_required": True, "gateway_running": True, "gateway_state": "running",
                "install_id": record["installation_id"], "profile": "fenko", "instance_id": gateway.identity[0],
            }
            assert request(gateway, readiness, headers=headers)[0] == 401
            assert [row["id"] for row in asyncio.run(retained_sessions(gateway))["sessions"]] == [saved["id"]]
            expired_generation, stale_ticket = gateway.identity[0], native(gateway)
        with (scratch_generation(root_fd, record["installation_id"]) as (home, home_fd),
              launch(prefix / "code", "desktop", "fenko", home, home_fd, verify_exit=True) as gateway):
            assert gateway.identity[0] != expired_generation
            assert request(gateway, "/api/status", headers=stale_ticket)[0] == 401
    finally:
        os.close(root_fd)

    # Execute the build-bound Electron entry with the same app shim used by its
    # admission tests. This exercises the bundled startup code without a GUI.
    node, compiled = _desktop_bundle(prefix, peer.parent / "bundle")
    shim = peer.parent / "electron-shim.mjs"
    shim.write_text('''
import { registerHooks } from 'node:module';
registerHooks({
  resolve: (name, context, next) => name === 'electron'
    ? { url: 'elnox-test:electron', shortCircuit: true } : next(name, context),
  load: (url, context, next) => url === 'elnox-test:electron'
    ? { format: 'module', source: 'export const app = { exit: code => process.exit(code) }; export const BrowserWindow = null; export const session = null', shortCircuit: true }
    : next(url, context)
});
''')
    result = subprocess.run([node, "--import", shim.as_uri(), compiled, "--elnox-probe-session-backend"],
                            cwd=peer, env=env, capture_output=True, text=True, check=False, timeout=65)
    assert result.returncode == 0, result.stderr
    admitted = json.loads(result.stdout)
    assert admitted["profile"] == "fenko" and admitted["backend"]["active_profile"]["current"] == "fenko"
    assert admitted["home_agent"] == "fenko"
    assert admitted["backend"]["health"]["auth_required"] is True
    assert admitted["backend"]["status"]["install_id"] == record["installation_id"]
    assert admitted["backend"]["status"]["profile"] == admitted["profile"]
    assert admitted["backend"]["status"]["instance_id"] == admitted["backend"]["active_profile"]["instance_id"]
    assert not (prefix / "desktop-state").exists()
    assert len(provider.requests) == 1


def test_desktop_backend_broker_keeps_generation_until_parent_pipe_closes(installed):
    prefix, peer, env, provider = installed
    _cli(installed, "chat", "--prompt", "Retain this before desktop starts")
    row, = _sessions(installed, "fenko")
    _enroll_desktop(prefix, peer, env)

    def start(*, parent_wrapper=False):
        fd = os.open(prefix / "desktop-state", os.O_RDONLY | os.O_DIRECTORY)
        try:
            command = [sys.executable, "-I", "-S", "-B", prefix / "code/elnox_bootstrap.py",
                       "desktop", "--hold-desktop-backend", str(fd)]
            if parent_wrapper:
                wrapper = """
import subprocess, sys
with subprocess.Popen(sys.argv[2:], pass_fds=(int(sys.argv[1]),), stdin=subprocess.PIPE,
                      stdout=subprocess.PIPE, text=True) as broker:
    print(broker.stdout.readline(), end='', flush=True)
    sys.stdin.buffer.read()
"""
                command = [sys.executable, "-I", "-S", "-B", "-c", wrapper, str(fd), *command]
            return subprocess.Popen(command, cwd=peer, env=env, pass_fds=(fd,), text=True,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        finally:
            os.close(fd)

    def read(broker):
        assert select([broker.stdout], [], [], 40)[0], "broker did not report readiness"
        line = broker.stdout.readline()
        assert line, broker.stderr.read()
        return json.loads(line)

    with start() as broker:
        try:
            first = read(broker)["status"]
            assert first["profile"] == "fenko" and first["gateway_running"]
            broker.stdin.write("status\n")
            broker.stdin.flush()
            assert read(broker)["status"] == first
            assert broker.poll() is None
            broker.stdin.close()
            assert broker.wait(timeout=20) == 0, broker.stderr.read()
        finally:
            if broker.poll() is None:
                broker.kill()
                broker.wait(timeout=10)
    assert not list((prefix / "runtime").iterdir())

    with start(parent_wrapper=True) as parent:
        try:
            replacement = read(parent)["status"]
            assert replacement["install_id"] == first["install_id"]
            assert replacement["instance_id"] != first["instance_id"]
        finally:
            if parent.poll() is None:
                parent.kill()
                parent.wait(timeout=10)
    wait_until(lambda: not list((prefix / "runtime").iterdir()), timeout=20, what="broker cleanup after parent death")
    assert [saved["id"] for saved in _sessions(installed, "fenko")] == [row["id"]]
    assert len(provider.requests) == 1


def test_desktop_window_bundle_starts_fresh_broker_before_each_window_construction(installed):
    prefix, peer, env, provider = installed
    _cli(installed, "chat", "--prompt", "Keep this across the window bundle check")
    saved, = _sessions(installed, "fenko")
    _enroll_desktop(prefix, peer, env)
    node, compiled = _desktop_bundle(prefix, peer.parent / "bundle")
    shim = peer.parent / "electron.mjs"
    shim.write_text('''
import { EventEmitter } from 'node:events'
import { readdirSync, readlinkSync, symlinkSync, unlinkSync } from 'node:fs'
import { hostname } from 'node:os'
import { join } from 'node:path'
const paths = new Map()
const singleton = new Map()
export const app = Object.assign(new EventEmitter(), {
  isReady: () => false,
  commandLine: { hasSwitch: () => false },
  setName: () => {},
  setPath: (key, value) => paths.set(key, value),
  getPath: key => paths.get(key),
  whenReady: async () => {},
  exit(code) {
    for (const [file, target] of singleton) {
      if (readlinkSync(file) === target) unlinkSync(file)
    }
    process.exit(code)
  },
  requestSingleInstanceLock() {
    const root = paths.get('userData')
    for (const [name, target] of [
      ['SingletonLock', hostname() + '-' + process.pid],
      ['SingletonCookie', 'fixture-cookie'],
      ['SingletonSocket', 'fixture-socket']
    ]) {
      const file = join(root, name)
      symlinkSync(target, file)
      singleton.set(file, target)
    }
    return true
  }
})
export const session = {
  fromPartition: key => ({ getStoragePath: () => join(paths.get('sessionData'), 'Partitions', key.slice(8)) })
}
export class BrowserWindow {
  constructor() {
    const runtime = join(paths.get('userData'), '..', 'runtime')
    const generations = readdirSync(runtime)
      .filter(name => name.startsWith('elnox-session-') && readdirSync(join(runtime, name)).includes('gateway.sock'))
    if (generations.length !== 1) {
      throw new Error('owned gateway was missing at window construction')
    }
    throw new Error('shim reached window with an owned gateway: ' + generations[0])
  }
}
''')
    hook = peer.parent / "electron-hook.mjs"
    hook.write_text(f"""
import {{ registerHooks }} from 'node:module'
registerHooks({{
  resolve: (name, context, next) => name === 'electron'
    ? {{ url: {json.dumps(shim.as_uri())}, shortCircuit: true }} : next(name, context)
}})
""")
    generations = set()
    for _ in range(2):
        result = subprocess.run([node, "--import", hook.as_uri(), compiled, "--elnox-native-window-backend-probe"],
                                cwd=peer, env=env, capture_output=True, text=True, check=False, timeout=90)
        prefix_message = "shim reached window with an owned gateway: "
        assert result.returncode == 1 and prefix_message in result.stderr, result.stderr
        generations.add(result.stderr.split(prefix_message, 1)[1].splitlines()[0])
        assert result.stdout == ""
        assert not list((prefix / "runtime").iterdir())
        assert not list((prefix / "desktop-state").glob("Singleton*"))
    assert len(generations) == 2
    assert [row["id"] for row in _sessions(installed, "fenko")] == [saved["id"]]
    assert len(provider.requests) == 1


def test_owned_desktop_chat_ipc_streams_and_resumes_against_installed_gateways(installed):
    prefix, peer, env, provider = installed
    _cli(installed, "chat", "--prompt", "Enroll the retained store for the desktop fixture")
    _enroll_desktop(prefix, peer, env)
    node = shutil.which("node")
    driver = peer.parent / "owned-chat.mjs"
    output = peer.parent / "desktop-output"
    fixture = _SOURCE / "docs/internal/fixtures/owned_desktop_chat.mjs"
    build = f"""
import {{ bundleElectronMain, elnoxDesktopBuild }} from {json.dumps((_SOURCE / 'apps/desktop/scripts/bundle-electron-main.mjs').as_uri())};
import {{ workspaceTool }} from {json.dumps((_SOURCE / 'scripts/build/frontend-common.mjs').as_uri())};
import {{ pathToFileURL }} from 'node:url';
const [source, driver, out, prefix, python, fixture] = process.argv.slice(1);
const {{ build }} = await import(pathToFileURL(workspaceTool(source, 'apps/desktop', 'esbuild')).href);
await bundleElectronMain({{ source, out, elnoxInstall: prefix, elnoxPython: python }});
await build({{ platform: 'node', format: 'esm', bundle: true, outfile: driver, entryPoints: [fixture],
  banner: {{ js: "import {{ createRequire }} from 'node:module'; const require = createRequire(import.meta.url);" }},
  define: {{ __ELNOX_DESKTOP_BUILD__: JSON.stringify(elnoxDesktopBuild(source, prefix, python)) }} }});
"""
    subprocess.run([node, "--input-type=module", "-e", build, str(_SOURCE), str(driver), str(output),
                    str(prefix), str(Path(sys.executable).resolve()), str(fixture)],
                   cwd=_SOURCE, check=True, capture_output=True, text=True, timeout=30)

    def run(*args):
        result = subprocess.run([node, driver, output / "electron-elnox-chat-preload.cjs", *args],
                                cwd=peer, env=env, capture_output=True,
                                text=True, check=False, timeout=90)
        assert result.returncode == 0, result.stderr
        assert not list((prefix / "runtime").iterdir())
        assert not list((prefix / "desktop-state").glob("Singleton*"))
        return json.loads(result.stdout)

    first = run()
    resumed = run(first["session_id"])
    assert first["instance_id"] != resumed["instance_id"]
    assert resumed["session_id"] == first["session_id"]
    assert len(provider.requests) == 3
    final_messages = provider.requests[-1]["body"]["messages"]
    assert [(row["role"], _user_text(row["content"])) for row in final_messages if row["role"] in {"user", "assistant"}] == [
        ("user", "First desktop chat turn"), ("assistant", "Retained fixture answer."),
        ("user", "Continue the desktop chat"),
    ]
