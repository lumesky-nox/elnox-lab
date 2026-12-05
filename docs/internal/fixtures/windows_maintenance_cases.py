"""Verify native SQLite maintenance with disposable standard-user installations."""

import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from uuid import uuid4


_fixture = runpy.run_path(str(Path(__file__).with_name("verify_windows_admission.py")))
_admitted = _fixture["_admitted"]
_enroll_fixture_store = _fixture["_enroll_fixture_store"]
_environment = _fixture["_environment"]
_refused = _fixture["_refused"]
_require_setup = _fixture["_require_setup"]
_run_checked_subprocess = _fixture["_run_checked_subprocess"]
_setup = _fixture["_setup"]
_terminate_storage_owner = _fixture["_terminate_storage_owner"]


def _maintenance_case(root, source, foreign, operation):
    prefix = root / f"Canonical maintenance {operation}"
    _require_setup(_setup(root, prefix, "--foreign-root", foreign.parent), "windows-installation-published")
    _enroll_fixture_store(prefix, wal=True)
    script = Path(__file__).resolve().with_name("windows_canonical_store.py")
    command = [sys.executable, "-I", "-S", "-B", script, prefix, source.resolve(strict=True), "maintenance"]
    context = _admitted(prefix, "gateway")
    directory = Path(context["profile_home"]) / ".elnox-sqlite-maintenance"
    request = uuid4().hex
    seed = "seed-repair" if operation == "repair-fts" else "seed"
    state = _terminate_storage_owner([*command, request, "--maintenance", seed], prefix,
                                     "maintenance-seed", include_state=True)
    binding = ["--epoch", str(state.pop("epoch")), "--instance", state.pop("instance")]
    if state["pending"] != [["unknown", "unknown"], ["follower", "queued"]]:
        raise RuntimeError("native maintenance seed lacks the canonical FIFO fence")
    return prefix, directory, command, request, binding, state


def _maintenance_refused(command, prefix, reason):
    result = subprocess.run(command, cwd=prefix, env=_environment(), capture_output=True, text=True,
                            timeout=25, check=False)
    if result.returncode != 1 or result.stdout or reason not in result.stderr:
        raise RuntimeError(f"Windows maintenance did not refuse {reason!r}: {result.stderr}")


def _verify_retained_substitutions(prefix, directory, quarantine):
    for name in ("state.db-wal", "state.db-shm"):
        live = directory.parent / name
        original = directory / f"preserved-{name}"
        live.rename(original)
        try:
            _maintenance_refused(quarantine, prefix, "FileNotFoundError")
            live.write_bytes(original.read_bytes())
            _maintenance_refused(quarantine, prefix, "plan differs")
            if live.read_bytes() != original.read_bytes():
                raise RuntimeError("maintenance touched a sidecar from a different NTFS identity")
        finally:
            if live.exists():
                live.rename(directory / f"refused-{name}")
            original.rename(live)


