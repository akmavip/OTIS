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
- [ ] G4 Build DEV
- [ ] G5 EX-02 + EX-01 run + report; owner GUI pending
- [ ] G6 Local commits (no push / no handoff)

## Receipts
- (G2/G3 2026-12-08) Interpreter `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`.
  - RED: `pytest tests/test_keep_budget_logic.py` → ImportError (module missing). Sau Task 1–2: 14 pass, `test_indexed_photo_reserve_category` FAIL (`'REJECT' == 'RESERVE'`) đúng lý do.
  - GREEN: `pytest tests/test_keep_budget_logic.py tests/test_table_coverage_logic.py -q` → exit 0, 30 passed in 0.66s.
  - Fence (D011, chỉ vì code đã đổi): `pytest tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q` → exit 0, 16 passed + 4 subtests in 0.93s (non-Qt).
  - `py_compile` 12 source + 1 test → exit 0. `git diff --check` → exit 0, sau khi đổi 8 dòng mới của `photo_grid.py` (file gốc trộn CRLF/LF) sang LF.
- Ruling: chỉnh fixture test 3 lần (`target_min_percent=1` khi trần 5%, `workflow_version=3`, dùng `PhotoDecision` thật). Đây là lỗi fixture, không đổi hành vi code. Nếu sai: không ảnh hưởng gì.
- Ruling: `apply_keep_budget(..., rank=None)` có tham số xếp hạng inject để test non-Qt không cần `rank_group`. Production dùng `ranker.rank_group(editorial=True)`. Nếu sai: đường production chỉ được kiểm bằng lượt EX-01.
- Ruling: không tạo worktree (D001), ledger = PROGRESS.md (D013), không chạy full suite (D011). Đây là các điểm contract chặt hơn skill superpowers. Nếu sai: không có.
