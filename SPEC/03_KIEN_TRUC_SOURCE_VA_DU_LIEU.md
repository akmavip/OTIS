# 03 · Kiến trúc source và dữ liệu

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md)

## Từ cửa sổ đến kết quả

Các đường dẫn dưới đây tính từ [src/otis_culling](../src/otis_culling/). Điểm vào [app.py](../src/otis_culling/app.py) tạo ứng dụng Qt, xác định thư mục dữ liệu, khóa catalog và kết nối giao diện. Chỉ luồng giao diện cập nhật widget. Khi truy lỗi cần phân biệt tín hiệu worker, kết quả đã lưu và nội dung đang hiển thị.

| Trách nhiệm | Điểm đọc | Bất biến cần bảo vệ |
|---|---|---|
| Nguồn, thành viên đi kèm | `sources/pairing.py`, `sources/fingerprints.py`, `sources/verification.py` | Định danh theo gốc. Khóa nhanh không thay thế SHA nội dung. |
| Gu và thiết lập | `otis_profiles.py`, `domain/settings.py`, `workflows/folder_run.py` | `prepare_settings` áp dụng Gu và ngữ cảnh. Duy trì phiên bản khi đọc lại. |
| Luồng đơn | `app.py`, `workflows/stream_analysis.py`, `workflows/folder_run.py` | Phân biệt phân tích mới, tiếp tục và phục hồi lựa chọn thủ công. |
| Nhiều thư mục | `desktop/folder_queue_panel.py`, `workflows/folder_queue.py`, `desktop/folder_queue_controller.py` | `Snapshot.freeze` chốt đầu vào. Kiểm tra thư mục chồng chéo và runtime trước xử lý. |
| Điều phối | `workflows/work_scheduler.py`, `workflows/folder_scope.py` | Ưu tiên thao tác chính, nhường tài nguyên có kiểm soát. Tránh chặn luồng GUI. |
| Quyết định và lưu | `core.py`, `workflows/folder_run.py`, `storage/session_catalog.py` | Khôi phục lựa chọn đúng phạm vi, hòa giải nhóm rồi lưu. Không lấy trạng thái tạm làm kết quả cuối. |
| Lọc lại | `workflows/reclassification_evidence.py`, `workflows/reclassify.py`, `workflows/verified_apply.py` | Kiểm nguồn và bản nháp trước khi áp dụng. Không ghi đè khi phiên đã đổi. |
| Giao ảnh | `desktop/transfer_dialog.py`, `transfers/plan.py`, `transfers/copy_transaction.py`, `transfers/multi_root_copy.py` | Kế hoạch gắn với lượt, phạm vi Đạt và chế độ xác thực. Nhật ký hỗ trợ phục hồi. |

## Hàng đợi bền vững

[FolderQueue](../src/otis_culling/storage/folder_queue.py) dùng SQLite. Bảng `folder_batches_v1` giữ lô, `folder_jobs_v1` giữ thứ tự, lần thử, snapshot, mốc quét và trạng thái. Chỉ mục duy nhất giới hạn một hàng RUNNING. `folder_outbox_v1` giữ sự kiện chờ chuyển tới giao diện. Một yêu cầu cũ không được điều khiển lần thử mới.

- `enqueue` → `claim` → `record_scan` → `checkpoint` → `commit` là đường thành công. DONE cần liên kết lượt đã lưu. Giao diện mở theo mã lượt, không suy từ tên thư mục.
- Phân biệt WITHDRAWN, CANCEL_REQUESTED, CANCELLED, FAILED và INTERRUPTED. Gián đoạn có thể cần kiểm lại mốc nguồn trước khi tiếp tục. Kiểm tra `pending_restart`, `decide_restart` và `prompt_restart` trước khi sửa logic khôi phục.
- Xóa một mục lịch sử có thể làm ẩn thẻ và xóa dữ liệu chi tiết liên quan. Không tái tạo kết quả từ thông báo. Không sửa DB thủ công để thử phục hồi.

## Phạm vi lưu trữ

`default_data_dir()` dùng `%LOCALAPPDATA%/OTIS_CULLING`, dự phòng thư mục người dùng. [workflow_catalog.py](../src/otis_culling/storage/workflow_catalog.py) phân biệt `sessions-v3.db` và `manual_overrides-v3.json` với bản cũ. Khi khởi tạo lần đầu có thể tạo bản riêng từ dữ liệu cũ. Không coi hai phiên bản là một cơ sở dữ liệu dùng chung.

`storage/analysis_checkpoints.py` hỗ trợ tiếp tục phân tích. `storage/observation_cache.py`, `storage/raw_observation.py`, `storage/identity_cache.py` và `storage/v10_preview_store.py` phục vụ các loại dữ liệu khác nhau. Có thumbnail không chứng minh có đủ bằng chứng lọc lại. Thay đổi phép đo phải đánh giá khóa cache và khả năng mở phiên cũ.

Lịch sử, cache, log, snapshot và nhật ký giao dịch đều là dữ liệu riêng tư. [Quy định lưu bằng chứng](../docs/engineering-contract/08-PRIVACY-GIT.md) áp dụng cả khi chẩn đoán lỗi.

## Thời hạn lịch sử

Sau khi thoát bình thường, lịch sử duyệt đã đóng, chủ catalog và bộ điều phối không bị chặn, bộ điều phối không bận, [main](../src/otis_culling/app.py) có thể gọi [maintain](../src/otis_culling/storage/maintenance.py). Khi an toàn để mở sessions-v3.db, _expire_history so created_at_utc với thời điểm dọn theo UTC. Đúng 30 ngày còn giữ. Quá 30 ngày có thể mất lượt, snapshot ảnh và lịch sử duyệt, dù vừa được mở hoặc chỉnh. Dọn cache thủ công không gọi bước này. Lỗi truy cập có thể hoãn dọn.

Ảnh nguồn không thuộc phạm vi dọn. Bằng chứng học có thể chuyển sang LEARNING_ONLY, gồm liên kết dự án và gốc. Thông báo, khóa duyệt và cache có vòng đời riêng. Không coi thông báo là bản sao của lượt đã hết hạn.

## Cài đặt chung

SessionStore đọc hàng ui_settings trước, sau đó mới xét settings.json cũ nếu chưa có hàng. Chỉ khởi tạo mặc định khi chưa có cả hai. Cho phép hiển thị mặc định tạm thời nếu dữ liệu không tương thích. Không dùng mặc định đó để nhập thay JSON lỗi hoặc ghi đè hàng lỗi. Lỗi khi lưu phải làm dừng giao dịch của caller. Không thay đổi schema, snapshot Gu hoặc chính sách lọc.
