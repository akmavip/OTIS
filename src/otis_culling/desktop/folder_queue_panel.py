"""Workflow 3 folder picker and durable queue views. No gallery of provisional photos."""
from dataclasses import replace
from pathlib import Path
import sqlite3
from uuid import uuid4

from PySide6.QtCore import QEasingCurve, QDir, QObject, QPropertyAnimation, Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QFileSystemModel, QFrame, QHBoxLayout, QLabel, QListWidget,
    QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QTreeView, QVBoxLayout, QWidget,
)

from ..workflows.folder_queue import Snapshot
from ..workflows.folder_run import prepare_settings
from ..workflows.folder_scope import guard_window
from .background_tasks import queue_problem
from .folder_queue_controller import RECOVERY_LABELS, start_worker


_ACTION = {"withdraw": "Rút khỏi hàng đợi", "cancel": "Hủy lọc…", "hide": "Đóng thẻ", None: "Đang hủy"}
_ACTIVE_STATES = frozenset(("WAITING", "RUNNING", "YIELDED", "INTERRUPTED", "CANCEL_REQUESTED"))
_STATE = {"WAITING": "Đang chờ", "RUNNING": "Đang lọc", "YIELDED": "Nhường thao tác chính",
          "INTERRUPTED": "Đã gián đoạn", "CANCEL_REQUESTED": "Đang hủy",
          "CANCELLED": "Đã hủy", "FAILED": "Lỗi", "DONE": "Hoàn tất"}
_PHASE = {"SCAN": "Chuẩn bị", "SCANNING": "Quét", "VERIFY": "Xác minh",
          "ANALYZING": "Phân tích", "GROUPING": "Gom nhóm", "SAVING": "Đang lưu"}
_STYLE = """
QFrame#folderQueue { background:transparent; border:0; }
QDialog#folderPicker { background:#191e25; border:1px solid #424b57; border-radius:8px; }
QLabel { color:#dce3ec; background:transparent; font:12px 'Segoe UI'; }
QLabel#queueTitle { color:#f2d399; font:700 13px 'Segoe UI'; }
QPushButton { background:#2a323d; color:#e6ebf3; border:1px solid #475362; border-radius:5px;
              padding:4px 9px; font:600 12px 'Segoe UI'; }
QPushButton:hover, QPushButton:focus, QComboBox:focus { border-color:#edcb84; color:#ffdf9e; }
QPushButton:disabled { color:#929eac; }
QPushButton#filterBatch { background:#ebc888; color:#201c16; padding:6px 20px; }
QTreeView, QListWidget, QComboBox, QAbstractItemView { background:#20262f; color:#ecf0f6;
              selection-background-color:#55452d; border:1px solid #404956; border-radius:4px; padding:4px; }
QWidget#queueRows, QScrollArea { background:transparent; border:none; }
QFrame#queueRow { background:transparent; border-radius:4px; }
QProgressBar { background:#404956; border:0; border-radius:2px; }
QProgressBar::chunk { background:#edcb84; border-radius:2px; }
"""


def _label(text="", name=""):
    label = QLabel(text)
    label.setObjectName(name)
    label.setTextFormat(Qt.TextFormat.PlainText)
    return label


