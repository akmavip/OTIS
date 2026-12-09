# OTIS v11.15 — Lọc trùng theo series (người + cảnh + thời gian + tên ảnh + mặt + trang phục): Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (native, một agent theo D011). Các bước dùng checkbox (`- [ ]`).

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07. `PLAN_CONTRACT_ACK=v1.1`. D áp dụng: D001–D007, D009–D016. EX-01: replay chỉ đọc trên bản sao catalog (xem QA-MANIFEST).

**Goal:** lọc ảnh trùng mạnh hơn, đúng như mắt người nhìn.
- Gom thành **series** những ảnh cùng người, cùng cảnh, gần nhau theo thời gian và theo tên file.
- Trong mỗi series: mỗi khoảnh khắc giữ 1 ảnh, cả series giữ tối đa 1–3 ảnh.
- 25–30% chỉ còn là con số để cảnh báo.

**Architecture:**
- Ngân sách giữ ảnh có bản thiết lập version 5: `{version 5, enabled, target_max_percent, target_min_percent, series_cap}`, với thuật toán mới chạy trong module `culling/keep_series.py`.
- v5 giữ hai nhóm bảo vệ của v3 (ảnh giữ tay / ảnh nguồn ghép, và ảnh bàn tiệc 1 mỗi khoảnh khắc).
- Ba bước của v3 được thay bằng một **pass series**:
  - bước bắt trùng bằng pHash / bố cục mặt;
  - bước phiên tạo dáng (SFace);
  - bước cắt theo trần.
- Run có snapshot v2–v4 vẫn chạy đúng thuật toán cũ.

**Tech Stack:** Python 3.12, NumPy, Pillow (đã có), SQLite. Không thêm thư viện, không thêm model, không thêm suy luận.

**Spec:** chính plan này (Owner scope + G1 findings + PD-01..PD-11). Bằng chứng mô phỏng: `%USERPROFILE%\Desktop\mcp-workspace\dup-sim-20261209\REPORT.md` (phần V2).

## Global Constraints

- Contract v1.1 áp dụng đầy đủ.
- Không đổi V10, table coverage, policy, phân tích ảnh, cache phân tích, model hay ngưỡng nào ngoài các hằng số series ghi trong PD-04.
- Không giải mã ảnh gốc trong bước ngân sách. Chỉ dùng:
  - ảnh thu nhỏ đã có trong bộ nhớ (lượt phân tích);
  - ảnh xem trước V10 đã lưu (Lọc lại).
- Không chạy SFace mới trong bước ngân sách; chỉ đọc cache.
- Không log tên file, đường dẫn, vector hay histogram.

---

## Trạng thái

**APPROVED 2026-12-09** — chủ: "Duyệt, làm luôn" (sau khi xem plan, mô phỏng V2 và ảnh ghép series).

## Owner scope (2026-12-09)

- "Tôi đang phát hiện APP còn nhiều ảnh được coi là "trùng" … để lấy căn cứ xử lý chung cho các lỗi trùng" ([dataset] nâng ly sample_282–sample_283; [dataset] trang trí sample_284–sample_285, cô dâu sample_286–sample_287).
- "Tôi muốn dễ tính hơn ở chỗ lọc ảnh trùng, cùng cảnh, cùng khoảnh khắc, series vì nó đang bị trùng nhiều á, ngưỡng 25%-30% chỉ là 1 con số tham chiếu thôi, cảnh báo chứ không phải ngưỡng cứng nên cứ làm tốt nhất nhé. Timeline cũng không nhất thiết phải là thời gian mà là tên ảnh liên tiếp cũng là một căn cứ. Đối tượng + cảnh + thời gian + tên ảnh + mặt + trang phục có thể lọc trùng tốt á, đó là nhận định bằng mắt thường."
- "Lập plan v11.15" (sau mô phỏng V2: [dataset] 389→319, [dataset] 225→201, [dataset] 73→40).

**Ngoài phạm vi:**
- Đổi bộ xếp hạng chọn ảnh đại diện.
- Sửa roster tượng Phật (khuôn mặt UNKNOWN).
- Phủ DINO cho mọi ảnh.
- Đổi V10.
- Dùng model nhận dạng trang phục.
- Ô chỉnh các hằng số series trong UI.

