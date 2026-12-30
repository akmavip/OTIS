"""Storage overview and explicit cleanup, outside the analysis pipeline."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog, QLabel, QMessageBox, QPushButton

from ..storage.maintenance import CACHE_LIMIT, MIB, maintain, usage


class StorageDialog(QDialog):
    finished_scan = Signal(str, str)

    def __init__(self, settings):
        super().__init__(settings)
        self.review = settings.review
        self.setWindowTitle("Quản lý bộ nhớ")
        from .theme import dialog_card, dialog_layout
        layout, footer = dialog_layout(self, 560, 416)
        usage_card = dialog_card(layout)
        self.summary = QLabel()
        self.summary.setMinimumHeight(110)
        usage_card.addWidget(self.summary)
        info = QLabel(
            "Tự dọn khi đóng OTIS\n"
            "Ảnh thu nhỏ tối đa 512 MB · Bộ nhớ đệm phân tích 1 GB\n"
            "Nhật ký tối đa 14 ngày và 100 MB\n\n"
            "Tự động xóa vĩnh viễn lịch sử lọc quá 30 ngày.\n"
            "Gu đã lưu, dữ liệu học gu và ảnh gốc được giữ nguyên.")
        info.setObjectName("studioHint")
        info.setWordWrap(True)
        layout.addWidget(info)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.clean = QPushButton("Dọn bộ nhớ đệm ngay…")
        self.clean.setAutoDefault(False)
        self.clean.clicked.connect(self.confirm)
        footer.addWidget(self.clean)
        footer.addStretch()
        self.done_button = QPushButton("Đóng")
        self.done_button.clicked.connect(self.reject)
        footer.addWidget(self.done_button)
        self.finished_scan.connect(self.show_result)
        self.scan(False)

    def reject(self):
        if self.done_button.isEnabled():
            super().reject()

    def confirm(self):
        if self.review._active_workers(include_source_card=True):
            self.status.setText("Vui lòng chờ các tác vụ hoàn tất.")
            return
        answer = QMessageBox.question(
            self, "Dọn bộ nhớ đệm", "Xóa ảnh thu nhỏ và dữ liệu phân tích có thể tạo lại? "
            "Dọn cả nhật ký quá hạn hoặc vượt giới hạn. Lần xem hoặc lọc lại tiếp theo có thể chậm hơn.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            self.scan(True)

    def scan(self, manual):
        root = self.review.session_store.root
        self.clean.setEnabled(False)
        self.done_button.setEnabled(False)
        self.status.setText("Đang dọn bộ nhớ đệm…" if manual else "Đang tính dung lượng…")

        def work():
            try:
                skipped = maintain(root, manual=True) if manual else 0
                sizes = usage(root)
                lines = [f"{k.replace('Cache', 'Bộ nhớ đệm')}     {v / MIB:,.1f} MB" for k, v in sizes.items()]
                lines.append(f"Tổng     {sum(sizes.values()) / MIB:,.1f} MB")
                note = "Đã dọn bộ nhớ đệm." if manual else ""
                if skipped:
                    note = f"Có {skipped} mục chưa dọn được. Hãy thử lại khi ổ đĩa đủ chỗ và tệp không bị khóa."
                if sizes["Cache phân tích"] > CACHE_LIMIT:
                    note += " Bộ nhớ đệm vượt mức 1 GB. OTIS giữ lại dữ liệu để tiếp tục phiên dở dang."
                self.finished_scan.emit("\n".join(lines), note)
            except Exception:
                self.finished_scan.emit("", "Không thể hoàn tất. Hãy kiểm tra quyền truy cập thư mục dữ liệu.")
        from .folder_queue_controller import pool_work
        pool_work("cleanup", work, reject=lambda: self.finished_scan.emit("", "Không thể cấp quyền dọn bộ nhớ."))

    def show_result(self, summary, note):
        self.summary.setText(summary)
        self.status.setText(note)
        self.clean.setEnabled(bool(summary))
        self.done_button.setEnabled(True)