class FolderPicker(QDialog):
    def __init__(self, window, runtime):
        super().__init__(window)
        self.setObjectName("folderPicker")
        self.setWindowTitle("Lọc nhiều thư mục")
        self.setStyleSheet(_STYLE)
        self.resize(680, 555)
        self.runtime = runtime
        self.batch_id = uuid4().hex
        self.snapshots = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.addWidget(_label("Chọn thư mục · Giữ Ctrl hoặc Shift để chọn nhiều", "queueTitle"))
        self.tree = QTreeView()
        self.tree.setAccessibleName("Thư mục nguồn")
        self.files = QFileSystemModel(self.tree)
        self.files.setReadOnly(True)
        self.files.setFilter(QDir.Filter.AllDirs | QDir.Filter.Drives | QDir.Filter.NoDotAndDotDot)
        self.files.setRootPath("")
        self.tree.setModel(self.files)
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tree.setHeaderHidden(True)
        for col in range(1, self.files.columnCount()):
            self.tree.hideColumn(col)
        layout.addWidget(self.tree, 3)
        controls = QHBoxLayout()
        self.mode = QComboBox()
        self.mode.setAccessibleName("Loại ảnh của thư mục được thêm")
        self.mode.addItem("Chọn loại ảnh…", None)
        self.mode.addItem("JPG + RAW đi kèm", "JPG_PLUS_RAW")
        self.mode.addItem("RAW độc lập", "RAW_ONLY")
        controls.addWidget(self.mode)
        add = QPushButton("Thêm thư mục đã chọn")
        add.clicked.connect(self._add)
        controls.addWidget(add)
        controls.addStretch()
        remove = QPushButton("Bỏ khỏi danh sách")
        remove.clicked.connect(self._remove)
        controls.addWidget(remove)
        layout.addLayout(controls)
        self.items = QListWidget()
        self.items.setAccessibleName("Thứ tự lọc, loại ảnh và Gu đã chốt")
        self.items.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.items.setTextElideMode(Qt.TextElideMode.ElideRight)
        layout.addWidget(self.items, 2)
        footer = QHBoxLayout()
        self.note = _label("Có thể thêm từ vị trí khác. Mỗi thư mục là một phiên riêng.")
        self.note.setWordWrap(True)
        footer.addWidget(self.note, 1)
        close = QPushButton("Đóng")
        close.clicked.connect(self.reject)
        footer.addWidget(close)
        self.submit = QPushButton("Lọc")
        self.submit.setObjectName("filterBatch")
        self.submit.clicked.connect(self._submit)
        self.submit.setEnabled(False)
        footer.addWidget(self.submit)
        layout.addLayout(footer)

    def _remove(self):
        index = self.items.currentRow()
        if index >= 0:
            self.items.takeItem(index)
            self.snapshots.pop(index)
            self.submit.setEnabled(bool(self.snapshots))

    def _add(self):
        mode = self.mode.currentData()
        rows = self.tree.selectionModel().selectedRows(0)
        if not rows or not mode:
            self.note.setText("Chọn thư mục và loại ảnh trước khi thêm.")
            return
        w = self.parentWidget()
        general = w.general_settings_dialog
        try:
            settings = prepare_settings(
                replace(w.settings, workflow_version=3, source_mode=mode), w.session_store.load_settings(),
                configure=w.profiles.configure_run, studio=w.session_catalog.preferences.studio.for_new_analysis,
                fresh=False, resume_cached=False)
            settings = replace(settings, verify_images=general.verification_enabled())
        except (ValueError, OSError, sqlite3.Error):
            self.note.setText("Không đọc được cài đặt hoặc Gu.")
            return
        skipped = []
        held = [s.folder() for s in self.snapshots]
        for row in rows:
            path = Path(self.files.filePath(row))
            try:
                if w.session_catalog.db_path.is_relative_to(path):
                    skipped.append(f"{path} · chứa dữ liệu ứng dụng")
                    continue
                snap = Snapshot.freeze(path, settings, self.runtime, auto=general.performance_auto(),
                                       max_resources=general.performance_max_resources())
                folder = snap.folder()
                if any(folder.overlaps(other) for other in held):
                    skipped.append(f"{path} · trùng hoặc lồng nhau")
                    continue
            except (OSError, ValueError):
                skipped.append(f"{path} · không xác minh được nguồn")
                continue
            held.append(folder)
            self.snapshots.append(snap)
            verification = "Xác thực bật" if settings.verify_images else "Xác thực tắt"
            text = f"{path.name or path}  ·  {self.mode.currentText()}  ·  {settings.decision_policy['name']}  ·  {verification}"
            self.items.addItem(text + "\n" + str(path))
            self.items.item(self.items.count() - 1).setToolTip(str(path))
        self.note.setText(f"{len(self.snapshots)} thư mục · Lọc theo thứ tự trong danh sách.")
        self.submit.setEnabled(bool(self.snapshots))
        if skipped:
            QMessageBox.warning(self, "Thư mục đã bỏ qua", "\n".join(skipped))

    def _submit(self):
        if not self.snapshots:
            return
        self.submit.setEnabled(False)
        try:
            self.parentWidget().folder_queue_session.enqueue(self.batch_id, self.snapshots)
        except (ValueError, OSError, RuntimeError, sqlite3.Error) as exc:
            self.note.setText("Không thể thêm. Kiểm tra thư mục đang được sử dụng hoặc bị trùng.")
            self.note.setToolTip(str(exc))
            self.submit.setEnabled(True)
            return
        self.accept()


class QueueButton(QPushButton):
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not event.isAutoRepeat():
                self.click()
            return
        super().keyPressEvent(event)