## G1 findings (đã kiểm @ `add32f5`, nhánh `v9/update`, sạch, ahead 6 so với origin)

**Vì sao còn trùng** (log run `[private-id]` [dataset], `[private-id]` [dataset], `[private-id]` [dataset]; bản sao chỉ đọc):
1. **pHash ≤48 bỏ sót:** loạt nâng ly cách 0,3–4 s có pHash 66–138, vì cánh hoa rơi làm ảnh khác ở cấp điểm ảnh.
2. **Bố cục mặt bị bỏ qua** khi số mặt chập chờn (5↔6) hoặc khác `group_id`.
3. **Phiên tạo dáng v3 chỉ xét ảnh có roster chắc chắn và đủ SFace.** [dataset] có mặt tượng Phật nhỏ khiến roster thành UNKNOWN, nên 116/225 ([dataset]) và 29/73 ([dataset]) ảnh Đạt không bao giờ được xét.
4. **v3 giới hạn 1 ảnh cho cả phiên**, nên cắt oan ảnh khác chỗ: sample_288 (phông cưới) bị cắt theo sample_289 (bàn thờ, cách 225 s, DINO 0,33).
5. **Phủ DINO chỉ khoảng 68%**; ảnh không người không có DINO.

**Mô phỏng V2** (`dup-sim-20261209\scripts\series_sim.py`, đặc trưng màu tính từ ảnh gốc 128 px):

| Album | Đạt hiện tại | Mô phỏng | Đạt→DP | DP→Đạt |
|---|---|---|---|---|
| [dataset] | 389 (23,0%) | 319 (18,9%) | 120 | 50 |
| [dataset] | 225 (17,0%) | 201 (15,2%) | 63 | 39 |
| [dataset] | 73 (15,4%) | 40 (8,4%) | 44 | 11 |

- AI đã xem bằng mắt ảnh ghép từng series.
- Nâng ly 9 ảnh còn 4.
- Nhóm khách khác nhau ở bàn quà được tách đúng **sau khi chuyển sang so trang phục từng người**. Bản so màu áo chung cả khung đã gộp nhầm.
- Bỏ SFace chỉ làm đổi 10/6/0 ảnh. Vì vậy SFace chỉ đọc cache, không suy luận mới (tiết kiệm 45–63 s mỗi lượt theo log v11.14).

**Hạ tầng có sẵn (đã đọc code):**
- **Lượt phân tích:** mọi record có `thumbnail_png` (≤450 px, đã xoay theo EXIF) khi `DuplicateService.apply_groups` gọi `apply_keep_budget` (`culling/groups.py:183`).
- **Lọc lại** (`workflows/reclassify.py:205`): record không có thumbnail. `identity.connection` là DB checkpoint chỉ đọc; trong đó bảng `v10_preview_v1` (`storage/v10_preview_store.py`) phủ 149/174 ([dataset]) và 573/648 ([dataset]) ứng viên. Ảnh thiếu thì bỏ qua căn cứ màu.
- **Hộp roster** `delivery_roster_v9` là x, y, w, h chuẩn hoá theo khung đã xoay (đã vẽ kiểm trên sample_288, sample_290, sample_291).
- **Gu chủ đang dùng** là factory `less_review`, `factory_keep_budget_v4` = `{session_cap 1, 25–30%}`.

## Quyết định (PD)

- **PD-01 — Thiết lập v5.**
  - `KEEP_BUDGET_DEFAULTS_V5 = {version 5, enabled True, target_max_percent 30, target_min_percent 25, series_cap 2}`; `series_cap` nhận 1–5.
  - Hình dạng v1–v4 giữ nguyên.
  - Editor lưu gu tự tạo có ngân sách v4 thành v5 khi chủ bấm lưu (như PD-01 v11.14); gu v2 giữ nguyên.
