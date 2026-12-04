"""Named agent management in an admitted Linux installation.

This uses the Hermes profile directories and configuration files. Process and
service mutations belong to their own ownership boundary.
"""

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
from uuid import uuid4


PROFILE_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
FILES = {"config": "config.yaml", "soul": "SOUL.md"}
MAX_FILE = 1024 * 1024
DISABLED = ".elnox-disabled"
SERVICE_STATE = ("gateway.lock", "gateway.pid", "gateway.sock", "gateway.sock.path")


def initial_config():
    return {
        "model": {"provider": "auto", "default": ""},
        "platform_toolsets": {"cli": [], "acp": []},
        "agent": {"coding_context": "off", "disabled_toolsets": ["project", "x_search"]},
        "gateway": {"standalone": True},
    }


def _name(value):
    if not PROFILE_NAME.fullmatch(value):
        raise argparse.ArgumentTypeError("use a canonical profile name (lowercase letters, digits, _ or -)")
    return value


def _parser():
    parser = argparse.ArgumentParser(prog="elnox agent", description="Manage profiles in this elnox installation.")
    commands = parser.add_subparsers(dest="operation", required=True)
    commands.add_parser("list")
    for operation in ("create", "enable", "disable", "delete", "select"):
        commands.add_parser(operation).add_argument("name", type=_name)
    for operation in ("rename", "duplicate"):
        command = commands.add_parser(operation)
        command.add_argument("name", type=_name)
        command.add_argument("target", type=_name)
    for operation in ("read", "write"):
        command = commands.add_parser(operation)
        command.add_argument("name", type=_name)
        command.add_argument("file", choices=FILES)
        if operation == "write":
            command.add_argument("--if-sha256", required=True, help="Expected SHA-256 of current bytes, or absent")
    return parser


def _digest(data):
    return "absent" if data is None else hashlib.sha256(data).hexdigest()


