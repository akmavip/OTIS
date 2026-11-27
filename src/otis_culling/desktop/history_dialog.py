"""CM13 local history viewer for stored sessions and missing-source diagnostics."""
from __future__ import annotations

from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QDialog,QFileDialog,QHBoxLayout,QLabel,QListWidget,QMessageBox,
    QPushButton,QVBoxLayout
)

from ..storage.session_catalog import SessionCatalog,SessionEntry


class HistoryDialog(QDialog):
    def __init__(self, catalog:SessionCatalog, parent=None):
        super().__init__(parent)
        self.catalog=catalog
        self.setWindowTitle("Lịch sử lọc ảnh")
        self.resize(650,500)
        self.setStyleSheet(
            "QDialog{background:#14171c;color:#e9edf6;}"
            "QListWidget{background:#20252d;color:#f0f2f6;}"
            "QPushButton{background:#2b3446;color:#fff;border:1px solid #505b70;padding:8px;}"
        )
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel("Các phiên đã phân tích (chỉ xóa lịch sử, không xóa ảnh gốc)"))
        self.runs_list=QListWidget()
        self.runs_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.runs_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        layout.addWidget(self.runs_list,1)
        buttons=QHBoxLayout()
        self.open_button=QPushButton("Mở kết quả")
        self.open_button.clicked.connect(self.reopen_selected)
        self.forget_button=QPushButton("Bỏ khỏi lịch sử")
        self.forget_button.clicked.connect(self.forget_selected)
        self.relink_button=QPushButton("Nối lại thư mục nguồn")
        self.relink_button.clicked.connect(self.relink_selected)
        self.close_button=QPushButton("Đóng")
        self.close_button.clicked.connect(self.reject)
        buttons.addWidget(self.open_button)
        buttons.addWidget(self.forget_button)
        buttons.addWidget(self.relink_button)
        self.copy_path_button = QPushButton("Sao chép đường dẫn")
        self.copy_path_button.clicked.connect(self.copy_selected_path)
        buttons.addWidget(self.copy_path_button)
        buttons.addStretch()
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)
        advanced = QHBoxLayout()
        self.organization_button = QPushButton("Gộp / tách nhiều nguồn…")
        self.organization_button.setAccessibleName("Xem trước gộp hoặc tách nhiều nguồn")
        self.organization_button.clicked.connect(self.open_organization)
        self.preferences_button = QPushButton("Lựa chọn đã học…")
        self.preferences_button.setAccessibleName("Xem lựa chọn đã học của dự án")
        self.preferences_button.clicked.connect(self.open_preferences)
        advanced.addWidget(self.organization_button)
        advanced.addWidget(self.preferences_button)
        advanced.addStretch()
        layout.addLayout(advanced)
        self.selected_entry:SessionEntry|None=None
        self.runs_list.currentItemChanged.connect(self._update_actions)
        self.refresh()

    def refresh(self):
        self.runs_list.clear()
        for entry in self.catalog.list_runs():
            missing=(
                (entry.source_root is not None and not entry.source_root.is_dir()) or
                (entry.raw_root is not None and not entry.raw_root.is_dir())
            )
            root = entry.source_root or entry.raw_root
            name = (root.name or str(root)) if root is not None else "(không rõ nguồn)"
            label = ("Thiếu nguồn · " if missing else "") + (
                f"{name} · {entry.created_at_utc[:16]} · {entry.total} ảnh · "
                f"Đạt {entry.kept} · Lỗi {entry.rejected} · Cần duyệt {entry.review_count}"
            )
            from PySide6.QtWidgets import QListWidgetItem
            item=QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole,entry.run_id)
            item.setToolTip(str(root) if root is not None else "")
            self.runs_list.addItem(item)
        available = bool(self.runs_list.count())
        self.organization_button.setEnabled(available)
        self.preferences_button.setEnabled(available)
        self.copy_path_button.setEnabled(available)
        if available:
            self.runs_list.setCurrentRow(0)
        self._update_actions()

    def _update_actions(self, *_):
        entry = self.current_entry()
        selected = entry is not None
        self.open_button.setEnabled(selected)
        self.forget_button.setEnabled(selected)
        self.preferences_button.setEnabled(selected)
        self.copy_path_button.setEnabled(selected and bool(entry.source_root or entry.raw_root))
        self.relink_button.setEnabled(selected and self.selected_missing_source())

    def copy_selected_path(self) -> bool:
        entry = self.current_entry()
        root = entry and (entry.source_root or entry.raw_root)
        if root is None:
            return False
        QGuiApplication.clipboard().setText(str(root))
        return True

    def open_organization(self):
        from .organization_dialog import MultiRootOrganizationDialog
        MultiRootOrganizationDialog(self.catalog, self).exec()

    def open_preferences(self):
        entry = self.current_entry()
        if entry is not None:
            from .preferences_dialog import PreferencesDialog
            PreferencesDialog(self.catalog, entry.run_id, self).exec()

    def current_entry(self)->SessionEntry|None:
        selected=self.runs_list.currentItem()
        if selected is None:
            return None
        run_id=selected.data(Qt.ItemDataRole.UserRole)
        return next((e for e in self.catalog.list_runs()
                     if e.run_id==run_id),None)

    def selected_missing_source(self)->bool:
        entry=self.current_entry()
        if entry is None:
            return False
        return bool(
            (entry.source_root is not None and not entry.source_root.is_dir()) or
            (entry.raw_root is not None and not entry.raw_root.is_dir())
        )

    def reopen_selected(self):
        entry=self.current_entry()
        if entry is None:
            return
        if self.selected_missing_source():
            QMessageBox.warning(
                self,"Thiếu nguồn ảnh",
                "Ổ đĩa hoặc thư mục của phiên đã lưu không còn truy cập được. "
                "Hãy nối lại ổ hoặc chọn một thư mục gốc hợp lệ."
            )
            return
        self.selected_entry=entry
        self.accept()

    def relink_selected(self)->bool:
        entry=self.current_entry()
        if entry is None or not self.selected_missing_source():
            return False
        replacements = {}
        for role, root, parameter in (
            ("JPG", entry.source_root, "jpg_root"),
            ("RAW", entry.raw_root, "raw_root"),
        ):
            if root is None or root.is_dir():
                continue
            selected = QFileDialog.getExistingDirectory(
                self, "Nối lại nguồn " + role, str(Path.home())
            )
            if not selected:
                return False
            replacements[parameter] = Path(selected)
        try:
            self.catalog.relink(entry.run_id, **replacements)
        except (OSError,ValueError) as exc:
            QMessageBox.warning(
                self,"Không thể nối nguồn",
                "Đường dẫn mới không khớp dữ liệu đã lưu: "+str(exc)
            )
            return False
        self.refresh()
        for index in range(self.runs_list.count()):
            item=self.runs_list.item(index)
            if item.data(Qt.ItemDataRole.UserRole)==entry.run_id:
                self.runs_list.setCurrentRow(index)
                break
        return True

    def forget_selected(self):
        entry=self.current_entry()
        if entry is None:
            return
        answer=QMessageBox.question(
            self,"Bỏ lịch sử",
            "Chỉ xóa phiên khỏi danh sách, không xóa ảnh nguồn. Tiếp tục?",
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if answer!=QMessageBox.StandardButton.Yes:
            return
        self.catalog.forget(entry.run_id)
        self.refresh()
