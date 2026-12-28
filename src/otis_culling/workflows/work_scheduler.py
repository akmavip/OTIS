"""Cooperative foreground admission. Only the background thread may wait."""
from collections import deque
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from threading import Condition
from time import monotonic


@dataclass(eq=False)
class Request:
    kind: str
    interrupt: Callable[[], None] | None = None
    cancelled: bool = False
    latest: object = None


class WorkScheduler:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self._changed = Condition()
        self._pending = deque()
        self._holder = None
        self._idle_since = float("-inf")
        self._best = self._stalls = 0
        self._job = None
        self.blocked = False

    def request(self, kind, *, latest=None):
        """Register before starting any work, including preflight and proof."""
        with self._changed:
            if latest is not None:
                for prior in tuple(self._pending):
                    if prior.latest == latest:
                        self.withdraw(prior)
            ticket = Request(kind, latest=latest)
            self._pending.append(ticket)
            if self._holder and self._holder.interrupt:
                # Only signals CancelToken. No DB, GUI or join under this lock.
                self._holder.interrupt()
            self._changed.notify_all()
            return ticket

    def busy(self):
        with self._changed:
            return bool(self._pending or (self._holder and not self.blocked))

    def take(self, ticket):
        with self._changed:
            if (self.blocked or self._holder or not self._pending
                    or self._pending[0] is not ticket):
                return False
            self._holder = self._pending.popleft()
            return True

    def withdraw(self, ticket):
        with self._changed:
            if ticket not in self._pending:
                return False
            self._pending.remove(ticket)
            ticket.cancelled = True
            self._idle_since = self.clock()
            self._changed.notify_all()
            return True

    @property
    def delay(self):
        return 10 if self._stalls >= 2 else 2

    def background(self, interrupt, closing, *, wait=True):
        with self._changed:
            while not closing.is_set():
                if self.blocked:
                    raise RuntimeError("TEARDOWN_UNVERIFIED")
                remaining = self._idle_since + self.delay - self.clock()
                if self._holder or self._pending:
                    remaining = None
                elif remaining <= 0:
                    self._holder = Request("queue", interrupt)
                    return self._holder
                if not wait:
                    break
                self._changed.wait(remaining)
            return None

    def wake(self):
        with self._changed:
            self._changed.notify_all()

    def release(self, ticket, *, confirmed=True, yielded=None):
        """An old completion, even of the same kind, cannot release a new owner."""
        with self._changed:
            if ticket is None or self._holder is not ticket or self.blocked:
                raise RuntimeError("STALE_WORK_LEASE")
            if not confirmed:
                self.blocked = True
            else:
                self._holder = None
                if ticket.interrupt is None:
                    self._idle_since = self.clock()
                elif yielded is None:
                    self._job = None
                    self._best = self._stalls = 0
                else:
                    job, processed = yielded
                    if self._job != job:
                        self._job, self._best, self._stalls = job, 0, 0
                    self._stalls = self._stalls + 1 if processed <= self._best else 0
                    self._best = max(self._best, processed)
            self._changed.notify_all()


scheduler = WorkScheduler()


class Foreground:
    """One operation may include verification, a live proof and a write."""
    def __init__(self, work=scheduler):
        self.work = work
        self.ticket = None
        self.proofs = []
        self.resources = ExitStack()
        self.failed = False

    def hold(self, proof):
        if proof is not None:
            self.proofs.append(proof)

    def release(self):
        # close() can precede pool shutdown. Expiry runs on a Timer which
        # drops the pins *after* changing the state under its own lock.
        for proof in self.proofs:
            if (proof.state not in ("expired", "closed") or not proof.done.is_set()
                    or proof.timer is not None and proof.timer.is_alive()):
                return False
        self.proofs.clear()
        self.resources.close()
        if self.ticket is not None:
            self.work.release(self.ticket, confirmed=not self.failed)
            self.ticket = None
        return True

    def submit(self, kind, start, reject, later, *, cancelled=lambda: False, latest=None):
        """Nonblocking. The caller's event loop owns this operation."""
        if self.ticket is not None:
            if cancelled():
                reject()
            elif any(p.state in ("expired", "closed") and
                     (not p.done.is_set() or p.timer is not None and p.timer.is_alive()) for p in self.proofs):
                later(25, lambda: self.submit(kind, start, reject, later, cancelled=cancelled))
            else:
                start()
            return
        pending = self.work.request(kind, latest=latest)

        def poll():
            if pending.cancelled or self.work.blocked or cancelled():
                self.work.withdraw(pending)
                reject()
            elif self.work.take(pending):
                self.ticket = pending
                try:
                    start()
                except BaseException:
                    self.release()
                    raise
            else:
                later(25, poll)

        if latest is not None:
            later(150, poll)
        else:
            poll()
