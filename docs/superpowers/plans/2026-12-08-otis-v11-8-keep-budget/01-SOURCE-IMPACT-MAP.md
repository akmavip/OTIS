# v11.8 Source Impact Map

Kiểm tra trên live source @ `362b6f6`. Cột theo `01-SOURCE-SAFETY.md`. Rà mọi hàng của ma trận 07. Hàng không liệt kê ở đây là READ_ONLY.

| File / symbol (caller) | Action | Bất biến được bảo vệ | Baseline → mong đợi | State/cache | Kiểm tra tối thiểu | Rollback |
|---|---|---|---|---|---|---|
| `culling/keep_budget.py` (mới). Caller: `groups.apply_groups` | EDIT (mới) | Không decode, không model. Chỉ đổi ảnh `keep`. Manual, merge, bàn không bị đụng | — → marker `keep_budget_v1`, summary | Marker nằm trong `quality_evidence` của snapshot. Không đụng cache phân tích | `tests/test_keep_budget_logic.py` | Tắt `keep_budget.enabled` hoặc revert commit |
| `culling/groups.py::DuplicateService.apply_groups`. Caller: engine finalize, reclassify | EDIT (2 điểm) | Thứ tự evaluate → quota → V10 → table không đổi. Provisional không chạy ngân sách | Ngân sách thêm ở cuối, chỉ khi không provisional và workflow 3 | Không | test Task 2 (tích hợp nhẹ qua `apply_keep_budget`) + đọc code | Revert 2 dòng |
| `core.py::policy_disposition` | EDIT (1 nhánh) | Mọi đường không có marker reserve trả về giống hệt. Override và `merge_protected` luôn thắng. Chỉ áp dụng khi profile selector == 4 | keep → reject `KEEP_BUDGET_RESERVE` khi có marker | Snapshot cũ không có marker nên không đổi | `test_disabled_or_absent_is_identity`, `test_reserve_disposition`, `test_manual_keep_beats_reserve` | Revert |
| `domain/settings.py` (`KEEP_BUDGET_DEFAULTS`, `validate_keep_budget_options`, `validate_decision_policy`) | EDIT | `SHOOT_DEFAULTS` và `DELIVERY_DEFAULTS` không đổi. Policy cũ vẫn hợp lệ | Thêm validate khi có khóa `keep_budget` | Không | `test_validate_keep_budget` | Revert |
| `otis_profiles.py::ProfileStore.snapshot` (v4), `save_factory_delivery` (v4), `factory_delivery_only` | EDIT | `factory_shoot_options_v4` không đổi. Gu tùy chỉnh không nhận `keep_budget` | Snapshot factory v4 có `keep_budget`. Bảng mới `factory_keep_budget_v1` | Bảng mới, tạo khi cần, không migrate dữ liệu cũ | `test_factory_snapshot_v4_has_keep_budget_defaults` | Bảng thừa vô hại. Revert code |
| `desktop/review_filters.py` (`indexed_photo`, `QUICK_FILTERS`, `LABELS`, `MEANINGS`) | EDIT | Category KEEP/REVIEW/REJECT của mọi ảnh không reserve giống hệt. `eligible_keep_ids` và export Đạt không đổi | Thêm category `RESERVE` | Không | `test_indexed_photo_reserve_category` | Revert |
| `desktop/issue_presentation.py` (`DELIVERY_LABELS`, verdict) | EDIT | Chuỗi hiện có không đổi | Thêm nhãn "Dự phòng" | Không | py_compile + GUI chủ | Revert |
| `desktop/detail_decision.py` (nhánh reject) | EDIT | Các lý do khác không đổi | Thêm dòng giải thích Dự phòng | Không | py_compile + GUI chủ | Revert |
| `photo_grid.py::PhotoGridModel.set_filter`, `matches_outcome` | EDIT | Bộ lọc cũ không đổi | Cho phép `RESERVE` | Không | py_compile + GUI chủ | Revert |
| `desktop/otis_shell.py::make_toolbar`, `filters()` | EDIT | Ba nút hiện có không đổi | Thêm `reserve_btn` (compact) | Không | py_compile + GUI chủ | Revert |
| `app.py::MainWindow._refresh_counters` | EDIT | Số Đạt/Duyệt/Lỗi = category index (Lỗi tự loại Dự phòng khi có index). Nhánh không index trừ reserve | Nút Dự phòng + `budget_status` | Không | py_compile + GUI chủ + run EX-01 (status string trong report.json) | Revert |
| `desktop/profile_editor.py` | EDIT | Lưu shoot/delivery cũ, quy tắc "lưu riêng cụm nội dung", Gu tùy chỉnh không đổi | Ô cài đặt ngân sách cho OTIS Ít duyệt v4 | Bảng factory mới | py_compile + GUI chủ | Revert |
| `lean_selector_v10.py`, `delivery_context.py`, `table_coverage.py`, `table_toast.py`, `review_quota.py`, `decision_policy.py`, `ranker.py`, `scenes.py`, model/analysis/perf, `storage/*`, transfer, `tools/package_windows.py`, `models/` | READ_ONLY | Đo đạc, chính sách, V10, ảnh bàn, model, catalog schema, transfer | — | — | — | — |
| `history_dialog.py`, `notification_snapshot.py`, `otis_actions.py`, `offscreen_automation.py` | READ_ONLY (PD-08) | Vẫn đếm Dự phòng trong Lỗi/không giao | — | — | Ghi nhận trong report | — |

## Ma trận 07 (tóm tắt)

- Source/RAW: N/A.
- Model/worker: READ_ONLY. Ngân sách chạy trong finalize, không model.
- Quality/grouping: EDIT tính năng mới, có hard negative (test 4 và 5 của Review Focus).
- Gu/settings: EDIT (namespace mới, test persist).
- Manual/merge: READ_ONLY, override thắng (test).
- Gallery: EDIT (category mới, test non-Qt + GUI chủ).
- Cache/history: snapshot cũ không đổi (test identity). EX-02 move có backup.
- COPY: READ_ONLY (G1-5, PD-08).
- Performance: thêm O(n log n) trong finalize, đo bằng `KEEP_BUDGET_SUMMARY.elapsed_ms`.
- Build: DEV_CANDIDATE.
