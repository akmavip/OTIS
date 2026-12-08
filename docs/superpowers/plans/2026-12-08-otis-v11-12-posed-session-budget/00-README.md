# OTIS v11.12 — Ngân sách theo phiên tạo dáng: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (native, một agent theo D011) để thực hiện plan theo từng task. Các bước dùng checkbox (`- [ ]`).

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07 (bắt buộc đọc trước khi làm). `PLAN_CONTRACT_ACK=v1.1`. D áp dụng: D001–D004, D007, D009–D016. D005/D006 chỉ được ngoại lệ khi chủ duyệt EX-01/EX-02 bên dưới.

**Goal:** Với các phiên chụp tạo dáng dài (cùng 1–2 người, cùng chỗ, chụp liền), mỗi cảnh chỉ còn 1–2 ảnh Đạt. Phần dư vào Dự phòng. Không đụng ảnh sự kiện, ảnh nhóm, ảnh người chưa xác định.

**Architecture:** Thuật toán keep budget lên v3 = luật trùng v2 (giữ nguyên) + **bước phiên** + trần cứng v2 (giữ nguyên). Bước phiên chỉ dùng bằng chứng đã có:
- roster v9 (`delivery_roster_v9`), đã loại người nền, người lạ, mặt chưa rõ;
- vector SFace qua `IdentityRun` có sẵn (có cache, Lọc lại chỉ đọc cache);
- so khớp người bằng `delivery_roster.complete_match` có sẵn (ngưỡng 0,64, biên 0,09);
- DINO `group_embedding` đã lưu để tách cảnh.

Không có đồ thị người toàn album, không đặt tên người, không lưu danh tính sang lượt sau.

**Tech Stack:** Python 3.12, PySide6 (chỉ UI chữ), OpenCV SFace/YuNet đã có trong `models/` (không thêm model).

**Spec:** chính plan này: Owner scope + G1 findings + PD-01..PD-12. Rút từ phiên làm việc với chủ ngày 2026-12-08, sau khi chủ nghiệm thu run v11.11 `[private-id]`.

## Global Constraints

- Contract v1.1, áp dụng đầy đủ theo điều khoản đã dẫn chiếu; không chép lại ở đây.
- Snapshot cũ: options v1 chạy v1, options v2 chạy v2, giống hệt hiện nay. Chỉ snapshot factory mới mang `{"version": 3, ...}`.
- Không đổi ngưỡng nhận người (0,64/0,09), không đổi V10 (`lean_selector_v10`, `shoot_selector_v3`), không đổi table coverage, luật trùng v2 hay trần v2.
- Hằng số phiên nằm trong code, không mở UI (PD-05). Số ảnh mỗi cảnh lấy từ `shoot_options.solo_cap` / `duo_cap` hiện có (PD-06).
- Không log tên file, đường dẫn hay vector (02-LEAN-QA-LOGS).
- Chuỗi UI tiếng Việt theo PD-10.

---

## Trạng thái

**APPROVED 2026-12-08** — chủ: "Duyệt, triển khai". Áp dụng PD-01..PD-12, EX-01, EX-02.

## Owner scope (chủ nói trong phiên 2026-12-08)

- "người đó ở nơi nào đó thì chụp 1 2 tấm thôi". sample_257, sample_258 cũng muốn bỏ bớt: phiên áo dài đỏ đang có 81 ảnh Đạt.
- "rule là áp dụng cho cả app, nên phải kiểm tra rõ những yếu tố impact để tránh phải sửa đi sửa lại conflict nhau": ảnh tĩnh, tranh tường, tượng, mặt mờ, người bối cảnh đông, unknown.
- "Cô dâu nhiều hơn cũng tạm bỏ trong plan này": tránh bắt chủ thao tác tay và tự định ngưỡng.
- Đã duyệt hướng: dùng lại roster + `solo_cap`/`duo_cap`, không làm đồ thị người toàn album.
- Đã quyết từ v11.11: bản ngang và bản dọc của cùng khoảnh khắc chỉ giữ 1.

**Ngoài phạm vi:**
- trần riêng cho cô dâu, chú rể; nút "Nhân vật chính";
- danh tính có tên hoặc lưu xuyên lượt chạy;
- phiên từ 3 người trở lên, ảnh sự kiện;
- sửa V10 hoặc table coverage;
- chuyển SFace sang bước phân tích (worker/lanes);
- tự tính lại sau khi sửa tay (giữ như v11.8 PD-06).

