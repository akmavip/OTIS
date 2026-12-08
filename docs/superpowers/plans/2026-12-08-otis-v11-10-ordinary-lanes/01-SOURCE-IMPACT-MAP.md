# v11.10 Source Impact Map

Matrix theo `07-REVIEW-GATES.md`. Chỉ các dòng dưới đây được sửa (D010). Symbol đã đối chiếu với HEAD `999bc78`.

| File / symbol (caller) | Action | Protected invariant | Baseline → expected | State/cache | Verification | Rollback |
|---|---|---|---|---|---|---|
| `workflows/stream_analysis.py` · `analyze_stream` (cổng dòng 116, SceneStream 128, vòng pool 236–262), `pool_mode` (mới), `ORDINARY_POOL_ENABLED` (mới) · caller `app.AnalysisWorker` (app.py:593) | EDIT | FRESH giữ đúng điều kiện cũ; resume/warm_manifest/serial không đổi; ORDER_MISMATCH vẫn assert; pass cuối và finalize không đổi | "Phân tích" thường: ảnh trượt cache → lane; ảnh trúng → `score()` tuần tự | Đọc cache qua `has_observation` (chỉ đọc) | `test_pool_mode_gate`, `test_ordinary_batch_routes_hits_serially`; probe D1/D2 | `ORDINARY_POOL_ENABLED=False` hoặc revert |
| `performance/cache_probe.py` (mới) · `CacheProbe` | EDIT (tạo) | Chỉ đọc file nguồn; không ghi DB; cancel được; lỗi băm → trượt | – | – | `test_cache_probe_*` | Xoá file |
| `storage/analysis_checkpoints.py` · `has_observation` (mới) | EDIT (thêm) | Schema, khoá, `get_observation`/`put_observation`, LRU `last_access` không đổi | Thêm truy vấn SELECT chỉ đọc | Không ghi | `test_has_observation_read_only` | Xoá hàm |
| `performance/analysis_pool.py` · `score_batch` | EDIT | ORDER, REORDER_CAP, cancel, fallback, đóng iterator | Nạp `_feed` lúc gọi thay vì lúc `next()` đầu | – | `test_score_batch_feeds_before_iteration` + fence `test_analysis_pool_logic.py`, `test_lane_planner_logic.py` | Revert |
| `engine.py` (`analyze_asset`, `finalize_groups`), `analysis.py`, models/face/variant, `culling/*`, `core.py`, settings/profiles, UI (`app.py`, `desktop/*`), transfers, packaging | READ_ONLY | Kết quả lọc, cache hit path, Gu, gallery, copy | Không đổi | – | Probe D = C 96/96 | – |
| `performance/perf_planner.py`, `lane_profile.py`, `analysis_pool` (phần còn lại) | READ_ONLY | Lane planner v11.9 | Không đổi | `lane-profile.json` dùng chung | – | – |

Regression matrix 07:
- **Model/worker lifecycle:** EDIT. Witness là fence test + probe.
- **Cache/history:** EDIT (đọc thêm). Witness là `has_observation` test + D2 trúng cache, 0 worker result.
- **Performance:** EDIT. Witness là probe log.
- **Các dòng khác:** NOT_APPLICABLE (không đổi quyết định, Gu, gallery, copy, build layout).