class QueueRow(QFrame):
    action = Signal(object)
    opened = Signal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("queueRow")
        self.setMinimumHeight(26)
        body = QHBoxLayout(self)
        body.setContentsMargins(6, 1, 4, 1)
        body.setSpacing(5)
        self.name = _label()
        self.name.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        body.addWidget(self.name, 1)
        self.status = _label()
        self.status.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        body.addWidget(self.status, 1)
        self.bar = QProgressBar()
        self.bar.setFixedSize(56, 4)
        self.bar.setTextVisible(False)
        body.addWidget(self.bar)
        self.open = QueueButton("Mở")
        self.open.clicked.connect(lambda: self.opened.emit(self.card.run_id))
        self.open.setFixedHeight(23)
        body.addWidget(self.open)
        self.x = QueueButton("×")
        self.x.setFixedSize(23, 23)
        self.x.setStyleSheet("padding:0; font:15px 'Segoe UI';")
        self.x.pressed.connect(self._capture)
        self.x.clicked.connect(lambda: self.action.emit(self.pressed_card))
        body.addWidget(self.x)

    def _capture(self):
        self.pressed_card = self.card

    def render(self, card):
        self.card = card
        mode = {"RAW_ONLY": "RAW", "JPG_PLUS_RAW": "JPG"}.get(card.mode, "")
        title = "  ·  ".join(filter(None, (card.folder, card.gu, mode)))
        self.name.setText(title)
        self.name.setToolTip("\n".join(filter(None, (title, card.path))))
        self.open.setVisible(bool(card.run_id))
        self.open.setAccessibleName("Mở kết quả " + title)
        action = card.intent[1]
        self.x.setEnabled(action is not None)
        self.x.setToolTip(_ACTION[action])
        self.x.setAccessibleName(_ACTION[action] + " " + card.folder)
        detail = _STATE[card.state]
        if card.state == "RUNNING":
            detail = _PHASE.get(card.phase, detail)
            if card.ticket.attempt > 1:
                detail += " · quét lại sau khi tiếp tục"
        elif card.state == "FAILED":
            detail += " · " + queue_problem(card.reason)
        elif card.state in ("YIELDED", "INTERRUPTED") or (card.paused and card.state == "WAITING"):
            detail = RECOVERY_LABELS[card.recovery]
            if card.recovery in ("SCAN", "VERIFY"):
                detail += " · Hủy và thêm lại"
            elif card.paused:
                detail += " · Chờ xác nhận tiếp tục"
            else:
                detail += " · Nhường thao tác chính"
        if card.total is not None or card.processed:
            detail += f"  ·  {card.processed}/{card.total or '…'} ảnh"
        if card.percent is not None:
            detail += f"  ·  {card.percent}%"
            self.bar.setValue(card.percent)
        self.bar.setVisible(card.percent is not None)
        if card.scan_codes:
            detail += "  ·  Có cảnh báo"
        self.status.setText(detail)
        self.status.setToolTip("\n".join(filter(None, (detail, card.reason, *card.scan_codes))))
        self.bar.setAccessibleName(title + " " + detail)
        self.status.setStyleSheet("color:" + {"DONE": "#82d5ac", "FAILED": "#ff998e",
                                              "RUNNING": "#f1cf91"}.get(card.state, "#b3c1d1"))