class Agents:
    def __init__(self, context, api, root, profiles):
        self.context = context
        self.api = api
        self.uid = os.getuid()
        self.root = root
        self.profiles = profiles

    def _revalidate(self, profile=None, name=None):
        location = Path(self.context["data_root"])
        expected = tuple(dict(self.context["directory_ids"])["data_root"])
        root = self.api.open_directory(location, self.uid, expected)
        try:
            profiles_id = self.api.file_id(os.fstat(self.profiles))
            profiles = self.api.open_directory("profiles", self.uid, profiles_id, parent=root)
            try:
                if profile is not None:
                    check = self.api.open_directory(name, self.uid, self.api.file_id(os.fstat(profile)), parent=profiles)
                    os.close(check)
            finally:
                os.close(profiles)
        finally:
            os.close(root)

    def _read(self, fd, filename, limit=MAX_FILE, *, private=False):
        try:
            return self.api.read_record(fd, filename, self.uid, limit, private=private)
        except FileNotFoundError:
            return None

    def _write(self, fd, filename, content, *, current):
        temp = f".elnox-write-{uuid4().hex}"
        try:
            _write_new(fd, temp, content)
            if self._read(fd, filename) != current:
                raise ValueError(f"{filename} changed while it was being edited")
            if current is None:
                self.api.rename_exclusive(fd, temp, filename)
            else:
                os.replace(temp, filename, src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        finally:
            if self.api.entry_stat(fd, temp) is not None:
                os.unlink(temp, dir_fd=fd)

    @contextmanager
    def _profile(self, name, *, mutation=False, allow_default=False):
        if name == "default":
            if not allow_default or self.context.get("home_agent"):
                raise ValueError("the reserved default profile cannot be changed by this operation")
            yield self.root
            return
        fd = self.api.open_directory(name, self.uid, parent=self.profiles)
        try:
            if mutation:
                import fcntl

                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as exc:
                    raise ValueError(f"agent {name!r} has an active session. Close it and retry") from exc
                if any(self.api.entry_stat(fd, item) is not None for item in SERVICE_STATE):
                    raise ValueError(f"agent {name!r} has unverified gateway state. Inspect it before changing this profile")
                self._revalidate(fd, name)
            yield fd
        finally:
            os.close(fd)

    def _disabled(self, fd):
        return self._read(fd, DISABLED, 0, private=True) is not None

    def _active(self):
        return self._read(self.root, "active_profile", 256)

    def _clear_selection(self, name):
        if self.context.get("home_agent"):
            return
        current = self._active()
        if current is not None and current.decode("utf-8-sig").strip() == name:
            self._write(self.root, "active_profile", b"default\n", current=current)

    def list(self, _):
        home = self.context.get("home_agent")
        selected = self.api.current_profile()
        roster = {name: (display, role) for name, display, role in self.api.roster} if home else {}
        agents = [] if home else [{"name": "default", "enabled": True, "main": selected == "default", "reserved": True}]
        names = set(os.listdir(self.profiles))
        for name in [*(key for key in roster if key in names), *sorted(names - roster.keys())]:
            if name == "default" or not PROFILE_NAME.fullmatch(name):
                continue
            with self._profile(name) as fd:
                entry = {"name": name, "enabled": not self._disabled(fd), "main": (home or selected) == name,
                         "reserved": home == name}
                if name in roster:
                    entry["display_name"], entry["description"] = roster[name]
                agents.append(entry)
        print(json.dumps(agents))

    def _protect_home(self, name):
        if name == self.context.get("home_agent"):
            raise ValueError("Fenko is the permanent home agent")

    def _new(self, name, files):
        if name == "default" or self.api.entry_stat(self.profiles, name) is not None:
            raise ValueError(f"agent {name!r} already exists")
        temp = f".elnox-agent-{uuid4().hex}"
        os.mkdir(temp, 0o700, dir_fd=self.profiles)
        fd = self.api.open_directory(temp, self.uid, parent=self.profiles)
        try:
            for filename, data in files.items():
                _write_new(fd, filename, data)
            _write_new(fd, ".env", b"")
            os.fsync(fd)
            self._revalidate(fd, temp)
            self.api.rename_exclusive(self.profiles, temp, name)
            os.fsync(self.profiles)
        finally:
            entry = self.api.entry_stat(self.profiles, temp)
            if entry is not None and self.api.file_id(entry) == self.api.file_id(os.fstat(fd)):
                shutil.rmtree(temp, dir_fd=self.profiles)
            os.close(fd)

    def create(self, args):
        self._new(args.name, {"config.yaml": _config_bytes()})

    def duplicate(self, args):
        with self._profile(args.name, allow_default=True) as fd:
            files = {}
            for filename in FILES.values():
                data = self._read(fd, filename)
                if data is not None:
                    files[filename] = data
            files.setdefault("config.yaml", _config_bytes())
            self._new(args.target, files)

    def rename(self, args):
        self._protect_home(args.name)
        if args.target == "default" or self.api.entry_stat(self.profiles, args.target) is not None:
            raise ValueError(f"agent {args.target!r} already exists")
        with self._profile(args.name, mutation=True):
            self._clear_selection(args.name)
            self.api.rename_exclusive(self.profiles, args.name, args.target)
            os.fsync(self.profiles)

    def delete(self, args):
        self._protect_home(args.name)
        with self._profile(args.name, mutation=True):
            self._clear_selection(args.name)
            target = f".elnox-removed-{uuid4().hex}"
            self.api.rename_exclusive(self.profiles, args.name, target)
            os.fsync(self.profiles)
            print(json.dumps({"removed": args.name, "retained_directory": target}))

    def disable(self, args):
        self._protect_home(args.name)
        with self._profile(args.name, mutation=True) as fd:
            if not self._disabled(fd):
                _write_new(fd, DISABLED, b"")
                os.fsync(fd)

    def enable(self, args):
        with self._profile(args.name, mutation=True) as fd:
            if self._disabled(fd):
                os.unlink(DISABLED, dir_fd=fd)
                os.fsync(fd)

    def select(self, args):
        home = self.context.get("home_agent")
        if home:
            if args.name != home:
                raise ValueError("Fenko is the permanent home agent. Use --profile for a specialist launch")
            return
        with self._profile(args.name, allow_default=True) as fd:
            if args.name != "default" and self._disabled(fd):
                raise ValueError(f"agent {args.name!r} is disabled")
            self._revalidate()
            self._write(self.root, "active_profile", (args.name + "\n").encode(), current=self._active())

    def read(self, args):
        with self._profile(args.name, allow_default=True) as fd:
            data = self._read(fd, FILES[args.file])
            print(_digest(data), file=sys.stderr)
            if data is not None:
                sys.stdout.buffer.write(data)

    def write(self, args):
        filename = FILES[args.file]
        with self._profile(args.name, mutation=True) as fd:
            current = self._read(fd, filename)
            if _digest(current) != args.if_sha256:
                raise ValueError(f"{filename} changed. Read the agent file and retry with its current SHA-256")
            self._revalidate()
            self._write(fd, filename, args.content, current=current)


def _write_new(fd, filename, data):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(filename, flags, 0o600, dir_fd=fd), "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def _config_bytes():
    return (json.dumps(initial_config(), indent=2) + "\n").encode()


def run(argv, context, api):
    import fcntl

    args = _parser().parse_args(argv)
    if args.operation == "write":
        args.content = sys.stdin.buffer.read(MAX_FILE + 1)
        if len(args.content) > MAX_FILE or b"\0" in args.content:
            raise ValueError("supply a UTF-8 configuration or SOUL file of at most 1 MiB")
        args.content.decode("utf-8")
    identity = dict(context["directory_ids"]).get("data_root")
    if identity is None:
        raise ValueError("agent management requires an enrolled data root")
    uid = os.getuid()
    root = api.open_directory(context["data_root"], uid, tuple(identity))
    try:
        fcntl.flock(root, fcntl.LOCK_EX)
        context = api.admit()
        if tuple(dict(context["directory_ids"])["data_root"]) != tuple(identity):
            raise ValueError("the data root changed before agent management acquired its lock")
        profiles = api.open_directory("profiles", uid, parent=root)
        try:
            manager = Agents(context, api, root, profiles)
            manager._revalidate()
            getattr(manager, args.operation)(args)
        finally:
            os.close(profiles)
    finally:
        os.close(root)
    return 0
