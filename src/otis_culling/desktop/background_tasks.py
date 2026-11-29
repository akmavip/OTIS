"""GUI-thread ownership of confirmed COPY plans and persistent notifications.

The copy service remains authoritative for file verification and journals.
Locks protect concurrent in-process operations until native worker completion.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import logging
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

from PySide6.QtCore import QObject, QSize, Qt, Signal, Slot

from ..storage.transactions import atomic_write
from ..transfers.journal import TornJournal, read_events, validate_transaction_id
from ..transfers.preflight import _reject_reparse
from .transfer_dialog import CopyWorker

LOG = logging.getLogger(__name__)


def _path_key(value):
    path = Path(value)
    if not path.is_absolute():
        raise ValueError("ABSOLUTE_JOB_PATH_REQUIRED")
    _reject_reparse(path)
    return Path(os.path.normcase(str(path.resolve(strict=False))))


def _overlap(a, b):
    return a == b or a.is_relative_to(b) or b.is_relative_to(a)


@dataclass(frozen=True)
class JobPaths:
    reads: frozenset[Path]
    writes: frozenset[Path]
    transactions: frozenset[str] = frozenset()

    def __iter__(self):
        yield self.reads
        yield self.writes

    def conflicts(self, other):
        return bool(self.transactions & other.transactions or
                    any(_overlap(a, b) for a in self.writes for b in other.reads | other.writes) or
                    any(_overlap(a, b) for a in self.reads for b in other.writes))


def job_paths(plan) -> JobPaths:
    """Include all source roots and aggregate/child destinations, never string prefixes."""
    reads, writes, transactions = set(), set(), set()
    pending = [plan]
    while pending:
        current = pending.pop()
        tx_id = current.tx_id
        validate_transaction_id(tx_id)
        if tx_id in transactions:
            raise ValueError("DUPLICATE_TRANSACTION_ID")
        transactions.add(tx_id)
        for name in ("source_root", "raw_root"):
            root = getattr(current, name, None)
            if root is not None:
                reads.add(_path_key(root))
        writes.add(_path_key(current.dest_root))
        pending.extend(getattr(current, "plans", ()))
    if not reads or not writes:
        raise ValueError("MISSING_JOB_ROOTS")
    return JobPaths(frozenset(reads), frozenset(writes), frozenset(transactions))


def _recovery_paths(plan_or_paths):
    if hasattr(plan_or_paths, "dest_root"):
        paths = job_paths(plan_or_paths)
        return JobPaths(frozenset(), paths.reads | paths.writes, paths.transactions)
    if isinstance(plan_or_paths, (str, os.PathLike)):
        plan_or_paths = (plan_or_paths,)
    writes = frozenset(_path_key(value) for value in plan_or_paths)
    if not writes:
        raise ValueError("MISSING_RECOVERY_ROOTS")
    return JobPaths(frozenset(), writes)


@dataclass(frozen=True)
class _Job:
    id: str
    worker: object
    plan: object
    run_id: str | None
    journal_root: Path


class TaskManager(QObject):
    taskFinished = Signal(dict)
    notificationWarning = Signal(str)

    def __init__(self, connection: sqlite3.Connection, parent=None):
        super().__init__(parent)
        self.connection = connection
        self._jobs = {}
        self._locks = {}
        self._accepting = True
        with atomic_write(connection):
            connection.execute("""CREATE TABLE IF NOT EXISTS otis_notifications(
                id INTEGER PRIMARY KEY, job_id TEXT, kind TEXT NOT NULL,
                status TEXT NOT NULL, dest TEXT, run_id TEXT, diagnostic TEXT,
                copied INTEGER, created_utc TEXT NOT NULL,
                read INTEGER NOT NULL DEFAULT 0)""")

    def running(self) -> bool:
        # Queued finished handling must complete before the database can close.
        return bool(self._jobs or self._locks)

    def active_jobs(self) -> tuple:
        return tuple(job.worker for job in self._jobs.values())

    def stop_accepting(self):
        self._accepting = False

    def _conflicts(self, paths):
        return any(paths.conflicts(held) for held in self._locks.values())

    def conflicts(self, plan_or_paths) -> bool:
        try:
            paths = (job_paths(plan_or_paths) if hasattr(plan_or_paths, "dest_root")
                     else _recovery_paths(plan_or_paths))
            return self._conflicts(paths)
        except (OSError, ValueError, TypeError, AttributeError):
            return True

    def conflicts_read(self, roots) -> bool:
        try:
            paths = JobPaths(frozenset(_path_key(root) for root in roots if root is not None),
                             frozenset())
            return self._conflicts(paths)
        except (OSError, ValueError, TypeError):
            return True

    def reserve_recovery(self, job_id: str, plan_or_paths) -> bool:
        if not self._accepting or not job_id or job_id in self._locks:
            return False
        try:
            paths = _recovery_paths(plan_or_paths)
            if self._conflicts(paths):
                return False
        except (OSError, ValueError, TypeError, AttributeError):
            return False
        self._locks[job_id] = paths
        return True

    def release_recovery(self, job_id: str) -> None:
        if job_id not in self._jobs:
            self._locks.pop(job_id, None)

    def submit_copy(self, plan, journal_root: Path, *, run_id: str | None) -> str | None:
        if not self._accepting or getattr(plan, "mode", "COPY") != "COPY":
            return None
        try:
            snapshot = deepcopy(plan)
            paths = job_paths(snapshot)
            if self._conflicts(paths):
                return None
            journal_root = Path(journal_root)
            _path_key(journal_root)
        except (OSError, ValueError, TypeError, AttributeError):
            return None
        job_id = uuid4().hex
        worker = None
        try:
            worker = CopyWorker(snapshot, journal_root, self)
            self._locks[job_id] = paths
            self._jobs[job_id] = _Job(job_id, worker, snapshot, run_id, journal_root)
            worker.finished.connect(self._worker_finished, Qt.ConnectionType.QueuedConnection)
            worker.start()
            return job_id
        except Exception:
            LOG.exception("COPY worker launch failed")
            # A started worker must keep its lock until finished.
            if worker is not None and worker.isRunning():
                return job_id
            self._jobs.pop(job_id, None)
            self._locks.pop(job_id, None)
            if worker is not None:
                worker.deleteLater()
            return None

    @staticmethod
    def _verified_partial(job, published):
        # A failed outcome can contain paths published before their verification.
        verified = set()
        known = set(published)
        children = getattr(job.plan, "plans", ()) or (job.plan,)
        for child in children:
            try:
                events = read_events(job.journal_root, child.tx_id)
            except TornJournal as exc:
                events = exc.events
            except (OSError, ValueError, TypeError):
                continue
            for row in events:
                member = row.get("member")
                if row.get("stage") != "ITEM_VERIFIED" or not isinstance(member, str):
                    continue
                try:
                    relative = (child.dest_root / member).relative_to(job.plan.dest_root).as_posix()
                except ValueError:
                    continue
                if relative in known:
                    verified.add(relative)
        return len(verified)

    @Slot()
    def _worker_finished(self):
        worker = self.sender()
        job = next((job for job in self._jobs.values() if job.worker is worker), None)
        if job is None or worker.isRunning():
            return
        try:
            outcome = worker.outcome
            status = str(getattr(outcome, "status", "UNKNOWN"))
            published = tuple(getattr(outcome, "copied", ()) or ())
            diagnostic = str(getattr(outcome, "diagnostic", "") or "")
            if outcome is None:
                diagnostic = "WORKER_FINISHED_WITHOUT_OUTCOME"
            # A partial result lists published paths, not necessarily fully verified
            # files. Keep that distinction visible; never offer its destination.
            count = len(published) if status == "COMMITTED" else self._verified_partial(job, published)
            if status != "COMMITTED" and published:
                diagnostic = (diagnostic + f"; published={len(published)}; journal_verified={count}").strip("; ")
            event = self.notify(kind="copy", status=status, run_id=job.run_id,
                                dest=str(job.plan.dest_root) if status == "COMMITTED" else None,
                                diagnostic=diagnostic, job_id=job.id, copied=count)
        finally:
            self._jobs.pop(job.id, None)
            self._locks.pop(job.id, None)
            worker.deleteLater()
        self.taskFinished.emit(event)

    def notify(self, *, kind: str, status: str, run_id: str | None,
               dest: str | None = None, diagnostic: str = "", job_id: str | None = None,
               copied: int = 0) -> dict:
        event = dict(id=None, job_id=job_id, kind=kind, status=status,
                     dest=dest if status == "COMMITTED" else None, run_id=run_id,
                     diagnostic=diagnostic, copied=int(copied),
                     created_utc=datetime.now(timezone.utc).isoformat(), read=False)
        try:
            with atomic_write(self.connection):
                cursor = self.connection.execute(
                    """INSERT INTO otis_notifications(job_id,kind,status,dest,run_id,diagnostic,copied,created_utc,read)
                       VALUES (?,?,?,?,?,?,?,?,0)""",
                    tuple(event[k] for k in ("job_id","kind","status","dest","run_id",
                                            "diagnostic","copied","created_utc")))
                event["id"] = cursor.lastrowid
        except sqlite3.Error as exc:
            # The copy journal is authoritative even if this secondary DB fails.
            event["id"] = None
            event["notification_error"] = str(exc)
            LOG.exception("Notification write failed; transaction status is unchanged")
            self.notificationWarning.emit(str(exc))
        return event

    def notifications(self, limit: int = 20) -> list[dict]:
        try:
            cursor = self.connection.execute(
                """SELECT id,job_id,kind,status,dest,run_id,diagnostic,copied,created_utc,read
                   FROM otis_notifications ORDER BY id DESC LIMIT ?""", (max(0, int(limit)),))
            fields = [item[0] for item in cursor.description]
            return [dict(zip(fields, row)) for row in cursor]
        except sqlite3.Error:
            LOG.exception("Notification read failed")
            return []

    def unread_count(self) -> int:
        try:
            return int(self.connection.execute(
                "SELECT COUNT(*) FROM otis_notifications WHERE read=0").fetchone()[0])
        except sqlite3.Error:
            LOG.exception("Notification count failed")
            return 0

    def mark_read(self, notification_id: int) -> None:
        try:
            with atomic_write(self.connection):
                self.connection.execute("UPDATE otis_notifications SET read=1 WHERE id=?", (notification_id,))
        except sqlite3.Error as exc:
            LOG.exception("Notification mark-read failed")
            self.notificationWarning.emit(str(exc))


# Widgets consume only notification snapshots, never mutable transfer settings.
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QFrame, QLabel, QMenu, QPushButton, QToolButton, QVBoxLayout, QWidgetAction


def notification_text(event):
    kind, status = event.get("kind"), event.get("status")
    if kind == "copy":
        if status == "COMMITTED":
            dest = event.get("dest") or ""
            copied = f"Đã sao chép {event.get('copied', 0)} tệp"
            return f"{copied} vào {Path(dest).name or dest}." if dest else f"{copied}."
        if status == "PARTIAL":
            return "Sao chép chưa hoàn tất. Mở Khôi phục để kiểm tra."
        return "Không thể hoàn tất sao chép. Mở Khôi phục để kiểm tra."
    if kind == "refilter":
        return "Đã lọc lại từ dữ liệu đã lưu." if status == "COMMITTED" else "Lọc lại chưa hoàn tất."
    if kind == "analysis":
        return "Đã phân tích và lưu kết quả." if status == "COMMITTED" else "Phân tích chưa hoàn tất."
    return "Tác vụ đã hoàn tất." if status == "COMMITTED" else "Tác vụ chưa hoàn tất."


class Toast(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("otisTaskToast")
        self.setStyleSheet(
            "QFrame#otisTaskToast {background:#202a35; border:1px solid #8e7750; border-radius:7px;}"
            "QLabel {color:#e5e9ef; background:transparent;}"
        )
        self.label = QLabel(self)
        self.label.setTextFormat(Qt.TextFormat.PlainText)
        self.label.setWordWrap(True)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 9, 12, 9)
        layout.addWidget(self.label)
        self._callback = None
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(4000)
        self.timer.timeout.connect(self.dismiss)
        self.hide()

    def reposition(self):
        parent = self.parentWidget()
        if parent is None:
            return
        self.setFixedWidth(max(1, min(360, parent.width() - 32)))
        self.adjustSize()
        self.move(max(0, parent.width() - self.width() - 16),
                  max(0, parent.height() - self.height() - 16))

    def show_notice(self, message, callback=None):
        self._callback = callback
        self.label.setText(message)
        self.setAccessibleName(message)
        self.reposition()
        self.show()
        self.raise_()
        self.timer.start()

    def dismiss(self):
        self.timer.stop()
        self._callback = None
        self.hide()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            callback = self._callback
            self.dismiss()
            if callback is not None:
                callback()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class NotificationBell(QToolButton):
    activated = Signal(dict)
    _NOTICE_WIDTH = 328

    def __init__(self, tasks, parent=None):
        super().__init__(parent)
        from .otis_shell import icon

        self.tasks = tasks
        self.setObjectName("otisNotificationBell")
        self.setFixedSize(42, 32)
        self.setIcon(icon("bell", "#ecd39f"))
        self.setIconSize(QSize(18, 18))
        self.setStyleSheet("""
            QToolButton#otisNotificationBell { background:#20242c; border:1px solid #343b47; border-radius:5px; }
            QToolButton#otisNotificationBell:hover { background:#2d333d; }
            QToolButton#otisNotificationBell:focus { border:2px solid #e9cb8a; }
            QToolButton::menu-indicator { image:none; width:0; }
        """)
        self.badge = QLabel(self)
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.badge.setStyleSheet(
            "color:#211a0d; background:#edcb84; border-radius:6px; font:700 9px 'Segoe UI';"
        )
        self.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(self)
        menu.setToolTipsVisible(True)
        menu.setStyleSheet("""
            QMenu {background:#20252d; border:1px solid #39424f; padding:4px 8px; menu-scrollable:1;}
            QMenu::item:disabled {color:#b5becb;}
        """)
        self.setMenu(menu)
        menu.aboutToShow.connect(self._populate)
        self.refresh()

    def refresh(self):
        count = self.tasks.unread_count()
        self.badge.setText(str(count) if count < 100 else "99+")
        width = max(13, self.badge.fontMetrics().horizontalAdvance(self.badge.text()) + 5)
        self.badge.setGeometry(self.width() - width - 1, 1, width, 13)
        self.badge.setVisible(count > 0)
        self.setAccessibleName(f"Thông báo, {count} chưa đọc")
        self.setToolTip(self.accessibleName())

    def _populate(self):
        menu = self.menu()
        menu.clear()
        heading = QLabel("Thông báo", menu)
        heading.setContentsMargins(12, 7, 12, 7)
        heading.setStyleSheet("color:#edf0f4; font:700 14px 'Segoe UI';")
        heading.setFixedWidth(self._NOTICE_WIDTH)
        heading_action = QWidgetAction(menu)
        heading_action.setEnabled(False)
        heading_action.setDefaultWidget(heading)
        menu.addAction(heading_action)
        notices = self.tasks.notifications(20)
        if not notices:
            menu.addAction("Chưa có thông báo").setEnabled(False)
        for event in notices:
            self._add_notice(menu, event)

    def _add_notice(self, menu, event):
        title = {"copy": "Chuyển ảnh Đạt", "refilter": "Lọc lại", "analysis": "Phân tích ảnh"}.get(
            event.get("kind"), "Tác vụ")
        content = notification_text(event)
        path = event.get("dest") or ""
        try:
            time = datetime.fromisoformat(event["created_utc"]).astimezone().strftime("%d/%m/%Y %H:%M")
        except (KeyError, TypeError, ValueError):
            time = "—"
        read = bool(event.get("read"))
        status = "Đã đọc" if read else "Chưa đọc"
        button = QPushButton(menu)
        button.setAccessibleName(f"{title}, {status}")
        button.setAccessibleDescription("\n".join(filter(None, (content, path, time))))
        button.setToolTip(button.accessibleDescription())
        button.setProperty("unread", not read)
        button.setStyleSheet("""
            QPushButton {background:#252b34; border:1px solid #35404d; border-radius:5px; margin:4px 0;}
            QPushButton[unread="true"] {background:#302a20; border-color:#806a43;}
            QPushButton:hover, QPushButton:focus {border-color:#e9cb8a;}
            QLabel {color:#e2e7ef; background:transparent; font:12px 'Segoe UI';}
            QLabel#noticeHeading {font:700 13px 'Segoe UI';}
            QLabel#noticeTime {color:#b5becb; font:11px 'Segoe UI';}
        """)
        layout = QVBoxLayout(button)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(3)
        for text, role in ((title, "noticeHeading"), (content, "noticeMessage"),
                           (path, "noticePath"), (f"{time} · {status}", "noticeTime")):
            if not text:
                continue
            label = QLabel(button)
            label.setObjectName(role)
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            label.ensurePolished()
            elide = Qt.TextElideMode.ElideMiddle if role == "noticePath" else Qt.TextElideMode.ElideRight
            label.setText(label.fontMetrics().elidedText(text, elide, self._NOTICE_WIDTH - 24))
            layout.addWidget(label)
        # QMenu reserves the widget's size hint; QPushButton measures its own
        # (empty) text. Reserve the space the child labels actually require.
        button.setFixedSize(self._NOTICE_WIDTH, layout.totalSizeHint().height())
        action = QWidgetAction(menu)
        action.setText(title)
        action.setToolTip(button.toolTip())
        action.setDefaultWidget(button)
        action.triggered.connect(lambda checked=False: self._open_notice(event))
        button.clicked.connect(action.trigger)
        menu.addAction(action)

    def _open_notice(self, event):
        self.menu().close()
        self.activated.emit(event)
