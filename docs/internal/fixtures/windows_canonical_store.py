"""Exercise canonical Fenko persistence in the trusted native fixture."""

import argparse
from contextlib import ExitStack, contextmanager, redirect_stdout
from dataclasses import asdict
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import runpy
import sys
from uuid import uuid4


CONVERSATION = (("user", "Fenko Windows storage fixture"), ("assistant", "Retained canonical reply"))
_RECOVERY_PRINCIPAL = "elnox-epoch-recovery-fixture"
_RECOVERY_STARTED = "started-before-owner-loss"
_RECOVERY_FOLLOWER = "queued-before-owner-loss"
_RECOVERY_ROUTE = "agent:main:local:elnox-epoch-recovery-fixture"
_RECOVERY_MARKER = {"session_key": _RECOVERY_ROUTE, "active_turn_token": "interrupted-turn",
                    "active_turn_started_at": "2026-01-01T00:00:00+00:00"}
_LOCAL_PRINCIPAL = "elnox-local-recovery-fixture"
_LOCAL_REQUEST = "before-owner-loss"


def _write(windows, database, session_id):
    from persistence_assembly import open_persistence, profile_scope

    with open_persistence(profile_scope(home=database.parent), eager=True) as store:
        sidecars = tuple(database.with_name(database.name + suffix) for suffix in ("-wal", "-shm"))
        with ExitStack() as pins:
            for path in sidecars:
                pins.enter_context(windows.checked(path, directory=False, share_write=True))
                try:
                    path.rename(path.with_suffix(".displaced"))
                except PermissionError:
                    continue
                raise RuntimeError(f"live {path.name} could be replaced during canonical persistence")
            _write_transcript(store, session_id)
    return {"session_id": session_id, "rows": len(CONVERSATION), "pinned_sidecars": [path.name for path in sidecars]}


def _write_transcript(store, session_id):
    from persistence.conversation.messages import NewMessage
    from persistence.conversation.sessions import NewSession

    store.sessions.create(NewSession(session_id, "local", profile_name="fenko"))
    batch = store.messages.append_batch(session_id, (
        NewMessage(*CONVERSATION[0]), NewMessage(*CONVERSATION[1], finish_reason="stop"),
    ))
    if batch.inserted != len(CONVERSATION):
        raise RuntimeError("canonical writer did not commit both transcript rows")
    store.sessions.end(session_id, "desktop_close")


def _restore(database, session_id):
    from persistence_assembly import open_persistence_reader

    with open_persistence_reader(database, check_drift=True) as reader:
        session = reader.sessions.get(session_id)
        if session is None or (session.session_id, session.profile_name, session.end_reason) != (
                session_id, "fenko", "desktop_close"):
            raise RuntimeError("canonical reader restored an unexpected Fenko session")
        transcript = reader.messages.read_resume_conversations(session_id)
        for rows in (transcript.model, transcript.display):
            if tuple((row.role, row.content) for row in rows) != CONVERSATION:
                raise RuntimeError("canonical resume changed the ordered transcript")
    return {"session_id": session_id, "profile": "fenko", "rows": len(CONVERSATION)}


@contextmanager
def _profile_ownership(windows, home):
    from gateway.runtime_ownership import process_ownership
    from hermes_dir_acl import process_is_elevated

    if process_is_elevated():
        raise RuntimeError("Windows canonical storage requires the standard-user fixture")
    lock_path = home / "gateway.lock"
    # The retained-store lease already pins the parent. Exclusive creation cannot open
    # an existing leaf; the native check pins its final path, type and owner before reserve writes.
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    with windows.checked(lock_path, directory=False, share_write=True):
        process_ownership.reserve([home])
        try:
            if not process_ownership.owns(home):
                raise RuntimeError("Windows canonical profile reservation was not acquired")
            yield
        finally:
            process_ownership.release(home)


def _seed_recovery(store, session_id, epoch, recovered, routing_scope):
    from persistence.conversation.sessions import NewSession

    if recovered != 0 or store.sessions.get(session_id) is not None:
        raise RuntimeError("Windows recovery seed requires a fresh fixture session and no recovered admissions")
    store.sessions.create(NewSession(session_id, "local", profile_name="fenko"))
    admissions = store.admissions
    started, created = admissions.admit(epoch=epoch, principal_id=_RECOVERY_PRINCIPAL, session_id=session_id,
                                         request_id=_RECOVERY_STARTED, payload={"text": _RECOVERY_STARTED})
    claimed = admissions.claim(epoch=epoch, session_id=session_id)
    if not created or not claimed or (claimed.admission_id, claimed.status, claimed.owner_epoch) != (
            started.admission_id, "started", epoch):
        raise RuntimeError("Windows recovery seed did not start its canonical admission")
    follower, created = admissions.admit(epoch=epoch, principal_id=_RECOVERY_PRINCIPAL, session_id=session_id,
                                          request_id=_RECOVERY_FOLLOWER, payload={"text": _RECOVERY_FOLLOWER})
    if not created or follower.status != "queued":
        raise RuntimeError("Windows recovery seed did not queue its canonical follower")
    route = dict(_RECOVERY_MARKER, session_id=session_id)
    store.routing.upsert_routing_entry(_RECOVERY_ROUTE, json.dumps(route), routing_scope=routing_scope)