class QueuePanel(QFrame):
    """Keep row widgets stable through progress changes and modal confirms."""
    action = Signal(object)
    opened = Signal(str)

    def __init__(self, window):
        super().__init__(window)
        self.setObjectName("folderQueue")
        self.setStyleSheet(_STYLE)
        self.setMaximumWidth(470)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self._hide_animation = None
        self._show_animation = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 1, 4, 1)
        layout.setSpacing(2)
        top = QHBoxLayout()
        self.title = _label("Hàng đợi", "queueTitle")
        top.addWidget(self.title, 1)
        self.toggle = QueueButton("Thu gọn")
        self.toggle.setCheckable(True)
        self.toggle.toggled.connect(self._collapse)
        top.addWidget(self.toggle)
        layout.addLayout(top)
        self.notice = _label()
        self.notice.setWordWrap(True)
        self.notice.hide()
        layout.addWidget(self.notice)
        self.pending = QueueButton()
        self.pending.hide()
        layout.addWidget(self.pending)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setAccessibleName("Tiến độ từng thư mục")
        content = QWidget()
        content.setObjectName("queueRows")
        self.rows = QHBoxLayout(content)
        self.rows.setContentsMargins(0, 0, 3, 0)
        self.rows.setSpacing(4)
        self.rows.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.scroll.setWidget(content)
        layout.addWidget(self.scroll)
        self.widgets = {}
        self.hide()

    def _animate_visibility(self, visible):
        animation = self._hide_animation or self._show_animation
        if animation is not None:
            animation.stop()
            if animation is self._hide_animation:
                self._hide_animation = None
            if animation is self._show_animation:
                self._show_animation = None
        if visible:
            if self.isVisible() and self._hide_animation is None:
                self.setMaximumHeight(16777215)
                return
            self.setMaximumHeight(0)
            self.show()
            target = max(28, self.sizeHint().height())
            animation = QPropertyAnimation(self, b"maximumHeight", self)
            animation.setDuration(180)
            animation.setEasingCurve(QEasingCurve.Type.OutCubic)
            animation.setStartValue(0)
            animation.setEndValue(target)
            self._show_animation = animation
            animation.finished.connect(lambda: self.setMaximumHeight(16777215))
            animation.finished.connect(lambda: setattr(self, "_show_animation", None))
            animation.start()
        else:
            if self.isHidden():
                return
            animation = QPropertyAnimation(self, b"maximumHeight", self)
            animation.setDuration(180)
            animation.setEasingCurve(QEasingCurve.Type.InCubic)
            animation.setStartValue(max(28, self.height()))
            animation.setEndValue(0)
            self._hide_animation = animation
            def finish():
                self.hide()
                self.setMaximumHeight(16777215)
                self._hide_animation = None
            animation.finished.connect(finish)
            animation.start()

    def sizeHint(self):
        size = super().sizeHint()
        size.setWidth(400)
        return size

    def _collapse(self, collapsed):
        self.toggle.setText("Mở rộng" if collapsed else "Thu gọn")
        self.scroll.setVisible(not collapsed and bool(self.widgets))

    def render(self, cards, message=""):
        cards = tuple(card for card in cards if card.state in _ACTIVE_STATES)
        if not cards and not message and self.pending.isHidden():
            for row in self.widgets.values():
                self.rows.removeWidget(row)
                row.hide()
                row.deleteLater()
            self.widgets.clear()
            self._animate_visibility(False)
            return
        keys = {card.ticket.job_id for card in cards}
        for key in self.widgets.keys() - keys:
            row = self.widgets.pop(key)
            self.rows.removeWidget(row)
            row.hide()
            row.deleteLater()
        for card in cards:
            key = card.ticket.job_id
            if key not in self.widgets:
                row = QueueRow()
                row.opened.connect(self.opened)
                row.action.connect(self.action)
                self.widgets[key] = row
                self.rows.addWidget(row)
            self.widgets[key].render(card)
        self.title.setText(f"Hàng đợi  ·  {len(cards)} thư mục" if cards else "Hàng đợi")
        self.notice.setText(message)
        self.notice.setVisible(bool(message))
        self.toggle.setVisible(bool(cards))
        self._collapse(self.toggle.isChecked())
        height = 30
        self.scroll.setFixedHeight(height)
        self._animate_visibility(bool(cards or message or not self.pending.isHidden()))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        toast = getattr(self.window(), "notification_toast", None)
        if toast and toast.isVisible():
            QTimer.singleShot(0, toast.reposition)


class RuntimeCheck(QThread):
    """Hash model bytes only on demand, off the GUI thread under a foreground lease."""
    def __init__(self, window):
        super().__init__(window)
        self.settings = replace(window.settings, workflow_version=3)
        self.runtime = None

    def run(self):
        from ..models.health import blocking_problems, check_model_health
        from ..workflows.folder_queue import Runtime
        try:
            health = check_model_health(self.settings, probe=False)
            if not blocking_problems(health):
                self.runtime = Runtime.from_health(health)
        except (OSError, ValueError, RuntimeError, ImportError):
            self.runtime = None


