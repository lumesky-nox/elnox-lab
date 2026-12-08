"""Measure an unmodified stock Hermes peer during the existing native elnox epochs."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import hashlib
import json
import logging
from pathlib import Path
import runpy
import sqlite3
from urllib.parse import urlsplit


STOCK = runpy.run_path(str(Path(__file__).with_name("windows_stock_hermes.py")))
FIRST = "Hermes started before elnox"
OVERLAP = "Hermes stream beside Fenko"
CRASH = "Hermes interrupted stream"
REVERSE = "elnox started before Hermes"
SURVIVOR = "Hermes after elnox process death"


def _store_ids(home):
    result = {}
    for suffix in ("", "-wal", "-shm"):
        path = home / ("state.db" + suffix)
        info = path.stat()
        if info.st_ino == 0 or info.st_nlink != 1 or path.resolve(strict=True) != path:
            raise RuntimeError(f"unexpected native identity for {path}")
        result[path.name] = [info.st_dev, info.st_ino]
    if len({tuple(pair) for pair in result.values()}) != len(result):
        raise RuntimeError(f"DB, WAL and SHM identities are aliased under {home}")
    return result


def _file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _preserved_files(home):
    return {str(path): _file_digest(path) for path in (home / "config.yaml", home / "SOUL.md")}


def _stock_home_digest(home):
    return {str(path.relative_to(home)): _file_digest(path) for path in home.rglob("*") if path.is_file()}


def _user_text(content):
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content if part.get("type") == "text")


def _exact_stock_turn(result, prompt, provider):
    digest = STOCK["assert_turn"](result, prompt)
    wire = [request for request in provider.requests
            if request.get("model") == "hermes-peer-model" and any(
                row["role"] == "user" and _user_text(row["content"]) == prompt for row in request["messages"])]
    if len(wire) != 1 or not wire[0]["stream"]:
        raise RuntimeError(f"expected one standalone stock provider stream for {prompt!r}")
    print(f"Stock Hermes settled {prompt!r}, transcript={digest}, admission={result['admission']}.", flush=True)
    return result


class Coexistence:
    def __init__(self, stock, prefix, pool, listener_owners, require_exclusive, reject_peer):
        self.stock = stock
        self.home = prefix / "elnox/profiles/fenko"
        self.receipt = prefix / "code/.elnox-install.json"
        self.pool = pool
        self.listener_owners = listener_owners
        self.require_exclusive = require_exclusive
        self.reject_peer = reject_peer
        self.failure = None
        self.pending = None
        self.lock = None
        self.evidence = set()
        self.stock_files = _preserved_files(stock.home)
        self.elnox_files = _preserved_files(self.home)
        self.elnox_receipt = _file_digest(self.receipt)
        self.stock_ids = self.fenko_ids = None

    def capture(self, label, operation, *args):
        if self.failure is not None:
            return
        try:
            operation(*args)
        except Exception as exc:
            self.failure = exc
            self._release_lock()
            self.stock.provider.release.set()
            logging.exception("Native Windows live coexistence failed during %s", label)

    def before_epoch(self, attempt):
        if attempt == 1:
            inventory = self.stock.query("inventory")
            print("Stock Hermes ABI inventory " + json.dumps(inventory, sort_keys=True), flush=True)
            self.stock.start()
            self.first_identity = self.stock.ready()
            self.seed = self._stock_turn(FIRST)
            self.reject_peer(self.stock.home)
            self._hold(OVERLAP)
        elif attempt == 2:
            self._hold(CRASH)

    def observe(self, attempt, owner, supervisor, worker, port):
        if attempt == 4:
            self.reverse_elnox_port = port
            if _stock_home_digest(self.stock.home) != self.stopped_stock_files:
                raise RuntimeError("running elnox changed the stopped stock Hermes profile bytes")
            self.stock.start()
            restarted = self.stock.ready()
            if (restarted["instance_id"] == self.first_identity["instance_id"] or
                    self.stock.turn(previous=self.overlap) != self.overlap):
                raise RuntimeError("stock restart changed the committed transcript or terminal receipt")
            self.pending = self.pool.submit(self.stock.turn, REVERSE)
        if self.stock.process is not None:
            self._assert_overlap(attempt, owner, supervisor, worker, port)
        if attempt == 1:
            self.lock = sqlite3.connect(self.stock.home / "state.db", timeout=1)
            self.lock.execute("BEGIN IMMEDIATE")
        elif attempt == 2:
            previous = self.stock.identity
            self.stock.stop(crash=True)
            if self.listener_owners(urlsplit(previous["api_origin"]).port):
                raise RuntimeError("stock listener survived the native process tree termination")
            self.stock.provider.release.set()
            # A client can report either a disconnect or an unknown interrupted settlement.
            # A completed crash turn would mean the held response escaped the fixture.
            try:
                result = self.pending.result(timeout=8)
            except RuntimeError:
                result = None
            if result is not None and result["receipt"]["outcome"] == "completed":
                raise RuntimeError("stock crash turn committed after the provider was held open")
            self.pending = None
            self.stopped_stock_files = _stock_home_digest(self.stock.home)
        elif attempt == 8:
            self.stock_at_final_epoch = self.stock.identity["instance_id"]

    def after_viewer(self, attempt):
        if attempt == 1:
            self._release_lock()
            self.stock.provider.release.set()
            self.overlap = _exact_stock_turn(self.pending.result(timeout=10), OVERLAP, self.stock.provider)
            self.pending = None
            self.evidence.update(("Hermes-first", "concurrent streams", "existing stock SQLite writer lock"))
        elif attempt == 2:
            self.evidence.add("elnox survived stock mid-stream process death")
        elif attempt == 4:
            reverse = _exact_stock_turn(self.pending.result(timeout=12), REVERSE, self.stock.provider)
            self.pending = None
            previous = self.stock.identity
            self.stock.stop()
            if self.listener_owners(urlsplit(previous["api_origin"]).port):
                raise RuntimeError("stock orderly shutdown left its listener bound")
            self.stock.start()
            restarted = self.stock.ready()
            if restarted["instance_id"] == previous["instance_id"] or self.stock.turn(previous=reverse) != reverse:
                raise RuntimeError("repeated elnox-first startup changed the stock instance or retained receipt")
            if not self.listener_owners(self.reverse_elnox_port):
                raise RuntimeError("stock orderly restart withdrew the live elnox listener")
            self.evidence.update(("elnox-first and repeated reverse startup", "stock exact restart receipt and transcript"))

    def after_epoch(self, attempt):
        if attempt == 6:
            self._stock_turn(SURVIVOR)
            if self.stock.turn(previous=self.overlap) != self.overlap:
                raise RuntimeError("elnox owner failure changed the independent stock receipt or transcript")
            self.evidence.add("stock survived elnox mid-stream process death")
        elif attempt == 7:
            # The pre-existing epoch checks restore the elnox transcript and interrupted claim.
            self.evidence.add("elnox restored transcript and fenced its interrupted receipt")
        elif attempt == 8:
            if self.stock.query("identify")["instance_id"] != self.stock_at_final_epoch:
                raise RuntimeError("elnox shutdown withdrew or replaced the stock authority")
            self._assert_preserved()
            self.stock.stop()
            self.evidence.add("repeat startup and independent shutdown")

    def finish(self):
        self._release_lock()
        if self.failure:
            raise RuntimeError(f"native Windows live coexistence failed: {self.failure}") from self.failure
        if len(self.evidence) != 9:
            raise RuntimeError(f"incomplete native coexistence scenarios: {sorted(self.evidence)}")
        print("Native Windows live coexistence passed: " + "; ".join(sorted(self.evidence)), flush=True)

    def _stock_turn(self, prompt):
        return _exact_stock_turn(self.stock.turn(prompt), prompt, self.stock.provider)

    def _hold(self, prompt):
        self.stock.provider.hold()
        self.pending = self.pool.submit(self.stock.turn, prompt)
        if not self.stock.provider.active.wait(timeout=12):
            if self.pending.done():
                self.pending.result()
            raise RuntimeError(f"stock provider never opened the stream for {prompt!r}")

    def _release_lock(self):
        if self.lock is not None:
            self.lock.close()
            self.lock = None

    def _assert_preserved(self):
        if (_preserved_files(self.stock.home) != self.stock_files or _file_digest(self.receipt) != self.elnox_receipt
                or _preserved_files(self.home) != self.elnox_files):
            raise RuntimeError("a coexistence action modified a foreign configuration or receipt")

    def _assert_overlap(self, attempt, owner, supervisor, worker, port):
        identity = self.stock.identity
        stock_port = urlsplit(identity["api_origin"]).port
        if (stock_port == port or identity["pid"] in {owner, supervisor, worker}
                or self.listener_owners(stock_port) != {identity["pid"]}
                or not self.listener_owners(port) or not self.listener_owners(port) <= {supervisor, worker}):
            raise RuntimeError("running Windows gateways did not own independent listeners")
        for listener in (stock_port, port):
            self.require_exclusive(listener)
        stock, fenko = _store_ids(self.stock.home), _store_ids(self.home)
        if set(map(tuple, stock.values())) & set(map(tuple, fenko.values())):
            raise RuntimeError("the two running Fenko profiles alias native SQLite resources")
        if self.stock_ids is not None and stock["state.db"] != self.stock_ids["state.db"]:
            raise RuntimeError("stock restart replaced the retained database")
        if self.fenko_ids is not None and fenko["state.db"] != self.fenko_ids["state.db"]:
            raise RuntimeError("elnox restart replaced its retained database")
        self.stock_ids, self.fenko_ids = stock, fenko
        self._assert_preserved()
        print(f"Native overlap epoch {attempt}: stock pid={identity['pid']} port={stock_port} db={stock} "
              f"elnox owner={owner} supervisor={supervisor} worker={worker} port={port} db={fenko}", flush=True)


@contextmanager
def coexistence(prepared, prefix, listener_owners, require_exclusive, reject_peer):
    with (STOCK["stock_fixture"](prepared, prefix.parent / "Stock Hermes live peer") as stock,
          ThreadPoolExecutor(max_workers=1) as pool):
        fixture = Coexistence(stock, prefix, pool, listener_owners, require_exclusive, reject_peer)
        try:
            yield fixture
        finally:
            fixture._release_lock()
            stock.provider.release.set()
