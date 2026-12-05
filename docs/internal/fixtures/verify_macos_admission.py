"""Exercise Darwin receipt admission and listener custody on a disposable native host."""

import argparse
from contextlib import ExitStack, chdir, closing
import ctypes
import errno
import json
import os
from pathlib import Path
import platform
import runpy
from secrets import token_bytes
import select
import socket
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).resolve()
SOURCE = SCRIPT.parents[3]
CONTROL = "control.sock"
LOOPBACK = "127.0.0.1"
LISTENER_CHALLENGE_SIZE = 32

# Darwin sys/un.h. CPython does not expose LOCAL_PEERPID.
SOL_LOCAL = 0
LOCAL_PEERPID = 2


def _run(bundle, *arguments, descriptors=()):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", bundle / "code/elnox_bootstrap.py", "desktop", *arguments],
        cwd=bundle, env={}, pass_fds=descriptors, capture_output=True, text=True, check=False, timeout=20,
    )


def _refused(bundle, expected, *arguments):
    result = _run(bundle, *arguments)
    if result.returncode != 1 or result.stdout or expected not in result.stderr:
        raise RuntimeError(f"macOS admission did not refuse {expected!r}: {result.stderr.strip()}")


def _is_peer(channel, pid):
    getpeereid = ctypes.CDLL(None, use_errno=True).getpeereid
    getpeereid.argtypes = (ctypes.c_int, ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint))
    getpeereid.restype = ctypes.c_int
    uid, gid = ctypes.c_uint(), ctypes.c_uint()
    if getpeereid(channel.fileno(), ctypes.byref(uid), ctypes.byref(gid)) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    reported = channel.getsockopt(SOL_LOCAL, LOCAL_PEERPID), uid.value, gid.value
    return reported == (pid, os.geteuid(), os.getegid())


def _serve_listener(listener, owner_fd, proof):
    while True:
        ready, _, _ = select.select((owner_fd, listener), (), (), 20)
        if owner_fd in ready:
            if os.read(owner_fd, 1):
                raise RuntimeError("macOS listener received unexpected owner data")
            return
        if listener not in ready:
            raise RuntimeError("macOS listener waited too long for owner withdrawal")
        connection, _ = listener.accept()
        with connection:
            connection.settimeout(5)
            connection.sendall(proof)


def _listener_worker(owner_pid, owner_fd, port):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as channel:
        channel.settimeout(10)
        channel.connect(CONTROL)
        if (channel.recv(1) != b"?" or os.getppid() != owner_pid or not _is_peer(channel, owner_pid)
                or os.getppid() != owner_pid):
            raise RuntimeError("macOS listener worker refused the supervisor")
        channel.sendall(b"+")
        offer, descriptors, flags, _ = socket.recv_fds(channel, 1, 1)
        if offer != b"L" or len(descriptors) != 1 or flags & socket.MSG_CTRUNC:
            for descriptor in descriptors:
                os.close(descriptor)
            raise RuntimeError("macOS listener worker refused the descriptor offer")
        with socket.socket(fileno=descriptors[0]) as listener:
            listener.set_inheritable(False)
            if (listener.family != socket.AF_INET or listener.type != socket.SOCK_STREAM
                    or listener.getsockname() != (LOOPBACK, port)):
                raise RuntimeError("macOS listener worker refused the offered socket")
            # Darwin does not expose SO_ACCEPTCONN through getsockopt. Prove custody
            # by serving this private challenge after the supervisor closes its copy.
            with channel.makefile("rb") as control:
                proof = control.read(LISTENER_CHALLENGE_SIZE)
            if len(proof) != LISTENER_CHALLENGE_SIZE:
                raise RuntimeError("macOS listener worker received an incomplete custody challenge")
            channel.sendall(b"+")
            channel.close()
            _serve_listener(listener, owner_fd, proof)


