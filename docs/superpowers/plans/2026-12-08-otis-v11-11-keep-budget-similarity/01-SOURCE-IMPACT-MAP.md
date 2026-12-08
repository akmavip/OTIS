# v11.11 Source Impact Map

Kiểm tra trên live source @ `b1535d4`. Cột theo `01-SOURCE-SAFETY.md`. Rà mọi hàng của ma trận 07. Hàng không liệt kê là READ_ONLY.

| File / symbol (caller) | Action | Bất biến được bảo vệ | Baseline → mong đợi | State/cache | Kiểm tra tối thiểu | Rollback |
|---|---|---|---|---|---|---|
| `culling/keep_budget.py`: thêm `_apply_v2`, `KEY2`, `SUMMARY_KEY2`; sửa `apply_keep_budget` (rẽ nhánh theo version), `is_reserve`, `clear_keep_budget`, `budget_status`. Caller: `groups.apply_groups` | EDIT | Đường v1 (`build_series`, cap, trần v1) giữ nguyên từng dòng. Không decode, không model. Manual/merge thắng | Options v2 → Dự phòng theo trùng + trần cứng; options v1 → như v11.8 | Marker/summary trong `quality_evidence` của snapshot. Không đụng cache phân tích | `tests/test_keep_budget_v2_logic.py` + fence `tests/test_keep_budget_logic.py` | Factory về v1 hoặc revert commit |
| `core.py::policy_disposition` | EDIT (1 điều kiện) | Không có marker → trả về giống hệt. Chỉ selector 4. Override/merge thắng | Nhận khóa `keep_budget_v1` **hoặc** `keep_budget_v2` | Snapshot cũ không đổi | `test_v2_reserve_disposition`, `test_v1_options_use_legacy_path`, `test_manual_keep_beats_v2_reserve` | Revert |
| `domain/settings.py`: `KEEP_BUDGET_V2_DEFAULTS`, `validate_keep_budget_options` | EDIT | `KEEP_BUDGET_DEFAULTS` (v1), `SHOOT_DEFAULTS`, `DELIVERY_DEFAULTS` không đổi. Policy v1 cũ vẫn hợp lệ | Chấp nhận hình dạng v2 | Không | `test_validate_keep_budget_v1_and_v2_shapes` | Revert |
| `otis_profiles.py::_factory_keep_budget`, `save_factory_delivery` (v4), `factory_delivery_only` | EDIT | Bảng `factory_keep_budget_v1` chỉ đọc. Gu tùy chỉnh không nhận `keep_budget` | Snapshot factory v4 dùng v2; bảng mới `factory_keep_budget_v2`, seed trần/mốc từ v1 | Bảng mới, tạo khi cần | `test_factory_v2_migrates_targets_from_v1`, `test_factory_delivery_only_allows_keep_budget_v2` | Bảng thừa vô hại; revert code về đọc v1 |
| `desktop/profile_editor.py` (`KEEP_BUDGET_FIELDS`, `keep_budget_lines`, `fill`, `draft`, `reset`, `persist`, `describe_diff`) | EDIT | Lưu shoot/delivery, quy tắc lưu riêng, Gu tùy chỉnh không đổi | Ô theo version: v2 = Bật/Trần/Mốc dưới; v1 = như cũ | Bảng factory mới | py_compile + GUI chủ | Revert |
| `desktop/detail_decision.py` (nhánh `KEEP_BUDGET_RESERVE`) | EDIT | Lý do khác và câu v1 không đổi | Câu PD-08 cho marker v2 | Không | test chuỗi nếu tách được, ngược lại py_compile + GUI chủ | Revert |
| `desktop/review_filters.py::MEANINGS["KEEP_BUDGET_RESERVE"]` | EDIT (chuỗi) | Category RESERVE và mọi category khác không đổi | Mô tả chung "trùng với ảnh đã giữ hoặc bị cắt theo trần đầu ra" | Không | py_compile | Revert |
| `culling/groups.py::apply_groups` | READ_ONLY | Thứ tự evaluate → quota → V10 → table → budget | Không đổi (vẫn gọi `clear_keep_budget`/`apply_keep_budget`) | — | đọc code | — |
| `app.py::_refresh_counters`, `photo_grid.py`, `desktop/issue_presentation.py`, `desktop/otis_shell.py` | READ_ONLY | Nút Dự phòng, category, nhãn | Tự nhận chuỗi mới từ `budget_status`/`REASON` | — | GUI chủ | — |
| `ranker.py`, `table_coverage.py`, `table_toast.py`, `lean_selector_v10.py`, `delivery_context.py`, `decision_policy.py`, `review_quota.py`, `scenes.py`, `similarity.py`, model/analysis/perf, `storage/*`, transfer, `history_dialog.py`, `notification_snapshot.py`, `tools/package_windows.py`, `models/` | READ_ONLY | Đo đạc, chính sách, V10, ảnh bàn (gom cụm), model, catalog, transfer | — | — | — | — |

## Ma trận 07 (tóm tắt)

- Source/RAW: N/A.
- Model/worker: READ_ONLY. Chạy trong finalize, không model.
- Quality/grouping: EDIT thuật toán Dự phòng (phạm vi chủ yêu cầu). Hard negatives N1–N4. Không bắc cầu.
- Gu/settings: EDIT (hình dạng v2 + bảng mới, migrate trần/mốc, test persist).
- Manual/merge: READ_ONLY, override/merge thắng (test).
- Gallery/progress/reasons: chuỗi trạng thái và giải thích mới; category không đổi.
- Cache/history: snapshot v1 không đổi (test identity). EX-01 chỉ trên bản sao.
- COPY: READ_ONLY (Dự phòng vẫn không được xuất cùng Đạt).
- Performance: cạnh trùng chỉ trong cửa sổ thời gian; trần dùng bisect trên thời gian đã sắp. Đo bằng `KEEP_BUDGET_SUMMARY.elapsed_ms` (v11.8: ~108 ms cho 576 ảnh).
- Build: DEV_CANDIDATE.
