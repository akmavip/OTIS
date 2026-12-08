# v11.9 Source Impact Map

Matrix theo `07-REVIEW-GATES.md`. Chỉ các dòng dưới đây được sửa (D010).

| File / symbol (caller) | Action | Protected invariant | Baseline → expected | State/cache | Verification | Rollback |
|---|---|---|---|---|---|---|
| `performance/perf_planner.py` · `plan_lanes` (mới), `LanePlan` (mới) · caller `analysis_pool._target` | EDIT (thêm) | `plan_analysis`, `batch_limit` giữ nguyên byte | Thêm hàm thuần | – | `test_lane_planner_logic.py` | Xoá hàm mới |
| `performance/analysis_pool.py` · `_Lane.sample/__init__`, `OrderedAnalysisPool.__init__/_target/_collect/_dispatch_to_lane/_update_lanes/_dispatch_loop/close` · caller `stream_analysis.analyze_stream` | EDIT | Thứ tự trả về (ORDER), fallback tuần tự, cancel, timeout lane, REORDER_CAP, chỉ bỏ lane rảnh, nhân chứng khi không seed | Lane count tính theo typical/spike; áp lực RAM bỏ lane ngay; seed bỏ pha nhân chứng | Đọc/ghi `lane-profile.json` (mới, không đụng file cũ) | Test pool mới + fence `test_analysis_pool_logic.py`; probe A/B | Revert commit; xoá `lane-profile.json` vô hại |
| `performance/lane_profile.py` (mới) | EDIT (tạo) | Không bao giờ ném lỗi ra lượt lọc | – | File mới trong AppData | `test_profile_roundtrip_and_key_mismatch` | Xoá file |
| `workflows/stream_analysis.py:121` · `analyze_stream` | EDIT (1 dòng) | Điều kiện bật pool không đổi | Truyền `profile_path` | – | Static + probe | Revert dòng |
| `storage/analysis_checkpoints.py` · `AnalysisCheckpointStore.__init__` | EDIT (additive `self.path`) | Schema, khoá, hành vi store không đổi | Thêm thuộc tính | – | Static | Revert dòng |
| `engine.py`, `analysis.py`, model/face/variant, `culling/*`, `core.py`, settings/profiles, UI, transfers, packaging | READ_ONLY | Kết quả lọc, provider, cache, Gu, gallery, copy | Không đổi | – | Probe B = A 96/96 | – |
| `performance/gpu_service.py`, `perf_profile.py`, `perf_probe.py` | READ_ONLY | Cổng GPU số học, perf-profile.json | Không đổi | – | – | – |

Regression matrix 07:
- **Model/worker lifecycle:** EDIT. Witness là probe + fence test.
- **Performance:** EDIT. Witness là probe log.
- **Cache/history:** NOT_APPLICABLE (file hồ sơ mới, không đổi khoá cache).
- **Các dòng khác:** NOT_APPLICABLE.
