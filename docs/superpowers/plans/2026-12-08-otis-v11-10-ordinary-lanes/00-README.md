# OTIS v11.10 — Chia lane cho nút "Phân tích" thường

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (inline, một agent, D011). Steps dùng checkbox.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07 (đọc lại 2026-12-08 cho plan này). `PLAN_CONTRACT_ACK=v1.1`.
**D IDs:** D001, D002, D003, D005 (EX-01), D006, D007, D009, D010, D011, D012, D013, D014, D015, D016.
**Spec:** `docs/superpowers/specs/2026-12-08-otis-ordinary-lanes-design.md`.

**Owner scope:** "Lập plan v11.10" (2026-12-08). Mục tiêu: nút "Phân tích" thường trên album chưa có cache cũng chia lane song song như "Phân tích mới".

**Out of scope:**
- Đường resume / CPU fallback / retry (`resume_cached=True`).
- Đường "Phân tích mới" (giữ nguyên cổng FRESH).
- Lane planner v11.9.
- Model, ngưỡng, policy, grouping, Gu, UI, cài đặt.
- Tăng tốc đường cache-hit.
- GPU.

**Baseline:** nhánh `v9/update`, HEAD `999bc78` (v11.9 xong). Upstream `origin/v9/update`, local đi trước 6 commit. Untracked `1` (timing log cũ, không đụng).
**Build mode:** DEV_CANDIDATE (D002/D003).
**GUI/real-run:** chủ chạy app. AI đọc `V11_ANALYSIS_MODE` / `V11_CACHE_PROBE` / `V11_ANALYSIS_PLAN`.
**QA:** xem `QA-MANIFEST.md`. Chỉ non-Qt. Probe 96 ảnh là EX-01 (cần chủ duyệt lại cho v11.10).
**Known blockers:**
- Ổ C ít chỗ trống, nên probe tiếp tục dùng hardlink `probe-v119\subset`.
- Máy test 16 GB không đại diện máy 64 GB.

## Architecture

- Cổng pool hiện tại (`stream_analysis.py:116`) tách thành hàm thuần `pool_mode()` với hai chế độ:
  - **FRESH:** điều kiện cũ, byte-for-byte.
  - **ORDINARY:** "Phân tích" thường, không resume.
- Trong ORDINARY, `CacheProbe` hỏi raw-observation cache trước cho từng ảnh của batch:
  - Ảnh trúng đi `score()` tuần tự như hôm nay.
  - Ảnh trượt đi `pool.score_batch` (lane `force_cold=True`, như FRESH).
- Lane không đụng DB. Coordinator vẫn là người ghi duy nhất.
- Pass cuối và finalize không đổi.

## G1 findings (đã đọc source thật, HEAD 999bc78)

- **`stream_analysis.analyze_stream`:**
  - `cold_prep` (dòng 107) đúng cho cả "Phân tích" thường khi selector v4 + Auto + không resume.
  - Pool chỉ tạo khi `force_cold` (dòng 116). `SceneStream` chỉ bật khi có pool (dòng 128).
  - Vòng batch dùng pool (dòng 236–262) đưa *mọi* ảnh chưa có record vào `score_batch` và assert thứ tự (`ANALYSIS_ORDER_MISMATCH`).
- **App:**
  - "Phân tích" gọi `start_analysis()`, tức `force_cold=False`, `resume_cached=False` (`otis_actions.analyze`, `app.py:1560`).
  - "Phân tích mới" gọi `fresh=True`, tức `force_cold=True`.
  - Resume / CPU fallback gọi `resume_cached=True` (`app.py:1521/1827/1835`).
- **Cache:**
  - `engine.analyze_asset` (dòng 250) tra `get_observation` khi `not force_cold`.
  - Khoá = `observation_key_for(asset, fingerprints, opts)`, cần vân tay nội dung (`capture_source_fingerprints((asset.path, *asset.companions))`).
  - `get_observation` → `_get_observation_payload`: SELECT + UPDATE `last_access` (ghi).
  - Kết nối SQLite tạo trên luồng worker của app.
- **Pool:**
  - `score_batch` là generator: chỉ nạp ảnh vào hàng đợi khi được `next()` lần đầu.
  - Batch rỗng không mở lane.
  - Lane: `_serve` → `analyze_asset(force_cold=True, publish_raw=False)`.
