# G3–G6 · QA duy nhất

[Hợp đồng](../engineering-contract/00-START-HERE.md) · [Plan](PLAN.md) · [Biên nhận](PROGRESS.md) · D004–D014. P0 theo yêu cầu test nền, chỉ hai node cũ ghi ở checkpoint. Các node Q dưới đây là **đề xuất sau GO, NOT_RUN**.

## G3 · Giới hạn

Python 3.12.10 của checkout chính, cwd dev, PYTHONPATH trỏ src dev, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, TEMP/TMP riêng. Dùng `python -B -m pytest -q -p no:cacheprovider <file>::<node>` qua supervisor timeout 120 giây mỗi nhóm. U = tests/unit/test_folder_queue.py, I = tests/integration/test_folder_queue_catalog.py. Dữ liệu tổng hợp và SQLite tạm, không Qt, không AppData thật. Từng mốc AST file .py thay đổi, xác nhận LF, git diff --check và --cached --check, hạn 30 giây. Ghi lệnh, HEAD, hash input, fixture, thời gian, exit, số pass/fail/skip, log và XML tại build/multi-folder-queue/<mốc-lượt>/, trỏ checkpoint. D014 một tái hiện + hai giả thuyết có căn cứ, hai timeout thì dừng. Không chạy lại vì đổi docs. Một tự rà cuối.

| Nhóm | Node và tiêu chí bắt buộc |
|---|---|
| Q1 · P1 | U::test_single_parity chốt chuẩn trước tách, sau tách diff 0 lạnh/ấm trên cùng số đo giả, hai nguồn trùng tên file, đổi Gu sau thêm, hard-fit/coverage/nhóm/override, fresh bỏ lock, gallery và refilter cũ nguyên. Tráo nhãn giữ nguyên tổng phải bị phát hiện. |
| Q2 · P2 | I::test_atomic_outcome hai kết nối, tranh claim, X trước/sau điểm ghi, lỗi sau insert và ngay trước commit, disk full giả, không có snapshot mồ côi hay ghi vào run cũ. |
| Q3 · P2/P4 | U::test_scope_guard đường cha/con hai chiều, tên gần giống, case, alias 8.3, junction, UNC giả lập, mất ổ, cặp root, relink, cùng nguồn khác Gu, COPY/recovery đích lồng, thay file và companion, revision đổi. Phân biệt guard logic với hành vi Windows thật. |
| Q4 · P3 | U::test_fifo_isolation rút chờ, hủy scan/verify/group/finalize, sự kiện cũ, lỗi/rỗng rồi thành công, mỗi job một trace, không side effect lên foreground, không tạo COPY. |
| Q5 · P4 | U::test_foreground_lease đồng hồ giả pause >120 s, ưu tiên lệnh tay, proof hết hạn, full preview, refilter, COPY đang chạy, teardown chậm, mất ACK, không có hai quyền nặng, tự tiếp đúng cờ. I::test_restart đóng kết nối tạm giữa chừng, trước/sau COMMIT, sau commit trước thông báo, replay hai lần vẫn đúng một run, một notice, giữ hủy và không chạy lại bộ xong. Giả lập crash không chứng minh mất điện thật. |
| Q6 · P5 | I::test_history_outbox hủy chỉ có metadata, X ẩn thẻ giữ lịch sử, xóa thông báo không sinh lại, quên run không chạy lại, đúng ID khi hai tên giống nhau, đúng tổng kể cả lỗi. Wiring UI chỉ đọc tĩnh. |

## G4–G6

G4 NO_BUILD. Nếu được yêu cầu thì đổi mode trong kế hoạch trước. Cần giải quyết môi trường và resolver theo 03, mã đã commit sạch, check trước, build có supervisor 900 giây, đường dist mới, xác minh PE/hash/commit/lock/report, lookup nhúng, shared pins/license, không sidecar. Không đi vòng khi bị chặn. G6 không handoff.

G5 chủ thao tác trên dữ liệu thử biệt lập. AI chỉ đọc log đúng lượt. Chưa chạy GUI, album, benchmark, COPY hoặc nghiệm thu.

- Kiểm 800×680 và 1440×900, DPI lớn, phím tắt, Tab, tooltip, scroll/collapse, toast, chọn nhiều và luồng một bộ/Hai thư mục cũ. Thử từng loại X, pause dài, đóng/mở, hủy khôi phục, lỗi đầu hàng, số tổng, click sau khi chuyển phiên. Kiểm chỉ xem cả lịch sử/merge/batch, Gu đổi sau khi thêm, bộ khác Giữ/Bỏ/undo/redo, Thử/Áp, lọc tay ưu tiên, số đếm và danh sách COPY Đạt, không chuyển nguồn.
- Với 576 RAW và 1.689 JPG, so mỗi lượt đơn với đúng job, cùng manifest + thứ tự + họ tệp, build/EXE, model/provider, Gu/policy, mode, learning và ledger ban đầu. Kiểm riêng lạnh và ấm có bằng chứng cache tương ứng, không xóa cache cũ. Phân tích mới thay đổi manual và studio nên không tự coi là chuẩn thường. Lưu baseline trước chỉnh tay. Dùng OTIS_REFILTER_QA=1 cho JPG, diagnostics/v9-*.jsonl, RUN_COMMITTED và refilter-parity-<trace>.json. Liên kết job, attempt, run, trace, generation, revision, so lại sau mở. Đòi **0/576 và 0/1689 sai khác**, đủ khóa duy nhất, nhãn kể cả Dự phòng, lý do, nhóm theo thành viên, đại diện/thay thế, khóa, bàn, dữ liệu lỗi và danh sách chuyển. Thiếu chứng cứ là NOT_VERIFIED, lệch một ảnh là FAIL.
- Đề xuất QC trên cùng máy và cấu hình, so thời gian bấm tới báo, từng phase, cache hit, số inference, lane, CPU/RAM/GPU, I/O, thời gian nhường và chạy lại. Không chồng pipeline nặng, không vượt cap, không rò worker, không đổi provider. Mục tiêu khi chạy nền đơn thuần ≤115% thời gian lượt đơn tương ứng, khi có ưu tiên đo riêng thời gian chờ, sau teardown cấp quyền ≤1 s, tự tiếp ≤3 s khi không debounce dài. Đề xuất p95 phản hồi Giữ/Bỏ ≤200 ms trên ≥20 thao tác và không khựng >1 s do queue. Cần timestamp thao tác tới cập nhật nhìn thấy, không suy từ worker, không claim cảm giác gõ. Thiếu log thì PERFORMANCE_NOT_VERIFIED, xin QC trước bổ sung đo. Không log đường dẫn riêng, ảnh, vector, token.