## Baseline

`v9/update` @ `2d48e19`, upstream `origin/v9/update`, ahead 14 / behind 0. Untracked: `1`. Đây là timing log cũ của driver v11.8; không đụng.

Code v11.11 = `153eb99`. DEV build gần nhất: `dist\dev-candidate-153eb99919ae-24915-9365` (BUILD_PASS). Build mode: **DEV_CANDIDATE**. Tooling (`build.cmd`, `tools/package_windows.py`, `models/installed.py`) không đổi kể từ `bd43134`.

## G1 findings (source @ `2d48e19` + run `[private-id]`, chỉ đọc)

- **G1-1 Phiên áo dài đỏ:** sample_258–sample_271, khoảng 250 khung hình, roster SOLO 242/254. App chia thành khoảng 30 nhóm trùng nhỏ, nên còn 81 ảnh Đạt.
  - SFace (spike ngoài app) cho thấy đây là **cô dâu**: cos 0,75–0,84 so với ảnh váy cưới 2300/2485. Bà ở ảnh 1512: khoảng 0,10.
- **G1-2 V10 đã có `solo_cap 1` / `duo_cap 2` nhưng gần như không tác dụng với phiên dài.** Trên run này:
  - 669 ảnh đủ điều kiện, chỉ bỏ 19, tốn 167,5 s;
  - `BUDGET_HOLD` 546: chỉ so tối đa 2 ảnh kề mỗi phía, có ngân sách ORB;
  - phông nền "chưa chắc" 260 + 160.
  - → v11.12 không sửa V10, mà bổ sung ở bước keep budget (chạy sau V10).
- **G1-3 Bộ lọc mặt hiện có (dùng lại, không đo lại):**
  - `face_observations.significance` (BACKGROUND, PICTURED, POSSIBLE_OUTSIDER);
  - `subject_roles_v5` (PRIMARY, SECONDARY, BACKGROUND, UNKNOWN);
  - roster v9 = chỉ người chính; chưa chắc thì `kind=UNKNOWN`;
  - `match_roster`: "missing actual count never authorizes a cap".
  - Run này: roster UNKNOWN 770/1689 (46%), SOLO 482, DUO 155, GROUP 223, SCENE 59.
- **G1-4 Ảnh in, standee, tượng:** album có **0** mặt `PICTURED`; `physical_type` trống ở mọi ảnh. Mặt in trên standee (sample_270, đã xem ảnh) bị gắn `UNKNOWN`/LOW, làm roster cả ảnh UNKNOWN, nên ảnh được giữ an toàn.
  - Nếu so danh tính toàn album, mặt in sẽ khớp cô dâu thật. → Chỉ so người giữa các ảnh liền kề trong một lần chụp liên tục; ảnh UNKNOWN không bao giờ là thành viên phiên.
- **G1-5 Mặt mờ, nhỏ, nghiêng:** `SFaceAdapter.vector` từ chối khi mặt < 48 px, YuNet < 0,90, hoặc không khớp đúng 1 mặt. Spike: 80/775 mặt (10,3%) không có vector. → Ảnh thiếu vector bị bỏ qua (không là thành viên, không bị cắt).
- **G1-6 Lọc lại:** `reclassify` dùng `IdentityRun(cached_only=True)` trên đúng file checkpoint của run (`fresh_cache_path(root, saved_fresh_token)`). Vector tính lúc phân tích sẽ đọc lại được; thiếu cache thì bước phiên phải bỏ qua (PD-08).
- **G1-7 Chi phí:**
  - Lọc trước bằng thời gian + roster: 7 đoạn SOLO/DUO ≥ 20 khung, **415 ảnh / 441 mặt** cần vector.
  - Đo trong app (trace `[private-id]`): decode preview 201 ms/ảnh, xác minh nguồn 2 × 8,5 ms, SFace 8,3 ms/mặt. V10 đã có cache cho 336 ảnh.
  - → Lượt lạnh ước tính +1–1,5 phút (khoảng +3–5% trên 1830 s). Lượt ấm và Lọc lại khoảng 0 (cache). Ghi là ước tính, đo thật ở G5.