def _transfer_listener(control, listener, worker, other_peer):
    if not _is_peer(other_peer, os.getpid()) or _is_peer(other_peer, worker.pid):
        raise RuntimeError("macOS supervisor could not distinguish a different same-account peer")
    connection, _ = control.accept()
    with connection:
        connection.settimeout(10)
        if not _is_peer(connection, worker.pid) or worker.poll() is not None:
            raise RuntimeError("macOS supervisor refused a peer outside its live child")
        connection.sendall(b"?")
        if connection.recv(1) != b"+" or worker.poll() is not None:
            raise RuntimeError("macOS listener worker did not authenticate its supervisor")
        if socket.send_fds(connection, [b"L"], [listener.fileno()]) != 1:
            raise RuntimeError("macOS supervisor could not transfer the held socket")
        proof = token_bytes(LISTENER_CHALLENGE_SIZE)
        connection.sendall(proof)
        if connection.recv(1) != b"+":
            raise RuntimeError("macOS listener worker did not accept custody")
        return proof


def _exercise_listener(prefix, *, report=None):
    bootstrap = runpy.run_path(str(prefix / "code/elnox_bootstrap.py"))
    with (TemporaryDirectory(prefix="listener-", dir=prefix.parent) as directory,
          chdir(directory),
          ExitStack() as descriptors,
          socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as control,
          socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener):
        directory_fd = bootstrap["_open_probe_directory"](".", os.getuid())
        descriptors.callback(os.close, directory_fd)
        if stat.S_IMODE(os.fstat(directory_fd).st_mode) != 0o700:
            raise RuntimeError("macOS listener control directory must be private to its owner")
        # A relative address stays below Darwin's sockaddr_un limit even on a long runner path.
        control.bind(CONTROL)
        control.listen()
        control.settimeout(10)
        listener.bind((LOOPBACK, 0))
        listener.listen()
        address = listener.getsockname()
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as decoy:
            decoy.settimeout(5)
            decoy.connect(CONTROL)
            other_peer, _ = control.accept()
            with other_peer:
                _handoff_listener(control, listener, address, other_peer, report=report)


def _handoff_listener(control, listener, address, other_peer, *, report):
    read_fd, write_fd = os.pipe()
    with os.fdopen(read_fd, "rb") as lifetime, os.fdopen(write_fd, "wb") as owner:
        worker = subprocess.Popen(
            [sys.executable, "-I", "-S", "-B", SCRIPT, "--arch", platform.machine(),
             "--listener-worker", str(os.getpid()), str(read_fd), str(address[1])],
            env={}, pass_fds=(read_fd,), stdin=subprocess.DEVNULL,
        )
        lifetime.close()
        try:
            proof = _transfer_listener(control, listener, worker, other_peer)
            listener.close()
            _verify_live_listener(address, proof)
            if report is not None:
                report(worker.pid, address[1], proof)
        finally:
            owner.close()
            try:
                status = worker.wait(timeout=10)
            except subprocess.TimeoutExpired:
                worker.kill()
                worker.wait(timeout=10)
                raise
        if status:
            raise RuntimeError(f"macOS listener worker exited with status {status}")
    try:
        with socket.create_connection(address, timeout=5):
            raise RuntimeError("macOS listener remained available after owner withdrawal")
    except ConnectionRefusedError:
        pass


def _verify_live_listener(address, proof):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as contender:
        try:
            contender.bind(address)
        except OSError as error:
            if error.errno != errno.EADDRINUSE:
                raise
        else:
            raise RuntimeError("macOS allowed a second socket to bind the transferred listener")
    with socket.create_connection(address, timeout=5) as client, client.makefile("rb") as stream:
        if stream.read(LISTENER_CHALLENGE_SIZE + 1) != proof:
            raise RuntimeError("macOS worker did not serve the transferred listener")


