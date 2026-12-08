# OTIS v11.9 — Lane planner theo từng máy

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (inline, một agent, D011). Steps dùng checkbox.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07 (đã đọc 2026-12-08). `PLAN_CONTRACT_ACK=v1.1`.
**D IDs:** D001, D002, D003, D005 (EX-01), D006, D007, D009, D010, D011, D013, D014, D015, D016.
**Spec:** `docs/superpowers/specs/2026-12-08-otis-lane-planner-design.md`.

**Owner scope:** "Đồng ý plan v11.9, sau khi task trước hoàn thành" (2026-12-08):
- Tối ưu số worker/lane để giảm thời gian lọc.
- Dùng tốt trên mọi máy; mọi máy phải được tính toán cẩn thận trước khi chạy.
- Lưu hồ sơ máy để lần sau vào thẳng số lane phù hợp, không cần chạy nóng riêng.
- Test hiệu năng không cần chạy lại 576 ảnh.

**Out of scope:**
- GPU/provider (giữ cổng số học hiện có).
- Mô hình, ngưỡng, policy, grouping, kết quả lọc.
- Số luồng trong mỗi lane.
- Giới hạn CPU `min(16, lõi vật lý − 2)`.
- Đường phân tích tuần tự.
- UI.

**Baseline:** nhánh `v9/update`, HEAD `4cc309c` (v11.8 xong; upstream `origin/v9/update`, local đi trước 3 commit). Untracked `1` (timing log cũ, không đụng).
**Build mode:** DEV_CANDIDATE (D002/D003).
**GUI/real-run:** chủ chạy app trên máy 64 GB và gửi log. AI đọc `V11_ANALYSIS_PLAN` / `V11_LANE_PROFILE`.
**QA:** xem `QA-MANIFEST.md`. Chỉ non-Qt. Probe 96 ảnh là EX-01.
**Known blockers:**
- Ổ C còn ~10,8 GB trống. Vì vậy probe dùng hardlink, không sao chép ảnh.
- Máy test 16 GB không đại diện máy 64 GB.

## Architecture

- Thay công thức dự trữ RAM trong `OrderedAnalysisPool._target` bằng thống kê RSS theo từng ảnh (`typical` p90, `spike` max) và hàm thuần mới `perf_planner.plan_lanes`.
- Thêm chốt áp lực RAM.
- Thêm hồ sơ `lane-profile.json` theo máy + loại ảnh để seed lần sau.
- Lịch chạy đổi; kết quả từng ảnh và thứ tự trả về không đổi.

## G1 findings (đã đọc source thật)

- **`analysis_pool.py`:**
  - `_Lane.sample()` giữ `peak` = max RSS mọi lúc (monotone).
  - `_target()` lấy `cost = max(peak×1.25, peak + 12×largest)` và `owned = Σ lane.peak`.
  - Pool `peak = max(lane.peak)`.
  - Pha nhân chứng: khi `peak == 0`, 1 lane, 1 ảnh (PD-04 v11.7).
  - `_update_lanes`: SERIAL_MEMORY bỏ lane ngay; lý do khác trễ 3 nhịp.
- **`perf_planner.plan_analysis`:** chỉ `_target` gọi. Giữ nguyên hàm (không xoá, D010).
- **Lane = tiến trình `spawn`, mỗi lane 1 luồng native** (`_serve`). `variant_landmarks` không tạo tiến trình con.
- **Pool được tạo duy nhất ở `workflows/stream_analysis.py:121`.**
  - `AnalysisCheckpointStore.__init__` không lưu `path` → cần thêm `self.path` (additive) để biết thư mục AppData.
  - Đây là cùng thư mục với `perf-profile.json` (`app.py:493`, `checkpoint_path.parent`).
- **Test có sẵn:** `tests/test_analysis_pool_logic.py` (fake lane, monkeypatch `_target`, 7 test).

## Technical decisions (AI đề xuất, auto-approved)

- **PD-01 Thống kê per-asset:**
  - `asset_peak` reset mỗi ảnh. Deque 128 mẫu `(asset_peak, pixels)`.
  - `typical` = p90 khi ≥ 8 mẫu, ngược lại = `spike`.
  - `spike` = max mẫu (và ≥ seed).