### Mô phỏng (scratchpad `g1_vectors.py`, `g1_sim.py`, `g1_sim2.py`; xếp hạng xấp xỉ bằng độ nét)

| Biến thể | Đạt | Phiên cô dâu áo đỏ (1226–1479) | Đoạn 30 s ngoài phiên tạo dáng mất hết Đạt |
|---|---|---|---|
| v11.11 hiện tại | 483 (28,6%) | 81 | 12/218 |
| Nhận người từng ảnh, nối qua 1 ảnh lỗi; cảnh ≤ 2 (tấm 2 phải khác khung); ≤ 6/phiên | 414 (24,5%) | 33 | 12/218 |
| Như trên nhưng mỗi cảnh = `solo_cap` 1 / `duo_cap` 2, ≤ 6/phiên | 406 (24,0%) | 29 | 12/218 |
| **Đề xuất PD-06:** `solo_cap`/`duo_cap` + tối đa 1 tấm khác cỡ khung, ≤ 6/phiên | ước tính 406–414 | 29–33 | 12/218 |

8 phiên tạo dáng bị siết:
- cô dâu áo đỏ: 5 phiên;
- cô dâu váy cưới 2290–2343 (16 → 4–6) và 2476–2508 (10 → 4–5);
- chú rể 2605–2629 (8 → 1–2).

Khoảng 15 ảnh Đạt của phiên áo đỏ nằm ngoài phiên (roster UNKNOWN hoặc thiếu vector). Các ảnh này được giữ: đó là cái giá của nguyên tắc an toàn.

## Acceptance (album `[dataset]`, run sạch sau build)

| # | Ca | Mong đợi |
|---|---|---|
| B1 | Phiên cô dâu áo đỏ 1226–1479 | Đạt ≤ 35 (mô phỏng 29–33). Mỗi phiên tạo dáng ≤ 6. Mỗi cảnh có ≥ 1 Đạt |
| B2 | Cô dâu váy cưới 2290–2343, 2476–2508; chú rể 2605–2629 | Mỗi phiên ≤ 6, ≥ 1 |
| B3 | Phiên trước standee 2521–2553 (roster UNKNOWN) | Bước phiên không đụng |
| B4 | A2 (gia đình anh A), A3 (sample_246), A4 (sample_242+sample_263), A6 (sample_060) | Như v11.11 |
| B5 | Ngoài phiên tạo dáng | Đoạn 30 s mất hết Đạt ≤ 14/218 (v11.11: 12) |
| B6 | Lọc lại run đó (cache-only) | Ra cùng tập Dự phòng `SESSION` |
| B7 | A1 cập nhật theo chủ | sample_258–sample_272 còn ≤ 6 Đạt; sample_245/sample_256/sample_257 có thể vào Dự phòng |

**Hard negatives:**
- N1: Không cắt ảnh roster GROUP/SCENE/UNKNOWN, ảnh bàn, ảnh giữ tay, ảnh merge, ảnh Duyệt/Lỗi.
- N2: Mặt in trên standee không bao giờ là người của phiên.
- N3: Hai người khác nhau chụp liền ở cùng chỗ (ví dụ cô dâu ↔ bà 1510) là hai phiên.
- N4: Snapshot v1/v2 mở lại hoặc Lọc lại cho kết quả giống hệt v11.8/v11.11.
- N5: Không có identity (provisional, thiếu cache, SFace lỗi) → bước phiên bỏ qua, không cắt.

## Proposed decisions (chờ chủ duyệt)

- **PD-01 Vị trí:** bước phiên chạy trong `apply_keep_budget`, chỉ với options v3.
  - Thứ tự: luật trùng v2 → bước phiên → trần cứng v2.
  - Vẫn chạy sau V10 và table coverage (`groups.apply_groups` giữ thứ tự).
  - **Khuyến nghị: DUYỆT.**
- **PD-02 Thành viên phiên:** ảnh có roster `SOLO`/`DUO`, không `missing`, mọi người trong roster có vector.
  - Ảnh UNKNOWN hoặc thiếu vector: bỏ qua, không là thành viên, không bị cắt, không ngắt phiên.
  - Ảnh `GROUP`/`SCENE`: ngắt phiên.
  - Xét mọi ảnh, kể cả Lỗi, để đo độ liền mạch; nhưng chỉ ảnh Đạt mới có thể vào Dự phòng.
  - **Khuyến nghị: DUYỆT.**
