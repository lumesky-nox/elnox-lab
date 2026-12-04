"""Exercise canonical Fenko persistence in the trusted native fixture."""

import argparse
from contextlib import ExitStack, contextmanager, redirect_stdout
import json
import os
from pathlib import Path
import runpy
import sys
from uuid import uuid4


CONVERSATION = (("user", "Fenko Windows storage fixture"), ("assistant", "Retained canonical reply"))


def _write(windows, database, session_id):
    from persistence.conversation.messages import NewMessage
    from persistence.conversation.sessions import NewSession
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
            store.sessions.create(NewSession(session_id, "local", profile_name="fenko"))
            batch = store.messages.append_batch(session_id, (
                NewMessage(*CONVERSATION[0]), NewMessage(*CONVERSATION[1], finish_reason="stop"),
            ))
            if batch.inserted != len(CONVERSATION):
                raise RuntimeError("canonical writer did not commit both transcript rows")
            store.sessions.end(session_id, "desktop_close")
    return {"session_id": session_id, "rows": batch.inserted, "pinned_sidecars": [path.name for path in sidecars]}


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


def _authority(windows, database, installation, generation, offer_output):
    from elnox_windows_epoch import EpochOffer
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
        # This diagnostic fences the earlier owner and recovers its admission ledger. The
        # remaining runner startup work (legacy backfills and live session restoration) is separate.
        recovered = store.admissions.recover(epoch=epoch)
        offer_output.write(EpochOffer(installation, generation, instance, epoch, recovered).encode())
        offer_output.flush()
        if sys.stdin.buffer.read(1):
            raise RuntimeError("Windows canonical authority accepts only supervisor shutdown by EOF")


def verify(prefix, source, mode, identity, *, offer_output=None):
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
            _authority(windows, database, installation, identity, offer_output)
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
    args = parser.parse_args()
    if sys.platform != "win32" or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        parser.error("use the native unelevated Windows fixture with -I -S -B")
    prefix, source = args.prefix.resolve(strict=True), args.source.resolve(strict=True)
    if args.mode == "authority":
        offer_output = sys.stdout.buffer
        with redirect_stdout(sys.stderr):
            verify(prefix, source, args.mode, args.session_id, offer_output=offer_output)
    else:
        verify(prefix, source, args.mode, args.session_id)


if __name__ == "__main__":
    main()
