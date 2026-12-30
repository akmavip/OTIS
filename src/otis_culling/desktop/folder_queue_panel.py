"""Workflow 3 folder picker and durable queue views. No gallery of provisional photos."""
from dataclasses import replace
from pathlib import Path
import sqlite3
from uuid import uuid4

from PySide6.QtCore import QDir, QEvent, QObject, QPoint, Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QFileSystemModel, QFrame, QHBoxLayout, QLabel, QListWidget,
    QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QTreeView, QVBoxLayout, QWidget,
)

from ..workflows.folder_queue import Snapshot
from ..workflows.folder_run import prepare_settings
from ..workflows.folder_scope import guard_window
from .background_tasks import queue_problem
from .folder_queue_controller import RECOVERY_LABELS, start_worker
from .progress_page import speed_text
from .progress_visibility import PendingOpen, active_cards, queue_counts


_ACTION = {"withdraw": "Rút khỏi hàng đợi", "cancel": "Hủy lọc…", "hide": "Đóng thẻ", None: "Đang hủy"}
_ACTIVE_STATES = frozenset(("WAITING", "RUNNING", "YIELDED", "INTERRUPTED", "CANCEL_REQUESTED"))
_STATE = {"WAITING": "Đang chờ", "RUNNING": "Đang lọc", "YIELDED": "Nhường thao tác chính",
          "INTERRUPTED": "Đã gián đoạn", "CANCEL_REQUESTED": "Đang hủy",
          "CANCELLED": "Đã hủy", "FAILED": "Lỗi", "DONE": "Hoàn tất"}
_PHASE = {"SCAN": "Chuẩn bị", "SCANNING": "Quét", "VERIFY": "Xác minh",
          "ANALYZING": "Phân tích", "GROUPING": "Gom nhóm", "SAVING": "Đang lưu"}
