"""Run with checkout dependencies: python -B docs/internal/fixtures/coinstall_external_lease.py.

Competing fixture processes use fake resource IDs. The old reader and its ownership
predicate are the real v0.23.6 functions. Nobody calls the takeover/signal path.
"""
from contextlib import ExitStack, contextmanager
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

SCOPE = "telegram-bot-token"
RESOURCE = "fixture-shared-bot"
OTHER = "fixture-independent-bot"


def fixture_env(tmp, product, override):
    # Preserve loader requirements for a Windows Python, but isolate all application state.
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "WINDIR") if k in os.environ}
    home = tmp / "account"
    env.update(HOME=str(home), USERPROFILE=str(home), HERMES_HOME=str(tmp / product / "profiles/research"),
               HERMES_RUNTIME_DIR=str(tmp / product / "runtime"), XDG_STATE_HOME=str(tmp / "state"),
               APPDATA=str(home / "Roaming"), LOCALAPPDATA=str(home / "Local"))
    if override:
        env["HERMES_GATEWAY_LOCK_DIR"] = str(tmp / "custom-legacy-lock-dir")
    return env


def run_worker(tmp, product, mode, override):
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()),
               mode, str(tmp), product, str(int(override))]
    subprocess.run(command, env=fixture_env(tmp, product, override), check=True, timeout=30)


def candidate_reserve(status, resource):
    """A live process-owned reservation distinct from a takeover-capable gateway record."""
    path = status._get_scope_lock_path(SCOPE, resource)
    path.parent.mkdir(parents=True, exist_ok=True)
    # This probe covers serial acquisition orders. Concurrent publication is a separate proof.
    record = status._build_pid_record()
    record.update(kind="elnox-external-lease", argv=["elnox"], metadata={"owner_kind": "process"})
    try:
        with path.open("x", encoding="utf-8") as handle:
            json.dump(record, handle)
    except FileExistsError:
        return False
    return True


def try_reserve(status, product, resource):
    if product == "hermes":
        # v0.23.6 supports a non-gateway process as the owner, e.g. a setup worker.
        return status.acquire_scoped_lock(SCOPE, resource, {"owner_kind": "process"})[0]
    return candidate_reserve(status, resource)


@contextmanager
def running_host(tmp, product):
    from gateway import host_rendezvous as host
    from gateway.runtime_ownership import ProfileOwnership

    with ExitStack() as stack:
        # This is the proposed split: only host roles move; external locks keep the
        # stock location. The unmodified Hermes participant retains both defaults.
        if product == "elnox":
            stack.enter_context(patch.object(host, "host_state_dir", return_value=tmp / product / "roles"))
        home = Path(os.environ["HERMES_HOME"])
        profiles = ProfileOwnership()
        stack.callback(profiles.close)
        profiles.reserve([home.parent.parent, home])
        profile_lock = home / "gateway.lock"
        files = [profile_lock]
        for role in (host.ROLE_GATEWAY, host.ROLE_SERVE, host.ROLE_DESKTOP_SERVE):
            assert host.claim_host_lock(role)[0] == host.HostLockOutcome.ACQUIRED
            stack.callback(host.release_host_lock, role)
            assert host.publish_record(role, profiles=["default", "research"], home=str(home),
                                       token=f"fixture-{product}-{role}")
            stack.callback(host.clear_record, role)
            assert host.read_record(role).home == str(home)
            files.extend([host.record_path(role), host.token_path(role)])
        saved = {p: p.read_bytes() for p in files}
        yield
        assert all(p.read_bytes() == data for p, data in saved.items())


def worker(mode, tmp, product, override):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from gateway import status
    from gateway.status_scoped_locks import release_scoped_lock

    same = status._get_scope_lock_path(SCOPE, RESOURCE)
    other = status._get_scope_lock_path(SCOPE, OTHER)
    assert same != other and same.is_relative_to(tmp) and other.is_relative_to(tmp)
    if mode == "holder":
        assert try_reserve(status, product, RESOURCE)
        saved = same.read_bytes()
        peer = "hermes" if product == "elnox" else "elnox"
        with running_host(tmp, product):
            run_worker(tmp, peer, "contender", override)
        assert same.read_bytes() == saved and not other.exists()
        release_scoped_lock(SCOPE, RESOURCE)
        assert not same.exists()
        run_worker(tmp, peer, "successor", override)
    elif mode == "contender":
        before = same.read_bytes()
        with running_host(tmp, product):
            assert not try_reserve(status, product, RESOURCE)
            assert try_reserve(status, product, OTHER)
        if product == "hermes":
            # This is the precise entry guard for the stock --replace handoff.
            assert status._validated_scoped_lock_gateway_owner(json.loads(before)) is None
        release_scoped_lock(SCOPE, RESOURCE)
        assert same.read_bytes() == before
        release_scoped_lock(SCOPE, OTHER)
    elif mode == "successor":
        assert try_reserve(status, product, RESOURCE)
        release_scoped_lock(SCOPE, RESOURCE)
        assert not same.exists()
    else:
        raise ValueError(mode)


def main():
    if not __debug__:
        raise SystemExit("Run without -O so ownership checks execute.")
    if len(sys.argv) > 1:
        mode, tmp, product, override = sys.argv[1:]
        worker(mode, Path(tmp), product, bool(int(override)))
        return
    with tempfile.TemporaryDirectory(prefix="elnox-external-lease-") as directory:
        tmp = Path(directory)
        for override in (False, True):
            for holder in ("hermes", "elnox"):
                run_worker(tmp, holder, "holder", override)
    print("4 two-process acquisition orders/locations passed, including simultaneous host roles, contention and handoff.")


if __name__ == "__main__":
    main()
