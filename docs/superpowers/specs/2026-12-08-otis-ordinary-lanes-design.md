# OTIS v11.10 — Chia lane cho nút "Phân tích" thường (design)

Ngày 2026-12-08. Chủ yêu cầu: "Lập plan v11.10", sau khi biết nút "Phân tích" thường không dùng bộ chia lane.

## Vì sao

- Khi bấm "Phân tích" (không phải "Phân tích mới") trên một album chưa có cache, ảnh được phân tích **tuần tự**, khoảng 4,6 s/ảnh trên máy test.
  - Bằng chứng: v11.6 chạy 576 ảnh mất 2658,7 s và không có `V11_WORKER_RESULT` nào.
- Đường "Phân tích mới" dùng lane: khoảng 2,2 s/ảnh với v11.9 trên probe 96 ảnh.
- Cổng hiện tại ở `workflows/stream_analysis.py:116`: `cold_prep and force_cold and parallel_analysis and selector==4`.
  - V11 (`bd43134`) cố ý giữ đường thường và đường resume ở chế độ tuần tự/prefetch/cache. Đây là giới hạn rủi ro từ lúc đó, không phải lỗi.
- Đường thường còn có ưu điểm mà đường mới không có: **tái dùng số đo đã lưu** (raw observation cache).
  - Khoá cache gồm vân tay nội dung file và chữ ký đo (`engine.analyze_asset`, `get_observation`).
  - Lane luôn chạy `force_cold=True` và không đọc cache.

## Mục tiêu

- "Phân tích" thường trên album mới (cache trống hoặc trượt) nhanh xấp xỉ "Phân tích mới".
- Ảnh đã có trong cache vẫn đi đường tái dùng như hôm nay. Không phân tích lại thứ đã đo.
- Kết quả lọc giữ nguyên so với "Phân tích" thường hiện tại.

**Không làm:**
- Đường resume/CPU fallback/retry (`resume_cached=True`).
- Đường "Phân tích mới".
- Lane planner v11.9.
- Model, ngưỡng, policy, grouping, UI, cài đặt.
- Tăng tốc đường cache-hit (lượt 576 ảnh tái dùng cache mất 903,6 s; để việc khác).

**Anti-goal:** lane đọc/ghi DB checkpoint; ảnh đã có cache bị đo lại; kết quả lệch so với đường thường.

## Phương án đã cân nhắc

1. **Cache trước, lane cho ảnh trượt (chọn).**
   - Coordinator hỏi cache cho từng ảnh trước. Ảnh trúng đi đường tái dùng tuần tự hiện có; ảnh trượt gửi cho lane.
   - Lane và DB giữ nguyên hợp đồng "coordinator-only publication".
   - Chi phí: băm thêm một lần cho mỗi ảnh (khoảng 166 ms đo ở probe B3), chạy trên luồng phụ.
2. **Lane tự đọc cache.**
   - Đỡ băm lặp, nhưng lane phải mở DB. `get_observation` có ghi `last_access`, và đường hit còn ghi thumbnail.
   - Phá hợp đồng một-người-ghi của v11. Loại.
3. **Bật lane cho mọi ảnh như "Phân tích mới".**
   - Đơn giản, nhưng đo lại cả ảnh đã có cache: chậm hơn hôm nay với album đã phân tích, và bỏ cache. Loại.

## Thiết kế

- Cổng mới: `pool_mode(...)` trả `FRESH` (giữ nguyên điều kiện cũ), `ORDINARY`, hoặc `None`.
  - `ORDINARY` = `cold_prep and not force_cold and not resume_cached and parallel_analysis and selector==4`.
  - Cùng điều kiện analyzer `IsolatedFaceAnalyzer.available` như FRESH.
- `CacheProbe`:
  - Băm vân tay nguồn trên tối đa 4 luồng phụ (chỉ đọc file).
  - Tạo khoá và tra `has_observation(key)` trên luồng coordinator, vì kết nối SQLite gắn với luồng.
  - Tra cache chỉ đọc: không giải mã, không cập nhật `last_access`.
  - Lỗi băm thì coi là trượt; lane sẽ báo lỗi thật như hôm nay.
- Vòng batch dùng pool (đã có):
  - Trong chế độ ORDINARY chỉ đưa ảnh trượt vào `score_batch`.
  - Ảnh trúng gọi `score()` tuần tự, đúng thứ tự trong batch.
- Pass cuối, finalize, `CandidateVerifier(read_vectors=not force_cold)` giữ nguyên.
  - `SceneStream` bật cùng pool, như FRESH.
- Log:
  - `V11_ANALYSIS_MODE` (mode, lý do).
  - `V11_CACHE_PROBE` theo batch (hits, misses, probe_ms).
- Hoàn tác: hằng `ORDINARY_POOL_ENABLED` trong `stream_analysis`. Đặt False là về đúng đường cũ.

## Phần để người làm tự quyết

- Kích thước pool luồng băm (≤ 4).
- Vị trí helper (module mới `performance/cache_probe.py`).
- Tên test.
