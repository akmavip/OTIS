# v11.11 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `b1535d4`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đã đọc AGENTS.md và contract 00, 01, 02, 03, 04, 06, 07; plan v11.8 (master, impact map, QA, PROGRESS) làm tham chiếu.
  - Git: `v9/update` @ `b1535d4`, upstream `origin/v9/update`, ahead 10 / behind 0. Untracked: `1` (timing log driver v11.8, không đụng).
  - Dữ liệu chủ chỉ đọc qua bản sao `sessions-v3.db*` trong scratchpad.
- [x] G1 Impact: DONE 2026-12-08. `01-SOURCE-IMPACT-MAP.md` + G1 findings + mô phỏng trong 00-README.
- [x] Owner approval: AUTO-APPROVED 2026-12-08 (PD-01..PD-09, EX-01, EX-02), chủ: "Tự động duyệt phương án lần này vì nó đang là bản vá. Thực thi theo plan đã lập ở trên."
- [x] G2 Implement (Task 1–3): DONE 2026-12-08. Chỉ file EDIT trong impact map + test.
  - Lệch nhỏ so với plan, đã ghi lại: test cũ `test_factory_snapshot_v4_has_keep_budget_defaults` (fence v11.8) đổi kỳ vọng sang mặc định v2, đúng theo PD-05. 15 test v1 còn lại giữ nguyên.
  - Hành vi cần biết (giống v1): khi Lọc lại, ảnh đã Giữ tay làm mốc cho ảnh trùng với nó, nên ảnh trùng đó vào Dự phòng (`test_manual_keep_beats_v2_reserve`). Sau khi bấm Giữ, app không tự tính lại (out of scope, giống v11.8).
  - `save_factory_delivery` từ chối `keep_budget` không phải v2 (`INVALID_SETTING:keep_budget_version`). Bảng v1 chỉ được đọc, không bị ghi.
- [x] G3 Lean verify: DONE 2026-12-08 (receipt bên dưới).
- [x] G4 Build DEV: BUILD_PASS `dist\dev-candidate-153eb99919ae-24915-9365` từ `153eb99`, sha256 [private-id]…be89 khớp report.
- [x] G5a EX-02 + EX-01 + AI đọc log: DONE 2026-12-08. Run `[private-id]` PASS 1689/1689. Báo cáo: `mcp-workspace/run1689-v1111/REPORT-1689-V1111.md`.
  - A1, A2, A3, A4, A6, A7, N1, N2 PASS. A5 còn 2 Đạt (giới hạn đã biết, đúng như mô phỏng).
  - Bản ngang + bản dọc của cùng khoảnh khắc (vd sample_268/sample_269) bị coi là trùng, chỉ giữ 1. **Chủ quyết 2026-12-08: "Giữ 1 như hiện tại"** — không thêm luật theo hướng khung.
- [ ] G5b Owner GUI acceptance — GUI_PENDING_OWNER
- [ ] G6 Local commit

Statuses:
- CODE_DONE · TARGETED_LOGIC PASS (68) · BUILD_PASS.
- GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS PASS (AI chấm trên run [private-id]; chủ chưa xác nhận) · PERFORMANCE_NOT_TESTED.

## Receipts
- (G1 2026-12-08) Bản sao catalog: `%USERPROFILE%\AppData\Local\Temp\claude\s\451324073293\scratchpad\db\` (copy `sessions-v3.db`, `-wal`, `-shm` lúc 14:43). Script phân tích: `dump.py`, `ana.py`, `ser.py`, `cases.py`, `dino.py`, `layout.py`, `laycheck.py`, `sim2.py`..`sim5.py` cùng thư mục. Scratchpad có thể bị dọn; số liệu chính đã chép vào 00-README.
- Quyết định chủ 2026-12-08 (trong phiên): trần cứng, trần trong Thiết lập gu, cảnh báo vượt/dưới; ảnh bàn trùng "cho phép, giữ 1"; thêm ca A4–A6 vào bộ kiểm tra lại.
- (G3 2026-12-08) `py_compile` 7 file: PASS. `git diff --check`: PASS. Lần đầu báo lỗi vì script sửa file trên Windows ghi ra CRLF; đã chuyển về LF, diff chỉ còn phần thay đổi thật.
  - `pytest tests/test_keep_budget_v2_logic.py tests/test_keep_budget_logic.py tests/test_table_coverage_logic.py tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q`: 68 passed, 4 subtests passed. Interpreter `build\eta-python\cpython-3.12.10`, `PYTHONNOUSERSITE=1`.
- (G4 2026-12-08) `build.cmd` (không cờ, giống v11.10), exit 0. Report: `PACKAGE_CONTENTS_VERIFIED`, `DEV_CANDIDATE`, `SHARED_CHECKOUT` `../../models`, commit 153eb99, EXE 171019000 B, sha256 61872c99d4f7b145294bf137b365cc9b78f796bac4517e88a83464cde7d1be89 (tính độc lập, khớp).
  - Cạnh EXE không có `models/`. EXE gốc ở root không đổi: 165846548 B, sha256 [private-id]…
- (EX-02 2026-12-08 16:2x) `backup1111_tmp.py`: đã move analysis-checkpoints.db, analysis-fresh-1b87….db, sessions-v3.db (lúc app đã đóng nên không có WAL) sang `backup-20261208-v1111`. Backup giữ 3 run ([private-id]/576, [private-id]/844, [private-id]/1689) và 3 thông báo.
- (EX-01 2026-12-08) Lần khởi chạy 1 bị AI dừng sau khoảng 1 phút (còn khởi tạo model, chưa có run), vì lệnh nền có thể bị giới hạn 10 phút cắt ngang. DB và trace của lần đó → `backup-20261208-v1111/attempt1-killed`. Lần 2: `launch.cmd` chạy tách riêng qua `Start-Process`.
  - Run [private-id]: ANALYSIS 1830,1 s lạnh. KEEP_BUDGET_SUMMARY v2: candidates 650, keep_after 483, reserved phash 106 / layout 55 / table 6 / ceiling 0, limit 506, elapsed 1957 ms. Driver exit 0.
