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
- [ ] G4 Build DEV
- [ ] G5 Owner run + AI đọc log
- [ ] G6 Local commit

Statuses:
- CODE_DONE · TARGETED_LOGIC PASS (68) · BUILD NOT_RUN.
- GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED.

## Receipts
- (G1 2026-12-08) Bản sao catalog: `%USERPROFILE%\AppData\Local\Temp\claude\s\451324073293\scratchpad\db\` (copy `sessions-v3.db`, `-wal`, `-shm` lúc 14:43). Script phân tích: `dump.py`, `ana.py`, `ser.py`, `cases.py`, `dino.py`, `layout.py`, `laycheck.py`, `sim2.py`..`sim5.py` cùng thư mục. Scratchpad có thể bị dọn; số liệu chính đã chép vào 00-README.
- Quyết định chủ 2026-12-08 (trong phiên): trần cứng, trần trong Thiết lập gu, cảnh báo vượt/dưới; ảnh bàn trùng "cho phép, giữ 1"; thêm ca A4–A6 vào bộ kiểm tra lại.
- (G3 2026-12-08) `py_compile` 7 file: PASS. `git diff --check`: PASS. Lần đầu báo lỗi vì script sửa file trên Windows ghi ra CRLF; đã chuyển về LF, diff chỉ còn phần thay đổi thật.
  - `pytest tests/test_keep_budget_v2_logic.py tests/test_keep_budget_logic.py tests/test_table_coverage_logic.py tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q`: 68 passed, 4 subtests passed. Interpreter `build\eta-python\cpython-3.12.10`, `PYTHONNOUSERSITE=1`.