- **PD-02 `plan_lanes(total, available, cores, typical, spike, k=2)`:**
  - `reserve = max(2.5 GiB, ⌈15% total⌉)` (giữ nguyên).
  - `n_ram` = n lớn nhất thoả `n·typical + min(n,k)·(spike − typical) ≤ available − reserve`.
  - `workers = min(16, max(1, cores − 2), n_ram)`, tối thiểu 1.
  - Trả `workers, reserve, budget, limit (CPU/RAM/CAP), reason (ADAPTIVE/SERIAL_MEMORY)`.
- **PD-03** K = 2 lane đỉnh cùng lúc. Đỉnh là pha giải mã tạm thời. Lưới an toàn là PD-05.
- **PD-04 Phần chưa đo:**
  - `available` truyền vào = `vm.available + Σ rss_now` (RSS hiện tại, thay vì đỉnh).
  - Ảnh chờ lớn hơn mọi ảnh đã đo → `spike += 12 × (pixels_mới − pixels_max_đã_đo)`.
- **PD-05 Chốt áp lực:** `vm.available < max(1 GiB, 5% total)` → `MEMORY_PRESSURE` → workers = số lane − 1 (tối thiểu 1), bỏ lane rảnh ngay như SERIAL_MEMORY.
- **PD-06 Hồ sơ lane `lane-profile.json`:**
  - Nằm cạnh checkpoint. Ghi atomic.
  - Khoá: version 1, `machine_key` sha256(lõi vật lý, lõi logic, RAM GiB, `platform.processor()`), `media_class` (`RAW`/`RASTER` + bậc 4 MP ảnh lớn nhất).
  - Seed thì bỏ pha nhân chứng.
  - Ghi khi `close()` nếu ≥ 8 mẫu. Lỗi đọc/ghi → bỏ qua (không bao giờ làm hỏng lượt lọc).
- **PD-07** Giới hạn CPU giữ `cores − 2` lõi *vật lý*. Không tính siêu phân luồng (v11.7: 8 lane làm mỗi ảnh chậm +17%).
- **PD-08 Log:**
  - `V11_ANALYSIS_PLAN` thêm `typical_bytes`, `spike_bytes`, `samples`, `limit`, `seeded`.
  - Event mới `V11_LANE_PROFILE` (`action` = seed_hit/seed_miss/write/skip, `machine` 12 ký tự đầu, `cores`, `ram_total`, `media_class`).
- **PD-09** Thứ tự và kết quả: không đổi hợp đồng ORDER và fallback tuần tự. Hard negative: probe B phải cho kết quả giống A 96/96.
- **PD-10** GPU không đổi. 12 GB VRAM máy chủ vẫn qua cổng `NUMERICAL_MISMATCH` hiện có. Nới cổng là quyết định riêng vì đổi kết quả.
- **EX-01 (D005)** Probe 96 ảnh do AI chạy, theo lệnh chủ "test lại hiệu năng … không cần chạy lại 576":
  - Hardlink từ bộ 576 (chỉ đọc), `LOCALAPPDATA` cô lập trong `probe-v119\appdata`.
  - Không đụng AppData hay lịch sử của chủ.
  - Mỗi probe đọc trước 96 file để bộ đệm như nhau.

## Review Focus

1. Máy RAM nhỏ (8 GB) hoặc RAM trống rất thấp: phải về 1 lane / SERIAL_MEMORY, không âm, không chia 0.
2. Hồ sơ seed sai hoặc cũ (đổi máy, đổi loại ảnh, file hỏng): bỏ qua đúng; mẫu thật cập nhật.
3. Áp lực RAM khi đang chạy: bỏ lane rảnh ngay, không bỏ lane đang bận (không mất ảnh).
4. Ảnh chờ lớn hơn mọi ảnh đã đo (album trộn JPG nhỏ rồi RAW lớn): spike phải tăng trước khi mở thêm lane.
5. Máy 64 GB: giới hạn là CPU, không phải RAM; `limit=CPU` hiện trong log.

## Tasks

### Task 1: `plan_lanes` thuần + ma trận máy

**Files:** Modify `src/otis_culling/performance/perf_planner.py`. Test (mới) `tests/test_lane_planner_logic.py`.

