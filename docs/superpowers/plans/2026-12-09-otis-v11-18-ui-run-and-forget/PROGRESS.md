# v11.18 PROGRESS (checkpoint + ledger)

PLAN_CONTRACT_ACK=v1.1 · D001–D006, D009–D016 (D007 chỉ mask hiển thị biến thể; D012 giữ) · DEV_CANDIDATE · baseline `f7fa606`

- [x] G0 Preflight 2026-12-09: AGENTS.md + contract 00, 01, 02, 03, 04, 06, 07 đã đọc trong phiên; `v9/update` HEAD `f7fa606`, đồng bộ origin 0/0, cây sạch; python pinned `build/eta-python/cpython-3.12.10-...` có. Code UI đã rà (đường dẫn trong impact map). AppData chỉ đọc (bảng `studio_*`, thư mục `diagnostics`).
- [x] G1 Plan · APPROVED 2026-12-09 ("Duyệt, làm luôn").
- [x] G2 T1 cây thư mục: `a5818f6`.
- [x] G2 T2 bộ lọc / menu / thanh phóng: `214b931`.
- [x] G2 T3 trang tiến độ tóm tắt: `47aad8f`. Sửa xuống dòng: `0d1f1b3` (xem Rulings).
- [x] G2 T4 chuông báo: `c7488ff`.
- [x] G2 T5 dừng rồi phân tích lại (UX + timing): `d391a52`. PD-13 chờ log G5.
- [x] G3 Verify lean, sau tự review: sửa `54f72f8`.
- [x] G4 Build DEV: BUILD_PASS (receipt bên dưới).
- [ ] G5 Owner GUI + log lượt dừng.

Statuses: CODE_COMPLETE (trừ PD-13 có điều kiện) · TARGETED_LOGIC_PASS · BUILD_PASS · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED.

## Rulings

- Thực thi inline, một agent, không worktree (D001/D011).
- Ý 4c/4d/5 tách sang plan sau (thay đổi ngữ nghĩa quyết định, D007).
- Qt tests liên quan không chạy, không sửa (D004); ghi STALE_RISK trong impact map. Thêm `tools/smoke_v3_windows.py` (còn gọi `review_now_button`).
- **Xuống dòng:** Python Windows khi ghi file đã đổi LF→CRLF ở `app.py`, `otis_shell.py`, `review_filters.py`, `tests/unit/test_v9_ui_export_hotfix.py` trong T1–T3. Commit `0d1f1b3` trả về LF. Không sửa lịch sử (không rebase, D001). `stream_analysis.py` có xuống dòng lẫn lộn sẵn; đã sửa đúng kiểu từng dòng. Nếu sai: `git blame` của 4 file có hai commit chỉ đổi xuống dòng (dùng `--ignore-rev`).
- Câu chuông Lọc lại là "Đã lọc lại <thư mục> trong …" (PD-08 ghi "Đã lọc xong" cho cả hai); phân biệt với Phân tích. Bản ghi cũ không có khoá mới giữ câu cũ (N2).
- Thanh phóng: `setValue(188)` trước khi nối signal; `_restore_width` áp nấc vào lưới khi khởi động (194 → 188).
- PD-12: hàng đợi tự chạy thử lại tối đa 25 × 200 ms nếu còn worker khác (thumbnail/prefetch) đang thoát; hết lượt thì báo "Bấm Phân tích để chạy lại".
- Không có pyflakes trong môi trường pinned (D009: không cài). Kiểm tra tên bằng đọc diff.

## Receipts

- (G3) Python pinned 3.12.10, `PYTHONPATH=src`, code `54f72f8`:
  - py_compile 14 file .py đã đổi: PASS.
  - `git -c core.whitespace=cr-at-eol diff --check f7fa606`: PASS.
  - `tests/test_v11_18_ui_logic.py`: 7 PASS. RED trước: lỗi import (T2), 2 FAIL (T4).
  - Fence `test_v9_ui_export_hotfix.py`, `test_v6_notification_text.py`, `test_labels_cleanup.py`: PASS. Tổng 16 pass, 1,2 s.
  - Qt tests: NOT_RUN (D004).
- (G4) `build.cmd` DEV_CANDIDATE, exit 0, ~2,2 phút:
  - `dist/dev-candidate-54f72f81b255-25401-29382/OTIS_CULLING.exe`, source `[private-id]`, PACKAGE_CONTENTS_VERIFIED.
  - SHARED_CHECKOUT `../../models`, không có `models/` cạnh EXE.
  - exe_sha256 `[private-id]…`, 171.077.768 byte. native_gui_smoke NOT_RUN.