- **PD-03 Nối người:**
  - Dùng `IdentityRun.collect(record, requested_face_ids=roster faces)` và `delivery_roster.complete_match` có sẵn.
  - Ảnh mới thuộc phiên nếu cách ảnh cuối ≤ 60 s và khớp đủ người với **một trong 3 thành viên gần nhất**.
  - 1 ảnh không khớp: bỏ qua. 2 ảnh liên tiếp không khớp mà khớp nhau: mở phiên mới.
  - Không nối giữa các lần chụp, không đồ thị toàn album.
  - **Khuyến nghị: DUYỆT.**
- **PD-04 Cảnh:** trong phiên, ngắt cảnh khi cách > 45 s, hoặc DINO cos(ảnh trước, ảnh này) < 0,80 khi cả hai có DINO. **Khuyến nghị: DUYỆT.**
- **PD-05 Phiên tạo dáng:** ≥ 20 thành viên. Hằng số nội bộ (20, 60 s, 45 s, 0,80, 3, 6, 0,85, cỡ khung 0,07/0,15) không mở UI. **Khuyến nghị: DUYỆT.**
- **PD-06 Chọn ảnh:**
  - Mỗi cảnh: xếp bằng `rank_group(..., editorial=True)`, giữ `solo_cap` (SOLO) hoặc `duo_cap` (DUO) ảnh đầu, lấy từ `shoot_options` của snapshot (mặc định 1/2).
  - Cộng tối đa 1 ảnh nếu khác cỡ khung (mặt cao < 0,07 / < 0,15 / ≥ 0,15 chiều cao ảnh) hoặc DINO < 0,85 so với mọi ảnh đã giữ của cảnh.
  - Cả phiên tối đa 6: ưu tiên ảnh đầu của từng cảnh theo cảnh nhiều khung trước, rồi các ảnh thêm.
  - Dư → Dự phòng `cause="SESSION"`, `anchor` = ảnh giữ tốt nhất của cùng cảnh, nếu cảnh không còn ảnh giữ thì lấy của phiên.
  - **Khuyến nghị: DUYỆT.**
- **PD-07 Bảo vệ:** ảnh giữ tay, merge, ảnh bàn không bao giờ bị cắt, nhưng **được tính vào số ảnh đã giữ của cảnh** (cảnh đã có 1 ảnh giữ tay thì với `solo_cap` 1 không giữ thêm ảnh tự động, trừ ảnh khác cỡ khung). Ảnh đã là Dự phòng do trùng (v2) không bị đếm lại. Duyệt/Lỗi không đổi. **Khuyến nghị: DUYỆT.**
- **PD-08 Bỏ qua an toàn:**
  - Không có `identity_run` (provisional, `reclassify` không có cache) hoặc SFace không tải được → không chạy bước phiên.
  - Summary ghi `session_abstain` = `NO_IDENTITY`/`SFACE_UNAVAILABLE`.
  - **Khuyến nghị: DUYỆT.**
- **PD-09 Cài đặt v3:**
  - `{"version": 3, "enabled", "target_max_percent", "target_min_percent"}`, cùng miền giá trị với v2.
  - Bảng `factory_keep_budget_v3` seed từ v2, nếu không có thì từ v1; bảng v1/v2 chỉ đọc.
  - "Thiết lập gu" hiển thị như v2.
  - **Khuyến nghị: DUYỆT.**
- **PD-10 Chữ UI:**
  - Chi tiết `SESSION`: "Dự phòng · Cùng phiên chụp với <anchor>, cảnh này đã đủ ảnh. Bấm Giữ để đưa về Đạt."
  - `MEANINGS`: thêm "hoặc đã đủ ảnh cho phiên chụp".
  - Dòng ngân sách không đổi.
  - **Khuyến nghị: DUYỆT.**
- **PD-11 Đo đạc:** `KEEP_BUDGET_SUMMARY` version 3 thêm:
  - `sessions`, `posed_sessions`, `scenes`, `reserved_session`;
  - `identity_frames`, `identity_cache_hits`, `identity_new`, `identity_missing`;
  - `session_abstain`, `session_ms`.
  - Không tên file, không vector.
  - **Khuyến nghị: DUYỆT.**
