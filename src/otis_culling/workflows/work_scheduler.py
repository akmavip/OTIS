"""Cooperative foreground admission. Only the background thread may wait."""
from collections import deque
from dataclasses import dataclass
from threading import Condition
from time import monotonic


@dataclass(eq=False)
class Request:
    kind: str
    interrupt: object = None
    cancelled: bool = False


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

    def request(self, kind):
        """Register before starting any work, including preflight and proof."""
        with self._changed:
            ticket = Request(kind)
            self._pending.append(ticket)
            if self._holder and self._holder.interrupt:
                # Only signals CancelToken. No DB, GUI or join under this lock.
                self._holder.interrupt()
            self._changed.notify_all()
            return ticket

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
