"""A modal progress surface that remains alive until its worker has stopped."""
from PySide6.QtWidgets import QDialog, QLabel, QProgressBar, QPushButton

from .theme import dialog_layout, motion_enabled


class EvidenceValidationDialog(QDialog):
    def __init__(self, worker, parent=None):
        super().__init__(parent)
        self.worker = worker
        self.setWindowTitle("Kiểm tra dữ liệu ảnh")
        layout, footer = dialog_layout(self, 480, 212, filter_controls=True)
        self.setModal(True)
        self.message = QLabel(
            "Đang kiểm tra ảnh nguồn và thông tin mô hình trước khi áp dụng cài đặt…")
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        self.progress.setVisible(motion_enabled())
        self.progress.setAccessibleName("Tiến trình kiểm tra dữ liệu ảnh")
        layout.addWidget(self.progress)
        self.cancel_button = QPushButton("Hủy")
        self.cancel_button.setAccessibleName("Hủy kiểm tra dữ liệu ảnh")
        self.cancel_button.clicked.connect(self.request_cancel)
        footer.addStretch()
        footer.addWidget(self.cancel_button)
        self.cancel_button.setFocus()

    def request_cancel(self):
        self.worker.cancel()
        self.message.setText("Đang dừng kiểm tra…")
        self.cancel_button.setEnabled(False)

    def reject(self):
        # Esc, close and Cancel request interruption. Terminal worker signals
        # close this dialog; no QWidget or QThread is destroyed while running.
        self.request_cancel()