- [ ] Viết test (RED):
  - `test_matrix_machines`:
    - 16 GiB / 14 lõi, typical 0,65 GiB, spike 1,2 GiB, available 9 GiB → RAM-limited, ≥ 7 lane, `limit == "RAM"`.
    - 64 GiB / 16 lõi, available 50 GiB → 14 lane, `limit == "CPU"`.
    - 64 GiB / 24 lõi → 16 lane, `limit == "CAP"`.
    - 8 GiB / 4 lõi, available 3 GiB → 1 lane, `reason == "SERIAL_MEMORY"`.
  - `test_spikes_bounded_by_k`: với k = 2, tăng n thêm 1 chỉ cộng `typical` sau 2 lane đầu.
  - `test_invalid_inputs_return_one`: số 0, số âm, `available > total` → 1 lane, `reason == "UNKNOWN_RESOURCES"`.
- [ ] Chạy test → FAIL (ImportError `plan_lanes`).
- [ ] Viết `plan_lanes(total, available, cores, typical, spike, k=2) -> LanePlan(workers, reserve_bytes, budget_bytes, limit, reason)`. Giữ `plan_analysis` nguyên vẹn.
- [ ] Chạy test → PASS.

### Task 2: Pool dùng thống kê per-asset + chốt áp lực + log

**Files:** Modify `src/otis_culling/performance/analysis_pool.py` (`_Lane`, `_target`, `_collect`, `_update_lanes`, `_dispatch_to_lane`). Test `tests/test_lane_planner_logic.py` + `tests/test_analysis_pool_logic.py` (fence).

- [ ] Viết test (RED):
  - `test_target_uses_typical_not_peak`:
    - Pool có 10 mẫu ~0,6 GiB và 1 mẫu 1,2 GiB, `vm` giả 16 GiB / 9 GiB trống, 14 lõi.
    - `_target` trả ≥ 7 lane. Công thức cũ trả 4.
  - `test_unseen_larger_media_raises_spike`: ảnh chờ có pixel lớn hơn max đã đo → `spike_bytes` trong event lớn hơn max mẫu.
  - `test_memory_pressure_pops_idle_now`: `vm.available` = 0,5 GiB → reason `MEMORY_PRESSURE`; `_update_lanes` bỏ lane rảnh ngay (không trễ 3 nhịp).
- [ ] Chạy → FAIL.
- [ ] Code:
  - `_Lane`: `asset_peak`, `rss_now`. `sample()` cập nhật cả `peak`, `asset_peak`, `rss_now`.
  - `_dispatch_to_lane` reset `asset_peak = 0`.
  - `_collect` ghi `(asset_peak, pixels)` vào `self.samples` (deque 128).
  - `_target` dùng `plan_lanes` + PD-04/PD-05. `_update_lanes` coi `MEMORY_PRESSURE` như SERIAL_MEMORY.
  - Log PD-08.
- [ ] Chạy test mới + `tests/test_analysis_pool_logic.py` → PASS.

### Task 3: Hồ sơ lane (seed / ghi)

**Files:** Create `src/otis_culling/performance/lane_profile.py`. Modify `analysis_pool.py` (`__init__` thêm `profile_path=None`, `_dispatch_loop` seed, `close` ghi), `workflows/stream_analysis.py:121` (truyền path), `storage/analysis_checkpoints.py` (`self.path = path`, additive).

- [ ] Viết test (RED):
  - `test_profile_roundtrip_and_key_mismatch`:
    - write → read cùng khoá trả typical/spike.
    - Khác `media_class` hoặc `machine_key` → None.
    - File hỏng → None.
  - `test_seed_skips_witness`: pool có seed → lần dispatch đầu mở `plan.workers` lane (không phải 1).
  - `test_close_writes_only_with_enough_samples`: < 8 mẫu → không ghi; ≥ 8 → ghi.
- [ ] Chạy → FAIL.
- [ ] Code:
  - `lane_profile.py`: `machine_key()`, `media_class(assets)`, `read_lane_profile(path, machine, media)`, `write_lane_profile(...)`. Atomic giống `perf_profile.write_profile`.
  - Nối vào pool + `stream_analysis`.
- [ ] Chạy test + fence → PASS. `py_compile`, `git diff --check`.
- [ ] Commit (local).

### Task 4: Build + probe + checkpoint

- [ ] `build.cmd` → candidate mới, kiểm độc lập (models chung, EXE gốc nguyên).
- [ ] Probe B1 (v11.9, chưa có hồ sơ) và B2 (có hồ sơ từ B1). So với A:
  - s/ảnh, lane, RAM trống thấp nhất, tổng thời gian.
  - Kết quả 96/96 giống A.
- [ ] Ghi `REPORT-PROBE-V119.md`, cập nhật PROGRESS/QA, commit docs local. Không push, không handoff.