def _verify_quarantine(root, source, foreign):
    prefix, directory, command, request, binding, state = _maintenance_case(root, source, foreign, "quarantine")
    quarantine = [*command, request, "--maintenance", "quarantine", *binding]
    pending, final = directory / "pending", directory / "quarantined"
    _terminate_storage_owner([*quarantine, "--interrupt", "before-plan"], prefix, "before-plan")
    if pending.exists() or final.exists():
        raise RuntimeError("offline quarantine published before preparing its maintenance plan")
    for step in ("planned", "first-file", "staged"):
        _terminate_storage_owner([*quarantine, "--interrupt", step], prefix, step)
        _refused(prefix, "requires offline maintenance recovery", "gateway", "--probe-windows-session-lease")
        if not (pending / "plan.json").is_file() or final.exists():
            raise RuntimeError("interrupted quarantine changed its durable publication phase")
    other = [*command, uuid4().hex, "--maintenance", "quarantine", *binding]
    _maintenance_refused(other, prefix, "plan differs")
    _verify_retained_substitutions(prefix, directory, quarantine)
    final.mkdir()
    _maintenance_refused(quarantine, prefix, "both pending and published state")
    final.rename(directory / "refused-destination-fixture")
    ready = json.loads((pending / "ready.json").read_bytes())
    stage = pending / ready["name"] / "state.db-wal"
    alias = directory / "staged-alias-fixture"
    os.link(stage, alias)
    _maintenance_refused(quarantine, prefix, "hard-linked file")
    alias.unlink()
    displaced = directory / "preserved-staging-wal"
    stage.rename(displaced)
    stage.write_bytes(displaced.read_bytes())
    _maintenance_refused(quarantine, prefix, "staging identities or content changed")
    stage.rename(directory / "refused-stage-fixture")
    displaced.rename(stage)
    _terminate_storage_owner([*quarantine, "--interrupt", "published"], prefix, "published")
    _refused(prefix, "requires offline maintenance recovery", "gateway", "--probe-windows-session-lease")
    if pending.exists() or json.loads(_run_checked_subprocess(quarantine, prefix)) != {"published": final.name}:
        raise RuntimeError("quarantine successor did not recognize the original atomic publication")
    recovered = json.loads(_run_checked_subprocess([*command, request, "--maintenance", "inspect-quarantine"], prefix))
    archive = recovered["archive"]
    if (not archive.pop("fts_ok") or recovered["original_ids"] != state["ids"]
            or set(archive.pop("ids")) != set(state["ids"]) or archive != {k: v for k, v in state.items() if k != "ids"}):
        raise RuntimeError("quarantine recovery lost the WAL-only transcript, receipt, FIFO or original identities")
    print("Native Windows recovered quarantine across repeated owner deaths and rejected a substituted staged WAL. "
          "The preserved set recovered the WAL-only canonical transcript, receipt and FIFO.", flush=True)


def _verify_fts_maintenance(root, source, foreign):
    prefix, directory, command, request, binding, state = _maintenance_case(root, source, foreign, "repair-fts")
    repair = [*command, request, "--maintenance", "repair-fts", *binding]
    inspect = [*command, request, "--maintenance", "inspect"]
    _maintenance_refused([*repair[:-1], uuid4().hex], prefix, "stale Windows maintenance authority")
    _maintenance_refused([*repair, "--interrupt", "invalid-repair"], prefix, "FTS repair failed content verification")
    for boundary in ("repair-write", "repair-committed", "published"):
        _terminate_storage_owner([*repair, "--interrupt", boundary], prefix, boundary)
    expected = {"published": f"repair-{request}"}
    if json.loads(_run_checked_subprocess(repair, prefix)) != expected or (directory / "pending").exists():
        raise RuntimeError("repair successor did not recognize the original publication")
    cleanup = [*command, request, "--maintenance", "cleanup"]
    for boundary in ("cleanup-before", "cleanup-write", "cleanup-reset"):
        _terminate_storage_owner([*cleanup, "--interrupt", boundary], prefix, boundary)
        if json.loads(_run_checked_subprocess(inspect, prefix)) != {**state, "fts_ok": True}:
            raise RuntimeError("an interrupted WAL reset changed the canonical turn, FIFO or file identities")
    for check in (inspect, cleanup, cleanup):
        if json.loads(_run_checked_subprocess(check, prefix)) != {**state, "fts_ok": True}:
            raise RuntimeError("FTS repair or checkpoint changed a canonical identity, transcript, receipt or FIFO")
    _run_checked_subprocess([*command, request, "--maintenance", "wrong-version"], prefix)
    _maintenance_refused([*command, uuid4().hex, "--maintenance", "repair-fts", *binding], prefix,
                         "unsupported Windows maintenance schema version")
    print("Native Windows interrupted transactional FTS repair during a WAL write and after commit, then recovered "
          "publication, interrupted native SQLite WAL reset and preserved the original database and sidecar identities.",
          flush=True)


def verify(root, source, foreign):
    original = foreign.read_bytes()
    failures = []
    for scenario in (_verify_quarantine, _verify_fts_maintenance):
        try:
            scenario(root, source, foreign)
        except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
            failures.append(exc)
    if list(foreign.parent.iterdir()) != [foreign] or foreign.read_bytes() != original:
        failures.append(RuntimeError("native SQLite maintenance changed the separate Hermes fixture"))
    if failures:
        raise RuntimeError("native SQLite maintenance acceptance failed") from ExceptionGroup("Maintenance cases", failures)
