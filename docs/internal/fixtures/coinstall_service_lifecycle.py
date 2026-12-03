"""Disposable service-ownership contract model. Run with python -B path/to/this/file.

Manager properties and receipts are independent JSON fixtures. No manager is contacted.
Names illustrate a registration scheme and do not allocate distribution identifiers.
"""
import hashlib
import itertools
import json
import tempfile
from dataclasses import asdict, dataclass, replace
from pathlib import Path


# "manager" is the registration store, "principal" is the user that the job runs as.
SURFACES = (
    ("systemd", "custom-xdg/user"),
    ("systemd", "etc/system"),
    ("launchd", "gui/501"),
    ("launchd", "user/501"),
    ("schtasks", "TaskScheduler"),
    ("startup", "Roaming/Startup"),
    ("scm", "Services"),
)


@dataclass(frozen=True)
class Binding:
    product: str
    install: str
    principal: str
    root: str
    profile: str
    action: str
    backend: str
    manager: str
    name: str


def binding(product, profile, backend, manager, install=None):
    instance = install or product
    windows = backend in {"schtasks", "startup", "scm"}
    principal = "S-1-5-21-1001" if windows else "501"
    base = "C:/fixture" if windows else "/fixture"
    root = f"{base}/data/{instance}"
    home = root if profile == "default" else f"{root}/profiles/{profile}"
    launcher = f"{base}/apps/{instance}/bin/{product}"
    # Keep the stock default and research profile names in the two-install model.
    stems = {"systemd": f"{product}-gateway", "launchd": f"ai.{product}.gateway",
             "schtasks": f"{product.title()}_Gateway", "startup": f"{product.title()}_Gateway",
             "scm": f"{product.title()}Gateway"}
    suffix = profile if product == "hermes" and profile != "default" else ""
    if product == "elnox":
        key = json.dumps([product, instance, principal, root, profile], separators=(",", ":"))
        suffix = hashlib.sha256(key.encode()).hexdigest()[:24]
    separator = "_" if windows else "-"
    name = stems[backend] + (separator + suffix if suffix else "")
    return Binding(product, instance, principal, root, home, launcher, backend, manager, name)


def encode(record):
    return json.dumps(record, sort_keys=True).encode()


def files(tmp, owner):
    suffix = {"systemd": ".service", "launchd": ".plist", "startup": ".vbs"}.get(owner.backend, "")
    parent = tmp / owner.backend / owner.manager
    return (tmp / "receipts" / owner.install / owner.backend / owner.manager / owner.name,
            parent / "definitions" / (owner.name + suffix),
            parent / "effective" / owner.name)


def register(tmp, owner):
    paths = files(tmp, owner)
    if any(path.exists() for path in paths):
        return False
    observed = {"binding": asdict(owner), "running": False, "generation": 1}
    for path, data in zip(paths, (asdict(owner), asdict(owner), observed), strict=True):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encode(data))
    return True


def act(tmp, owner, verb):
    receipt, definition, effective = files(tmp, owner)
    try:
        evidence = [json.loads(p.read_bytes()) for p in (receipt, definition, effective)]
        observed = evidence[2]
        matches = all(record == asdict(owner) for record in (*evidence[:2], observed["binding"]))
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if not matches:
        return False
    if verb == "remove":
        for path in (effective, definition, receipt):
            path.unlink()
    elif verb in {"start", "stop", "upgrade", "resume"}:
        if verb == "upgrade":
            observed["generation"] += 1
        observed["running"] = verb != "stop"
        effective.write_bytes(encode(observed))
    else:
        raise ValueError(verb)
    return True


def snapshot(tmp):
    return {p.relative_to(tmp): p.read_bytes() for p in tmp.rglob("*") if p.is_file()}


def run_order(tmp, backend, manager, order, first_removed):
    groups = {product: [binding(product, p, backend, manager) for p in ("default", "research")]
              for product in order}
    for product in order:
        for owner in groups[product]:
            assert register(tmp, owner) and act(tmp, owner, "start")
    survivor = next(product for product in order if product != first_removed)
    survivor_files = [p for owner in groups[survivor] for p in files(tmp, owner)]
    saved = {p: p.read_bytes() for p in survivor_files}
    for owner in groups[first_removed]:
        for verb in ("stop", "start", "upgrade", "stop", "resume", "remove"):
            assert act(tmp, owner, verb)
            assert all(p.read_bytes() == prior for p, prior in saved.items())
        assert all(not p.exists() for p in files(tmp, owner))
    for owner in groups[survivor]:
        assert json.loads(files(tmp, owner)[2].read_bytes())["running"]
        for verb in ("stop", "start", "upgrade", "remove"):
            assert act(tmp, owner, verb)
    assert not snapshot(tmp)


def rejected(tmp, owner):
    before = snapshot(tmp)
    assert not register(tmp, owner)
    for verb in ("start", "stop", "upgrade", "resume", "remove"):
        assert not act(tmp, owner, verb)
    assert snapshot(tmp) == before


def run_conflicts(tmp, backend, manager):
    owner = binding("elnox", "research", backend, manager)
    peer = binding("elnox", "research", backend, manager, install="elnox-other-root")
    assert set(files(tmp, owner)).isdisjoint(files(tmp, peer))
    assert register(tmp, owner)
    receipt, definition, effective = files(tmp, owner)
    # Origin of the request, on-disk launch definition and current manager target
    # must still agree after discovery, including when resuming an interrupted update.
    for target in (receipt, definition, effective):
        original = target.read_bytes()
        target.unlink()
        rejected(tmp, owner)
        target.write_bytes(b"legacy unpinned definition")
        rejected(tmp, owner)
        for field in asdict(owner):
            wrong = asdict(replace(owner, **{field: "different"}))
            data = {"binding": wrong, "running": True, "generation": 1} if target == effective else wrong
            target.write_bytes(encode(data))
            rejected(tmp, owner)
        target.write_bytes(original)
    assert act(tmp, owner, "remove")


def main():
    if not __debug__:
        raise SystemExit("Run without -O so ownership checks execute.")
    count = 0
    with tempfile.TemporaryDirectory(prefix="elnox-services-") as temp:
        tmp = Path(temp)
        for backend, manager in SURFACES:
            for order in itertools.permutations(("hermes", "elnox")):
                for first_removed in order:
                    run_order(tmp, backend, manager, order, first_removed)
                    count += 1
            run_conflicts(tmp, backend, manager)
    print(f"{count} install/removal orders passed across {len(SURFACES)} synthetic manager scopes.")
    print("Receipt, definition and manager mismatch, missing and legacy refusal passed in every scope.")


if __name__ == "__main__":
    main()