def _listener_supervisor(prefix):
    def report(pid, port, proof):
        print(json.dumps({"pid": pid, "port": port, "proof": proof.hex()}), flush=True)
        if sys.stdin.buffer.read(1):
            raise RuntimeError("unexpected verifier command for the macOS listener")

    state = os.open(prefix / "desktop-state", os.O_DIRECTORY | os.O_RDONLY)
    try:
        lease = _run(prefix, "--lease-desktop-state", str(state), descriptors=(state,))
        if lease.returncode or json.loads(lease.stdout)["profile"] != "fenko":
            raise RuntimeError(f"macOS supervisor could not hold the enrolled Fenko lease: {lease.stderr}")
        _exercise_listener(prefix, report=report)
    finally:
        os.close(state)


def _verify_abrupt_listener(prefix):
    command = [sys.executable, "-I", "-S", "-B", SCRIPT, "--arch", platform.machine(), "--listener-supervisor", prefix]
    with subprocess.Popen(command, env={}, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as supervisor:
        try:
            ready, _, _ = select.select((supervisor.stdout,), (), (), 15)
            if not ready or supervisor.poll() is not None:
                raise RuntimeError("macOS supervisor did not transfer its listener")
            offer = json.loads(supervisor.stdout.readline(512))
            address = LOOPBACK, offer["port"]
            with closing(select.kqueue()) as watch:
                worker_exit = select.kevent(offer["pid"], filter=select.KQ_FILTER_PROC,
                                            flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                            fflags=select.KQ_NOTE_EXIT)
                watch.control([worker_exit], 0, 0)
                _verify_live_listener(address, bytes.fromhex(offer["proof"]))
                supervisor.kill()
                supervisor.wait(timeout=5)
                events = watch.control(None, 1, 10)
                if len(events) != 1 or events[0].ident != offer["pid"] or not events[0].fflags & select.KQ_NOTE_EXIT:
                    raise RuntimeError("macOS did not report the exact listener worker's exit after supervisor death")
            try:
                with socket.create_connection(address, timeout=5):
                    raise RuntimeError("macOS listener remained reachable after supervisor death")
            except ConnectionRefusedError:
                pass
        finally:
            if supervisor.poll() is None:
                supervisor.stdin.close()
                try:
                    supervisor.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    supervisor.kill()
                    supervisor.wait(timeout=5)


def verify(root):
    peer = root / "stock-hermes"
    peer.mkdir(mode=0o700)
    sentinel = peer / "settings"
    sentinel.write_bytes(b"independent macOS state")
    provision = runpy.run_path(str(Path(__file__).with_name("packaged_bootstrap.py")))["provision"]
    bundle = provision(root, foreign_roots=(str(peer),))
    first, repeat = _run(bundle), _run(bundle)
    if first.returncode or repeat.returncode or first.stdout != repeat.stdout:
        raise RuntimeError(f"macOS receipt admission did not repeat: {first.stderr} {repeat.stderr}")
    context = json.loads(first.stdout)
    if (context["identity"]["principal"] != f"uid:{os.getuid()}"
            or context["identity"]["product"] != "elnox" or Path(context["data_root"]) != bundle / ".elnox"
            or Path(context["desktop_user_data"]) != bundle / "desktop-state"):
        raise RuntimeError("macOS receipt selected an unexpected principal or installation")

    receipt = bundle / "code/.elnox-install.json"
    subprocess.run(["/bin/chmod", "+a", "everyone allow write", receipt], check=True, timeout=15)
    _refused(bundle, "extended ACL")
    _refused(bundle, "packaged launch probes require verified native platform tests", "--launch-probe")
    if list(peer.iterdir()) != [sentinel] or sentinel.read_bytes() != b"independent macOS state":
        raise RuntimeError("macOS admission modified its Hermes peer")
    if any((bundle / name).exists() for name in ("desktop-state", "runtime", "payload.started")):
        raise RuntimeError("read-only macOS admission created runtime state")


def verify_source_install(root):
    peer = root / "stock-hermes"
    sentinel = peer / "settings"
    original = sentinel.read_bytes()
    prefix = root / "installed"
    installer = [sys.executable, "-I", "-S", "-B", SOURCE / "scripts/install_elnox.py", "--prefix", prefix,
                 "--foreign-root", peer]

    def setup(*options):
        return subprocess.run([*installer, *options], cwd=root, env={}, check=True,
                              capture_output=True, text=True, timeout=35)

    setup()
    setup("--enroll-desktop-state")
    state = prefix / "desktop-state"
    saved = state / "retained"
    saved.write_bytes(b"macOS fixture preference")
    before = json.loads((prefix / "code/.elnox-install.json").read_bytes())
    data = prefix / ".elnox"
    marker = data / ".elnox-default-agents.json"
    initial_roster = marker.read_bytes()
    setup()
    setup("--enroll-desktop-state")
    after = json.loads((prefix / "code/.elnox-install.json").read_bytes())
    profiles = (data / "profiles").iterdir()
    expected = ["fenko", "scout", "echo", "null"]
    if (before != after or saved.read_bytes() != b"macOS fixture preference"
            or marker.read_bytes() != initial_roster or json.loads(initial_roster)["defaults"] != expected
            or {path.name for path in profiles} != set(expected)):
        raise RuntimeError("macOS source setup changed the roster, receipt or desktop state")

    first = os.open(state, os.O_DIRECTORY | os.O_RDONLY)
    contender = os.open(state, os.O_DIRECTORY | os.O_RDONLY)
    try:
        lease = _run(prefix, "--lease-desktop-state", str(first), descriptors=(first,))
        if lease.returncode or json.loads(lease.stdout)["profile"] != "fenko":
            raise RuntimeError(f"macOS lease did not bind Fenko: {lease.stderr}")
        rejected = _run(prefix, "--lease-desktop-state", str(contender), descriptors=(contender,))
        if rejected.returncode != 1 or "already leased" not in rejected.stderr:
            raise RuntimeError(f"macOS accepted a competing state lease: {rejected.stderr}")
        _exercise_listener(prefix)
    finally:
        os.close(first)
        os.close(contender)

    _verify_abrupt_listener(prefix)
    retry = os.open(state, os.O_DIRECTORY | os.O_RDONLY)
    try:
        reopened = _run(prefix, "--lease-desktop-state", str(retry), descriptors=(retry,))
        if reopened.returncode:
            raise RuntimeError(f"macOS lease could not be reacquired: {reopened.stderr}")
        subprocess.run(["/bin/chmod", "+a", "everyone allow write", saved], check=True, timeout=15)
        rejected = _run(prefix, "--lease-desktop-state", str(retry), descriptors=(retry,))
        if rejected.returncode != 1 or "extended ACL" not in rejected.stderr:
            raise RuntimeError(f"macOS lease accepted a foreign-writable desktop entry: {rejected.stderr}")
    finally:
        os.close(retry)

    if list(peer.iterdir()) != [sentinel] or sentinel.read_bytes() != original:
        raise RuntimeError("macOS source setup modified the Hermes peer")
    print("macOS source installation, protected roster, enrolled lease and ACL refusal passed")
    print("macOS exact peer identity, listener custody and withdrawal on owner pipe closure passed")
    print("macOS native worker exit, listener withdrawal and lease reacquisition after supervisor death passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arch", choices=("arm64", "x86_64"), required=True)
    parser.add_argument("--listener-worker", type=int, nargs=3, help=argparse.SUPPRESS)
    parser.add_argument("--listener-supervisor", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if sys.platform != "darwin" or not os.getuid() or os.getuid() != os.geteuid():
        parser.error("native unelevated macOS is required")
    if platform.machine() != args.arch or os.uname().machine != args.arch:
        parser.error(f"expected native {args.arch} macOS, got {platform.machine()}")
    if args.listener_worker is not None:
        _listener_worker(*args.listener_worker)
        return
    if args.listener_supervisor is not None:
        _listener_supervisor(args.listener_supervisor.resolve(strict=True))
        return
    with TemporaryDirectory(prefix="elnox-macos-receipt-") as scratch:
        root = Path(scratch).resolve(strict=True)
        verify(root)
        verify_source_install(root)
    print(f"macOS {args.arch} receipt admission checks passed")


if __name__ == "__main__":
    main()
