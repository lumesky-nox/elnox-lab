"""Qualify CPython 3.13.17 IOCP wakeup without creating a self-socket."""

import asyncio
from asyncio.windows_events import IocpProactor, ProactorEventLoop
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from functools import partial
import sys
from threading import Event, Lock, Thread, current_thread, main_thread
import _overlapped
import _winapi


class ObservedProactor(IocpProactor):
    def __init__(self, idle):
        super().__init__()
        self._idle = idle

    def select(self, timeout=None):
        if timeout is None:
            self._idle.set()
        return super().select(timeout)


class EventProactorLoop(ProactorEventLoop):
    """Use a private unnamed event for scheduling within the confined process."""

    def __init__(self, idle):
        if sys.version_info[:3] != (3, 13, 17) or current_thread() is main_thread():
            raise RuntimeError("owned IOCP wakeup requires pinned CPython on a dedicated thread")
        self._wake_event = None
        self._wake_lock = Lock()
        self._wake_wait = None
        self._disable_wake = False
        super().__init__(ObservedProactor(idle))

    def _make_self_pipe(self):
        # wait_for_handle rechecks signal state before returning its result.
        self._wake_event = _overlapped.CreateEvent(None, True, False, None)
        self._internal_fds += 1

    def _loop_self_reading(self):
        if not self._disable_wake and self._wake_wait is None:
            waiting = self._proactor.wait_for_handle(self._wake_event)
            self._wake_wait = waiting
            waiting.add_done_callback(self._finish_wake)

    def _finish_wake(self, waiting):
        if self._wake_wait is not waiting:
            return
        if not waiting.result():
            raise RuntimeError("IOCP did not observe the private wake event")
        # call_soon_threadsafe queues its callback before it signals. A reset
        # may coalesce pending signals, while their callbacks remain queued.
        _overlapped.ResetEvent(self._wake_event)
        self._wake_wait = None
        self._loop_self_reading()

    def _write_to_self(self):
        with self._wake_lock:
            if not self._disable_wake:
                _overlapped.SetEvent(self._wake_event)

    def _close_self_pipe(self):
        with self._wake_lock:
            self._disable_wake = True
        if self._wake_wait is not None:
            self._wake_wait.cancel()
            self._wake_wait = None
        if self._wake_event is not None:
            self._internal_fds -= 1

    def close(self):
        super().close()
        # The proactor closes and unregisters all native waits first.
        if self._wake_event is not None:
            _winapi.CloseHandle(self._wake_event)
            self._wake_event = None


async def _prove_idle_wakeup(loop, idle):
    idle.clear()
    wake = loop.create_future()

    def from_thread():
        if idle.wait(timeout=3):
            loop.call_soon_threadsafe(wake.set_result, True)

    producer = Thread(target=from_thread, daemon=True)
    producer.start()
    # Deliberately no event-loop timer. A lost wake is caught by the native
    # supervisor deadline, rather than an unrelated timer waking this poll.
    await wake
    producer.join(timeout=1)


async def _exercise(listener, admit, record, idle):
    loop = asyncio.get_running_loop()
    for _ in range(3):
        await _prove_idle_wakeup(loop, idle)
    if await asyncio.to_thread(current_thread) is current_thread():
        raise RuntimeError("executor callback did not cross the IOCP thread boundary")
    record("IOCP woke repeatedly from an idle native wait and completed an executor callback")

    listener.setblocking(False)
    pending = asyncio.create_task(loop.sock_accept(listener))
    await asyncio.sleep(0)  # Submit AcceptEx before cancellation, without a timer.
    if pending.done():
        pending.result()
        raise RuntimeError("listener unexpectedly accepted before the acknowledgement")
    pending.cancel()
    with suppress(asyncio.CancelledError):
        await pending
    if not pending.cancelled():
        raise RuntimeError("pending AcceptEx was not cancelled")
    admit()
    accepted, peer = await asyncio.wait_for(loop.sock_accept(listener), timeout=5)
    with accepted:
        if peer[0] != "127.0.0.1" or await asyncio.wait_for(loop.sock_recv(accepted, 1), timeout=2) != b"Q":
            raise RuntimeError("unexpected client or marker on the IOCP listener")
        await asyncio.wait_for(loop.sock_sendall(accepted, b"A"), timeout=2)
    record("IOCP cancelled a pending accept and served the original listener with AcceptEx")


def run(coroutine):
    idle = Event()

    def drive():
        with asyncio.Runner(loop_factory=partial(EventProactorLoop, idle)) as runner:
            runner.run(coroutine(idle))

    with ThreadPoolExecutor(max_workers=1) as thread:
        thread.submit(drive).result()


def verify(listener, admit, record):
    run(lambda idle: _exercise(listener, admit, record, idle))
