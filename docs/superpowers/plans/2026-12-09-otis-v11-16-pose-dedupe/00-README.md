# OTIS v11.16 — Tách tư thế trong series + kiểm tra đại diện (keep budget v6) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (một agent chính, theo contract D011). Bước dùng checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07 (đã đọc 2026-12-09). `PLAN_CONTRACT_ACK=v1.1`.
**D IDs áp dụng:** D001, D002, D003, D004, D005, D006, D007 (ngưỡng/gom nhóm mới chỉ trong phạm vi đã duyệt dưới đây), D009, D010, D011, D012, D013, D014, D015, D016. D008 không áp dụng (không HANDOFF).
**Trạng thái:** APPROVED 2026-12-09. Chủ tự duyệt: "Tự động duyệt phương án lần này vì nó đang là bản vá thôi. Thực thi theo plan đã lập."
**Baseline:** nhánh `v9/update`, HEAD `afeff17` (v11.15 G4 receipt), ahead origin 8, chưa push. Thay đổi chưa commit: `docs/.../v11-15-series-dedupe/PROGRESS.md` (receipt G5 do AI ghi, sẽ commit riêng).
**Build mode:** `DEV_CANDIDATE` (`build.cmd`, models chung `<repo>/models`, thư mục `dist/` mới, không đè EXE gốc).
**GUI / real-run:** chủ nghiệm thu GUI 100% và chạy Lọc lại / Phân tích; AI đọc log + bản sao catalog (02-LEAN-QA-LOGS).
**QA:** chỉ các node non-Qt trong `QA-MANIFEST.md`.
**Known blockers:** không có. Đường dẫn `OTIS_Culling_TOOLING\superpowers` chủ nêu không tồn tại; dùng plugin Superpowers đã cài.

**Goal:** Trong mỗi series v5, giữ 1 ảnh tốt nhất cho mỗi tư thế/khung hình thật sự khác nhau. Thêm một lưới an toàn so mỗi đại diện với ảnh Đạt ngay trước nó. Có các ô gu để chủ tùy chỉnh.

**Architecture:** Keep budget v6 dùng lại toàn bộ pass v5: bảo vệ, bàn tiệc, `build_series`, luật MOMENT. Chỉ thay bước chọn trong series: tách nhóm tư thế theo hướng ảnh, cỡ mặt và độ giống vùng người (DINO CLS trên crop người, có sẵn trong `models/`). Sau đó chạy bước kiểm tra đại diện với láng giềng, chỉ dùng pHash/DINO đã lưu. v5 giữ nguyên thuật toán cho snapshot v5.

**Tech Stack:** Python 3.12, numpy, PIL, onnxruntime (CPU), DINOv2-small uint8 đã pin hash.

