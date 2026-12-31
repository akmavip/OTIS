"""Short user-facing errors. Keep the original diagnostic for reports."""

import logging
import re
import sqlite3


def profile_message(error):
    """Keep developer codes out of Gu dialogs and re-filter notices."""
    message = str(error)
    for code, explanation in (
        ("INVALID_SETTING:delivery_selector_version", "Gu lọc không tương thích. Hãy chọn lại gu."),
        ("INVALID_SETTING:keep_budget_version", "Thiết lập giới hạn ảnh không hợp lệ. Hãy kiểm tra lại."),
        ("V10_AUTOMATIC_REVIEW", "Không thể hoàn tất việc phân loại ảnh. Hãy thử lại."),
        ("INVALID_SETTING", "Thiết lập gu không hợp lệ. Hãy kiểm tra lại."),
    ):
        if code in message:
            logging.getLogger(__name__).warning("Gu: %s", message)
            return explanation
    if isinstance(error, (OSError, sqlite3.Error)):
        return "Không thể đọc hoặc lưu dữ liệu. Hãy kiểm tra ổ đĩa và quyền truy cập."
    if re.search(r"(?i:\b(?:v[0-9]+|r[23]|phase 2)\b)|\b[A-Z]{2,}_[A-Z_]+\b", message):
        logging.getLogger(__name__).warning("Gu: %s", message)
        return "Không thể xử lý dữ liệu của phiên. Hãy thử lại."
    return message


def analysis_message(message: str) -> str:
    if message.startswith("MODEL_HEALTH_BLOCKED:"):
        return ("Không thể bắt đầu lọc vì một mô hình bắt buộc chưa sẵn sàng. "
                "Kiểm tra bộ cài và thư mục models, sau đó thử lại.")
    if "V10_AUTOMATIC_REVIEW" in message or "INVALID_SETTING" in message:
        return profile_message(message)
    return message


def transfer_message(error: Exception) -> str:
    code = str(error)
    hint = {
        "DESTINATION_NOT_WRITABLE": "Không thể ghi vào thư mục đích. Kiểm tra quyền ghi hoặc chọn thư mục khác.",
        "DESTINATION_EXISTS": "Thư mục đích đã có tệp cùng tên. Chọn thư mục khác để tránh ghi đè.",
        "CASEFOLD_DESTINATION_COLLISION": "Có tệp trùng tên tại đích khi bỏ qua chữ hoa và chữ thường.",
    }.get(code)
    return f"{hint} ({code})" if hint else code