- **Chi phí băm (probe B3):** `ASSET_SOURCE_HASH` trung bình 166 ms, tối đa 369 ms mỗi lần.
- **Bằng chứng cổng:** v11.6 PROGRESS:35 cho thấy đường thường 576 ảnh mất 2658,7 s, 0 `V11_WORKER_RESULT`, khoảng 4,6 s/ảnh.

## Technical decisions (AI đề xuất, chờ chủ duyệt)

- **PD-01 Cổng ORDINARY:**
  - `pool_mode(cold_prep, force_cold, resume_cached, parallel, selector, analyzer_ok)` → `"FRESH" | "ORDINARY" | None`.
  - FRESH giữ đúng điều kiện cũ.
  - ORDINARY = `cold_prep and not force_cold and not resume_cached and parallel and selector == 4 and analyzer_ok`.
- **PD-02 Cache trước, lane cho ảnh trượt** (phương án 1 của spec). Ảnh trúng không bao giờ gửi cho lane.
- **PD-03 `CacheProbe(store, settings, cancel, workers)`** (module mới `performance/cache_probe.py`), với `misses(assets) -> set[str]` (asset_id trượt):
  - Băm vân tay trên `ThreadPoolExecutor(max_workers=min(4, cores))`, chỉ đọc file.
  - `observation_key_for` + `has_observation` chạy trên luồng gọi.
  - Kiểm tra cancel giữa các ảnh; khi cancel thì ném `FingerprintCancelled`.
  - Lỗi băm (OSError…) → trượt.
- **PD-04 `AnalysisCheckpointStore.has_observation(key) -> bool`:**
  - Cùng điều kiện WHERE với `_get_observation_payload`.
  - Không giải mã, không UPDATE `last_access`.
  - Khoá sai định dạng → False.
- **PD-05 Trúng chỉ là gợi ý:** nếu payload trúng nhưng khôi phục thất bại, `analyze_asset` vẫn tự phân tích đầy đủ như hôm nay (chậm hơn, không sai).
- **PD-06 `score_batch` nạp ngay khi gọi:**
  - Thành hàm thường: nạp `_feed` rồi trả generator.
  - Nhờ vậy lane chạy ảnh trượt trong lúc coordinator xử lý ảnh trúng.
  - Hành vi với caller hiện tại (FRESH) không đổi.
- **PD-07 `SceneStream`** bật cùng pool ở ORDINARY như FRESH. `CandidateVerifier(read_vectors=not force_cold)` giữ nguyên (ORDINARY đọc vector cache như đường thường hôm nay).
- **PD-08 Log:**
  - `V11_ANALYSIS_MODE` một lần mỗi lượt: `mode` = FRESH_POOL / ORDINARY_POOL / SERIAL, và `reason`.
  - `V11_CACHE_PROBE` mỗi batch: `hits`, `misses`, `probe_ms`.
- **PD-09 Hoàn tác:** hằng `ORDINARY_POOL_ENABLED = True` trong `stream_analysis.py`. Đặt False là về đúng đường cũ. Không thêm cài đặt UI.
- **PD-10 Hard negatives:**
  - Probe D1 (thường, cache trống) phải cho kết quả giống C0 (thường, code cũ) 96/96.
  - D2 (thường, cache đầy) phải có 0 `V11_WORKER_RESULT` và kết quả giống C1 96/96.
- **EX-01 (D005), cần chủ duyệt:** 4 probe 96 ảnh do AI chạy, cùng harness v11.9.
  - Hardlink chỉ đọc, `LOCALAPPDATA` cô lập trong `probe-v119\appdata`.
  - Thêm `-Mode ordinary` (gọi `start_analysis()`) và `-Warm` (giữ AppData của lượt trước để cache trúng).
  - Không đụng AppData hay lịch sử của chủ.

## Review Focus

1. Album trộn ảnh trúng/trượt: thứ tự trả về và record phải đúng từng ảnh. Không gửi ảnh trúng cho lane.
2. Cache có payload hỏng hoặc chữ ký đo khác (đổi model/cài đặt đo): coi là trượt, hoặc phân tích lại đúng như hôm nay.
3. Huỷ (cancel) giữa lúc băm thăm dò: luồng phụ dừng, không treo, không lộ tiến trình lane.
4. Resume / CPU fallback / "Phân tích mới": hành vi không đổi.
5. File nguồn đổi giữa lúc thăm dò và lúc phân tích: lane băm lại, pass cuối kiểm tra; không dùng số đo cũ cho file mới.

