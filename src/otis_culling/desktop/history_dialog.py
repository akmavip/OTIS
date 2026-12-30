"""Open, relink or forget a saved analysis without modifying its source files."""
from __future__ import annotations

import os
from pathlib import Path
import sqlite3

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMessageBox, QPushButton, QVBoxLayout

from ..storage.session_catalog import SessionCatalog, SessionEntry
from .background_tasks import Toast
from .detail_overlay import DetailOverlay
from .accessibility import windows_high_contrast
from .theme import STUDIO, ThemeTokens, dialog_header, review_style


class HistoryList(QListWidget):
    openRequested = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not event.isAutoRepeat():
                self.openRequested.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class HistoryDialog(DetailOverlay):
    def __init__(self, catalog: SessionCatalog, parent=None):
        super().__init__(parent, None)
        self.catalog = catalog
        self.selected_entry: SessionEntry | None = None
        self.setWindowTitle("Lịch sử lọc ảnh")
        self.resize(650, 500)
        self.panel.setObjectName("historyPanel")
        theme = ThemeTokens.high_contrast() if windows_high_contrast() else STUDIO
        self.panel.setStyleSheet(review_style(theme) + """
            QListWidget::item {padding:8px;}
            QPushButton#forgetHistory {background:#5B2B35; border-color:#D98282;}
            QPushButton#forgetHistory:hover:enabled {background:#78363E;}
        """)
        # The scrim handles the dismissal sequence. The panel and descendants,
        # including child file pickers, stay interactive.
        self._blank.remove(self.panel)
        self.watch_background()
        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.addLayout(dialog_header(self, movable=False))
        warning = QLabel(
            "Khi đóng OTIS, các phiên lọc đã tạo quá 30 ngày sẽ tự động bị xóa vĩnh viễn. "
            "Ảnh gốc, Gu đã lưu và dữ liệu học Gu vẫn được giữ lại.")
        warning.setObjectName("studioWarning")
        warning.setWordWrap(True)
        layout.addWidget(warning)
        self.runs_list = HistoryList()
        self.runs_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.runs_list.setAccessibleName("Các phiên lọc ảnh đã lưu")
        self.runs_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.runs_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.runs_list.openRequested.connect(self.reopen_selected)
        self.runs_list.itemDoubleClicked.connect(self._reopen_clicked)
        layout.addWidget(self.runs_list, 1)
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.forget_button = QPushButton("Xóa")
        self.forget_button.setObjectName("forgetHistory")
        self.forget_button.setAutoDefault(False)
        self.forget_button.setDefault(False)
        self.forget_button.clicked.connect(self.forget_selected)
        buttons.addWidget(self.forget_button)
        layout.addLayout(buttons)
        self.toast = Toast(self.panel)
        self.runs_list.itemSelectionChanged.connect(self._update_actions)
        self.refresh()
        self.runs_list.setFocus(Qt.FocusReason.OtherFocusReason)

    @staticmethod
    def _roots(entry):
        return (("JPG", "jpg_root", entry.source_root), ("RAW", "raw_root", entry.raw_root))

    @classmethod
    def _missing_roots(cls, entry, *, check_access=False):
        missing = []
        for role, parameter, root in cls._roots(entry):
            if root is None:
                continue
            try:
                if check_access:
                    with os.scandir(root):
                        pass
                elif not root.is_dir():
                    missing.append((role, parameter, root))
            except OSError:
                missing.append((role, parameter, root))
        return missing

    def refresh(self, run_id=None):
        current = self.runs_list.currentItem()
        prior = current.text() if current and not run_id and not self.current_entry() else None
        selected = set(self._selected_run_ids()) if run_id else set()
        self.runs_list.clear()
        selected_row = 0
        for entry in self.catalog.list_runs():
            missing = self._missing_roots(entry)
            root = entry.source_root or entry.raw_root
            shown_path = str(root) if root is not None else "Không rõ đường dẫn nguồn"
            prefix = "Thiếu nguồn · " if missing else ""
            label = (
                f"{prefix}{entry.created_at_utc[:16]} · {entry.total} ảnh · "
                f"Đạt {entry.kept} · Bỏ + dự phòng {entry.rejected} · Cần duyệt {entry.review_count}\n{shown_path}"
            )
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, entry.run_id)
            item.setData(Qt.ItemDataRole.UserRole + 1, str(root) if root is not None else "")
            item.setToolTip("\n".join(f"{role} · {path}" for role, _, path in self._roots(entry) if path))
            if entry.run_id == run_id:
                selected_row = self.runs_list.count()
            self.runs_list.addItem(item)
        from ..storage.folder_queue import cancelled_history
        for stamp, data, processed, total in cancelled_history(self.catalog.connection):
            item = QListWidgetItem(
                f"Đã hủy · {stamp[:16]} · {processed}/{total or '…'} ảnh · Chỉ xem\n"
                f"{data['folder']} · {data['gu']}")
            if item.text() == prior:
                selected_row = self.runs_list.count()
            item.setToolTip("Đã hủy theo yêu cầu. Không có kết quả để mở.")
            self.runs_list.addItem(item)
        if self.runs_list.count():
            self.runs_list.setCurrentRow(selected_row)
            if run_id in selected and len(selected) > 1:
                for i in range(self.runs_list.count()):
                    item = self.runs_list.item(i)
                    item.setSelected(item.data(Qt.ItemDataRole.UserRole) in selected)
        self._update_actions()

    def _selected_run_ids(self):
        return tuple(key for item in self.runs_list.selectedItems()
                     if (key := item.data(Qt.ItemDataRole.UserRole)))

    def _update_actions(self, *_):
        count = len(self._selected_run_ids())
        self.forget_button.setEnabled(bool(count))
        self.forget_button.setText(f"Xóa ({count})" if count > 1 else "Xóa")

    def copy_selected_path(self, item=None) -> bool:
        item = item if item is not None else self.runs_list.currentItem()
        path = item.data(Qt.ItemDataRole.UserRole + 1) if item is not None else None
        if not path:
            return False
        QGuiApplication.clipboard().setText(path)
        self.toast.show_notice("Đã sao chép đường dẫn.")
        return True

    def current_entry(self) -> SessionEntry | None:
        item = self.runs_list.currentItem()
        if item is not None and item.data(Qt.ItemDataRole.UserRole):
            try:
                return self.catalog._entry(item.data(Qt.ItemDataRole.UserRole))
            except ValueError:
                pass
        return None

    def selected_missing_source(self) -> bool:
        entry = self.current_entry()
        return entry is not None and bool(self._missing_roots(entry, check_access=True))

    def _reopen_clicked(self, item):
        self.runs_list.setCurrentItem(item)
        self.reopen_selected()

    def reopen_selected(self):
        entry = self.current_entry()
        if entry is None:
            return
        missing = self._missing_roots(entry, check_access=True)
        if missing:
            from .folder_queue_controller import run_command
            def relink():
                if self.current_entry() == entry and self.relink_selected(entry, missing):
                    self.selected_entry = self.catalog._entry(entry.run_id)
                    self.accept()
            run_command(self, "relink", relink)
            return
        self.selected_entry = entry
        self.accept()

    def relink_selected(self, entry=None, missing=None) -> bool:
        entry = entry if entry is not None else self.current_entry()
        if entry is None:
            return False
        if missing is None:
            missing = self._missing_roots(entry, check_access=True)
        if not missing:
            return False
        general = getattr(self.parent(), "general_settings_dialog", None)
        if general is not None and not general.verification_enabled():
            QMessageBox.warning(self, "Chưa xác minh nguồn",
                                "Hãy bật Xác thực ảnh để nối lại phiên có bằng chứng SHA-256.")
            return False
        replacements = {}
        for role, parameter, _ in missing:
            selected = QFileDialog.getExistingDirectory(self, f"Nối lại nguồn {role}", str(Path.home()))
            if not selected:
                return False
            replacements[parameter] = Path(selected)
        try:
            current = self.catalog._entry(entry.run_id)
            if self._roots(current) != self._roots(entry):
                raise ValueError("Nguồn của phiên đã thay đổi. Hãy mở lại lịch sử.")
            from ..workflows.folder_scope import reserve_action
            with reserve_action(self.catalog.connection, (entry.source_root, entry.raw_root),
                                run_id=entry.run_id, targets=replacements.values()):
                self.catalog.relink(entry.run_id, **replacements)
        except (OSError, ValueError, sqlite3.Error) as exc:
            QMessageBox.warning(self, "Không thể nối nguồn", "Không thể xác minh đường dẫn mới. " + str(exc))
            return False
        self.refresh(entry.run_id)
        return True

    def forget_selected(self):
        run_ids = self._selected_run_ids()
        if not run_ids:
            return
        answer = QMessageBox.question(
            self, "Xóa phiên khỏi lịch sử",
            f"Xóa {len(run_ids)} phiên đã chọn khỏi lịch sử? Ảnh nguồn vẫn được giữ nguyên.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            from ..storage.transactions import atomic_write
            from ..workflows.folder_scope import guard_catalog
            try:
                with atomic_write(self.catalog.connection):
                    for key in run_ids:
                        entry = self.catalog._entry(key)
                        guard_catalog(self.catalog.connection, (entry.source_root, entry.raw_root), run_id=key)
                    for key in run_ids:
                        if not self.catalog.forget(key):
                            raise ValueError("Lịch sử đã thay đổi. Hãy mở lại danh sách.")
            except (OSError, ValueError, sqlite3.Error) as exc:
                QMessageBox.warning(self, "Không thể xóa phiên", str(exc))
                return
            self.refresh()