- **PD-12 Chi phí:** chỉ tính vector cho ảnh trong đoạn SOLO/DUO liền mạch ≥ 20 khung (lọc trước không cần SFace). Có `check(should_cancel)` trong vòng lặp; giữ giới hạn `MAX_RUN_VECTORS`. Nếu G5 đo bước phiên > 3 phút lượt lạnh → ghi finding, không tự tối ưu thêm. **Khuyến nghị: DUYỆT.**

## Exceptions (cần chủ duyệt riêng; plan v11.11 không tự gia hạn)

- **EX-01 (D004/D005):** AI chạy lại **fresh** 1689 ảnh `[dataset]` qua `MainWindow` offscreen, theo mẫu `run1689-v1111/driver.py`. Thư mục `mcp-workspace\run1689-v1112`. Sau đó chạy **Lọc lại** trên chính run đó để kiểm B6, bằng code path `reclassify`, không qua GUI.
- **EX-02 (D006):** trước EX-01, move các DB hiện tại (chứa run v11.11 `[private-id]`) sang `mcp-workspace\backup-20261208-v1112`, theo mẫu `backup1111_tmp.py`.
- Spike SFace ở G1 là đọc ảnh ngoài app, không ghi gì. Vector chỉ nằm trong scratchpad (`g1_vectors.json`) và được xóa ở G6.

## Gates

- **G0 Preflight** — DONE khi lập plan (PROGRESS).
- **G1 Impact** — DONE: `01-SOURCE-IMPACT-MAP.md` + G1 findings.
- **G2 Implement** — Task 1–3, sau khi chủ duyệt.
- **G3 Lean verify** — `QA-MANIFEST.md`.
- **G4 Build** — DEV_CANDIDATE theo 03.
- **G5 Run + owner:**
  - Nếu EX được duyệt: EX-02 → EX-01 → báo cáo `run1689-v1112/REPORT-1689-V1112.md` (B1–B7, N1–N5, thời gian bước phiên).
  - Nếu không: chủ tự chạy, AI đọc log.
  - Chủ làm checklist GUI.
- **G6 Delivery** — commit local; không push, không handoff trừ khi chủ yêu cầu.

## Review Focus (dễ hỏng nhất)

1. Snapshot v2/v1 Lọc lại hoặc mở lại → không đi vào bước phiên → `test_v2_options_skip_session_pass`.
2. Ảnh roster UNKNOWN chen giữa phiên → không bị cắt, không ngắt phiên → `test_unknown_frames_skipped_never_trimmed`.
3. Hai người khác nhau liền nhau, cùng phông → hai phiên → `test_different_people_split_sessions`.
4. Thiếu identity → bỏ qua → `test_no_identity_abstains`.
5. Ảnh giữ tay hoặc ảnh bàn trong phiên tạo dáng → không bị cắt, vẫn được tính vào số ảnh giữ của cảnh → `test_protected_photos_count_toward_scene`.

---

### Task 1: Logic phiên (`culling/keep_session.py`, mới)

**Files:** Create `src/otis_culling/culling/keep_session.py`. Test mới `tests/test_keep_session_logic.py` (non-Qt, fake record theo mẫu `tests/test_keep_budget_v2_logic.py`, vector giả 128-d).

**Interfaces — Produces:**
- `MIN_POSED = 20`, `SESSION_GAP_S = 60.0`, `SCENE_GAP_S = 45.0`, `SCENE_DINO_MIN = 0.80`, `MATCH_WINDOW = 3`, `SESSION_CAP = 6`, `EXTRA_DINO_MAX = 0.85`, `FRAME_BANDS = (0.07, 0.15)`.
- `candidate_runs(records) -> list[list[record]]`: lọc trước PD-12, không SFace.
- `build_sessions(rows, vectors: dict[asset_id, dict[face_id, ndarray]]) -> list[list[record]]`: PD-02/03, dùng `delivery_roster.complete_match`.
- `split_scenes(session) -> list[list[record]]`: PD-04.
- `select_session(session, settings, rank, caps: dict[str,int]) -> list[tuple[record, anchor]]`: trả về các cặp (ảnh vào Dự phòng, anchor), theo PD-06/07.