_STYLE = """
QDialog#folderPicker { background:#191e25; border:1px solid #424b57; border-radius:8px; }
QLabel { color:#dce3ec; background:transparent; font:500 12px 'Segoe UI Variable'; }
QLabel#queueTitle { color:#f2d399; font:700 13px 'Segoe UI Variable'; }
QPushButton { background:#2a323d; color:#e6ebf3; border:1px solid #475362; border-radius:5px;
              padding:4px 9px; font:600 12px 'Segoe UI Variable'; }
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
            self._refresh_selection()

    def _refresh_selection(self):
        count = len(self.snapshots)
        self.note.setText("Thêm một thư mục nữa hoặc dùng Phân tích để lọc một thư mục." if count == 1 else
                          f"{count} thư mục · Lọc theo thứ tự trong danh sách." if count else
                          "Có thể thêm từ vị trí khác. Mỗi thư mục là một phiên riêng.")
        self.submit.setEnabled(count >= 2)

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
        self._refresh_selection()
        if skipped:
            QMessageBox.warning(self, "Thư mục đã bỏ qua", "\n".join(skipped))

    def _submit(self):
        if len(self.snapshots) < 2:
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


class PendingAlbum(QFrame):
    """Footer request independent of queue availability and notification storage."""

    def __init__(self, window):
        super().__init__(window)
        self.review = window
        self.request = PendingOpen()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        self.label = _label()
        self.label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.label.setMinimumWidth(74)
        layout.addWidget(self.label, 1)
        self.open_button = QueueButton("Mở")
        self.open_button.clicked.connect(self._open)
        cancel = QueueButton("Hủy")
        cancel.setAccessibleName("Hủy yêu cầu mở album")
        cancel.clicked.connect(self.clear_request)
        for button in (self.open_button, cancel):
            button.setFixedHeight(26)
            button.setStyleSheet("QPushButton {padding:2px 8px;}")
            layout.addWidget(button)
        self.setMaximumWidth(340)
        self.timer = QTimer(self)
        self.timer.setInterval(250)
        self.timer.timeout.connect(self._refresh)
        self.hide()

    def busy(self):
        return (self.review._close_pending or self.review._refilter_busy
                or QApplication.activeModalWidget() is not None or bool(self.review._other_history_workers()))

    def defer_open(self, entry):
        self.request.request(entry.run_id)
        path = entry.source_root or entry.raw_root
        self.album = (path.name or str(path)) if path else "Album"
        self.label.setToolTip(self.album)
        self._refresh()
        self.show()
        self.timer.start()

    def _refresh(self):
        busy = self.busy()
        self.label.setText(("Chờ mở · " if busy else "Sẵn sàng · ") + self.album)
        self.open_button.setVisible(not busy)

    def _open(self):
        run_id = self.request.take(busy=self.busy())
        if run_id:
            self.clear_request()
            self.review._activate_notification(dict(kind="analysis", status="COMMITTED", run_id=run_id))

    def clear_request(self):
        self.request.clear()
        self.timer.stop()
        self.hide()


class QueueRow(QFrame):
    action = Signal(object)
    opened = Signal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("queueRow")
        self.setMinimumHeight(30)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        body = QHBoxLayout(self)
        body.setContentsMargins(8, 2, 6, 2)
        body.setSpacing(6)
        self.name = _label()
        self.name.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        labels = QVBoxLayout()
        labels.setSpacing(2)
        labels.addWidget(self.name)
        body.addLayout(labels, 1)
        self.status = _label()
        self.status.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        labels.addWidget(self.status)
        self.bar = QProgressBar()
        self.bar.setFixedSize(96, 6)
        self.bar.setTextVisible(False)
        body.addWidget(self.bar)
        self.open = QueueButton("Mở")
        self.open.clicked.connect(lambda: self.opened.emit(self.card.run_id))
        self.open.setFixedHeight(24)
        body.addWidget(self.open)
        self.x = QueueButton("×")
        self.x.setFixedSize(25, 24)
        self.x.setStyleSheet("padding:0; font:500 15px 'Segoe UI Variable';")
        self.x.pressed.connect(self._capture)
        self.x.clicked.connect(lambda: self.action.emit(self.pressed_card))
        body.addWidget(self.x)

    def _capture(self):
        self.pressed_card = self.card

    def render(self, card, *, speed=None, origin="UNKNOWN"):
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
            if speed is not None:
                detail += "  ·  " + speed_text(speed, origin)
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
        else:
            self.bar.setValue(0)
        self.bar.setVisible(card.percent is not None)
        if card.scan_codes:
            detail += "  ·  Có cảnh báo"
        self.status.setText(detail)
        self.status.setToolTip("\n".join(filter(None, (detail, card.reason, *card.scan_codes))))
        self.bar.setAccessibleName(title + " " + detail)
        color = {"DONE": "#82C7A2", "FAILED": "#D98282", "RUNNING": "#D6B477"}.get(card.state, "#F0F0F0")
        if self.status.styleSheet() != "color:" + color:
            self.status.setStyleSheet("color:" + color)


class QueuePanel(QFrame):
    """The compact queue progress control and its footer disclosure."""
    action = Signal(object)
    opened = Signal(str)

    def __init__(self, window):
        super().__init__(window.centralWidget() if window.centralWidget() else window)
        self.window_ref = window
        self.setObjectName("folderQueue")
        self.setFixedWidth(224)
        self._expanded = False
        self._dismiss_button = None
        self._dismiss_end = QTimer(self)
        self._dismiss_end.setSingleShot(True)
        self._dismiss_end.timeout.connect(self._end_dismiss)
        self.widgets = {}
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.compact = QueueButton()
        self.compact.setObjectName("queueCompact")
        self.compact.setCursor(Qt.CursorShape.PointingHandCursor)
        self.compact.setFixedHeight(30)
        self.compact.setStyleSheet("""
            QPushButton#queueCompact {background:transparent; border:2px solid transparent; border-radius:8px;}
            QPushButton#queueCompact:focus {border-color:#3D8DCC;}
            QProgressBar {background:#343840; border:0; border-radius:3px;}
            QProgressBar::chunk {background:#D6B477; border-radius:3px;}
            QPushButton:hover QProgressBar {background:#626671;}
        """)
        layout.addWidget(self.compact)
        bar_layout = QHBoxLayout(self.compact)
        bar_layout.setContentsMargins(8, 0, 8, 0)
        self.compact_bar = QProgressBar()
        self.compact_bar.setFixedSize(120, 6)
        self.compact_bar.setTextVisible(False)
        self.compact_bar.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        bar_layout.addWidget(self.compact_bar)
        self.count = _label()
        self.count.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.count.setStyleSheet("color:#F0F0F0; font:500 12px 'Segoe UI Variable';")
        bar_layout.addWidget(self.count, 1)
        self.compact.clicked.connect(lambda: self._set_expanded(not self._expanded))

        # A floating sibling. Never insert the detail into the gallery layout.
        self.detail = QFrame(window.centralWidget())
        self.detail.setObjectName("folderQueueDetail")
        self.detail.setStyleSheet("""
            QFrame#folderQueueDetail {background:#252525; border:1px solid #444444; border-radius:8px;}
            QWidget#queueRows, QScrollArea {background:#252525; border:0;}
            QLabel {color:#F0F0F0; background:transparent; font:500 12px 'Segoe UI Variable';}
            QProgressBar {background:#343840; border:0; border-radius:3px;}
            QProgressBar::chunk {background:#D6B477; border-radius:3px;}
            QLabel#queueTitle {font:700 13px 'Segoe UI Variable'; color:#D6B477;}
            QPushButton {color:#F0F0F0; background:#303030; border:1px solid #343840;
                         border-radius:8px; padding:3px 8px;}
            QPushButton:hover {background:#33353B;}
            QPushButton:focus {border-color:#3D8DCC;}
            QPushButton:disabled {color:#9FA5AF;}
        """)
        detail_layout = QVBoxLayout(self.detail)
        detail_layout.setContentsMargins(7, 5, 7, 5)
        detail_layout.setSpacing(2)
        header = QHBoxLayout()
        header.addSpacing(26)
        self.detail_count = _label("", "queueTitle")
        self.detail_count.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(self.detail_count, 1)
        self.close_panel = QueueButton("−")
        self.close_panel.setObjectName("queueClose")
        self.close_panel.setFixedSize(26, 24)
        self.close_panel.setStyleSheet("""
            QPushButton {padding:0; font:500 16px 'Segoe UI Variable'; border:none; background:transparent;}
            QPushButton:hover, QPushButton:focus {color:#D6B477; background:#292C32;}
        """)
        self.close_panel.setAccessibleName("Thu gọn danh sách thư mục")
        self.close_panel.setToolTip("Thu gọn danh sách thư mục")
        self.close_panel.clicked.connect(lambda: self._set_expanded(False))
        header.addWidget(self.close_panel)
        detail_layout.addLayout(header)
        self.notice = _label()
        self.notice.setWordWrap(True)
        self.notice.hide()
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setMinimumHeight(0)
        self.scroll.setAccessibleName("Tiến trình từng thư mục")
        content = QWidget()
        content.setObjectName("queueRows")
        self.rows = QVBoxLayout(content)
        self.rows.setContentsMargins(0, 0, 0, 0)
        self.rows.setSpacing(3)
        self.rows.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.rows.addWidget(self.notice)
        self.scroll.setWidget(content)
        detail_layout.addWidget(self.scroll)
        self.detail.hide()
        self.hide()

    def eventFilter(self, obj, event):
        kind = event.type()
        if self._dismiss_button is not None:
            # PhotoGrid handles right release and Windows can send a separate
            # context event. Consume the rest of the click that closed the panel.
            if kind == QEvent.Type.MouseButtonRelease and event.button() == self._dismiss_button:
                self._dismiss_end.start(0)
                return True
            if kind in (QEvent.Type.ContextMenu, QEvent.Type.MouseMove):
                return True
            if kind in (QEvent.Type.MouseButtonPress, QEvent.Type.ApplicationDeactivate):
                self._end_dismiss()
            return False
        if kind in (QEvent.Type.Resize, QEvent.Type.Move) and obj in (self, self.detail.parentWidget()):
            self._position_detail()
        if isinstance(obj, QWidget) and obj.window() is self.window_ref:
            if kind == QEvent.Type.ShortcutOverride and event.key() == Qt.Key.Key_Escape:
                event.accept()
                return True
            if kind == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Escape:
                self._set_expanded(False)
                return True
            if kind in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonDblClick):
                pos = event.globalPosition().toPoint()
                if not any(widget.rect().contains(widget.mapFromGlobal(pos))
                           for widget in (self.detail, self.compact)):
                    self._dismiss_button = event.button()
                    self._set_expanded(False)
                    return True
        return False

    def _end_dismiss(self):
        self._dismiss_end.stop()
        self._dismiss_button = None
        if not self._expanded:
            QApplication.instance().removeEventFilter(self)

    def shutdown(self):
        self._expanded = False
        self._end_dismiss()
        self.detail.hide()

    def _position_detail(self):
        if not self._expanded:
            return
        parent = self.detail.parentWidget()
        width = min(380, parent.width() - 16)
        top = self.mapTo(parent, QPoint(0, 0)).y() - 6
        height = 40 + self.rows.sizeHint().height()
        if not self.notice.isHidden():
            height += max(0, self.notice.heightForWidth(width - 32) - self.notice.sizeHint().height())
        height = min(height, self.window_ref.height() * 2 // 5, top - 8)
        self.detail.setGeometry(parent.width() - width - 8, top - height, width, height)

    def _set_expanded(self, expanded):
        if self._expanded == bool(expanded):
            return
        self._expanded = bool(expanded)
        if expanded:
            QApplication.instance().installEventFilter(self)
        elif self._dismiss_button is None:
            QApplication.instance().removeEventFilter(self)
        self._position_detail()
        self.detail.setVisible(self._expanded)
        if expanded:
            self.detail.raise_()
            self.close_panel.setFocus(Qt.FocusReason.OtherFocusReason)
        if not expanded and self.isVisible():
            self.compact.setFocus(Qt.FocusReason.OtherFocusReason)
        self._update_caption()
        toast = getattr(self.window_ref, "notification_toast", None)
        if toast and toast.isVisible():
            QTimer.singleShot(0, toast.reposition)

    def _update_caption(self):
        action = "Thu gọn" if self._expanded else "Xem tiến trình"
        caption = " · ".join(filter(None, (action, self.compact_bar.accessibleName(), self.notice.text())))
        self.compact.setAccessibleName(caption)
        self.compact.setToolTip(caption)

    def _clear_rows(self):
        for row in self.widgets.values():
            self.rows.removeWidget(row)
            row.hide()
            row.deleteLater()
        self.widgets.clear()

    def render(self, cards, message="", progress=None):
        cards = tuple(cards)
        visible = tuple(card for card in cards if card.state in _ACTIVE_STATES or card.state in
                        ("DONE", "FAILED", "CANCELLED"))
        active = tuple(card for card in visible if card.state in _ACTIVE_STATES)
        terminal, total, value = queue_counts(visible)
        if not active:
            self._clear_rows()
            self.hide()
            if self._expanded:
                self._set_expanded(False)
            return
        keys = {card.ticket.job_id for card in visible}
        for key in self.widgets.keys() - keys:
            row = self.widgets.pop(key)
            self.rows.removeWidget(row)
            row.hide()
            row.deleteLater()
        for card in visible:
            key = card.ticket.job_id
            if key not in self.widgets:
                row = QueueRow()
                row.opened.connect(self.opened)
                row.action.connect(self.action)
                self.widgets[key] = row
                self.rows.addWidget(row)
            snapshot = progress if progress and progress.get("job_id") == key else None
            self.widgets[key].render(card,
                                     speed=snapshot.get("speed") if snapshot else None,
                                     origin=snapshot.get("origin", "UNKNOWN") if snapshot else "UNKNOWN")
        self.detail_count.setText(f"Tiến trình lọc · {terminal}/{total} thư mục")
        # Keep the same terminal/total metric. A static lead mark signals
        # activity at zero without inventing a percentage or starting a timer.
        self.count.setText(f"{value}% · {terminal}/{total}")
        self.compact_bar.setValue(value)
        self.compact_bar.setAccessibleName(self.detail_count.text())
        mark = "border-left:5px solid #D6B477;" if not value else ""
        if self.compact_bar.styleSheet() != mark:
            self.compact_bar.setStyleSheet(mark)
        self.notice.setText(message)
        self.notice.setVisible(bool(message))
        self.scroll.setVisible(bool(visible or message))
        self._update_caption()
        self._position_detail()
        if self.isHidden():
            self.show()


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
            message = "Đã dừng hàng đợi. Hãy đóng và mở lại ứng dụng để kiểm tra."
            self.panel.render(self._cards, message, self.controller.progress_snapshot())
            w.notification_toast.show_notice(message)
            return
        try:
            stamp = (q.db.execute("PRAGMA data_version").fetchone()[0], w._active_catalog_run_id,
                     w.height() < 760, self.controller.work.delay)
            if force or stamp != self._stamp:
                self._cards = active_cards(q.db, q.cards())
                self._stamp = stamp
                message = ""
                if any(c.state in ("YIELDED", "INTERRUPTED") and c.recovery in ("SCAN", "VERIFY")
                       for c in self._cards):
                    message = "Chưa đủ mốc đối chiếu nguồn. Hãy hủy thẻ thiếu mốc và thêm lại thư mục."
                elif any(c.state == "YIELDED" for c in self._cards):
                    message = ("Đang chờ thao tác chính kết thúc. Sẽ quét lại khi rảnh."
                               if stamp[-1] == 10 else "Đang nhường tài nguyên. Sẽ quét lại khi rảnh.")
                active = tuple(c for c in self._cards if c.state in _ACTIVE_STATES)
                failed = next((c for c in self._cards if c.state == "FAILED"), None)
                if failed and active:
                    message = f"{failed.folder} · {queue_problem(failed.reason)}. Đang chuyển sang thư mục tiếp theo."
                if w._active_catalog_run_id and any(c.intent[1] != "hide" for c in self._cards):
                    try:
                        guard_window(w)
                    except (OSError, ValueError):
                        message = "Phiên đang mở chỉ cho xem trong lúc thư mục còn trong hàng đợi."
                self.panel.render(self._cards, message, self.controller.progress_snapshot())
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
            message = "Không cập nhật được hàng đợi. Hãy mở lại để kiểm tra."
            self.panel.render(self._cards, message, self.controller.progress_snapshot())
            w.notification_toast.show_notice(message)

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
        self.panel._set_expanded(False)
        self.refresh(force=True)

    def open_result(self, run_id):
        self.window._activate_notification(dict(kind="analysis", status="COMMITTED", run_id=run_id))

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
