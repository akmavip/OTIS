"""Short user-facing errors. Keep the original diagnostic for reports."""


def analysis_message(message: str) -> str:
    if message.startswith("MODEL_HEALTH_BLOCKED:"):
        return ("Không thể bắt đầu lọc vì một mô hình bắt buộc chưa sẵn sàng. "
                "Kiểm tra bộ cài và thư mục models, sau đó thử lại.")
    return message


def transfer_message(error: Exception) -> str:
    code = str(error)
    hint = {
        "DESTINATION_NOT_WRITABLE": "Không thể ghi vào thư mục đích. Kiểm tra quyền ghi hoặc chọn thư mục khác.",
        "DESTINATION_EXISTS": "Thư mục đích đã có tệp cùng tên. Chọn thư mục khác để tránh ghi đè.",
        "CASEFOLD_DESTINATION_COLLISION": "Có tệp trùng tên tại đích khi bỏ qua chữ hoa và chữ thường.",
    }.get(code)
    return f"{hint} ({code})" if hint else code