- [ ] **Step 1: Viết test lỗi trước:**
  - `test_candidate_runs_prefilter`
  - `test_same_person_one_session`
  - `test_different_people_split_sessions` (N3)
  - `test_unknown_frames_skipped_never_trimmed` (N1, N2)
  - `test_single_mismatch_bridged_two_split`
  - `test_scene_split_by_gap_and_dino`
  - `test_select_solo_cap_plus_framing_extra`
  - `test_session_cap_six_firsts_first`
  - `test_protected_photos_count_toward_scene`
  - `test_short_session_untouched`
- [ ] **Step 2:** `pytest tests/test_keep_session_logic.py -q` → FAIL đúng lý do (module chưa có).
- [ ] **Step 3:** Cài đặt. Thuần Python + numpy; không decode ảnh, không gọi model.
- [ ] **Step 4:** PASS.

### Task 2: Nối vào keep budget v3, disposition, identity

**Files:**
- Modify `culling/keep_budget.py`: `apply_keep_budget(..., identity=None)`, nhánh `version == 3`, `_collect_vectors`, marker `keep_budget_v3`, summary v3.
- Modify `culling/groups.py:183-184`: truyền `self.identity_run`.
- Modify `core.py:256`: thêm khóa `keep_budget_v3`.
- Modify `domain/settings.py`: `KEEP_BUDGET_DEFAULTS_V3`, validate v1/v2/v3.
- Modify `otis_profiles.py`: `_factory_keep_budget` v3 seed từ v2, rồi v1; `save_factory_delivery` ghi bảng v3.
- Test: thêm vào `tests/test_keep_session_logic.py`.

**Interfaces — Consumes:** Task 1. **Produces:**
- `KEY3 = "keep_budget_v3"`, `SUMMARY_KEY3`;
- `_collect_vectors(rows, identity, should_cancel) -> tuple[dict[str, dict[str, ndarray]], Counter]`: chỉ gọi `identity.collect(row, requested_face_ids=<roster faces>)`; Counter gồm `identity_frames`, `identity_cache_hits`, `identity_new`, `identity_missing`;
- `is_reserve` nhận cả v1/v2/v3;
- `budget_status` đọc v3 → v2 → v1.

- [ ] **Step 1: Test:**
  - `test_v3_pipeline_duplicate_then_session_then_ceiling`
  - `test_v2_options_skip_session_pass` (N4)
  - `test_no_identity_abstains` (N5)
  - `test_v3_reserve_disposition_and_manual_keep`
  - `test_validate_keep_budget_v3_shape`
  - `test_factory_v3_seeds_from_v2_then_v1`
  - `test_refilter_cache_only_same_result` (identity giả `cached_only`)
- [ ] **Step 2:** FAIL → **Step 3:** cài đặt → **Step 4:** PASS, cộng fence:
  - `tests/test_keep_budget_v2_logic.py`
  - `tests/test_keep_budget_logic.py`
  - `tests/test_table_coverage_logic.py`
  - `tests/test_decision_profiles032.py`
  - `tests/test_v9_phase2_contracts.py`

### Task 3: UI chữ

**Files:**
- `desktop/detail_decision.py`: câu PD-10 cho marker v3, giữ v2/v1.
- `desktop/review_filters.py`: `MEANINGS`.
- `desktop/profile_editor.py`: chấp nhận `version` 3 giống v2 (ô trần, mốc), mặc định v3.

`app.py`, `photo_grid.py`, `issue_presentation.py` READ_ONLY.

- [ ] **Step 1:** `test_detail_text_v3_session`, `test_budget_status_v3`.
- [ ] **Step 2–4:** FAIL → cài đặt → PASS. Profile editor (Qt): chỉ `py_compile` + GUI chủ.

### Task 4: Verify, commit, build, run, giao chủ

- [ ] G3 theo `QA-MANIFEST.md`. Commit `feat(v11.12): posed-session keep budget (v3)`.
- [ ] G4 `build.cmd` (nền), kiểm build-report.
- [ ] G5 theo EX nếu được duyệt. Báo cáo B1–B7, N1–N5, `session_ms`.
- [ ] Cập nhật PROGRESS; commit docs.
