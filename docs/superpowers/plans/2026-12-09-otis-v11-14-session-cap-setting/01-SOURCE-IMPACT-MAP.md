# v11.14 Source impact map (verified @ `ff89ac8`)

| File / symbol | Action | Protected invariant | Verification | Rollback |
|---|---|---|---|---|
| `domain/settings.py`: `KEEP_BUDGET_DEFAULTS_V4`, `validate_keep_budget_options` | EDIT | v1/v2/v3 hình dạng như cũ | `test_validate_keep_budget_v4_shape` + fence v3 | Bỏ v4 |
| `otis_profiles.py::_factory_keep_budget`, `save_factory_delivery` | EDIT | Bảng v1–v3 chỉ đọc; seed một lần | `test_factory_v4_seeds_from_v3` | Đọc lại v3 |
| `culling/keep_budget.py::apply_keep_budget/_apply_v2/_session_pass` | EDIT | Thuật toán v3, marker v3 không đổi; snapshot v3 = 6 | `test_session_cap_from_settings`, fence keep budget | Hằng số 6 |
| `culling/keep_session.py::select_session` | EDIT (tham số `cap`) | Mặc định `SESSION_CAP` 6 | Như trên | Bỏ tham số |
| `desktop/profile_editor.py` | EDIT (ô mới, chặn lăn chuột, ẩn ô L2, chữ) | Không đổi giá trị đã lưu; chỉ hiển thị | Test chữ không Qt; GUI chủ | Revert |
| `culling/lean_selector_v10.py`, V10, `keep_session` luật phiên | READ_ONLY | Không đổi | Fence | — |
| `app.py`, `refilter_saved_run` | READ_ONLY | Dùng gu đã lưu | Đọc code | — |

Regression matrix (07): Quality — chỉ đổi khi chủ đổi ô. Cache/history — thêm bảng factory v4. Gu/settings — snapshot mới version 4. Performance, Source, COPY, Gallery: NOT_APPLICABLE.