**Spec / căn cứ:**
- Mô phỏng và quyết định của chủ trong phiên 2026-12-09: memory `dup-leak-diagnosis-v1114`.
- Receipt G5 v11.15 trong `../2026-12-09-otis-v11-15-series-dedupe/PROGRESS.md`.
- Scripts mô phỏng: `mcp-workspace\dup-sim-20261209\v1116\`.

## Owner scope (nguyên văn rút gọn)

1. "Trong mỗi series, giữ 1 ảnh tốt nhất cho mỗi tư thế/khung hình … phải thật sự khác biệt": đứng / ngồi / nửa người / cận mặt khác nhau; zoom phải có ngưỡng, hơi zoom không tính là khác.
2. Ngang/dọc: đưa vào Thiết lập gu.
3. Đạo cụ cầm tay thể hiện qua dáng tay, **không làm nhận diện đạo cụ riêng**.
4. Luật "cùng khoảnh khắc": giữ như cũ, nhưng **đưa phạm vi vào Thiết lập gu** (mặc định như cũ).
5. Thêm log cho Lọc lại. Việc ảnh thiếu dữ liệu màu: AI tự cân nhắc (đã quyết: sửa, PD-07).
6. Đại diện so với ảnh trước (ca sample_300/sample_301): AI cân nhắc chi phí. Đã đo 1–134 ms/album → giữ (PD-06).

**Ngoài phạm vi:**
- Không đổi `build_series`, các ngưỡng series v5, luật MOMENT (4 s / DINO 0,90 / pHash 70), bộ xếp hạng `_default_rank`, pass bàn tiệc, V10 delivery, SFace.
- Không thêm model mới, không đổi cache phân tích, không đổi snapshot/run cũ.

## Quyết định kỹ thuật AI đề xuất (chủ duyệt chung theo câu tự duyệt; ghi lại để tra)

| ID | Quyết định | Căn cứ |
|---|---|---|
| PD-01 | Gu `keep_budget` **version 6** = `{version, enabled, target_max_percent, target_min_percent, pose_cap 1–3 (mặc định 1), moment_scope "series"\|"pose" (mặc định "series"), keep_orientations bool (mặc định true)}`. Bỏ `series_cap` ở v6 vì nhóm tư thế thay cho nó. | Chủ: ô gu mặc định như mô phỏng |
| PD-02 | Gu gốc dùng bảng `factory_keep_budget_v6`, seed **một lần** từ v5→v4→v3→v2→v1 (chỉ lấy `enabled`, hai mốc %). Bảng v1..v5 chỉ đọc. Gu tự tạo đang ở v5 giữ v5 (thuật toán v5). | Mẫu v11.15 PD-02; 01-SOURCE-SAFETY #3 |
| PD-03 | **Nhóm tư thế** trong mỗi series (`keep_series.pose_groups`), duyệt theo thứ tự file. Mỗi ảnh vào nhóm khớp nhất trong 4 nhóm gần nhất; mở nhóm mới nếu không nhóm nào khớp. "Khớp" khi qua đủ ba điều kiện: (a) cùng hướng ảnh nếu `keep_orientations`, so với ảnh đầu và ảnh cuối nhóm; (b) tỉ lệ cỡ mặt lớn nhất `< 1,5`, so với ảnh đầu và ảnh cuối nhóm; (c) độ giống vùng người tối đa với 3 ảnh cuối `≥ 0,65`, và với ảnh đầu nhóm `≥ 0,55`. Cue thiếu thì bỏ qua cue đó, không tách. | Mô phỏng: 0,65 + best-fit → series lớn giữ 5–8 thay vì 3 |
| PD-04 | **Cue vùng người** = DINOv2-small CLS (chuẩn hóa) của crop hợp các box người + mặt mở rộng (x−1,5w, y−0,5h, 4w, 8h). Crop lấy trên ảnh ≤450 px, resize 224 BOX, chuẩn ImageNet. Model `pilot_path("dino")` phải qua `verified_pilot_file`. Session CPU tạo **một lần** mỗi lượt. Embedding tính **lười** (chỉ khi cặp đã qua hướng + zoom), có cache trong lượt, kiểm tra hủy. Model lỗi/thiếu → cue abstain + đếm `subject_missing`. | Đo: cùng tư thế 0,82–0,91; khác dáng 0,40–0,69; ~77 ms/ảnh CPU máy test |
| PD-05 | **Chọn trong series:** đi theo thứ tự hạng của cả series. Ảnh khớp MOMENT với một ảnh đã giữ (cả series nếu `moment_scope="series"`, chỉ trong nhóm nếu `"pose"`) → Dự phòng `MOMENT`. Nhóm tư thế đã đủ `pose_cap` → Dự phòng `POSE`. Còn lại → giữ. Ảnh cố định (bảo vệ/bàn) vẫn tính vào nhóm của nó. | Mô phỏng: scope "pose" làm nâng ly 4→6 nên mặc định "series" |
| PD-06 | **Kiểm tra đại diện** sau khi chọn. Mỗi ảnh Đạt so với ≤3 ảnh Đạt trước nó, trong ≤6 file và ≤10 s; "gần như giống hệt" khi pHash ≤40 hoặc DINO đã lưu ≥0,97. Ảnh hạng thấp hơn thua (ảnh cố định không bao giờ thua). Nhóm tư thế của ảnh thua thử ảnh khác của nhóm không trùng ảnh Đạt nào → đổi; nếu không có thì ảnh thua vào Dự phòng `SIMILAR` / signal `REPRESENTATIVE`, anchor là ảnh thắng. | Đo 1–134 ms/album; 61/63 cặp được xử lý |
| PD-07 | **Nguồn điểm ảnh:** thumbnail → preview V10 → **ảnh gốc** `analysis.load_rgb(path, 450)` (chỉ đọc). Chỉ v6 bật lấy ảnh gốc; v5 giữ đúng hành vi cũ. Đếm `look_source`. | Chủ để AI cân nhắc; ~4 s/70 ảnh |
| PD-08 | **Log Lọc lại:** `timing.mark_committed(kind="refilter")` ghi thêm `KEEP_BUDGET_SUMMARY` lấy từ summary v6/v5 lưu trong record. Chỉ diagnostics, lỗi được nuốt như hiện tại. | Phát hiện 3 của G5 v11.15 |
| PD-09 | Marker mới `keep_budget_v6` (role/cause/anchor/series_id/pose_id) và `keep_budget_summary_v6`. `is_reserve`, `clear_keep_budget`, `budget_status`, `core.policy_disposition`, chi tiết ảnh đọc v6. Chữ POSE: "Dự phòng · Cùng tư thế, cùng khung hình với {anchor}. Bấm Giữ để đưa về Đạt." | Mẫu v11.15 PD-08 |
| PD-10 | **UI** Thiết lập gu (v6): spin "Số ảnh giữ mỗi tư thế" (1–3); checkbox "Giữ cả ảnh ngang và dọc"; combobox "Phạm vi cùng khoảnh khắc" (Cả series / Trong cùng tư thế); nhãn "Trần đầu ra (cảnh báo)"; tooltip v6. Ô series v5 ẩn với v6. | Chủ: 3 ô, mặc định như mô phỏng |
| PD-11 | Hằng số nội bộ (không phải gu): `POSE_ZOOM=1.5`, `POSE_SUBJECT=0.65`, `POSE_ANCHOR_SLACK=0.10`, `POSE_OPEN=4`, `POSE_LOOKBACK=3`, `REP_PHASH=40`, `REP_DINO=0.97`, `REP_FILES=6`, `REP_SECONDS=10.0`, `REP_LOOKBACK=3`. | Mô phỏng 2026-12-09 |

## Acceptance (quan sát được) và hard negatives

- **B1:** một series chụp chân dung với hai cỡ mặt cách ≥1,5 lần → 2 Đạt; cách 1,3 lần → 1 Đạt.
- **B2:** cùng cỡ mặt, độ giống vùng người 0,4 → 2 Đạt; 0,9 → 1 Đạt.
- **B3:** ngang + dọc → 2 Đạt khi `keep_orientations=true`, 1 Đạt khi false.
- **B4:** cặp gần như giống hệt nằm ở hai series (số người lệch) → còn 1 Đạt, lý do SIMILAR/REPRESENTATIVE.
- **B5 (EX-01, quan sát):** replay chỉ đọc trên bản sao 3 album. Nâng ly vẫn 4 (sample_292, sample_282, sample_297, sample_283); sample_300/sample_301 → 1; ba series lớn giữ nhiều hơn 3. Ghi số Đạt từng album.
- **B6:** log Lọc lại có dòng `KEEP_BUDGET_SUMMARY` version 6.
- **N1:** snapshot v5 chạy đúng thuật toán v5, không lấy ảnh gốc.
- **N2:** ảnh giữ tay / merge vẫn được bảo vệ, không bao giờ thua ở bước kiểm tra đại diện.
- **N3:** model DINO thiếu/lỗi → không crash; tách chỉ theo hướng + zoom; `subject_missing` > 0.
- **N4:** Lọc lại lại xóa marker cũ (v5/v6) trước khi chạy.
- **N5:** `moment_scope="pose"` cho phép hai ảnh cùng khoảnh khắc ở hai tư thế đều Đạt; `"series"` thì không.

## Review Focus (dễ hỏng nhất ngoài test chính)

1. Ảnh không có mặt (decor, chụp lưng): không có cỡ mặt → chỉ dựa hướng + vùng người. Test: series ảnh không mặt vẫn gom theo vùng người, không crash (Task 2).
2. Model DINO không tải được trên máy chủ: abstain, có đếm (N3, Task 2).
3. Ảnh gốc đã bị di chuyển: `load_rgb` lỗi → `look_missing`, không crash (Task 3).
4. Hủy giữa chừng khi đang mã hóa vùng người: `check(should_cancel)` trong vòng lặp encoder (Task 2, kiểm tĩnh).
5. Gu tự tạo v5 mở lại trong editor: vẫn hiện ô series v5, không bị đổi sang v6 (Task 1 test `keep_budget_lines` + draft giữ version).

---

### Task 1: Gu v6 (settings + factory + editor + detail text)

**Files:**
- Modify: `src/otis_culling/domain/settings.py` (KEEP_BUDGET_DEFAULTS_V6, `validate_keep_budget_options`)
- Modify: `src/otis_culling/otis_profiles.py` (`_factory_keep_budget` → v6 table, `save_factory_delivery` yêu cầu v6)
- Modify: `src/otis_culling/desktop/profile_editor.py` (fields, fill, draft, defaults, `keep_budget_lines`)
- Modify: `src/otis_culling/desktop/detail_decision.py` (đọc `keep_budget_v6`, chữ POSE)
- Test: `tests/test_keep_pose_logic.py`

**Interfaces — Produces:**
- `KEEP_BUDGET_DEFAULTS_V6 = dict(KEEP_BUDGET_DEFAULTS_V3, version=6, pose_cap=1, moment_scope="series", keep_orientations=True)`
- `MOMENT_SCOPES = ("series", "pose")`

- [ ] Test: `test_v6_shape_and_ranges` (pose_cap 0/4 lỗi, moment_scope "x" lỗi, keep_orientations 1 lỗi vì phải bool, v5 vẫn hợp lệ); `test_factory_v6_seeds_from_v5_once`; `test_v6_detail_text_pose`; `test_keep_budget_lines_v6`.
- [ ] Chạy → FAIL (chưa có V6).
- [ ] Code theo PD-01/02/09/10.
- [ ] Chạy → PASS.

### Task 2: Nhóm tư thế + chọn v6 (`keep_series.py`, `keep_budget.py`)

**Files:**
- Modify: `src/otis_culling/culling/keep_series.py`
- Modify: `src/otis_culling/culling/keep_budget.py` (`KEY6`, `SUMMARY_KEY6`, dispatch, `_apply_v6`, `clear/is_reserve/touched/budget_status`)
- Modify: `src/otis_culling/core.py` (`policy_disposition` nhận `keep_budget_v6`)
- Test: `tests/test_keep_pose_logic.py`

**Interfaces — Produces (keep_series):**
- `frame(row) -> tuple[str, float | None]`: ("L"/"P", cỡ mặt lớn nhất theo cạnh dài)
- `subject_box(row) -> tuple[float, float, float, float] | None` (x0, y0, x1, y1 chuẩn hóa)
- `class SubjectEncoder: __init__(self, pixels, should_cancel=None); vector(row) -> np.ndarray | None; stats: Counter` (session DINO lười, cache theo `id(row)`)
- `class Pixels: __init__(self, connection, source_fallback: bool); rgb(row) -> np.ndarray | None; stats: Counter`
- `collect_looks(rows, connection, should_cancel=None, *, source_fallback=False)` (giữ chữ ký cũ cho v5)
- `pose_groups(c, members, encoder, keep_orientations) -> list[list[row]]`
- `select_pose(c, members, groups, fixed_ids, ranked, pose_cap, moment_scope)` → yield `(row, role, cause, anchor, pose_index)`
- `representative_check(c, kept, fixed_ids, groups_of, ranked) -> list[tuple[row, row | None, row]]` (loser, replacement, winner)

- [ ] Test: `test_pose_split_by_zoom` (B1), `test_pose_split_by_subject` (B2, encoder giả), `test_orientation_setting` (B3), `test_moment_scope` (N5), `test_representative_check_headcount_flicker` (B4), `test_representative_never_drops_protected` (N2), `test_encoder_missing_abstains` (N3), `test_no_face_series_uses_subject` (RF1), `test_v5_snapshot_runs_v5` (N1), `test_rerun_clears_v6` (N4).
- [ ] Chạy → FAIL.
- [ ] Code theo PD-03..06, 09, 11.
- [ ] Chạy → PASS.

### Task 3: Nguồn ảnh gốc + log Lọc lại

**Files:**
- Modify: `src/otis_culling/culling/keep_series.py` (`Pixels` fallback `analysis.load_rgb(path, 450)`)
- Modify: `src/otis_culling/diagnostics/timing.py` (`mark_committed`)
- Test: `tests/test_keep_pose_logic.py`

- [ ] Test: `test_source_fallback_v6_only` (thumbnail/preview trống → đọc file JPEG tạm; v5 → look_missing); `test_source_missing_file_counts_missing` (RF3); `test_refilter_log_has_summary` (B6, file jsonl tạm).
- [ ] FAIL → code PD-07/08 → PASS.

### Task 4: Fence, EX-01, commit, build

- [ ] Cập nhật kỳ vọng factory v5→v6 trong các test fence (CONDITIONAL theo impact map); chạy fence theo QA-MANIFEST.
- [ ] `py_compile` + `git diff --check`.
- [ ] EX-01: replay chỉ đọc trên bản sao (B5), ghi PROGRESS.
- [ ] Commit `feat(v11.16)` (chỉ file trong impact map) → `build.cmd` → receipt G4 → commit docs.
- [ ] G5: báo chủ checklist GUI + Lọc lại / Phân tích.
