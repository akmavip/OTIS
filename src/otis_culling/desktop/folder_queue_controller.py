"""Opt-in background FIFO. No Qt signals, gallery references or automatic startup."""
from contextlib import contextmanager
import errno
from hashlib import sha256
import json
from multiprocessing import active_children
import sqlite3
from threading import Event, Lock, Thread, current_thread, enumerate as threads
from time import monotonic
from uuid import uuid4

from ..diagnostics import timing
from ..diagnostics.delivery_patch import fresh_cache_path
from ..diagnostics.shoot_trace_v3 import RunTraceV3
from ..sources.fingerprints import FingerprintCancelled
from ..sources.verification import CHANGED
from ..storage.folder_queue import recovery_stage
from ..storage.review_locks import ReviewLocks
from ..workflows.adaptive_prefetch import RunStrategy
from ..workflows.cancel import CancelToken
from ..workflows.events import ActivePipelineClock, RunPhase
from ..workflows.folder_queue import Runtime
from ..workflows.folder_run import (TeardownError, analysis_slot, finalize_results, measure_folder,
                                    probe_hardware, restore_choices)
from ..workflows.folder_scope import require_free
from ..workflows.work_scheduler import Foreground, WorkScheduler, scheduler
from ..workflows.stream_analysis import analyze_stream, source_roots
from .progress_page import LiveProgressController


class QueueBlocked(RuntimeError):
    """The catalog owner must reconcile this attempt before any more dispatch."""


def _children():
    import psutil
    return {(p.pid, p.create_time()) for p in psutil.Process().children(recursive=True)}


def _pipeline_busy():
    prefixes = ("OTIS analysis dispatcher", "OTIS source enumeration", "OTIS lane spawn",
                "OTIS-prep", "otis-cache-probe")
    # The face analyzer and GPU probe have no stable process name. They
    # and the lane processes are daemon children of this application.
    return (any(t.name.startswith(prefixes) for t in threads())
            or any(p.daemon and p.is_alive() for p in active_children()))


@contextmanager
def _resources():
    # A timeout in pool.close or a dropped process reference is not proof
    # of teardown. An unaccounted-for child is a stop, never a kill target.
    try:
        before = _children()
        busy = _pipeline_busy()
    except Exception as exc:
        raise TeardownError("PIPELINE_UNVERIFIED") from exc
    if busy:
        raise TeardownError("PIPELINE_ALREADY_ACTIVE")
    try:
        yield
    finally:
        try:
            released = not _pipeline_busy() and not (_children() - before)
        except Exception as exc:
            raise TeardownError("TEARDOWN_UNVERIFIED") from exc
        if not released:
            raise TeardownError("TEARDOWN_INCOMPLETE")


