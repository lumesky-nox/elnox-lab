"""Write and restore one canonical Fenko conversation in the trusted native fixture."""

import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import runpy
import sys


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


def verify(prefix, source, mode, identity):
    fixtures = runpy.run_path(str(Path(__file__).with_name("verify_windows_admission.py")))
    api, store, windows, admit = fixtures["_session_store_fixture"](prefix)
    context = admit()
    home = context["profile_home"]
    sys.path[:0] = [str(source), str(source / "dependencies")]
    runtime = Path(context["runtime_root"]) / "canonical-store-fixture"
    runtime.mkdir(mode=0o700, exist_ok=True)
    os.environ.update(USERPROFILE=str(runtime), APPDATA=str(runtime / "Roaming"),
                      LOCALAPPDATA=str(runtime / "Local"), TEMP=str(runtime), TMP=str(runtime),
                      HERMES_HOME=str(home), HERMES_RUNTIME_DIR=str(runtime), HERMES_SHARED_AUTH_DIR=str(runtime),
                      HERMES_DISABLE_LAZY_INSTALLS="1", HERMES_SKIP_PIP="1")
    from persistence import SessionId

    with store["open_store"](windows, context, api["_unique_record"], admit) as database:
        session_id = SessionId(identity)
        result = _write(windows, database, session_id) if mode == "write" else _restore(database, session_id)
    print(json.dumps(result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("mode", choices=("write", "restore"))
    parser.add_argument("session_id")
    args = parser.parse_args()
    if sys.platform != "win32" or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        parser.error("use the native unelevated Windows fixture with -I -S -B")
    verify(args.prefix.resolve(strict=True), args.source.resolve(strict=True), args.mode, args.session_id)


if __name__ == "__main__":
    main()
