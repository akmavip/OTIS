# v11.15 Source impact map (đã kiểm @ `add32f5`)

| File / symbol | Action | Bất biến cần giữ | Baseline → kỳ vọng | State/cache | Kiểm | Rollback |
|---|---|---|---|---|---|---|
| `domain/settings.py`: `KEEP_BUDGET_DEFAULTS_V5`, `validate_keep_budget_options` | EDIT | Hình dạng v1–v4 không đổi | Thêm version 5 (`series_cap` 1–5) | Snapshot mới mang v5 | `test_validate_keep_budget_v5_shape`, `test_series_cap_range` | Bỏ nhánh v5 |
| `otis_profiles.py::_factory_keep_budget`, `save_factory_delivery`, chỗ gọi trong `snapshot` (l.353) | EDIT | Bảng `factory_keep_budget_v1..v4` chỉ đọc; seed một lần | Factory trả v5 | Bảng mới `factory_keep_budget_v5` | `test_factory_v5_seeds_from_v4` + fence factory | Đọc lại bảng v4 |
| `culling/keep_series.py` (mới) | EDIT (file mới) | Không giải mã ảnh gốc, không suy luận, không ghi DB | Đặc trưng màu + luật series PD-04/05 | Chỉ đọc `v10_preview_v1`, cache SFace | B1, B2, N3, test PNG | Xoá file, v5 không được chọn |
| `culling/keep_budget.py`: `apply_keep_budget` (dispatch), `_apply_v5` mới, `KEY5`/`SUMMARY_KEY5`, `clear_keep_budget`, `budget_status` | EDIT | `_apply_v2` (v2–v4) và nhánh v1 giữ nguyên từng dòng | Version 5 → `_apply_v5` | Marker mới `keep_budget_v5` | N1 (fence v3), N2, N6, khóa tóm tắt | Bỏ dispatch 5 |
| `core.py::policy_disposition` | EDIT (thêm khóa `keep_budget_v5` vào điều kiện) | Gate `delivery_selector_version == 4`, `is_reserve` không đổi | Marker v5 được tính là Dự phòng | — | Test disposition với marker v5 | Bỏ khóa |
| `culling/keep_budget.py::is_reserve` | EDIT (hiện chỉ đọc `KEY`/`KEY2`/`KEY3`, đã kiểm l.60–64) | Ảnh giữ tay / ảnh ghép luôn thắng | Thêm cặp (`KEY5`, 5) | — | N2 | Revert |
| `desktop/detail_decision.py` (nhánh `KEEP_BUDGET_RESERVE`) | EDIT | Chữ v1–v3 không đổi | Thêm chữ `MOMENT`/`SERIES` cho v5 | — | Test chữ không Qt | Revert |
| `desktop/profile_editor.py`: `KEEP_BUDGET_FIELDS`, `BUDGET_FIELD_DEFAULTS`, `keep_budget_lines`, tooltip, nhãn trần, nâng v4→v5 khi lưu | EDIT | Không đổi giá trị đã lưu khi chỉ mở xem; gu v2 giữ v2 | Ô `series_cap`, nhãn "(cảnh báo)" | — | Test `keep_budget_lines` v5; GUI chủ | Revert |
| `culling/shoot_evidence_v2.py::_thumbnail` | READ_ONLY (import) | Không đổi | — | — | — | — |
| `storage/v10_preview_store.py` | READ_ONLY | `create=False`, không ghi | — | — | N6 | — |
| `models/face_identity.py::IdentityRun` | READ_ONLY | Dùng `cached_only=True` | — | Cache SFace chỉ đọc | N6 | — |
| `culling/keep_session.py`, `_session_pass`, `_collect_vectors` | READ_ONLY | Vẫn phục vụ snapshot v3/v4 | — | — | Fence v3 | — |
| `culling/groups.py::apply_groups`, `workflows/reclassify.py` | READ_ONLY | Thứ tự gọi và IdentityRun giữ nguyên | — | — | Đọc code | — |
| `culling/lean_selector_v10.py`, `table_coverage.py`, analysis, engine | READ_ONLY | Không đổi | — | — | Fence V10 | — |
| `tests/test_keep_series_logic.py` (mới) | EDIT | — | Test B1, B2, N1–N6 | — | QA-MANIFEST | Xoá |
| Fence test factory (`tests/test_keep_session_logic.py::test_factory_v4_seeds_from_v2_then_v1`, `::test_factory_v4_seeds_from_v3_once`, `tests/test_keep_budget_logic.py::test_factory_snapshot_v4_has_keep_budget_defaults`, `tests/test_keep_budget_v2_logic.py::test_factory_v2_migrates_targets_from_v1`, `::test_factory_delivery_only_allows_keep_budget_v2`) | CONDITIONAL | Chỉ đổi kỳ vọng factory v4 → v5, không đổi luật | Ruling ghi PROGRESS | — | Fence | Revert |

## Regression matrix (07)

| Vùng | Trạng thái | Ghi chú |
|---|---|---|
| Source / RAW+JPG / stale | READ_ONLY | Không đọc ảnh gốc; preview khoá theo `family_digest` |
| Model / worker lifecycle | READ_ONLY | Không suy luận mới; SFace chỉ đọc cache |
| Quality / grouping / variants | EDIT | Pass mới chỉ áp cho snapshot v5; luật ghi PD-04; hard negatives N1–N3 |
| Gu / settings / legacy | EDIT | Thêm v5 + factory v5; v1–v4 chỉ đọc; snapshot cũ không đổi |
| Manual / merge / ledger | READ_ONLY | N2 |
| Gallery / progress / reasons | EDIT (chữ) | `budget_status`, chi tiết ảnh; số Đạt/Dự phòng vẫn từ `policy_disposition` |
| Cache / history | READ_ONLY | Không đổi cache phân tích; marker trong `quality_evidence` |
| COPY / recovery | NOT_APPLICABLE | Xuất ảnh đọc cùng disposition |
| Performance | EDIT (giới hạn) | Giải mã ≤ số ứng viên ảnh nhỏ; log `look_ms`/`series_ms`; bỏ pass SFace mới (−45–63 s) |
| Build / models / handoff | DEV_CANDIDATE | D002/D003; không model mới |
