# v11.8 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `362b6f6`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đã đọc AGENTS.md và contract 00–07.
  - Theo lệnh chủ, đã push 27 commit cũ lên `origin/v9/update` (`6070181..362b6f6`, normal push).
  - Untracked: `1` (của chủ, không đụng).
- [x] G1 Impact: DONE 2026-12-08. Xem `01-SOURCE-IMPACT-MAP.md` và G1 findings trong 00-README. Hiệu chỉnh loạt dùng bản sao catalog trong scratchpad (chỉ đọc).
- [x] Owner approval: AUTO-APPROVED 2026-12-08 (PD-01..PD-10, EX-01, EX-02), theo lệnh chủ "Tự động duyệt phương án lần này vì nó đang là feature mới".
- [x] G2 Implement (Task 1–3): DONE 2026-12-08, 12 source files + 1 new test file (impact map rows only).
- [x] G3 Lean verify: DONE 2026-12-08 (receipts below).
- [x] G4 Build DEV: DONE 2026-12-08, candidate `dev-candidate-d41fad430aef-1721-2852`.
- [x] G5 (AI part) DONE 2026-12-08: EX-01 lần 2 run `[private-id]` PASS 576/576.
  - 172 Đạt (29,9%) / 246 Dự phòng / 146 Lỗi / 12 Duyệt. 1658.3 s.
  - Báo cáo `%USERPROFILE%\Desktop\mcp-workspace\run576-v118\REPORT-576-V118.md`.
  - **Owner GUI pending** trên candidate `dev-candidate-d41fad430aef-1721-2852`.
- [x] G6 Local commits DONE: `bed8144`, `d41fad4` + commit docs này. Không push, không handoff.

Statuses:
- CODE_COMPLETE · TARGETED_LOGIC_PASS (16/16) · BUILD_PASS.
- GUI_PENDING_OWNER.
- REAL_RUN_OBSERVED · PERFORMANCE_OBSERVED (máy test 16 GB).

## Receipts
- (G2/G3 2026-12-08) Interpreter `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`.
  - RED: `pytest tests/test_keep_budget_logic.py` → ImportError (module missing). Sau Task 1–2: 14 pass, `test_indexed_photo_reserve_category` FAIL (`'REJECT' == 'RESERVE'`) đúng lý do.
  - GREEN: `pytest tests/test_keep_budget_logic.py tests/test_table_coverage_logic.py -q` → exit 0, 30 passed in 0.66s.
  - Fence (D011, chỉ vì code đã đổi): `pytest tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q` → exit 0, 16 passed + 4 subtests in 0.93s (non-Qt).
  - `py_compile` 12 source + 1 test → exit 0. `git diff --check` → exit 0, sau khi đổi 8 dòng mới của `photo_grid.py` (file gốc trộn CRLF/LF) sang LF.
- Ruling: chỉnh fixture test 3 lần (`target_min_percent=1` khi trần 5%, `workflow_version=3`, dùng `PhotoDecision` thật). Đây là lỗi fixture, không đổi hành vi code. Nếu sai: không ảnh hưởng gì.
- Ruling: `apply_keep_budget(..., rank=None)` có tham số xếp hạng inject để test non-Qt không cần `rank_group`. Production dùng `ranker.rank_group(editorial=True)`. Nếu sai: đường production chỉ được kiểm bằng lượt EX-01.
- Ruling: không tạo worktree (D001), ledger = PROGRESS.md (D013), không chạy full suite (D011). Đây là các điểm contract chặt hơn skill superpowers. Nếu sai: không có.
- Final review: self-review (no subagent tool / D011, một agent).
  - Finding (Important): `policy_result.final_action/final_reason` lưu trong catalog không theo budget. Số đếm catalog/gallery không bị ảnh hưởng vì dùng `policy_disposition` live, nhưng diagnostics và `table_toast_dialog` đọc trường lưu.
  - Fix: `_sync_final` trong `keep_budget.py`, đồng bộ cả đường tắt budget.
  - `test_stored_final_action_synced` RED (`'keep' == 'reject'`) → GREEN. `pytest tests/test_keep_budget_logic.py -q` → 16 passed in 0.66s. `git diff --check` exit 0.
  - Commit `d41fad4` (local).
- (G4 2026-12-08) Build lần 1 từ `bed8144` → `dist/dev-candidate-bed814497b6c-27138-23742`, PACKAGE_CONTENTS_VERIFIED.
  - Bị thay thế vì thiếu fix `d41fad4`. Không dùng để nghiệm thu.