def seed_local_receipt(store, epoch, home, *, request_id=_LOCAL_REQUEST, valid=True, subject=_LOCAL_PRINCIPAL):
    from gateway.session import SessionEntry, build_session_key
    from gateway.session_local_recovery import standalone_local_source
    from gateway.session_policy import LocalSessionPolicy
    from persistence import SessionId
    from persistence.authority.bindings import NewSessionBinding, local_session_id
    from persistence.conversation.sessions import NewSession

    sid = local_session_id(str(home), subject, request_id)
    source = standalone_local_source(sid, subject)
    route = build_session_key(source)
    now = datetime(2026, 1, 1, tzinfo=UTC)
    entry = SessionEntry(route, sid, now, now, origin=source, platform=source.platform)
    terminal = json.dumps({"TERMINAL_CWD": str(home)})
    policy = LocalSessionPolicy("gui", "desktop", str(home), None, (), "{}", "{}", terminal)
    fields = asdict(policy)
    if not valid:
        fields["cwd"] = "relative"
    store.bindings.reserve(epoch=epoch, owner=None, binding=NewSessionBinding(
        str(home), subject, request_id, sid, route, entry.to_dict(), fields, "desktop"))
    # Model an older writer that opened the next compression segment without advancing its receipt.
    child = SessionId(f"{sid}-child")
    store.sessions.create(NewSession(child, "local", parent_session_id=sid, profile_name="fenko",
                                     session_key=route, chat_id=sid, user_id=subject))
    store.sessions.end(sid, "compression")
    return sid, child


@contextmanager
def _require_recovery_refusal(reason):
    from persistence.core.errors import AuthorityRefusal

    try:
        yield
    except AuthorityRefusal as exc:
        if exc.reason != reason:
            raise
    else:
        raise RuntimeError(f"Windows recovery write did not refuse with {reason}")


def _verify_recovery(store, session_id, epoch, recovered, routing_scope, verdict):
    session = store.sessions.get(session_id)
    admissions = store.admissions
    rows = admissions.list(session_id=session_id, pending_only=False)
    if recovered != 1 or session is None or session.message_count != 0 or len(rows) != 2:
        raise RuntimeError("Windows recovery did not preserve exactly one interrupted claim and its follower")
    head, follower = rows
    prior_epoch = epoch - 1
    if (head.principal_id, head.request_id, head.status, head.owner_epoch, head.generation, head.outcome) != (
            _RECOVERY_PRINCIPAL, _RECOVERY_STARTED, "unknown", prior_epoch, 1, None):
        raise RuntimeError("Windows recovery did not fence the prior owner's claim as unknown")
    if (follower.principal_id, follower.request_id, follower.status, follower.generation, follower.outcome) != (
            _RECOVERY_PRINCIPAL, _RECOVERY_FOLLOWER, "queued", None, None):
        raise RuntimeError("Windows recovery did not preserve its queued follower")

    with _require_recovery_refusal("stale_epoch"):
        admissions.resolve_unknown(epoch=prior_epoch, admission_id=head.admission_id, generation=head.generation)
    with _require_recovery_refusal("stale_epoch"):
        admissions.cancel(epoch=prior_epoch, admission_id=follower.admission_id)
    with _require_recovery_refusal("unknown_execution"):
        admissions.claim(epoch=epoch, session_id=session_id)
    if (admissions.list(session_id=session_id, pending_only=False) != rows or store.sessions.get(session_id) != session
            or store.runtime.current_epoch() != epoch):
        raise RuntimeError("Windows recovery changed durable state after refusing a fenced write")
    marker = json.loads(store.routing.load_routing_entries(routing_scope=routing_scope)[_RECOVERY_ROUTE])
    if verdict["interrupted_markers"] != 1 or marker != dict(
            _RECOVERY_MARKER, session_id=session_id, active_turn_token=None, active_turn_started_at=None):
        raise RuntimeError("Windows recovery did not clear only the canonical interrupted routing marker")