- **PD-02 — Factory v5.**
  - Bảng mới `factory_keep_budget_v5`, seed một lần từ v4 (rồi v3/v2/v1) cho `enabled` và hai mốc %. `series_cap` bắt đầu ở 2.
  - Các bảng v1–v4 chỉ đọc.
  - `save_factory_delivery` yêu cầu version 5.
  - `session_cap` của v4 **không** chép sang, vì khác nghĩa.
- **PD-03 — Thuật toán v5** (marker `keep_budget_v5`, tóm tắt `keep_budget_summary_v5`).
  - **Ứng viên:** ảnh đang Đạt sau V10 và table coverage.
  - **Bảo vệ:** ảnh giữ tay hoặc ảnh nguồn ghép → `protected`; ảnh bàn tiệc → pass bàn tiệc như v3 (1 mỗi khoảnh khắc).
  - **Pass series:** chạy trên ảnh còn lại, cùng với các ảnh đã cố định (protected + bàn tiệc được giữ). Ảnh cố định tính vào số đã giữ của series nhưng không bao giờ bị đổi.
  - **Bỏ trong v5:** pass pHash / bố cục, pass phiên, cắt trần.
  - **Run cũ:** snapshot v2–v4 → `_apply_v2` như hiện tại.
- **PD-04 — Luật series** (hằng số nội bộ, lấy đúng từ mô phỏng V2).
  - Duyệt ứng viên theo **thứ tự tên file**. Vị trí tính trên toàn bộ record của run, kể cả ảnh Bỏ.
  - Ảnh mới vào một trong 4 series mở gần nhất nếu khớp ≥1 trong 3 ảnh cuối của series đó, và khớp ảnh đầu series về phông (chống trôi, khi phông đáng tin).
  - "Khớp" nghĩa là **tất cả** căn cứ có mặt đều đồng ý; căn cứ thiếu thì không chặn:
    - **Gần:** cách ≤240 s, và (cách ≤20 s hoặc ≤12 file).
    - **Số người:** 0/1/2 phải bằng nhau; từ 3 người cho lệch ≤ max(1, 25%).
    - **Mặt:** SFace (cache) best-match <0,40 → khác người.
    - **Trang phục từng người:** ghép từng người theo histogram màu thân ngay dưới mặt. Người khớp kém nhất ≥0,55 (nhóm ≥5 người bỏ qua 1 người). Thiếu thì dùng màu trang phục chung.
    - **Cảnh:** DINO ≥0,85, hoặc histogram màu phông (đã che người) ≥0,55 khi phần phông ≥25% khung. Ảnh cận mặt (phông <25%) chỉ gộp khi cách ≤20 s hoặc ≤3 file.
    - **Chống trôi:** phông so với ảnh đầu series ≥0,45.
  - **Khoảnh khắc** (trong series): cách ≤4 s, hoặc DINO ≥0,90, hoặc pHash ≤70.
  - **Giữ ảnh:** theo `_ranked` hiện có. Ảnh trùng khoảnh khắc với ảnh đã giữ → `MOMENT`. Series đã đủ ảnh → `SERIES`.
    - Đủ = 1 nếu series kéo dài ≤15 s; `series_cap` nếu dài hơn; `series_cap + 1` nếu series có ≥25 ứng viên.
- **PD-05 — Nguồn căn cứ.**
  - **Màu:** `row.thumbnail_png`, nếu không có thì `V10PreviewStore(identity.connection, create=False)` theo `preview_key`. Giải mã bằng `shoot_evidence_v2._thumbnail` (chỉ import, không sửa), thu về ≤128 px rồi tính histogram HSV 12×3×3.
  - **Mặt nạ người** giống mô phỏng: hộp roster mặt + thân, cộng cột thân dưới mặt.
  - **SFace:** `IdentityRun(SimpleNamespace(connection=identity.connection), cached_only=True)` cho ảnh 1–2 mặt. Không bao giờ suy luận mới. Không có identity → bỏ căn cứ mặt.
  - **DINO** `group_embedding` và pHash hiện có: dùng khi có.
