"""The admitted constructor consumes frozen configuration and cannot start a service."""

import os
from pathlib import Path
import subprocess
import sys
import sysconfig


_REPO = Path(__file__).resolve().parents[2]
_CHILD = """
import sys
from pathlib import Path

sys.path[:0] = sys.argv[1:]
from agent.safe_worker_policy import _bind_gateway_profile_startup

def refuse_ambient(event, args):
    if event in {'sqlite3.connect', 'subprocess.Popen', 'socket.connect', 'socket.bind', 'socket.getaddrinfo'}:
        raise AssertionError(event)
    if event == 'open' and isinstance(args[0], (str, bytes)):
        from os import fsdecode
        if Path(fsdecode(args[0])).name in {'.env', '.op.env', 'config.yaml', 'gateway.json'}:
            raise AssertionError('ambient gateway configuration')

sys.addaudithook(refuse_ambient)
_bind_gateway_profile_startup('fenko', {'display': {'show_reasoning': True}})
from gateway.run import GatewayRunner
from gateway.config import GatewayConfig
from gateway.run_runtime import initialize_gateway_runtime

for config in (None, GatewayConfig(multiplex_profiles=True)):
    try:
        GatewayRunner(config)
    except ValueError:
        pass
    else:
        raise AssertionError('unscoped gateway configuration accepted')

runner = GatewayRunner(GatewayConfig(multiplex_profiles=False))
assert runner._primary_profile_name == 'fenko'
assert runner._show_reasoning is True
assert runner.persistence is None and runner.session_store is None
assert 'hermes_bootstrap' not in sys.modules
for operation in (runner.start(), initialize_gateway_runtime(runner)):
    try:
        operation.send(None)
    except RuntimeError as exc:
        assert str(exc).startswith('admitted')
    else:
        raise AssertionError('incomplete runtime started')
"""


def test_admitted_runner_construction_is_in_memory_and_reads_the_snapshot(tmp_path):
    env = {**os.environ, "HERMES_HOME": str(tmp_path), "HERMES_RUNTIME_DIR": str(tmp_path),
           "HERMES_SHARED_AUTH_DIR": str(tmp_path)}
    result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", _CHILD, _REPO, sysconfig.get_path("purelib")], cwd=tmp_path,
                            env=env, capture_output=True, text=True, timeout=60, check=False)
    assert result.returncode == 0, result.stderr