class QueueSession(QObject):
    """One GUI reader and notification pump for the lifetime of this catalog."""
    def __init__(self, window, queue, controller):
        super().__init__(window)
        self.window, self.queue, self.controller = window, queue, controller
        self.panel = window.folder_queue_panel
        self.panel.action.connect(self.act)
        self.panel.opened.connect(self.open_result)
        self.panel.pending.clicked.connect(self._retry_open)
        self.requested = None
        self.build = None
        self.worker = None
        self._stamp = None
        self._cards = ()
        self._notice_failed = False
        self._recovering = False
        self.timer = QTimer(self)
        self.timer.setInterval(300)
        self.timer.timeout.connect(self.refresh)
        self.timer.start()

    def refresh(self, *, force=False):
        w, q = self.window, self.queue
        if w._close_pending:
            self.timer.stop()
            return
        if q.owner.blocked or self.controller.work.blocked:
            self.timer.stop()
            w.otis_actions.menu_actions["queue"].setEnabled(False)
            self.panel.render(self._cards, "Đã dừng hàng đợi. Hãy đóng và mở lại ứng dụng để kiểm tra.")
            return
        try:
            stamp = (q.db.execute("PRAGMA data_version").fetchone()[0], w._active_catalog_run_id,
                     w.height() < 760, self.controller.work.delay)
            if force or stamp != self._stamp:
                self._cards = tuple(q.cards())
                self._stamp = stamp
                message = ""
                if any(c.state in ("YIELDED", "INTERRUPTED") and c.recovery in ("SCAN", "VERIFY")
                       for c in self._cards):
                    message = "Chưa đủ mốc đối chiếu nguồn. Hãy hủy thẻ thiếu mốc và thêm lại thư mục."
                elif any(c.state == "YIELDED" for c in self._cards):
                    message = ("Đang chờ thao tác chính kết thúc. Sẽ quét lại khi rảnh."
                               if stamp[-1] == 10 else "Đang nhường tài nguyên. Sẽ quét lại khi rảnh.")
                if w._active_catalog_run_id and any(c.intent[1] != "hide" for c in self._cards):
                    try:
                        guard_window(w)
                    except (OSError, ValueError):
                        message = "Phiên đang mở chỉ cho xem trong lúc thư mục còn trong hàng đợi."
                self.panel.render(self._cards, message)
            # Only committed notifications enter the existing UI signal path.
            # Never call TaskManager.notify here: it would insert a second row.
            if not self._notice_failed and q.db.execute(
                    "SELECT 1 FROM folder_outbox_v1 WHERE delivered=0 AND payload IS NOT NULL LIMIT 1").fetchone():
                try:
                    event = q.deliver_next()
                except sqlite3.Error:
                    # Leave the outbox intact for recovery, without freezing
                    # progress, the writer, or the independent history view.
                    self._notice_failed = True
                    w.task_manager.notificationWarning.emit("Mở lại OTIS để kiểm tra thông báo hàng đợi.")
                else:
                    if event:
                        w.task_manager.taskFinished.emit(dict(event, queue_event=True))
            if self._notice_failed and self._stamp != getattr(self, "_last_history_check", None):
                self._last_history_check = self._stamp
                w.otis_actions.refresh_history()
            # Catch an enqueue concurrent with the preceding drain's last read.
            if q.owner.runtime and not self._recovering and not self.controller.busy() and q.next_ticket():
                self.controller.start()
        except (ValueError, RuntimeError, sqlite3.Error, OSError):
            self.timer.stop()
            w.otis_actions.menu_actions["queue"].setEnabled(False)
            self.panel.render(self._cards, "Không cập nhật được hàng đợi. Hãy mở lại để kiểm tra.")

    def act(self, card):
        action = card.intent[1]
        if action is None:
            return
        if action == "cancel":
            answer = QMessageBox.question(self.window, "Hủy lọc", f"Hủy lọc thư mục {card.folder}?",
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                          QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                return
        try:
            self.controller.cancel(card.ticket, intent=card.intent)
        except ValueError:
            self.window.status_label.setText("Trạng thái đã thay đổi. Hãy kiểm tra lại thẻ.")
        except (OSError, RuntimeError, sqlite3.Error):
            self.window.status_label.setText("Chưa xác nhận được yêu cầu. Hãy kiểm tra lại hàng đợi.")
        self.refresh(force=True)

    def _build_ready(self):
        if self.build is None or not self.timer.isActive():
            return False
        if not self.build.current():
            from .folder_queue_controller import disable_queue
            disable_queue(self.window, "Bản dựng hoặc biên nhận đã thay đổi. Hãy mở lại OTIS.")
            self.build = None
            return False
        return True

    def enqueue(self, batch_id, snapshots):
        if self.window._close_pending or not self.queue.owner.runtime or not self._build_ready():
            raise RuntimeError("QUEUE_UNAVAILABLE")
        jobs = self.queue.enqueue(batch_id, snapshots, start=True)
        if len(jobs) != len(snapshots):
            accepted = {self.queue.job(t.job_id)["position"] for t in jobs}
            skipped = [s.folder().path for i, s in enumerate(snapshots) if i not in accepted]
            QMessageBox.information(self.window, "Bỏ qua thư mục trùng hoặc đang dùng", "\n".join(skipped))
        self.panel.toggle.setChecked(False)
        self.refresh(force=True)

    def open_result(self, run_id):
        self.window._activate_notification(dict(kind="analysis", status="COMMITTED", run_id=run_id))

    def defer_open(self, entry):
        self.requested = entry.run_id
        path = entry.source_root or entry.raw_root
        self.panel.pending.setText("Mở khi rảnh · " + (path.name if path else entry.run_id[:8]))
        self.panel.pending.setToolTip("Bấm để mở lại khi thao tác hiện tại đã kết thúc.")
        self.panel.pending.show()
        self.refresh(force=True)

    def _retry_open(self):
        if self.requested:
            run_id = self.requested
            self.clear_request()
            self.open_result(run_id)

    def clear_request(self):
        if self.requested:
            self.requested = None
            self.panel.pending.hide()
            self._stamp = None

    def prepare(self, *, pick=False):
        w = self.window
        if w._close_pending or self.worker is not None or not self._build_ready():
            return
        if self.queue.owner.runtime:
            self._resume_or_pick(pick)
            return
        self._previous_status = w.status_label.text()
        w.status_label.setText("Đang kiểm tra mô hình cho hàng đợi…")
        self.worker = RuntimeCheck(w)
        self.worker.finished.connect(lambda: self._ready(pick), Qt.ConnectionType.QueuedConnection)
        start_worker(self.worker, "queue-models")

    def _ready(self, pick):
        w = self.window
        worker, self.worker = self.worker, None
        worker.deleteLater()
        if w._close_pending or not self._build_ready():
            return
        if worker.runtime is None or worker.runtime.build != self.build.commit:
            w.status_label.setText("Chưa xác minh được mô hình. Không thể bắt đầu hàng đợi.")
            return
        if w.status_label.text() == "Đang kiểm tra mô hình cho hàng đợi…":
            w.status_label.setText(self._previous_status)
        self.queue.owner.runtime = worker.runtime
        self._resume_or_pick(pick)

    def _resume_or_pick(self, pick):
        w = self.window
        try:
            from .folder_queue_controller import prompt_restart
            if any(c.paused and c.intent[1] != "hide" for c in self.queue.cards()):
                self._recovering = True
                try:
                    prompt_restart(w, self.controller)
                finally:
                    self._recovering = False
        except (ValueError, OSError, RuntimeError, sqlite3.Error):
            self.queue.owner.blocked = True
        self.refresh(force=True)
        if pick and self.timer.isActive() and not w._close_pending:
            self._pick()

    def _pick(self):
        dialog = FolderPicker(self.window, self.queue.owner.runtime)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()


class BuildCheck(QThread):
    build = None

    def run(self):
        from ..workflows.queue_receipt import verify_queue_build
        self.build = verify_queue_build()


def install_queue(window, owner, lifetime):
    """Check the running executable under a lease before offering Start or Resume."""
    from ..workflows.folder_scope import foreground_folders
    from .folder_queue_controller import FolderQueueController, disable_queue, enable_queue

    action = window.otis_actions.menu_actions["queue"]
    action.setEnabled(False)
    action.setToolTip("Đang xác minh bản dựng cho hàng đợi…")
    check = BuildCheck(window)

    def finished():
        build = check.build
        check.deleteLater()
        if window._close_pending:
            return
        try:
            # Keep previous cards and undelivered notices accessible even
            # when this build cannot start or resume an analysis.
            session = None
            pending = ()
            if build or window.session_catalog.connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='folder_jobs_v1'").fetchone():
                owner.initialize()
                queue = lifetime.enter_context(owner.connect())
                pending = queue.pending_restart()
                controller = FolderQueueController(owner, occupied=foreground_folders)
                session = window.folder_queue_session = QueueSession(window, queue, controller)
                session.refresh(force=True)
            if enable_queue(window, session, build) and pending:
                QTimer.singleShot(0, session.prepare)
        except (OSError, RuntimeError, ValueError, sqlite3.Error):
            disable_queue(window, "Không thể mở hàng đợi. Hãy kiểm tra lịch sử và mở lại OTIS.")

    check.finished.connect(finished, Qt.ConnectionType.QueuedConnection)
    start_worker(check, "queue-build")
