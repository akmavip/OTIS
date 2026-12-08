# OTIS v11.9 — Lane planner theo từng máy (design)

Status: approved (owner auto-approve 2026-12-08: "Đồng ý plan v11.9 … Tự động duyệt phương án lần này").

## Intent

Lọc nhanh hơn trên mọi máy mà không làm hết RAM và không đổi kết quả lọc. App phải tự đo máy và bộ ảnh trước khi quyết định số lane chạy song song.
- Máy test: 16 GB, 14 lõi.
- Máy lọc thật của chủ: 64 GB RAM, 12 GB VRAM.

## Evidence (run [private-id] + v11.7 run [private-id], máy test)

- **Planner hiện tại:** `analysis_pool._target`, `perf_planner.plan_analysis`.
  - Dự trữ mỗi lane = `max(peak×1.25, peak + 12×pixel_lớn_nhất)`, với `peak` là RSS cao nhất từng thấy của một lane.
  - 576 ảnh 36,7 MP → `peak` 1,18 GB → dự trữ 1,57 GB/lane.
- **Thực tế:**
  - RSS thường gặp của một lane ~0,55–0,65 GB (tree RSS ÷ số lane).
  - CPU 17–28%. RAM trống 5,4–6,9 GB không dùng.
  - Kết quả 5–6 lane, 1658 s. Lần v11.7 có thêm 1,2 GB RAM trống → 8 lane, 1185 s.
- **Mỗi lane là một tiến trình 1 luồng** (OMP/MKL/cv2/ORT = 1), nên CPU dùng ≈ số lane / số luồng logic.
- **GPU:** đã có cổng kiểm tra số học (perf-profile.json, DINO `NUMERICAL_MISMATCH`). Production dùng CPU. Không thuộc phạm vi này.

## Goals / non-goals / anti-goals

- **Goal:** số lane = min(giới hạn CPU, giới hạn RAM). Giới hạn RAM tính bằng mức dùng thường gặp đo trên chính bộ ảnh, cộng biên cho đỉnh tạm thời.
- **Goal:** hồ sơ lane theo máy + loại ảnh, để lần chạy sau vào thẳng số lane phù hợp.
- **Goal:** chống hết RAM khi đang chạy.
- **Goal:** log đủ để chủ gửi log từ máy 64 GB và AI chẩn đoán được.
- **Non-goal:**
  - Không đổi GPU/provider.
  - Không đổi mô hình, ngưỡng, policy, kết quả.
  - Không đổi số luồng trong mỗi lane.
  - Không đổi giới hạn CPU (lõi vật lý − 2, tối đa 16).
- **Anti-goal:**
  - Nhanh hơn mà kết quả lọc khác đi.
  - Tối ưu riêng cho máy test.
  - Hết RAM hoặc treo máy.

## Approaches considered

1. **Chỉ hạ hệ số dự trữ** (ví dụ `peak×1.0`, bỏ `+12×pixel`): rẻ, nhưng vẫn là một hằng số. Máy khác hoặc ảnh khác có thể sai.
2. **(Chọn) Thống kê RSS theo từng ảnh:**
   - `typical` = p90 đỉnh-mỗi-ảnh, `spike` = max.
   - Cho phép tối đa K lane đỉnh cùng lúc. Có chốt áp lực RAM khi đang chạy.
   - Lưu hồ sơ theo máy + loại ảnh.
   - Tổng quát vì số liệu là đo trên chính máy và chính bộ ảnh.
3. **Probe tổng hợp trước khi chạy** (giải mã thử N ảnh): tốn thời gian và trùng việc thật. Pool hiện đã dùng ảnh thật đầu tiên làm nhân chứng hiệu chuẩn (PD-04 của v11.7).

## Design

- **Per-asset peak:**
  - Lane reset `asset_peak` khi nhận ảnh, lấy mẫu RSS trong lúc chạy (cơ chế sample hiện có).
  - Khi trả kết quả, ghi `(asset_peak, pixels)` vào deque tối đa 128 mẫu.
  - Lane cũng giữ `rss_now`.