- **PD-06 — Trần và mốc chỉ để cảnh báo (v5).** Không cắt theo trần. Tóm tắt vẫn ghi `over_ceiling`/`below_min`. Dòng ngân sách trong gallery ghi "vượt trần (cảnh báo)" / "dưới mốc".
  - Quyết định này thay quyết định chủ đưa ngày 2026-12-08 ("hard ceiling = Trần đầu ra"), chỉ áp cho snapshot v5.
- **PD-07 — Marker và log.**
  - **Marker:** `{version 5, role keep|reserve|protected|table, cause MOMENT|SERIES|SIMILAR, signal (TABLE khi là bàn tiệc), series_id "ks-0001", anchor_id, anchor_name}`.
  - **Tóm tắt** (log `KEEP_BUDGET_SUMMARY`, không tên file): `candidates`, `protected`, `table_kept`, `reserved_table`, `series`, `multi_series`, `largest_series`, `reserved_moment`, `reserved_series`, `look_thumbnail`, `look_preview`, `look_missing`, `identity_frames`, `identity_cache_hits`, `identity_missing`, `series_cap`, `keep_before`, `keep_after`, `denominator`, `target_min`, `target_max`, `over_ceiling`, `below_min`, `look_ms`, `series_ms`, `elapsed_ms`.
  - Lấp lỗ hổng log v3: biết được ảnh thuộc series nào và vì sao bị cắt.
- **PD-08 — Chữ trong chi tiết ảnh:**
  - `MOMENT`: "Dự phòng · Cùng khoảnh khắc với {anchor}. Bấm Giữ để đưa về Đạt."
  - `SERIES`: "Dự phòng · Cùng người, cùng cảnh với {anchor}; series này đã đủ ảnh. Bấm Giữ để đưa về Đạt."
  - `SIMILAR`/`TABLE` giữ chữ cũ.
- **PD-09 — Editor.**
  - Gu v5 hiện ô "Tối đa Đạt mỗi series" (1–5) thay cho ô phiên tạo dáng.
  - Đổi nhãn "Trần đầu ra" thành "Trần đầu ra (cảnh báo)" cho v5.
  - Tooltip mô tả luật series.
  - Gu v4 hiển thị như cũ.
- **PD-10 — Hiệu năng và an toàn.**
  - Chỉ tính đặc trưng cho ứng viên; mỗi ảnh giải mã 1 lần.
  - Ghép series có giới hạn (4 series mở × 3 ảnh) → O(n).
  - Kiểm hủy mỗi ảnh.
  - Ảnh lỗi hoặc thiếu → bỏ căn cứ, không văng.
  - Không ghi DB trong Lọc lại.
- **PD-11 — Cache / tương thích.**
  - Không đổi cache phân tích, không thêm cột catalog.
  - Marker v5 nằm trong `quality_evidence` như v3. `clear_keep_budget` xoá thêm `keep_budget_v5`/`summary_v5`.
  - `core.policy_disposition` nhận thêm `keep_budget_v5`.
  - Lọc lại run cũ bằng gu v4 → kết quả như trước.

## Acceptance

- **B1 — Logic (test không Qt, fixture tổng hợp):**
  - Hai ảnh cùng người, cùng phông, cách 2 s → 1 Đạt (`MOMENT`).
  - Series 40 ảnh, cùng người, cùng phông, kéo dài 5 phút → giữ `series_cap + 1` = 3.
  - Series kéo dài ≤15 s → giữ 1.
- **B2 — Tách đúng:**
  - Cùng phông nhưng trang phục một người khác hẳn (khách đổi) → 2 series.
  - Phông khác (bàn thờ ↔ phông cưới) → 2 series.
  - Số người 1 ↔ 2 → 2 series.
- **B3 — EX-01 (replay chỉ đọc trên bản sao catalog và checkpoint, dùng ảnh xem trước V10)**, kỳ vọng định tính, không ép con số:
  - Nâng ly [dataset] sample_292–sample_283 ≤4 Đạt.
  - Cô dâu [dataset] sample_293–sample_287 giảm rõ so với 52.
  - [dataset]: sample_245/sample_256 còn 1; sample_246 khác series với sample_241; sample_248/sample_249/sample_252 còn 1; sample_242/sample_253 còn 1 và giữ sample_263; sample_060/sample_061 còn 1.
  - Ghi số Đạt từng album và so với mô phỏng; chênh lệch vì thiếu ảnh xem trước được ghi rõ.
