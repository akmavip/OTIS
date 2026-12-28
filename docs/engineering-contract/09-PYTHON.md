# 09 · Python và kiến trúc

[Contract v2.1](00-START-HERE.md) · [D019–D027](06-DECISION-REGISTRY.md) · [Kiểm tra](10-DELIVERY.md)

## D019–D021 · Viết mã dễ đọc

- Dùng [PEP 8](https://peps.python.org/pep-0008/) làm nền. Python 3.12, UTF-8, thụt bốn dấu cách, Ruff định dạng ở 100 cột, dấu nháy kép. Nhóm import theo thư viện chuẩn, bên thứ ba và nội bộ. Giữ import trì hoãn khi cần tránh nạp Qt hoặc model vào worker.
- Module, hàm, biến dùng `snake_case`, lớp dùng `PascalCase`, hằng dùng `UPPER_CASE`. Dùng tiền tố `_` cho chi tiết nội bộ. Tên lỗi kết thúc bằng `Error` khi phù hợp. Giữ phương thức Qt như `closeEvent`, tên khóa lưu và API cũ.
- Tên tiếng Anh rõ nghĩa trong code. Giao diện và hướng dẫn người dùng dùng tiếng Việt có dấu. Phân biệt số ảnh logic với số tệp vật lý, thời lượng với thời điểm, đơn vị giây với mili giây.
- Áp dụng [type hints](https://peps.python.org/pep-0484/) cho đầu vào và đầu ra công khai, dữ liệu qua worker và biên lưu trữ. Khai báo trường hợp thiếu bằng `T | None`. Kiểm tra thực tế dữ liệu từ JSON, SQLite và model. Chú thích kiểu không tự xác thực dữ liệu.
- Theo [PEP 257](https://peps.python.org/pep-0257/), dùng docstring tóm tắt trách nhiệm module, lớp và hàm công khai. Khi cần, dùng Google style với Args, Returns, Raises, điều kiện trước, tác dụng phụ và hành vi hủy. Bình luận giải thích lý do, giới hạn và quyết định khó thấy.

```python
def progress_percent(completed: int, total: int) -> int | None:
    """Return a whole percentage for a known batch size.

    Returns:
        None if the batch size is zero.

    Raises:
        ValueError: If the completed count falls outside the batch.
    """
    if not 0 <= completed <= total:
        raise ValueError("Invalid completed count")
    return 100 * completed // total if total else None
```

Ví dụ minh họa cách ghi hợp đồng hàm. Công thức tiến trình thực tế vẫn do mã hàng đợi quy định.

## D022 · Ranh giới trách nhiệm

[Kiến trúc](../architecture/README.md) mô tả hệ thống hiện tại. Với code mới, UI nhận trạng thái và phát ý định, workflow điều phối, domain và culling tính quyết định, adapter làm việc với tệp, DB hoặc model. Không import Qt, app hay desktop vào nghiệp vụ thuần. Không thêm phụ thuộc trực tiếp từ domain sang storage. Ghi ngoại lệ cũ trong [sổ rủi ro](../RISKS.md).

Áp dụng SOLID theo nhu cầu. Mỗi thành phần có một trách nhiệm chính. Nếu đã có hai backend cùng hợp đồng, kiểm tra khả năng thay thế cả khi lỗi và hủy. Ưu tiên giao diện nhỏ ở nơi cần thay thế. Tách logic quyết định dùng chung để tránh sai khác (DRY), chọn cách đơn giản có kiểm chứng (KISS), tránh lớp trừu tượng cho nhu cầu giả định (YAGNI). Không gộp hai phiên bản chính sách chỉ vì có các dòng giống nhau.

## D023 · Ngưỡng xem xét của OTIS

| Thước đo | Mục tiêu | Cần giải thích khi vượt |
|---|---:|---:|
| Ký tự mỗi dòng | 100 | 120 |
| Dòng mỗi hàm | 50 | 80 |
| Dòng mỗi lớp | 300 | 500 |
| Dòng mỗi tệp | 500 | 800 |
| Tham số, bỏ self và cls | 5 | 7 |
| Độ sâu khối điều khiển | 3 | 4 |
| Độ phức tạp McCabe | 10 | 15 |

Ruff C901 cảnh báo từ trên 10. Các mức khác được xem trong review. Khi vượt cột cuối, ghi lý do giữ hoặc hướng tách và cách kiểm tra bảo toàn. Không nhồi nhiều câu lệnh trên một dòng hoặc sửa thuật toán cũ chỉ để đạt số đẹp.

## D024–D025 · Phụ thuộc và lỗi

- Ưu tiên thư viện chuẩn khi đủ. Tách phụ thuộc sản phẩm, công cụ phát triển và bộ ghim build. Thêm thư viện cần đánh giá giấy phép, kích thước, offline, tương thích Windows/PyInstaller và đường quay lui theo D009. Không tự cài hoặc tải model.
- Bắt ngoại lệ cụ thể ở biên có thể xử lý. Bảo toàn nguyên nhân bằng `raise ... from exc`. Chỉ bắt rộng tại ranh giới worker hoặc hành động có đường báo lỗi rõ ràng. Không nuốt lỗi lưu. Không báo thất bại nghiệp vụ chỉ vì thông báo bị lỗi sau COMMIT.
- Giải phóng tài nguyên khi thành công, hủy hoặc lỗi. Phân biệt lỗi đọc nguồn, thiếu bằng chứng, bị hủy, lỗi ghi và trạng thái chưa xác minh. Log mã lỗi ổn định và giai đoạn, giữ chi tiết riêng theo [08](08-PRIVACY-GIT.md). Tránh đưa nội dung ngoại lệ chứa đường dẫn vào tài liệu hoặc báo cáo công khai.

## D026–D027 · Bảo toàn hành vi

1. Chốt đầu vào giả, cài đặt và kết quả cũ có thể đối chiếu. Chỉ ra caller, dữ liệu lưu, tác vụ đồng thời và đường lỗi có thể ảnh hưởng.
2. Tách thay đổi cơ học khỏi thay đổi hành vi. Không thay import path, public API, khóa cache, schema, fallback, ngưỡng, thứ tự hoặc mặc định ngầm. Chuyển đổi được duyệt cần đường đọc bản cũ và cách quay lui.
3. So cùng ca trước và sau. Với lọc ảnh, so kết quả từng ảnh logic, lý do, ảnh đại diện, quyết định tay và nhóm bảo vệ. Với COPY, so thành viên, đích, xử lý xung đột và phục hồi. Với worker, kiểm tra hủy và kết thúc. Chỉ chọn ca liên quan.
4. Nếu sai khác ngoài dự kiến, dừng phần đó, lưu bằng chứng riêng, ghi rủi ro và không tuyên bố tương đương. Tổng số ảnh hoặc lint không thay thế kiểm tra hành vi.
