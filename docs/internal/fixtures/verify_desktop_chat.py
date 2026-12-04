"""Verify visible Fenko chat and a retained follow-up in real sandboxed Electron."""

import argparse
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


SOURCE = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).resolve().parent
FIRST_PROMPT = "Fenko native desktop question"
FIRST_REPLY = "Fenko streamed the first native desktop answer."
FOLLOWUP = "Fenko native desktop follow-up"
FOLLOWUP_REPLY = "Fenko remembered the native desktop conversation."


def _user_text(value):
    if isinstance(value, list):
        return "".join(block.get("text", "") for block in value if isinstance(block, dict))
    return value


def verify(args, root):
    from tests.fakes.fake_llm_provider import FakeLLMServer, Text

    run = runpy.run_path(str(FIXTURES / "verify_desktop_window.py"))["_run"]
    provision = runpy.run_path(str(FIXTURES / "packaged_bootstrap.py"))["provision_session"]
    account = root / "account"
    peer = root / "peer"
    tmp = root / "tmp"
    for directory in (account, peer, tmp):
        directory.mkdir(mode=0o700)
    sentinel = peer / "config.yaml"
    sentinel.write_text("# untouched stock Hermes fixture\n", encoding="utf-8")
    env = {"HOME": str(account), "TMPDIR": str(tmp), "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8",
           "HERMES_HOME": str(peer), "HERMES_DESKTOP_USER_DATA_DIR": str(peer), "DISPLAY": os.environ["DISPLAY"]}
    if "XAUTHORITY" in os.environ:
        env["XAUTHORITY"] = os.environ["XAUTHORITY"]

    def answer(request):
        prompt = _user_text(request["body"]["messages"][-1]["content"])
        if prompt == FOLLOWUP:
            return Text(FOLLOWUP_REPLY, chunk_chars=3, delay_per_chunk=0.2)
        if prompt == FIRST_PROMPT:
            return Text(FIRST_REPLY, chunk_chars=3, delay_per_chunk=0.2)
        return Text("Storage enrollment fixture.")

    with FakeLLMServer(script=answer, aux=answer, api_key="elnox-disposable") as provider:
        prefix = provision(root, node=args.node, dependencies=args.dependencies, provider_port=provider.port,
                           model="fixture-model", retained=True)
        enrollment = [sys.executable, "-I", "-S", "-B", SOURCE / "scripts/install_elnox.py", "--prefix", prefix,
                      "--foreign-root", peer, "--enroll-mock-provider", str(provider.port)]
        receipt = prefix / "code/.elnox-install.json"
        before = receipt.read_bytes()
        assert run("verify repeat mock enrollment", [*enrollment, "fixture-model"], root, env).strip().endswith(
            "(mock-provider-already-enrolled)")
        changed = subprocess.run([*enrollment, "different-model"], cwd=root, env=env, capture_output=True,
                                 text=True, timeout=20, check=False)
        assert changed.returncode == 1 and "different mock runtime enrollment" in changed.stderr
        assert receipt.read_bytes() == before
        installer = [sys.executable, "-I", "-S", "-B", SOURCE / "scripts/install_elnox.py", "--prefix", prefix,
                     "--enroll-desktop-state", "--foreign-root", peer]
        run("enroll desktop state", installer, root, env)
        config = prefix / ".elnox/profiles/fenko/config.yaml"
        settings = json.loads(config.read_text(encoding="utf-8"))
        base_config = "".join(f"{key}: {json.dumps(value)}\n" for key, value in settings.items())
        cli = prefix / "bin/elnox"
        run("seed retained store", [cli, "chat", "--prompt", "Enroll native chat storage"], root, env)

        def sessions():
            inventory = json.loads(run("read retained conversation inventory", [cli, "sessions"], root, env))
            return {row["id"] for row in inventory["sessions"]}

        seed_ids = sessions()
        bundle = root / "bundle"
        run("build the admitted chat main and preload", [args.node, SOURCE / "apps/desktop/scripts/bundle-electron-main.mjs",
            "--elnox-install", prefix, "--elnox-python", sys.executable, "--out", bundle], root, env)
        shutil.copytree(args.renderer, bundle / "renderer")

        def launch(scene):
            flag = "--ozone-platform=x11" if scene == "first" else "--ozone-platform-hint=x11"
            config.write_text(f"{base_config}desktop:\n  electron_flags: [{flag}, --no-sandbox]\n", encoding="utf-8")
            proof = json.loads(run(f"visible Fenko {scene} launch", [args.node, bundle / "electron-elnox-launch.mjs",
                args.electron, f"--elnox-native-chat-probe={scene}"], root, env))
            assert proof["chat"] == scene and proof["profile"] == "fenko" and proof["sandboxed"] is True
            assert proof["ozone_platform"] == "x11"
            assert not list((prefix / "runtime").iterdir())
            assert not list((prefix / "desktop-state").glob("Singleton*"))
            return proof

        first = launch("first")
        first_ids = sessions()
        assert len(first_ids - seed_ids) == 1, (seed_ids, first_ids)
        resumed = launch("resume")
        assert first["installation_id"] == resumed["installation_id"]
        assert first["partition_storage"] == resumed["partition_storage"]
        assert first["backend_instance_id"] != resumed["backend_instance_id"]
        assert sessions() == first_ids
        assert len(provider.requests) == 3
        messages = provider.requests[-1]["body"]["messages"]
        assert [(row["role"], _user_text(row["content"])) for row in messages if row["role"] in ("user", "assistant")] == [
            ("user", FIRST_PROMPT), ("assistant", FIRST_REPLY), ("user", FOLLOWUP)
        ]

    assert list(peer.iterdir()) == [sentinel]
    assert sentinel.read_text(encoding="utf-8") == "# untouched stock Hermes fixture\n"
    if args.artifacts:
        args.artifacts.mkdir(parents=True, exist_ok=True)
        for scene in ("first", "resume"):
            shutil.copyfile(bundle / f"fenko-{scene}.png", args.artifacts / f"fenko-{scene}.png")
    print("Verified visible streaming, restart and retained Fenko follow-up in sandboxed Electron", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("node", "electron", "dependencies", "renderer"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path)
    args = parser.parse_args()
    if sys.platform != "linux" or not os.getuid() or os.getuid() != os.geteuid() or not os.environ.get("DISPLAY"):
        parser.error("run as an unelevated Linux user with an X11 display")
    sys.path[:0] = [str(SOURCE), str(args.dependencies)]
    with TemporaryDirectory(prefix="elnox-native-chat-") as scratch:
        verify(args, Path(scratch).resolve())


if __name__ == "__main__":
    main()
