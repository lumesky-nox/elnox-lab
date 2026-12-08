"""Loopback mock for the Windows canonical provider acceptance fixture."""

import json


def _send_provider_stream(connection, chunks):
    for chunk in chunks:
        # Deliberately split the length header from its payload.
        connection.sendall(len(chunk).to_bytes(2, "big"))
        connection.sendall(chunk)


def _canonical_provider_reply(context):
    if context == [["user", "Name?"]]:
        return (b"Fen", b"ko")
    if context == [["user", "Name?"], ["assistant", "Fenko"], ["user", "Again?"]]:
        return (b"Fenko", b" again")
    return (b"History missing",)


def _canonical_provider_rounds(listener, proof, withdrawn, viewer_lost):
    for turn in ("Name?", "Stop?", "Drop?", "Again?", "Lose?", "Next?"):
        connection, _ = listener.accept()
        with connection:
            connection.settimeout(5)
            connection.sendall(proof.encode("ascii"))
            with connection.makefile("rb") as request:
                size = int.from_bytes(request.read(2), "big")
                if not 1 <= size <= 128:
                    raise RuntimeError("canonical provider request exceeded its envelope")
                context = json.loads(request.read(size))
            expected_context = [["user", turn]] if turn == "Name?" else [
                ["user", "Name?"], ["assistant", "Fenko"], ["user", turn]]
            if turn in {"Lose?", "Next?"}:
                expected_context[2:2] = [["user", "Again?"], ["assistant", "Fenko again"]]
            if context != expected_context:
                raise RuntimeError("canonical provider did not receive the exact retained context")
            if turn == "Drop?":
                _send_provider_stream(connection, (b"Incomplete",))
                continue
            if turn == "Stop?":
                _send_provider_stream(connection, (b"Partial",))
                if connection.recv(1):
                    raise RuntimeError("cancelled provider still accepted input")
                continue
            if turn == "Lose?":
                _send_provider_stream(connection, (b"Uncommitted",))
                try:
                    if connection.recv(1):
                        raise RuntimeError("provider accepted data after loss of its trusted owner")
                except ConnectionResetError:
                    pass  # Winsock may reset an abruptly closed native broker socket.
                withdrawn.set()
                continue
            if turn == "Next?":
                _send_provider_stream(connection, (b"Fenko", b" again", b""))
                continue
            chunks = _canonical_provider_reply(context)
            if turn == "Name?":
                _send_provider_stream(connection, chunks[:1])
                if not viewer_lost.wait(timeout=6):
                    raise RuntimeError("initial WebSocket viewer did not receive its live provider delta and disconnect")
                chunks = chunks[1:]
            _send_provider_stream(connection, (*chunks, b""))
