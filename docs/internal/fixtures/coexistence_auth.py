"""Offline architecture probe. Run with an interpreter containing the checkout's dependencies.

Each child gets a scratch OS home and a fresh environment. Only the HTTP client is
replaced in the Nous runtime path. The product-to-engine projection below is
review code, not an elnox launcher or an installed product.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.parse import parse_qs


REPO = Path(__file__).resolve().parents[3]
PRODUCTS = ("hermes", "elnox")


def state(product, generation, stamp, subject="fixture-user"):
    claims = {"sub": subject, "scope": "inference:invoke", "iat": stamp + generation,
              "exp": stamp + generation + 7200, "fixture": product}
    body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    return {"access_token": f"eyJhbGciOiJub25lIn0.{body}.fixture",
            "refresh_token": f"fixture-{product}-{generation}", "scope": "inference:invoke"}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest_tree(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


def product_root(area, product):
    return area / "account" / ("." + product)


def engine_env(area, product, profile, explicit_shared):
    root = product_root(area, product)
    home = root / "profiles" / profile if profile else root
    # Illustrate a validated descriptor overriding legacy inherited selectors.
    # The custom location is explicitly within this product fixture.
    env = {"HOME": str(root.parent), "PATH": os.defpath, "TMPDIR": str(area),
           "PYTHONDONTWRITEBYTECODE": "1", "HERMES_SKIP_PIP": "1",
           "HERMES_HOME": str(home), "HERMES_RUNTIME_DIR": str(root / "runtime")}
    if explicit_shared:
        env["HERMES_SHARED_AUTH_DIR"] = str(root / "custom-shared")
    return env


def child(area, product, profile, explicit, mode, generation, stamp):
    root = product_root(area, product)
    home = root / "profiles" / profile if profile else root
    # A guard also covers indirect dependency calls during pool reseeding.
    denied = []
    def guard(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.bind", "socket.sendto"}:
            denied.append(event)
            raise RuntimeError(f"offline fixture denied {event}")
        paths = ()
        if event == "open" and isinstance(args[0], (str, bytes)):
            candidate, _, flags = args
            writes = flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)
            sensitive = Path(os.fsdecode(candidate)).name in {".env", "auth.json", "nous_auth.json"}
            paths = (candidate,) if writes or sensitive else ()
        elif event in {"os.mkdir", "os.remove", "os.rmdir", "os.chmod", "os.unlink"}:
            paths = args[:1]
        elif event in {"os.rename", "os.link", "os.symlink"}:
            paths = args[:2]
        for raw in paths:
            if isinstance(raw, (str, bytes)):
                path = Path(os.fsdecode(raw)).resolve()
                if not path.is_relative_to(area):
                    denied.append(event)
                    raise RuntimeError(f"fixture denied {event} outside its scratch directory")
    # Some inherited helpers swallow errors. A denied call must still fail the worker.
    import atexit
    def check_guard():
        if denied:
            print(f"offline fixture guard denied {denied}", file=sys.stderr, flush=True)
            os._exit(1)
    atexit.register(check_guard)
    sys.addaudithook(guard)
    sys.path.insert(0, str(REPO))
    from unittest.mock import patch
    import httpx
    from hermes_cli import auth, auth_nous
    from hermes_constants import get_default_hermes_root, get_hermes_home, set_hermes_home_override

    assert get_default_hermes_root() == root and get_hermes_home() == home
    if mode == "child":
        from terminal_backends.local import gateway_child_env
        target = root / "profiles" / "research"
        target.mkdir(parents=True)
        (target / "config.yaml").write_text("{}\n", encoding="utf-8")
        foreign = product_root(area, next(p for p in PRODUCTS if p != product))
        stale = {**os.environ, "HERMES_SHARED_AUTH_DIR": str(foreign / "shared"),
                 "HERMES_RUNTIME_DIR": str(foreign / "runtime")}
        forwarded = gateway_child_env(target, base=stale)
        assert Path(forwarded["HERMES_HOME"]) == target
        assert Path(forwarded["HERMES_SHARED_AUTH_DIR"]) == foreign / "shared"
        assert Path(forwarded["HERMES_RUNTIME_DIR"]) == foreign / "runtime"
        # Project owner-selected values last, after the real child-env builder and
        # all profile secret overlays. This synthetic internal child validates them.
        forwarded.update(engine_env(area, product, "research", True))
        invoke(area, product, "research", True, "receiver", 0, stamp, env=forwarded)
        return
    if mode == "receiver":
        assert os.environ["HERMES_RUNTIME_DIR"] == str(root / "runtime")
        assert auth_nous._nous_shared_store_path() == root / "custom-shared/nous_auth.json"
        return
    if mode == "ambient":
        # Reproduce a plain home-only wrapper leaving a legacy shared override in scope.
        assert auth_nous._nous_shared_store_path() == area / "ambient" / "nous_auth.json"
        return
    if mode == "routed":
        peer = next(p for p in PRODUCTS if p != product)
        set_hermes_home_override(product_root(area, peer) / "profiles" / "research")
        assert auth._auth_file_path().is_relative_to(product_root(area, peer))
        assert auth._global_auth_file_path() == root / "auth.json"
        assert auth_nous._nous_shared_store_path().is_relative_to(root)
        return
    shared_dir = root / ("custom-shared" if explicit else "shared")
    assert auth_nous._nous_shared_store_path() == shared_dir / "nous_auth.json"
    old = state(product, generation, stamp)
    new = state(product, generation + 1, stamp)
    posts = []

    def exchange(request):
        assert request.method == "POST"
        assert request.url == "https://portal.nousresearch.com/api/oauth/token"
        assert parse_qs(request.content.decode()) == {
            "grant_type": ["refresh_token"], "client_id": ["hermes-cli"]}
        assert request.headers["x-nous-refresh-token"] == old["refresh_token"]
        posts.append(1)
        if mode == "retryable":
            return httpx.Response(503)
        # Let the other worker start resolving while the source/shared locks are held.
        if mode == "race":
            time.sleep(0.15)
        return httpx.Response(200, json={**new, "expires_in": 7200, "token_type": "Bearer"})

    def client(timeout, verify):
        return httpx.Client(transport=httpx.MockTransport(exchange), trust_env=False)

    with patch.object(auth_nous, "_nous_http_client", client):
        try:
            result = auth.resolve_nous_runtime_credentials(
                force_refresh=True, stale_access_token=old["access_token"])
        except auth.AuthError as exc:
            if mode == "retryable":
                assert exc.code == "temporarily_unavailable" and exc.retryable and len(posts) == 1
            elif mode == "missing":
                assert exc.code == "nous_auth_missing" and not posts
            else:
                raise
            return
    assert mode not in {"retryable", "missing"}
    assert result["api_key"] == new["access_token"] and result["auth_path"] == "invoke_jwt"
    source = Path(result["state_path"])
    assert source in {root / "auth.json", home / "auth.json"}
    print(json.dumps({"source": str(source.relative_to(root)), "posts": len(posts)}))


def invoke(area, product, profile, explicit, mode, generation, stamp, *, env=None):
    if env is None:
        env = engine_env(area, product, profile, explicit)
    if mode == "ambient":
        env["HERMES_SHARED_AUTH_DIR"] = str(area / "ambient")
    args = [sys.executable, "-I", "-B", __file__, "worker", str(area), product,
            profile, str(int(explicit)), mode, str(generation), str(stamp)]
    result = subprocess.run(args, env=env, cwd=area, text=True, stdout=subprocess.PIPE,
                            check=True, timeout=30)
    return json.loads(result.stdout) if result.stdout.strip() else None


def scenario(area, order, profile, owns, explicit, stamp):
    for product in order:
        root = product_root(area, product)
        local = root / "profiles" / profile if profile else root
        for directory in {local, root}:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "config.yaml").write_text("{}\n", encoding="utf-8")
        provider = {"marker": {"id": product}}
        write_json(root / "auth.json", {"active_provider": "marker", "providers": provider})
        if profile:
            write_json(local / "auth.json", {"active_provider": "marker", "providers": provider})
        source = local if owns else root
        store = read_json(source / "auth.json")
        store["providers"]["nous"] = state(product, 0, stamp)
        write_json(source / "auth.json", store)
        if owns and profile:
            store["providers"]["nous"] = state(product + "-root", 0, stamp, "other-subject")
            write_json(root / "auth.json", store)

    for product, peer in (order, order[::-1]):
        root, other = product_root(area, product), product_root(area, peer)
        foreign = digest_tree(other)
        home = root / "profiles" / profile if profile else root
        source = (home if owns else root) / "auth.json"
        shared = root / ("custom-shared" if explicit else "shared") / "nous_auth.json"
        # A retryable exchange must leave token stores byte-for-byte intact.
        prior = {p: p.read_bytes() for p in root.rglob("*.json")}
        invoke(area, product, profile, explicit, "retryable", 0, stamp)
        assert prior == {p: p.read_bytes() for p in root.rglob("*.json")}
        with ThreadPoolExecutor(max_workers=2) as workers:
            calls = [workers.submit(invoke, area, product, profile, explicit, "race", 0, stamp)
                     for _ in range(2)]
            replies = [call.result() for call in calls]
        assert sorted(r["posts"] for r in replies) == [0, 1]
        assert all(r["source"] == str(source.relative_to(root)) for r in replies)
        for path in set([root / "auth.json", home / "auth.json"]):
            store = read_json(path)
            assert store["active_provider"] == "marker"
            assert store["providers"]["marker"] == {"id": product}
            if path == source:
                assert store["providers"]["nous"]["refresh_token"] == f"fixture-{product}-1"
            elif owns:
                assert path.read_bytes() == prior[path]
            else:
                assert "nous" not in store["providers"]
        assert read_json(shared)["refresh_token"] == f"fixture-{product}-1"
        assert digest_tree(other) == foreign


def sibling_contention(area, stamp):
    product = "elnox"
    root = product_root(area, product)
    profiles = ["first", "second"]
    for profile in profiles:
        target = root / "profiles" / profile
        write_json(target / "auth.json", {"providers": {"nous": state(product, 0, stamp)}})
        (target / "config.yaml").write_text("{}\n", encoding="utf-8")
    with ThreadPoolExecutor(max_workers=2) as workers:
        calls = [workers.submit(invoke, area, product, profile, False, "race", 0, stamp)
                 for profile in profiles]
        replies = [call.result() for call in calls]
    assert sorted(r["posts"] for r in replies) == [0, 1]
    for reply, profile in zip(replies, profiles):
        source = root / "profiles" / profile / "auth.json"
        assert reply["source"] == str(source.relative_to(root))
        assert read_json(source)["providers"]["nous"]["refresh_token"] == f"fixture-{product}-1"


def reconciliation(area, stamp):
    product, peer = PRODUCTS
    root = product_root(area, product)
    other = product_root(area, peer)
    root.mkdir(parents=True)
    other.mkdir(parents=True)
    source, mirror = root / "auth.json", root / "shared/nous_auth.json"
    write_json(other / "auth.json", {"providers": {"nous": state(peer, 9, stamp)}})
    foreign = digest_tree(other)
    store = {"active_provider": "marker", "providers": {"nous": state(product, 0, stamp)}}
    write_json(source, store)
    write_json(mirror, state(product, 1, stamp))
    assert invoke(area, product, "", False, "adopt", 0, stamp)["posts"] == 0
    assert read_json(source)["providers"]["nous"]["refresh_token"] == f"fixture-{product}-1"
    # Local generation 1 outranks shared generation 0. A transient exchange
    # failure makes its preceding repair of the shared copy observable.
    write_json(mirror, state(product, 0, stamp))
    invoke(area, product, "", False, "retryable", 1, stamp)
    assert read_json(mirror)["refresh_token"] == f"fixture-{product}-1"
    # A newer unrelated identity keeps its primary slot when this account rotates.
    write_json(mirror, state("different", 7, stamp, "different-subject"))
    assert invoke(area, product, "", False, "rotate", 1, stamp)["posts"] == 1
    held = read_json(mirror)
    assert held["refresh_token"] == "fixture-different-7"
    assert held["renewal"]["refresh_token"] == f"fixture-{product}-2"
    assert digest_tree(other) == foreign
    # Neither a foreign credential nor a same-product shared record supplies a
    # missing runtime login. Device login/import is a separate entry point.
    write_json(source, {"providers": {}})
    invoke(area, product, "", False, "missing", 0, stamp)
    assert digest_tree(other) == foreign


def main():
    if sys.flags.optimize:
        raise SystemExit("run without -O so fixture assertions are enabled")
    if len(sys.argv) > 1:
        _, _, directory, product, profile, explicit, mode, generation, stamp = sys.argv
        child(Path(directory), product, profile, bool(int(explicit)), mode, int(generation), int(stamp))
        return
    stamp = int(time.time()) - 30
    with TemporaryDirectory(prefix="coexistence-auth-") as scratch:
        area = Path(scratch)
        for product in PRODUCTS:
            invoke(area, product, "", False, "child", 0, stamp)
            for mode in ("ambient", "routed"):
                invoke(area, product, "research", False, mode, 0, stamp)
        for index, order in enumerate((PRODUCTS, PRODUCTS[::-1])):
            for case, profile, owns, explicit in (
                ("default", "", True, False), ("own", "research", True, True),
                ("fallback", "research", False, False),
            ):
                scenario(area / f"{index}-{case}", order, profile, owns, explicit, stamp)
        sibling_contention(area / "siblings", stamp)
        reconciliation(area / "reconcile", stamp)
    print("PASS: both orders, default/profile/fallback, transient retry and concurrent refresh,")
    print("sibling contention, reconciliation, peer file digests, child env and inherited controls.")


if __name__ == "__main__":
    main()