def _authority(windows, database, installation, generation, offer_output, recovery=None):
    from elnox_windows_epoch import EpochOffer
    from elnox_windows_session_owner import SessionOwner, recover_storage
    from persistence import SessionId
    from persistence.conversation.sessions import NewSession
    from persistence_assembly import open_persistence, profile_scope, store_location

    home = database.parent
    scope = profile_scope(home=home)
    if scope.name != EpochOffer.profile or scope.profile_dir != home or store_location(scope) != database:
        raise RuntimeError("Windows canonical storage scope differs from the enrolled Fenko profile")
    if database.with_name(database.name + "-journal").exists():
        raise RuntimeError("Windows canonical authority requires the enrolled WAL store")
    wal, shm = (database.with_name(database.name + suffix) for suffix in ("-wal", "-shm"))
    instance = uuid4().hex
    with (_profile_ownership(windows, home), open_persistence(scope, eager=True) as store,
          windows.checked(wal, directory=False, share_write=True),
          windows.checked(shm, directory=False, share_write=True)):
        epoch = store.runtime.begin_epoch(instance_id=instance)
        recovered = store.admissions.recover(epoch=epoch)
        routing_scope = str(home / "sessions")
        verdict = recover_storage(store, epoch, routing_scope=routing_scope)
        transcript = SessionId(f"elnox-runtime-transcript-{installation}")
        if store.sessions.get(transcript) is None:
            _write_transcript(store, transcript)
            store.sessions.create(NewSession(SessionId(f"elnox-runtime-foreign-{installation}"), "local",
                                             profile_name="scout"))
        recovery_session = SessionId(f"elnox-epoch-recovery-{installation}")
        if recovery == "seed":
            _seed_recovery(store, recovery_session, epoch, recovered, routing_scope)
            seed_local_receipt(store, epoch, home)
        elif recovery == "verify":
            _verify_recovery(store, recovery_session, epoch, recovered, routing_scope, verdict)
            from persistence.authority.bindings import local_session_id

            sid = local_session_id(str(home), _LOCAL_PRINCIPAL, _LOCAL_REQUEST)
            if (verdict["local_receipts_recovered"], verdict["local_compressions_adopted"],
                    store.bindings.receipt(sid).current_target) != (1, 1, f"{sid}-child"):
                raise RuntimeError("Windows recovery did not advance the owned local receipt to its compression target")
        offer = EpochOffer(installation, generation, instance, epoch, recovered)
        owner = SessionOwner(store, offer, verdict)
        owner.publish_recovered(_LOCAL_PRINCIPAL, routing_scope=routing_scope)
        offer_output.write(offer.encode())
        offer_output.flush()
        owner.serve(sys.stdin.buffer, offer_output)


def verify(prefix, source, mode, identity, *, offer_output=None, recovery=None):
    fixtures = runpy.run_path(str(Path(__file__).with_name("verify_windows_admission.py")))
    api, store, windows, admit = fixtures["_session_store_fixture"](prefix)
    context = admit()
    home = context["profile_home"]
    sys.path[:0] = [str(source), str(source / "dependencies")]
    if mode == "authority":
        from elnox_windows_epoch import validate_offer_identity

        installation = context["identity"]["installation_id"]
        validate_offer_identity(installation)
        validate_offer_identity(identity)
    runtime = Path(context["runtime_root"]) / "canonical-store-fixture"
    runtime.mkdir(mode=0o700, exist_ok=True)
    os.environ.update(USERPROFILE=str(runtime), APPDATA=str(runtime / "Roaming"),
                      LOCALAPPDATA=str(runtime / "Local"), TEMP=str(runtime), TMP=str(runtime),
                      HERMES_HOME=str(home), HERMES_RUNTIME_DIR=str(runtime), HERMES_SHARED_AUTH_DIR=str(runtime),
                      HERMES_DISABLE_LAZY_INSTALLS="1", HERMES_SKIP_PIP="1")
    from persistence import SessionId

    with store["open_store"](windows, context, api["_unique_record"], admit) as database:
        if mode == "authority":
            _authority(windows, database, installation, identity, offer_output, recovery)
            return
        session_id = SessionId(identity)
        result = _write(windows, database, session_id) if mode == "write" else _restore(database, session_id)
    print(json.dumps(result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("mode", choices=("write", "restore", "authority"))
    parser.add_argument("session_id")
    parser.add_argument("--recovery", choices=("seed", "verify"))
    args = parser.parse_args()
    if args.recovery and args.mode != "authority":
        parser.error("--recovery requires authority mode")
    if sys.platform != "win32" or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        parser.error("use the native unelevated Windows fixture with -I -S -B")
    prefix, source = args.prefix.resolve(strict=True), args.source.resolve(strict=True)
    if args.mode == "authority":
        offer_output = sys.stdout.buffer
        with redirect_stdout(sys.stderr):
            verify(prefix, source, args.mode, args.session_id, offer_output=offer_output, recovery=args.recovery)
    else:
        verify(prefix, source, args.mode, args.session_id)


if __name__ == "__main__":
    main()