- **`plan_lanes(total, available, cores, typical, spike, k=2)`** (thuần, mới):
  - `reserve = max(2.5 GiB, 15% total)` (giữ nguyên như hiện nay).
  - `budget = available − reserve`.
  - `n_ram` = n lớn nhất thoả `n·typical + min(n,k)·(spike−typical) ≤ budget`.
  - `workers = min(16, max(1, cores−2), n_ram)`, tối thiểu 1.
  - `limit` ∈ {CPU, RAM, CAP}.
  - `reason`: ADAPTIVE, hoặc SERIAL_MEMORY khi `n_ram = 0`.
- **Thống kê:**
  - `typical` = p90 nếu có ≥ 8 mẫu, ngược lại = `spike` (thận trọng).
  - `available` truyền vào = vm.available + Σ `rss_now` của các lane đang có.
  - Ảnh chờ có pixel lớn hơn mọi ảnh đã đo → `spike += 12×(pixel mới − pixel lớn nhất đã đo)`. Giữ ý nghĩa của hệ số 12 cũ cho phần chưa đo.
- **Chốt áp lực:** `vm.available < max(1 GiB, 5% total)` → reason `MEMORY_PRESSURE` → bỏ lane rảnh ngay (không trễ 3 nhịp), giống SERIAL_MEMORY.
- **Hồ sơ lane (`lane-profile.json`, cạnh file checkpoint trong AppData):**
  - Ghi atomic như `perf_profile.write_profile`.
  - Khoá theo:
    - `machine_key` = sha256(lõi vật lý, lõi logic, RAM GiB, processor).
    - `media_class` = RAW/RASTER + bậc 4 MP của ảnh lớn nhất.
    - `version` = 1.
  - **Seed:** khi pool khởi động có hồ sơ khớp → dùng typical/spike làm thống kê ban đầu, bỏ pha 1 lane đơn lẻ. Mẫu đo thật vẫn cập nhật liên tục.
  - **Ghi** khi pool đóng, nếu đo được ≥ 8 mẫu: thay bằng số đo của lần chạy này.
  - File hỏng hoặc không khớp → bỏ qua (về đường hiệu chuẩn bằng ảnh đầu như cũ).
- **Log:**
  - `V11_ANALYSIS_PLAN` thêm `typical_bytes`, `spike_bytes`, `samples`, `limit`, `seeded`.
  - Event mới `V11_LANE_PROFILE` (seed hit/miss/write, machine_key rút gọn, cores, RAM total, media_class).
- **Kết quả lọc không đổi:** số lane chỉ ảnh hưởng lịch chạy. Kết quả từng ảnh vẫn trả theo thứ tự (hợp đồng ORDER của v11.7).

## Verification (không chạy lại 576)

- **Test non-Qt thuần cho `plan_lanes`** với ma trận máy:
  - 8 GB/4 lõi, 16 GB/14 lõi, 32 GB/8 lõi, 64 GB/16 lõi, 64 GB/24 lõi.
  - RAM trống thấp; áp lực RAM.
- **Test pool logic** (fake lane, có sẵn `tests/test_analysis_pool_logic.py`): seed bỏ pha đơn lẻ; MEMORY_PRESSURE bỏ lane ngay.
- **Probe 96 ảnh** (mỗi 6 ảnh lấy 1 từ bộ 576, hardlink, AppData cô lập, đọc trước ổ đĩa như nhau):
  - A = code cũ, B1 = v11.9 lạnh, B2 = v11.9 có hồ sơ.
  - So s/ảnh, số lane, RAM trống thấp nhất.
  - **Kết quả lọc phải giống A 96/96** (hard negative).
- Chủ chạy GUI trên máy 64 GB và gửi log. AI đọc `V11_ANALYSIS_PLAN` / `V11_LANE_PROFILE`.

## Left to builder

Tên biến nội bộ, cách lưu deque, vị trí reset `asset_peak`, trong phạm vi file của impact map.
