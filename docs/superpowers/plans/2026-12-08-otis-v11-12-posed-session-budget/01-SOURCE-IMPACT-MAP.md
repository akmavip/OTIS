# v11.12 Source impact map (đã kiểm source @ `2d48e19`)

Contract 01 (bảng impact tối thiểu), 07 (ma trận regression). D007/D010: chỉ sửa file EDIT; file CONDITIONAL phải cập nhật bảng này trước khi sửa.

## EDIT

| File / symbol | Caller | Bất biến cần giữ | Hành vi mới | State/cache | Kiểm tối thiểu |
|---|---|---|---|---|---|
| `culling/keep_session.py` (mới): `candidate_runs`, `build_sessions`, `split_scenes`, `select_session` | `keep_budget._apply_v3` | Không decode, không model, không ghi | Logic phiên PD-02..PD-07 | Không | `tests/test_keep_session_logic.py` |
| `culling/keep_budget.py`: `apply_keep_budget(+identity)`, `_apply_v3`, `_collect_vectors`, `is_reserve`, `clear_keep_budget`, `budget_status`, `KEY3`, `SUMMARY_KEY3` | `groups.apply_groups` | Nhánh v1/v2 giữ nguyên byte logic; REASON giữ nguyên | v3 = v2 trùng → phiên → trần v2 | Marker mới `keep_budget_v3`; v1/v2 vẫn đọc được | Test v3 + fence v1/v2 |
| `culling/groups.py:183-184` | `DuplicateService.apply_groups` | Thứ tự: V10 → table coverage → keep budget | Truyền `identity=self.identity_run` | Không | Đọc code + test pipeline |
| `core.py:256` `policy_disposition` | gallery, filter, transfer, catalog | Disposition v1/v2 không đổi | Thêm khóa `keep_budget_v3` | Không | `test_v3_reserve_disposition_and_manual_keep` |
| `domain/settings.py`: `KEEP_BUDGET_DEFAULTS_V3`, `validate_keep_budget_options` | profiles, policy validate | v1/v2 hợp lệ như cũ | Chấp nhận v3 | Không | `test_validate_keep_budget_v3_shape` |
| `otis_profiles.py`: `_factory_keep_budget`, `save_factory_delivery` | snapshot factory, Thiết lập gu | Bảng v1/v2 chỉ đọc; Gu tùy biến không bị đổi | Bảng `factory_keep_budget_v3` seed v2 → v1 → mặc định | Bảng mới, versioned | `test_factory_v3_seeds_from_v2_then_v1` |
| `desktop/detail_decision.py:167-175` | khung chi tiết ảnh | Câu v1/v2 giữ nguyên | Câu `SESSION` (PD-10) | Không | `test_detail_text_v3_session` |
| `desktop/review_filters.py:40` `MEANINGS` | bộ lọc Dự phòng | Danh mục RESERVE không đổi | Câu mô tả | Không | Đọc code |
| `desktop/profile_editor.py` (fill/draft/reset) | Thiết lập gu | v1/v2 hiển thị như cũ | v3 hiển thị như v2 | Không | `py_compile` + GUI chủ |

## READ_ONLY (đã kiểm, không sửa)

| File / symbol | Lý do giữ nguyên | Rủi ro nếu hiểu sai |
|---|---|---|
| `models/face_identity.py` `SFaceAdapter`, `IdentityRun.collect` | Dùng nguyên: kiểm nguồn, decode preview, fallback full JPEG cho mặt < 96 px, cache, cancel, `MAX_RUN_VECTORS` | Gọi ngoài `collect` sẽ bỏ mất kiểm nguồn và cache |
| `models/delivery_roster.py` `annotate_roster`, `complete_match`, `match_faces`, `MATCH_MIN`, `MATCH_MARGIN` | Roster đã loại BACKGROUND, PICTURED, outsider; ngưỡng nhận người | Tự đo lại mặt sẽ conflict với ảnh in, tượng, người nền (G1-3, G1-4) |
| `storage/identity_cache.py` | Khóa cache theo sha nguồn + model + box | Không đổi khóa, không thêm cột |
| `workflows/reclassify.py:195-213` | Lọc lại: `cached_only=True` trên checkpoint của run | B6 phụ thuộc vào đường này |
| `engine.py:195` (provisional, không identity), `engine.py:505-515` (finalize có identity) | Provisional không chạy keep budget | — |
| `culling/lean_selector_v10.py`, `shoot_selector_v3.py`, `shoot_background_v3.py`, `delivery_context.py` | V10 giữ nguyên; v11.12 chỉ đọc kết quả qua disposition | Đổi V10 sẽ làm hỏng 19 ảnh V10 đang bỏ và đổi thời gian |
| `otis_profiles.shoot_options` | Chỉ đọc `solo_cap` / `duo_cap` | Không ghi `shoot_options` |
| `culling/table_coverage.py`, `table_toast.py` | Ảnh bàn giữ luật v11.11 | — |
| `culling/ranker.rank_group` | Xếp hạng trong cảnh | — |
| `app.py:2205` `budget_status`, `desktop/issue_presentation.py`, `photo_grid` | Đã dùng `REASON`, không cần biết v3 | — |
| Worker phân tích, lanes v11.10, `models/installed.py`, `tools/package_windows.py`, `build.cmd` | Không đụng; SFace không chuyển vào worker | — |
| Catalog, transfer, lịch sử | Dự phòng vẫn đếm là "Lỗi" trong catalog/transfer như v11.8 PD-08 | — |

## 07 regression matrix

| Khu vực | Đánh giá |
|---|---|
| Source / RAW+JPG / stale | READ_ONLY. `collect` tự kiểm `source_matches_saved` |
| Model / worker | READ_ONLY về model. SFace chạy ở finalize (thread worker hiện có), một adapter cho mỗi run, có cancel |
| Quality / grouping / variants | EDIT (bước mới). Unknown = bỏ qua; không bắc cầu giữa các phiên; hard negative N1–N3 |
| Gu / settings / legacy | EDIT, có version: v3 mới; v1/v2 giữ nguyên |
| Manual / merge / ledger | READ_ONLY. Giữ tay và merge luôn được bảo vệ (`is_reserve`) |
| Gallery / reasons | EDIT chữ; disposition đi qua `policy_disposition` |
| Cache / history | Dùng cache identity hiện có; không ghi snapshot cũ; marker mới chỉ ở run mới hoặc Lọc lại có v3 |
| COPY / recovery | NOT_APPLICABLE (chỉ đổi disposition như v11.8) |
| Performance | Ước tính +1–1,5 phút lượt lạnh; ấm/Lọc lại khoảng 0; giới hạn bằng lọc trước + `MAX_RUN_VECTORS` + cancel |
| Build / models | DEV_CANDIDATE, không thêm model |
