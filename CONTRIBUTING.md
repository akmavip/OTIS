# Phát triển OTIS CULLING

[Hợp đồng v2.1](docs/engineering-contract/00-START-HERE.md) · [Kiến trúc](docs/architecture/README.md) · [Quy chuẩn Python](docs/engineering-contract/09-PYTHON.md) · [Báo lỗi riêng tư](SECURITY.md)

## Trước khi sửa

1. Agent đọc [AGENTS.md](AGENTS.md) và [quy chuẩn AI](docs/architecture/AI-DEVELOPMENT.md), hoàn thành preflight. Người đóng góp kiểm tra checkout, nhánh, upstream và trạng thái. Xác định hành vi phải giữ trước khi chỉnh.
2. Chọn đúng [kế hoạch](docs/plans/README.md) đã duyệt. Xác định caller, dữ liệu cũ, ranh giới module, lỗi và kiểm tra tối thiểu. Ghi vấn đề ngoài phạm vi vào [sổ tổng hợp](docs/RISKS.md).
3. Dùng môi trường đã có theo [SPEC 05](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md). Công cụ chất lượng chạy riêng trên máy phát triển. Không đưa chúng vào bộ thư viện đóng gói.

## Kiểm tra có chọn lọc

Chạy từ gốc checkout trong PowerShell. Tùy mục đích, chọn các lệnh dưới đây. Python của công cụ cần từ 3.12. Ruff phải có trên PATH để kiểm tra Python.

```powershell
git status -sb
git diff --check
python -B tools/check_quality.py
```

Lệnh cuối kiểm tra mã quyết định, phiên bản ở điểm đọc và đường dẫn Markdown nội bộ trong tài liệu hiện hành. Không kiểm tra liên kết mạng, nội dung lịch sử hoặc độ chính xác của từng đoạn mô tả.

### Python mới và cũ

- Với file mới, chạy lệnh dưới đây và thay đường dẫn bằng các tệp đã sửa. Công cụ đọc source, phân tích AST rồi chạy Ruff lint và format ở chế độ check.
- Với file cũ, kiểm tra Ruff trên tệp liên quan, so với mốc đầu để phân biệt cảnh báo mới và nợ cũ. Kiểm tra format phần thay đổi bằng review. Không format lại cả module để xử lý một lỗi nhỏ. C901 là tín hiệu review, tách hàm khi an toàn hoặc ghi giải trình cụ thể cho ngoại lệ tại đúng vị trí.
- Pyright dùng cấu hình cơ bản trong pyproject nếu đã có. Mở rộng phạm vi từng module. Không tự cài thêm gói khi thiếu công cụ.

```powershell
python -B tools/check_quality.py tools/check_quality.py tests/architecture/test_boundaries.py tests/regression/test_settings_contract.py
```

### Kiến trúc và hồi quy

Hai tệp dưới đây dành cho thay đổi liên quan đến biên phụ thuộc và thiết lập. Dùng một phiên PowerShell riêng để biến môi trường chỉ có hiệu lực trong phiên. Chọn đúng tệp hoặc node cần kiểm tra.

```powershell
$env:PYTHONPATH = "src;."
.\.venv-build\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --disable-plugin-autoload tests/architecture/test_boundaries.py tests/regression/test_settings_contract.py
```

Không đưa ảnh thật vào fixture. Xem [hợp đồng kiểm tra](docs/engineering-contract/10-DELIVERY.md) và [cách chọn bằng chứng](docs/engineering-contract/02-LEAN-QA-LOGS.md). Chủ dự án thực hiện GUI, album và hiệu năng.

## Trước commit đã được phép

Stage rõ từng tệp, xem lại thay đổi và danh tính Git theo [D017](docs/engineering-contract/08-PRIVACY-GIT.md). Chạy lệnh sau.

```powershell
git diff --cached --check
python -B tools/check_staged_privacy.py
python -B tools/check_quality.py --staged
```

`--staged` lấy Python từ index, chạy đầy đủ lint và format check cho tệp thêm mới, kiểm tra cú pháp và lỗi tên nghiêm trọng trên tệp cũ. Tài liệu và đường dẫn đọc từ index. Công cụ từ chối khi pyproject.toml hoặc chính công cụ khác bản trong index ngoài khác biệt xuống dòng. Kiểm tra checkout chính và một số ký hiệu luồng desktop bằng AST. So lại index nếu stage một phần. Chỉ cài [hook tùy chọn](.pre-commit-config.yaml) khi có quyền và đã kiểm tra hook hiện hữu. Khi pre-commit đã có, có thể dùng `pre-commit run` mà không cài hook. Hook không thay thế nghiệm thu và không cấp quyền push.

## Bàn giao thay đổi

Tóm tắt mục tiêu, mốc Git, hành vi trước/sau, kiểm tra cùng giới hạn, ảnh hưởng dữ liệu cũ, tài liệu liên quan, mã rủi ro và cách quay lui. Theo [D032](docs/engineering-contract/10-DELIVERY.md). Không ghi lại dữ liệu khách hàng trong commit hoặc trao đổi công khai.