- **B4 — GUI chủ:** Lọc lại [dataset] bằng gu mặc định mới → thấy ít trùng hơn; chi tiết ảnh hiện chữ PD-08; ô series hiện, ô phiên ẩn; trần ghi "(cảnh báo)".
- **Hard negatives:**
  - **N1:** snapshot v4 → marker v3 y như trước (fence hiện có).
  - **N2:** ảnh giữ tay / nguồn ghép không bao giờ vào Dự phòng.
  - **N3:** thiếu cả màu lẫn DINO và cách >20 s, >3 file → không gộp.
  - **N4:** bảng factory v1–v4 không bị ghi.
  - **N5:** `series_cap` ngoài 1–5 bị từ chối.
  - **N6:** Lọc lại không gọi SFace suy luận và không giải mã ảnh gốc (IdentityRun cached_only; không có `thumbnail_png` thì chỉ đọc preview store).

## Rủi ro đã biết

- **[dataset] xuống khoảng 8%.** Series bàn thờ 80 khung chỉ giữ 3 ảnh. Chủ chỉnh bằng `series_cap` (lên 3–5) nếu thấy quá tay. Mốc dưới chỉ cảnh báo.
- **Màu áo / phông chỉ là chỉ báo thô:** hai nhóm mặc màu gần nhau vẫn có thể bị gộp. Ảnh vẫn nằm trong Dự phòng nên bấm Giữ để lấy lại.
- **Lọc lại dùng ảnh xem trước V10:** 12–14% ứng viên không có ảnh xem trước, nên ít bị gộp hơn so với lượt phân tích mới.
- **Ngưỡng mới chỉ được hiệu chỉnh** bằng mắt trên khoảng 30 cặp ảnh và 3 album.

## Tasks

- [ ] **Task 1 — Thiết lập v5 + factory v5.** `domain/settings.py` (`KEEP_BUDGET_DEFAULTS_V5`, `validate_keep_budget_options` nhận 5), `otis_profiles.py` (`_factory_keep_budget` → bảng v5, `save_factory_delivery` yêu cầu v5).
  - Test mới trong `tests/test_keep_series_logic.py`: `test_validate_keep_budget_v5_shape`, `test_factory_v5_seeds_from_v4`, `test_series_cap_range`.
  - Fence factory v4 đổi kỳ vọng nếu cần (ghi ruling).
- [ ] **Task 2 — `culling/keep_series.py`** (mới): `look_features(rows, connection)`, `Cues`, `same_series`, `same_moment`, `build_series`, `select_series`.
  - Hàm thuần, nhận đặc trưng đã tính để test được không cần ảnh.
  - Test: B1, B2, N3 với histogram tổng hợp; một test giải mã PNG nhỏ tạo trong bộ nhớ để kiểm mặt nạ và hướng hộp.
- [ ] **Task 3 — Nối vào ngân sách.**
  - `culling/keep_budget.py`: `_apply_v5`, dispatch version 5, `KEY5`/`SUMMARY_KEY5`, `is_reserve` (thêm v5), `clear_keep_budget`, `budget_status`.
  - `core.py`: `policy_disposition` nhận `keep_budget_v5`.
  - Test: N1, N2, N6 (IdentityRun giả ghi nhận `cached_only`), tóm tắt có đủ khóa PD-07.
- [ ] **Task 4 — Chữ UI.** `desktop/detail_decision.py` (PD-08), `desktop/profile_editor.py` (PD-09).
  - Test không Qt: `keep_budget_lines` cho v5, chữ chi tiết cho `MOMENT`/`SERIES`.
- [ ] **Task 5 — EX-01** replay chỉ đọc (B3), ghi receipt vào PROGRESS.
- [ ] **G3** lean verify, commit (chỉ file trong impact map). **G4** build DEV. **G5** chủ duyệt GUI và Lọc lại 3 album; AI đọc log run mới.