- (G4 2026-12-08) `build.cmd` từ `d41fad4` → exit 0 → `dist/dev-candidate-d41fad430aef-1721-2852`.
  - status PACKAGE_CONTENTS_VERIFIED, DEV_CANDIDATE / SHARED_CHECKOUT, native_gui_smoke NOT_RUN.
  - EXE sha256 `ccc99a2ba0cdd58c29b0ca325dd589bae193a611b73a61751cd889c2202bd8f4` (kiểm độc lập), 170,996,683 bytes.
  - Không có `models/` cạnh EXE. EXE gốc không đổi (165,846,548 bytes).
- (G5 EX-02 2026-12-08) Đã chuyển `analysis-fresh-d48b…db` + `sessions-v3.db` → `%USERPROFILE%\Desktop\mcp-workspace\backup-20261208-v118`. Backup chứa run [private-id]: 576 ảnh / 427 Đạt / 146 Lỗi / 3 Duyệt.
  - Giữ nguyên `manual_overrides-v3.json` của chủ (3 override: 2 Loại, 1 Giữ) để so sánh được với baseline.
- (G5 EX-01 lần 1, source `[private-id]`) Phân tích 576/576 trong 1732 s. Log `diagnostics/v9-[private-id]…jsonl`: `ANALYSIS_END success=true`.
  - `TABLE_COVERAGE`: clusters 11, rescued 10.
  - `KEEP_BUDGET_SUMMARY`:
    - series 142, floor 122, protected 17, extras_kept 33.
    - reserved_cap 198, reserved_ceiling 48.
    - **keep_before 418 → keep_after 172 / 576 (29,9%)**.
    - over_ceiling false, below_min false, elapsed_ms 107.8.
  - Driver báo `WORKER_STOPPED_WITHOUT_COMMIT` nên catalog không có run mới. Đây là race của driver (lỗi harness, không phải lỗi app):
    - `QThread.finished` → `_publish_outcome` được queue → handler commit trên GUI thread.
    - Tick của driver chạy chen vào khoảng ~0,2 s ở giữa và gọi `close()`.
    - Do đó `EVENT_REJECTED reason=closing` (file timing).
  - Artifacts: `run576-v118/*-attempt1.*`, DB → `backup-20261208-v118/attempt1-race/`.
- Ruling: driver chờ 120 s sau khi worker dừng rồi mới báo lỗi. Timing log trỏ vào `run576-v118/timing.jsonl` thay vì `OTIS_CULLING_TIMING_LOG=1`, vì giá trị `1` bị hiểu là tên file và tạo file `1` ở gốc repo. Nếu sai: chỉ chậm phát hiện lỗi thật thêm 2 phút.
- Ruling: chạy lại EX-01 (lần 2) bằng source `[private-id]` để có run được commit cho chủ nghiệm thu GUI. Nếu sai: tốn thêm ~30 phút máy.
- Ruling: file `1` không còn coi là "của chủ". Đó là timing log do driver đặt `OTIS_CULLING_TIMING_LOG=1` (timing.py:94). Vẫn không xoá; đã sao vào `backup-20261208-v118/attempt1-race/timing-file-1.jsonl`. Nếu sai: không ảnh hưởng.
- (G5 EX-01 lần 2 2026-12-08, source `[private-id]`) driver exit 0, `report.json` PASS.
  - run `[private-id]`, total 576, snapshots 576, kept 172, rejected 392 (146 lỗi + 246 Dự phòng), review 12.
  - Trace `v9-[private-id]…jsonl`, ANALYSIS_START→END 1658.3 s.
  - Phân tích read-only `analyze118_tmp.py` + `analyze118b_tmp.py`:
    - keep_before 418 = số Đạt lúc phân tích của v11.7.
    - 0 loạt mất hết ảnh; ảnh bàn 28 → 17 Đạt / 10 Duyệt / 1 Lỗi / 0 Dự phòng.
    - stored final_action = live 576/576.
    - 9 keep→review đều là ảnh bàn chủ đã chọn tay ở run cũ (TABLE_TOAST_*).
  - Hiệu năng: chậm hơn v11.7 vì RAM trống lúc bắt đầu 9,26 GB (v11.7: 10,48 GB) nên còn 5–6 lane (v11.7: 8). v11.8 không đổi file nào của khâu phân tích. → v11.9.