## Tasks

### Task 0: Probe baseline (trước khi sửa code, HEAD 999bc78)

- [ ] Harness: thêm `-Mode ordinary` vào `run-probe.ps1` + `driver.py` (env `PROBE_FRESH=0` → `start_analysis()`), và `-Warm` (không xoá AppData).
- [ ] C0 = thường, cache trống. C1 = thường, `-Warm` sau C0. Lưu `appdata-copy` mỗi lượt.
- [ ] Kỳ vọng: C0 không có `V11_WORKER_RESULT` (tuần tự). C1 trúng cache phần lớn.

### Task 1: `pool_mode` + `has_observation`

**Files:** Modify `src/otis_culling/workflows/stream_analysis.py` (thêm `pool_mode`, chưa đổi call site), `src/otis_culling/storage/analysis_checkpoints.py` (`has_observation`). Test (mới) `tests/test_ordinary_lanes_logic.py`.

- [ ] Test (RED):
  - `test_pool_mode_gate`: FRESH với điều kiện cũ; ORDINARY khi `force_cold=False, resume_cached=False`; None khi `resume_cached`, `parallel=False`, selector 3, hoặc analyzer không sẵn.
  - `test_has_observation_read_only`: put → True; khoá lạ / sai định dạng → False; `last_access` không đổi sau khi gọi.
- [ ] Chạy → FAIL. Code. Chạy → PASS.

### Task 2: `CacheProbe` + `score_batch` nạp ngay

**Files:** Create `src/otis_culling/performance/cache_probe.py`. Modify `performance/analysis_pool.py` (`score_batch`). Test `tests/test_ordinary_lanes_logic.py` + fence `tests/test_analysis_pool_logic.py`, `tests/test_lane_planner_logic.py`.

- [ ] Test (RED):
  - `test_cache_probe_splits_hits`: store giả trúng 2/5 ảnh → `misses()` trả đúng 3 id. `has_observation` gọi trên luồng gọi (so `threading.get_ident`).
  - `test_cache_probe_hash_error_is_miss`: hàm băm ném OSError cho 1 ảnh → ảnh đó là trượt, không ném ra ngoài.
  - `test_cache_probe_cancel`: cancel → `FingerprintCancelled`, executor đã tắt.
  - `test_score_batch_feeds_before_iteration`: gọi `score_batch(assets)` chưa `next()` → `_feed` đã có đủ ảnh.
- [ ] Chạy → FAIL. Code. Chạy test mới + fence → PASS.

### Task 3: Nối vào `analyze_stream`

**Files:** Modify `src/otis_culling/workflows/stream_analysis.py` (cổng dòng 116, vòng pool 236–262, log PD-08, hằng PD-09).

- [ ] Test (RED) `test_ordinary_batch_routes_hits_serially`: fake pool ghi lại các ảnh nhận được, fake probe trúng ảnh 1 và 3 trong 4 → pool chỉ nhận ảnh 2, 4; `score()` gọi đủ 4 ảnh theo thứ tự. Dùng helper thuần `route_batch(items, misses)` tách ra từ vòng lặp nếu cần để test không cần scanner thật.
- [ ] Chạy → FAIL. Code. Chạy toàn bộ test v11.10 + fence → PASS. `py_compile`, `git diff --check`.
- [ ] Commit (local).

### Task 4: Build + probe + checkpoint

- [ ] `build.cmd` → candidate mới. Kiểm độc lập: models chung, EXE gốc nguyên, SHA khớp report.
- [ ] D1 = thường, cache trống (v11.10). D2 = thường, `-Warm` sau D1.
- [ ] Đạt khi:
  - D1 = C0 và D2 = C1, 96/96.
  - D1 nhanh hơn C0 rõ rệt.
  - D2 không chậm hơn C1 quá 5%, và có 0 `V11_WORKER_RESULT`.
  - RAM trống thấp nhất ≥ mức dự trữ.
- [ ] Không đạt → D014: tối đa 2 lần thử, sau đó đặt `ORDINARY_POOL_ENABLED = False` và báo trung thực.
- [ ] Ghi `probe-v119\REPORT-PROBE-V1110.md`, cập nhật PROGRESS/QA, commit docs local. Không push, không handoff.