class _Attempt:
    cpu_fallback = False
    model_health_provider = None

    def __init__(self, queue, ticket, token, job, occupied):
        self.queue, self.ticket, self.cancel_token = queue, ticket, token
        self.job, self.occupied = job, occupied
        self.source_roots = job.roots
        self.settings = job.worker_settings()
        self.checkpoint_path = fresh_cache_path(queue.owner.path.parent)
        self.progress_clock = ActivePipelineClock()
        self.selector = self.settings.decision_policy.get("delivery_selector_version", 1)
        self.strategy = (RunStrategy(job.auto, self.selector == 4, parallel_analysis=True,
                                     max_resources=job.max_resources) if self.selector in (3, 4) else None)
        self.trace_id = uuid4().hex
        self.path = self.checkpoint_path.parent / "diagnostics" / ("v9-" + self.trace_id + ".jsonl")
        self._phase = None
        self._last_write = 0.
        self._streaming = False
        self._thread = current_thread()
        self._total = None
        self._verified = False
        self._seen = set()
        self._codes = ()
        self.live_progress = LiveProgressController()

    def should_cancel(self):
        return self.cancel_token.is_cancelled()

    _cancel_requested = should_cancel

    def _check(self):
        if self.should_cancel():
            raise FingerprintCancelled()

    def _progress(self, phase, done=0, total=None):
        if not self._streaming or current_thread() is not self._thread:
            return
        self._check()
        now = monotonic()
        if self._phase != phase or now - self._last_write >= .15:
            self.queue.progress(self.ticket, phase, done, total)
            self._phase, self._last_write = phase, now

    def _scanned(self, assets, diagnostics):
        if not self._streaming or current_thread() is not self._thread:
            return
        self._codes = tuple(dict.fromkeys(d.partition(":")[0] for d in diagnostics))
        if {"SOURCE_SCAN_IO", "SOURCE_ENTRY_IO", "SCAN_CANCELLED"}.intersection(self._codes):
            raise ValueError("QUEUE_INCOMPLETE_SCAN")
        self._check()
        self.queue.record_scan(self.ticket, assets, self._check)
        self._total = len(assets)
        self._seen.clear()
        if self.live_progress.current_phase != RunPhase.ANALYZING:
            self.live_progress.phase(RunPhase.ANALYZING, total=self._total)
        else:
            self.live_progress.set_total(self._total)
        self._progress("VERIFY", 0, self._total)

    def _checkpoint(self, rows):
        self._check()
        if not self._streaming or current_thread() is not self._thread or self._total is None:
            raise ValueError("QUEUE_INCOMPLETE_SCAN")
        self.queue.checkpoint(self.ticket, rows, scan_codes=self._codes, check=self._check)
        self._check()
        self._verified = True

    def _sample(self, sample):
        if self._streaming and current_thread() is self._thread:
            if self.live_progress.current_phase != RunPhase.ANALYZING:
                self.live_progress.phase(RunPhase.ANALYZING)
            try:
                self.live_progress.record_sample(*sample)
            except ValueError:
                # A progress sample is observational UI data. An older or
                # synthetic callback must never change the queue outcome.
                pass
            self._seen.add(sample[0])
            if self._total is None:
                self._progress("ANALYZING", len(self._seen))

    def _grouping(self, *_):
        # Group callbacks count scenes. The durable count is always photos.
        if self._streaming and self._total is not None:
            self._progress("GROUPING", self._total, self._total)

    def _analyze(self, analyzer, checkpoint):
        roots = source_roots(*self.source_roots, self.settings.source_mode)
        self._streaming = True
        try:
            self._progress("SCANNING")
            # Never request the deep-copied provisional gallery or acquire
            # foreground delivery credits. All photo data stays on this thread.
            rows = analyze_stream(
                roots, self.settings, face_analyzer=analyzer, checkpoint_store=checkpoint,
                strategy=self.strategy, progress_clock=self.progress_clock, should_cancel=self.should_cancel,
                on_manifest=self._scanned, on_verified=self._checkpoint,
                on_progress=lambda i, n: self._progress("VERIFY", i, n),
                on_sample=self._sample, on_phase=self._grouping, on_group_progress=self._grouping)
        finally:
            self._streaming = False
        self._check()
        if not self._verified:
            raise ValueError("QUEUE_INCOMPLETE_SCAN")
        self.queue.check_manifest(self.ticket, rows)
        self._check()
        return rows

    def _identity(self, health):
        if Runtime.from_health(health) != self.queue.owner.runtime:
            raise QueueBlocked("QUEUE_RUNTIME_CHANGED")

    def run(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.touch(exist_ok=False)
        except OSError as exc:
            raise QueueBlocked("QUEUE_TRACE_UNAVAILABLE") from exc
        t = self.ticket
        trace = (RunTraceV3(self.trace_id, t.attempt, self.path, selector_version=self.selector)
                 if self.selector in (3, 4) else None)
        with (timing.run_log(self.path), timing.run_shoot_trace(trace), self.progress_clock.participant(),
              timing.scoped_fields(job_id=t.job_id, attempt=t.attempt, trace_id=self.trace_id, generation=t.attempt)):
            timing.mark("ANALYSIS_START", workflow=3, source_mode=self.settings.source_mode,
                        selector_version=self.selector, verify_images=self.settings.verify_images,
                        policy_sha256=sha256(json.dumps(self.settings.decision_policy, sort_keys=True,
                                                        separators=(",", ":")).encode()).hexdigest(),
                        performance_auto=bool(self.strategy and self.strategy.auto), force_cold=False,
                        resume_cached=False, cpu_fallback=False, fresh=False, **timing.build_identity())
            measured = False
            problem = None
            try:
                self._check()
                if trace:
                    trace.resource_sample("START")
                with _resources():
                    probe_hardware(self)
                    rows = measure_folder(self, self._analyze, check_identity=self._identity)
                self._check()
                measured = rows is not None
            except Exception as exc:
                problem = type(exc).__name__
                raise
            finally:
                timing.mark("ANALYSIS_END", cancelled=self.should_cancel(), success=measured, problem=problem)
                if trace:
                    trace.resource_sample("END")
                    trace.summary()
            self._check()
            ledger = self.queue.ledger(t, rows)
            locks = ReviewLocks(self.queue.db, self.source_roots)

            def choice(row):
                self._check()
                row.decision.override = locks.choice(row)
                row.decision.restored_override = False
                return row.decision.override

            restore_choices(rows, choice=choice, lookup=lambda _: None)
            self._check()
            rows = finalize_results(rows, self.settings)
            self._check()
            require_free([self.job.folder], self.occupied())
            self.queue.progress(t, "SAVING", len(rows), len(rows))
            entry = self.queue.commit(t, rows, settings=self.settings, ledger=ledger, cancel=self.cancel_token,
                                      elapsed_s=int(self.progress_clock.now()) if t.attempt == 1 else None)
            timing.mark_committed(self.path, kind="analysis", run_id=entry.run_id, generation=t.attempt,
                                  trace_id=self.trace_id, records=rows, settings=self.settings)


class FolderQueueController:
    """One drain per explicit start. Caller supplies the live foreground scopes."""

    def __init__(self, owner, *, occupied, work: WorkScheduler = scheduler):
        self.owner, self.occupied, self.work = owner, occupied, work
        self._lock = Lock()
        self._active = self._thread = self._token = None
        self._active_attempt = None
        self._closing = Event()
        self.blocker = None

    def recover(self, decide, *, deliver=True):
        """Before Start. Prompt without a writer. None defers the decision."""
        with self.owner.connect() as queue:
            for prompt in queue.pending_restart():
                answer = decide(prompt)
                if answer is True or answer is False:
                    queue.decide_restart(prompt, resume=answer)
            while deliver and queue.deliver_next() is not None:
                pass
            return queue.next_ticket() is not None

    def start(self):
        with self._lock:
            if self._closing.is_set():
                raise RuntimeError("QUEUE_CLOSING")
            if not self.busy():
                self._thread = Thread(target=self.drain, name="OTIS folder queue")
                self._thread.start()
            return self._thread

    def busy(self):
        return bool(self._thread and self._thread.is_alive())

    def join(self):
        if self._thread is not None:
            self._thread.join()

    def request_close(self):
        with self._lock:
            self._closing.set()
            if self._token:
                self._token.cancel()
        self.work.wake()

    def cancel(self, ticket, *, intent=None):
        # SQLite decides the race, including a late X after a durable commit.
        with self.owner.connect() as queue:
            queue.cancel(ticket, intent=intent)
            if queue.job(ticket.job_id)["state"] == "CANCEL_REQUESTED":
                with self._lock:
                    if self._active and self._active[0] == ticket:
                        self._active[1].cancel()

    def progress_snapshot(self):
        with self._lock:
            attempt = self._active_attempt
            if attempt is None:
                return None
            activity = getattr(attempt, "parser_activity", None)
            return {
                "job_id": attempt.ticket.job_id,
                "parser": activity.label() if activity else "",
                "speed": attempt.live_progress.speed_per_second,
                "origin": attempt.live_progress.sample_origin,
            }

    def drain(self):
        try:
            with self.owner.connect() as queue:
                while queue.next_ticket() and not self._closing.is_set():
                    token = CancelToken()
                    lease = self.work.background(token.cancel, self._closing)
                    if lease is None:
                        return
                    if not analysis_slot.acquire(blocking=False):
                        self.work.release(lease)
                        return
                    try:
                        with self._lock:
                            self._token = token
                        more, yielded = (False, None) if self._closing.is_set() else self._next(queue, token)
                    except BaseException as exc:
                        if not isinstance(exc, TeardownError):
                            analysis_slot.release()
                        self.work.release(lease, confirmed=False)
                        raise
                    finally:
                        with self._lock:
                            self._token = None
                    analysis_slot.release()
                    self.work.release(lease, yielded=yielded)
                    if not more:
                        return
        except Exception as exc:
            self.blocker = ("TEARDOWN_UNVERIFIED" if isinstance(exc, TeardownError) else
                            str(exc) if isinstance(exc, QueueBlocked) else "QUEUE_INFRASTRUCTURE")
            self.owner.blocked = True

    def _next(self, queue, token):
        expected = queue.next_ticket()
        if expected is None:
            return False, None
        try:
            ticket = queue.claim(expected, occupied=self.occupied())
        except (OSError, ValueError) as exc:
            if str(exc) == "QUEUE_FOLDER_RESERVED":
                return False, None
            if not isinstance(exc, OSError) and str(exc) not in {
                "QUEUE_ROOT_CHANGED", "QUEUE_UNSAFE_ROOT", "QUEUE_UNVERIFIED_VOLUME"
            }:
                raise
            queue.fail(expected, "QUEUE_SOURCE_CHANGED" if expected.attempt else "QUEUE_ROOT_CHANGED")
            return True, None
        if ticket is None:
            return queue.next_ticket() != expected, None
        with self._lock:
            self._active = ticket, token
        try:
            return True, self._execute(queue, ticket, token)
        finally:
            with self._lock:
                self._active = None

    def _execute(self, queue, ticket, token):
        problem = None
        try:
            if queue.job(ticket.job_id)["state"] == "CANCEL_REQUESTED":
                token.cancel()
                raise FingerprintCancelled()
            job = queue.inputs(ticket)
            if self.owner.path.is_relative_to(job.folder.path):
                raise QueueBlocked("QUEUE_CATALOG_INSIDE_SOURCE")
            attempt = _Attempt(queue, ticket, token, job, self.occupied)
            with self._lock:
                self._active_attempt = attempt
            try:
                attempt.run()
            finally:
                with self._lock:
                    self._active_attempt = None
        except (TeardownError, QueueBlocked, sqlite3.Error):
            raise
        except (ValueError, OSError, RuntimeError, FingerprintCancelled) as exc:
            code = str(exc).partition(":")[0]
            if code in {"MODEL_HEALTH_BLOCKED", "QUEUE_RUNTIME_REQUIRED", "QUEUE_INCOMPATIBLE_SNAPSHOT"}:
                raise QueueBlocked(code) from exc
            if code == CHANGED or (code == "QUEUE_ROOT_CHANGED" and queue.job(ticket.job_id)["manifest"]):
                code = "QUEUE_SOURCE_CHANGED"
            if isinstance(exc, OSError) and exc.errno == errno.ENOSPC:
                raise QueueBlocked("QUEUE_DISK_FULL") from exc
            problem = code if code in {
                "QUEUE_INCOMPLETE_SCAN", "QUEUE_EMPTY_SOURCE", "QUEUE_NO_READABLE_PHOTOS",
                "QUEUE_INVALID_FAMILY", "QUEUE_SOURCE_CHANGED", "QUEUE_LEDGER_CHANGED",
                "QUEUE_ROOT_CHANGED", "QUEUE_FOLDER_RESERVED", "MODEL_RUNTIME_FAILED",
            } else "ANALYSIS_WORKER_FAILED"
        if problem:
            stop = None
            if token.is_cancelled() and problem in ("ANALYSIS_WORKER_FAILED", "QUEUE_INCOMPLETE_SCAN"):
                stop = "CLOSING" if self._closing.is_set() else "FOREGROUND"
            return queue.settle(ticket, problem, stop=stop)


# Qt imports stay at the GUI boundary. In particular, a queued command does
# not occupy a pool thread or block the event loop waiting for the drain.
def later(ms, callback):
    from PySide6.QtCore import QTimer
    QTimer.singleShot(ms, callback)


def release_when_idle(operation):
    if not operation.release():
        later(25, lambda: release_when_idle(operation))


def worker_busy(worker):
    return getattr(worker, "_waiting_for_lease", False) or worker.isRunning()


def interrupt_worker(worker):
    worker._withdraw_work = True
    worker.requestInterruption()


def start_worker(worker, kind, *, operation=None, latest=None, priority=None, before=None, reserve=None):
    from PySide6.QtCore import Qt
    from shiboken6 import isValid

    own = operation is None
    op = operation or Foreground()
    worker._waiting_for_lease = True

    def cancelled():
        if not isValid(worker) or getattr(worker, "_withdraw_work", False):
            return True
        token = getattr(worker, "cancel_token", None)
        return ((token and token.is_cancelled())
                or getattr(worker, "is_cancelled", lambda: False)())

    def rejected():
        if not isValid(worker):
            return
        worker._waiting_for_lease = False
        if kind == "verify":
            worker.cancel()
        elif kind == "analysis":
            worker._failure_message = "TEARDOWN_UNVERIFIED"
        elif kind == "copy-preview":
            worker.outcome = ValueError("QUEUE_WORK_UNAVAILABLE")
        elif kind == "copy":
            from ..transfers.copy_transaction import CopyOutcome
            worker.outcome = CopyOutcome(worker.plan.tx_id, "PARTIAL", (), "QUEUE_WORK_UNAVAILABLE")
        elif kind == "recovery":
            from ..transfers.move_transaction import MoveOutcome
            worker.outcome = MoveOutcome("CONFLICT_NEEDS_USER", "QUEUE_WORK_UNAVAILABLE", worker.plan.tx_id)
        elif kind == "table":
            worker.cancel()
        # Existing slots retire their own references, reservations and
        # dialogs. There is no native thread to join for a withdrawn ticket.
        worker.finished.emit()

    def granted():
        worker._waiting_for_lease = False
        if before or reserve:
            try:
                if before:
                    before()
                if reserve:
                    op.resources.enter_context(reserve())
            except (OSError, ValueError, sqlite3.Error):
                if own:
                    op.release()
                rejected()
                return
        if own:
            # Install last, after the worker's outcome, DB and cleanup slots.
            def finished():
                op.failed = getattr(worker, "_teardown_failed", False)
                release_when_idle(op)
            worker.finished.connect(finished, Qt.ConnectionType.QueuedConnection)
        try:
            if priority is None:
                worker.start()
            else:
                worker.start(priority)
        except RuntimeError:
            if not worker.isRunning():
                rejected()

    op.submit(kind, granted, rejected, later, cancelled=cancelled, latest=latest)


def pool_work(kind, function, *, cancelled=lambda: False, reject=lambda: None, reserve=None):
    from PySide6.QtCore import QThreadPool
    op = Foreground()

    def run():
        try:
            if not cancelled():
                function()
        finally:
            op.release()

    def granted():
        try:
            if reserve:
                op.resources.enter_context(reserve())
            QThreadPool.globalInstance().start(run)
        except (OSError, ValueError, sqlite3.Error, RuntimeError):
            op.release()
            reject()

    op.submit(kind, granted, reject, later, cancelled=cancelled)


def run_command(parent, kind, action):
    """Defer synchronous button commands and abandon a dismissed dialog."""
    from shiboken6 import isValid
    op = Foreground()

    def granted():
        try:
            action()
        finally:
            op.release()

    op.submit(kind, granted, lambda: None, later,
              cancelled=lambda: not isValid(parent) or not parent.isVisible())


def attach_queue(window, controller):
    """Bind one checked owner before accepting window commands."""
    controller.owner.check()
    if (controller.work is not scheduler or controller.busy()
            or not controller.owner.path.samefile(window.session_catalog.db_path)
            or getattr(window, "_folder_queue_controller", None) is not None):
        raise ValueError("QUEUE_OWNER_MISMATCH")
    window._folder_queue_controller = controller


def disable_queue(window, message):
    action = window.otis_actions.menu_actions["queue"]
    action.setEnabled(False)
    action.setToolTip(message)
    if not window._close_pending:
        window.status_label.setText(message)


def enable_queue(window, session, build):
    """Only the first, verified GUI admission may offer Start or Resume."""
    if window._close_pending:
        return False
    if build is None or not build.current():
        disable_queue(window, "Không thể lọc nhiều thư mục. Biên nhận bản dựng thiếu, lỗi hoặc không khớp EXE.")
        return False
    controller = session.controller
    if not session.timer.isActive() or controller.work.blocked:
        return False
    try:
        import psutil
        psutil.Process().children(recursive=True)
    except (ImportError, OSError):
        disable_queue(window, "Không thể lọc nhiều thư mục vì không kiểm tra được tiến trình.")
        return False
    except psutil.Error:
        disable_queue(window, "Không thể lọc nhiều thư mục vì không kiểm tra được tiến trình.")
        return False
    attach_queue(window, controller)
    session.build = build
    action = window.otis_actions.menu_actions["queue"]
    action.setToolTip("")
    action.setEnabled(True)
    return True


RECOVERY_LABELS = {
    "WAITING": "Chưa quét",
    "SCAN": "Thiếu danh sách quét",
    "VERIFY": "Đã quét, thiếu mốc xác minh",
    "VERIFIED": "Đã lưu mốc xác minh",
}


def prompt_restart(window, controller):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMessageBox

    def decide(prompt):
        if window._close_pending:
            return None
        _, tickets = prompt
        with controller.owner.connect() as queue:
            jobs = [queue.job(t.job_id) for t in tickets]
            pending = [json.loads(j["snapshot"]) for j in jobs if not j["finished"]]
        if not pending:
            return None
        from dataclasses import asdict
        from pathlib import Path
        compatible = all(spec["runtime"] == asdict(controller.owner.runtime) for spec in pending)
        box = QMessageBox(window)
        box.setWindowTitle("Hàng đợi lọc ảnh")
        first = Path(pending[0]["root"]["path"]).name
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(f"Còn {len(pending)} thư mục chưa lọc xong, bắt đầu từ {first}.")
        stages = [recovery_stage(j) for j in jobs if not j["finished"]]
        details = [f"{label} ({stages.count(stage)})" for stage, label in RECOVERY_LABELS.items() if stage in stages]
        if any(stage in ("SCAN", "VERIFY") for stage in stages):
            compatible = False
            message = ("Không thể xác minh thư mục nguồn. Chọn Để sau để hủy riêng thẻ này rồi thêm lại. "
                       "Hủy sẽ bỏ tất cả thư mục chưa xong.")
        elif not compatible:
            message = "Phiên bản hoặc mô hình đã đổi. Hãy hủy và thêm lại."
        else:
            message = "Tiếp tục sẽ quét lại và đối chiếu các thư mục dở dang. Các phiên đã lưu được giữ nguyên."
        box.setInformativeText(" · ".join(details) + "\n" + message)
        resume = box.addButton("Tiếp tục", QMessageBox.ButtonRole.AcceptRole)
        resume.setEnabled(compatible)
        cancel = box.addButton("Hủy", QMessageBox.ButtonRole.DestructiveRole)
        later_button = box.addButton("Để sau", QMessageBox.ButtonRole.RejectRole)
        box.setEscapeButton(later_button)
        box.exec()
        if compatible and box.clickedButton() is resume:
            return True
        if box.clickedButton() is cancel:
            return False
        return None

    # QueueSession is the sole dispatcher, also after a restart decision.
    controller.recover(decide, deliver=False)
