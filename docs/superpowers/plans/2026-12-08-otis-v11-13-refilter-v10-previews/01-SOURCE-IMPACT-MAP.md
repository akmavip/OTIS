# v11.13 Source impact map (verified @ `7a17be2`)

| File / symbol (caller) | Action | Protected invariant | Baseline → expected | State / cache | Minimal verification | Rollback |
|---|---|---|---|---|---|---|
| `storage/v10_preview_store.py` (mới): `V10PreviewStore`, `preview_key` (gọi từ `LeanPairEvidence`) | EDIT (mới) | Không đụng bảng checkpoint khác; kết nối chỉ đọc không bị ghi | — → bảng `v10_preview_v1` trong DB checkpoint của run | Bảng mới, khóa SHA-256 họ file; giới hạn 256 MB (PD-04) | `tests/test_v10_preview_store.py` | Bỏ module; bảng thừa không ai đọc |
| `culling/shoot_background_v3.py::extract_background` (gọi từ `LeanPairEvidence.feature`, `shoot_background_v3` dòng ~230 cho selector 3) | EDIT (thêm `png=None`) | Gọi không có `png` y hệt hiện nay; selector 3 không đổi | đọc `row.thumbnail_png` → như cũ, hoặc đọc `png` được truyền | Không | Fence `test_v10_lean_culling.py`, `test_v11_3_quality.py` | Bỏ tham số |
| `culling/lean_pair_v10.py::LeanPairEvidence.__init__/feature/background_pair/source` + `flush_previews` mới | EDIT | Lượt mới: kết luận y hệt. Lọc lại: không decode nguồn, không SFace mới, không dùng `row.thumbnail_png`; thiếu bằng chứng → `FRESH_REQUIRED` như cũ | Lọc lại `FRESH_REQUIRED` mọi cặp → phát lại khi có thumbnail lưu + nguồn đã xác minh | Ghi bảng mới ở lượt mới; Lọc lại chỉ đọc | `tests/unit/test_v10_refilter_previews.py` + fence | Trả guard `cached_only` như cũ |
| `culling/lean_selector_v10.py::apply_shoot_selector_v10` | EDIT (gọi `flush_previews`, mốc log) | Thứ tự chọn, ngân sách ORB, publish nguyên tử không đổi; lỗi ghi không làm hỏng chọn | thêm 1 lời gọi sau publish + `V10_PREVIEW_STORE` | Như trên | `test_store_write_failure_does_not_fail_selection`, `test_selector_v10_same_drops_fresh_vs_refilter` | Bỏ lời gọi |
| `models/face_identity.py::IdentityRun` (`connection`, `cached_only`) | READ_ONLY | SFace cache-only khi Lọc lại | Không đổi | — | Test N4 | — |
| `workflows/reclassify.py::CachedReclassifier.reclassify` (gán `validated_ids`, mở DB chỉ đọc) | READ_ONLY | Lọc lại không ghi DB, không decode | Không đổi | DB run mở `mode=ro` | Đọc code; EX-01 | — |
| `workflows/reclassification_evidence.py::build_reclassification_contexts`, `source_matches_saved` | READ_ONLY | Băm họ file trong lần Lọc lại | Không đổi | — | — | — |
| `engine.py` (tạo `IdentityRun(checkpoint_store)`), `storage/analysis_checkpoints.py` | READ_ONLY | Schema bảng hiện có, resume | Không đổi; DB có thêm 1 bảng | Không kiểm schema chặt (đã đọc) | Đọc code | — |
| `culling/delivery_context.py` (nhánh V9, `EpisodeEvidence`), `shoot_selector_v3.py` | READ_ONLY | Selector 1–3 không đổi | Không đổi | — | Fence | — |
| `media/thumbnail_cache.py`, `thumbnail_service.py` | READ_ONLY | Cache chung không đổi (PD-06 không dùng) | Không đổi | — | — | — |
| `culling/keep_budget.py`, `keep_session.py`, `table_coverage.py` | READ_ONLY | Tập SESSION không đổi (B3) | Không đổi | — | Fence `test_keep_session_logic.py` | — |
| `app.py`, worker, UI, packaging | READ_ONLY | Không chữ UI mới (PD-08) | Không đổi | — | Build G4 | — |

Regression matrix (07): Quality/grouping — V10 kết luận chỉ đổi ở Lọc lại theo hướng giống lượt mới. Cache/history — thêm bảng vào DB của run, không sửa run cũ. Performance — Lọc lại +~1 phút (G1), lượt mới thêm một lần ghi. Source — không decode, không ghi nguồn. Gu/settings, Manual/merge, COPY, Gallery: NOT_APPLICABLE (không đổi code đường đó).
