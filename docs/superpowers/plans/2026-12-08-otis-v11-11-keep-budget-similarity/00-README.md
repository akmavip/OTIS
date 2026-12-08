# OTIS v11.11 — Dự phòng theo độ trùng, trần cứng, bỏ phụ thuộc chia loạt — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans, inline, một agent (D011 chặt hơn subagent-driven; không worktree theo D001). Bước dùng checkbox `- [ ]`.

**Goal:** Dự phòng chỉ gồm ảnh trùng hoặc ảnh bị cắt theo trần cứng, không phụ thuộc chia loạt.
**Architecture:** Thuật toán v2 trong `culling/keep_budget.py`, chọn theo `keep_budget.version == 2`; v1 giữ nguyên cho snapshot cũ. Chi tiết ở mục Architecture bên dưới.
**Tech Stack:** Python 3.12 (interpreter ghim `build\eta-python\...`), PySide6 (UI, chủ test), pytest non-Qt.
**Spec:** thiết kế nằm ngay trong plan này (Owner scope + G1 findings + PD-01..PD-09), rút từ phiên làm việc với chủ 2026-12-08. Không có file spec riêng.

## Global Constraints

- Chỉ dùng bằng chứng đã lưu: không decode ảnh, không gọi model, không thêm dependency.
- Hằng số PD-07: pHash 48 / 120 s; bố cục 0,20 / 30 s / cùng `group_id` / ≥ 2 mặt; ảnh bàn 30 s, pHash 48 hoặc cùng nhóm 64; mật độ ±60 s.
- Trần mặc định 30%, mốc dưới 25%, chỉnh trong "Thiết lập gu".
- Chuỗi giao diện tiếng Việt theo PD-04, PD-08.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07; preflight theo `AGENTS.md`. Quy tắc chỉ dẫn chiếu, không chép lại.
**PLAN_CONTRACT_ACK=v1.1**
**Applicable decisions:**
- D001: một checkout, nhánh `v9/update`.
- D002/D003: DEV_CANDIDATE dùng `repo/models`, thư mục candidate mới, không đụng EXE gốc.
- D004: chủ nghiệm thu GUI 100%.
- D005/D006: ngoại lệ EX-01 (lượt chạy sạch 1689 ảnh) và EX-02 (backup/move dữ liệu), chủ ra lệnh.
- D007: đổi thuật toán Dự phòng là phạm vi chủ đã yêu cầu (xem Owner scope). Không đổi ngưỡng lỗi, model, V10, table coverage, `decision_policy.py`.
- D008: không HANDOFF.
- D009: toolchain/model đã ghim.
- D010: `01-SOURCE-IMPACT-MAP.md`.
- D011: một agent, chỉ test non-Qt có mục tiêu.
- D012: manual/merge/lịch sử giữ nguyên; snapshot cũ mở lại không đổi.
- D013: checkpoint duy nhất `PROGRESS.md`.
- D014: mỗi lỗi 1 tái hiện + tối đa 2 lần sửa.
- D015: commit local đúng phạm vi; push chỉ khi chủ yêu cầu.
- D016: đọc contract trước khi làm.

**Trạng thái:** AUTO-APPROVED 2026-12-08 — chủ: "Tự động duyệt phương án lần này vì nó đang là bản vá. Thực thi theo plan đã lập ở trên." Áp dụng cho PD-01..PD-09, EX-01, EX-02.

## Owner scope (chủ đã nói trong phiên 2026-12-08)

1. Ảnh chỉ vào Dự phòng khi **trùng** với ảnh tốt hơn đã giữ, không phải vì vượt "N ảnh mỗi loạt".
2. Chia loạt theo thời gian/nền/số người "quá nguy hiểm" → quyết định không được phụ thuộc vào loạt.
3. **Trần cứng**. Con số trần nằm trong "Thiết lập gu" để chỉnh. Vượt hoặc dưới mốc thì **cảnh báo**.
4. Ảnh bàn tiệc được bảo vệ mà trùng nhau: **cho phép đưa bớt vào Dự phòng, giữ 1** mỗi khoảnh khắc.
5. Sau bản vá, kiểm tra lại toàn bộ ca chủ đã chỉ ra (bảng Acceptance bên dưới).

**Ngoài phạm vi:**
- Ngưỡng lỗi, model, nhận dạng người, DINO/embedding mới, `decision_policy.py`, V10, cách `table_coverage` gom cụm, review quota.
- Chất lượng xếp hạng trong cụm (`ranker.rank_group` giữ nguyên; ví dụ chọn sample_248 thay vì sample_249).
- Tự tính lại Dự phòng sau sửa tay (giữ như v11.8 PD-06).
- Đổi schema catalog/transfer; Dự phòng vẫn đếm trong "Lỗi" ở catalog/lịch sử như v11.8 PD-08.
- Push, HANDOFF.

**Baseline:** `v9/update` @ `b1535d4` (docs(v11.10) receipts), upstream `origin/v9/update`, ahead 10 / behind 0. Untracked: `1` (timing log do driver v11.8 tạo, không đụng — xem PROGRESS v11.8).
**Build mode:** DEV_CANDIDATE (`build.cmd`, `dist/dev-candidate-<commit12>-<suffix>`, không có `models/` cạnh EXE).
**GUI/real-run:** chủ nghiệm thu GUI và chạy app. AI đọc log/DB của run chủ chạy.
**QA:** chỉ các node non-Qt trong `QA-MANIFEST.md` + EX-01 nếu được duyệt.
**Known blockers:** không có. DEV packager chạy ổn ở v11.8 G4 (`dev-candidate-d41fad430aef-1721-2852`).

**Goal:** Dự phòng chỉ chứa ảnh trùng hoặc ảnh bị cắt theo trần cứng, chọn theo độ dày khoảnh khắc thay vì theo loạt, để không mất trắng một khoảnh khắc (ví dụ một lượt gia đình) và không còn cặp "Trùng" cùng Đạt.

**Architecture:**
- Giữ nguyên module `culling/keep_budget.py` và điểm gọi cuối `DuplicateService.apply_groups`.
- Thêm thuật toán v2 trong cùng module, chọn theo `keep_budget.version == 2` của snapshot. Thuật toán v1 (loạt + cap) **giữ nguyên** cho snapshot cũ (contract 01 bất biến 6).
- Marker mới `keep_budget_v2` + summary `keep_budget_summary_v2`. `is_reserve`, `policy_disposition`, chi tiết, trạng thái đọc được cả v1 và v2.
- Cài đặt factory mới `factory_keep_budget_v2` chỉ gồm bật/tắt, trần, mốc dưới; migrate giá trị trần/mốc từ bảng v1.

## G1 findings (đã kiểm tra source @ `b1535d4` và bản sao catalog, chỉ đọc)

- **G1-1 (run [private-id], [dataset], 1689 ảnh):** trước ngân sách 650 Đạt → sau 323 (19,1%), 327 Dự phòng, tất cả do CAP, 0 do trần. `below_min=True`. 201 loạt.
  - Ảnh Dự phòng → ảnh Đạt gần nhất cùng loạt: Hamming pHash trung vị 112/256; 285/327 (87%) cách > 50, tức là **không trùng** theo ngưỡng app (≤ 48 trong `similarity.py`, `engine.py`).
  - Trong khi đó 36 cặp Đạt cùng loạt có pHash ≤ 50, và 6 cặp gần trùng nằm ở **hai loạt kề nhau** (ví dụ sample_239/sample_250 cách 0,7 s).
- **G1-2 (gộp loạt sai):** `kb-0087` = sample_240→sample_251 (42 ảnh, 121 s) gộp hai gia đình. Ngưỡng số người bị chặn ở "3+" nên 4/5/9 mặt là một nhóm; nền không đổi; khoảng nghỉ < 45 s. Gia đình anh A (sample_241–sample_251) chỉ còn sample_241; ảnh chụp chung (sample_248/sample_249/sample_252) vào Dự phòng hết.
- **G1-3 (không có tín hiệu người xuyên ảnh):** `scene_person_id` chỉ cục bộ theo nhóm; `face_signature` là ô màu 6×6; DINO `group_embedding` chỉ có ở 1169/1689 ảnh và thiếu đúng ở chỗ chuyển gia đình. → Không sửa được việc cắt loạt bằng bằng chứng đã lưu; v2 bỏ loạt khỏi quyết định.
- **G1-4 (pHash hỏng khi đổi zoom):** sample_242/sample_253 cùng tư thế, khác zoom → pHash 130. Bố cục tương đối của mặt (tâm mặt chuẩn hóa theo bề rộng mặt, từ `delivery_roster_v9.faces` + `asset.width/height`) cho 0,01.
  - Bố cục mặt **đứng riêng thì sai**: sample_243 (đứng cạnh) vs sample_254 (ôm sau) = 0,095, khác nhóm trùng. → Chỉ dùng khi cùng `decision.group_id` (vd sample_244/sample_255 cùng tư thế, khung ngang/dọc = 0,06).
- **G1-5 (ảnh bàn):** `decision.group_id` quá rộng cho ảnh bàn (nhóm S-b8e4… chứa 6 ảnh của 4 cụm bàn, pHash 106–130). → Ảnh bàn chỉ coi là cùng khoảnh khắc khi cách ≤ 30 s và pHash ≤ 48, hoặc cùng nhóm và pHash ≤ 64.
- **G1-6 (điểm đọc marker):** `core.policy_disposition` (khóa `keep_budget_v1`), `desktop/detail_decision.py` (`anchor_name`), `keep_budget.budget_status` (`app._refresh_counters`), `review_filters` (`MEANINGS`), `issue_presentation`, `photo_grid` (REASON). Cài đặt: `domain/settings.py`, `otis_profiles.py` (`snapshot` v4, `_factory_keep_budget`, `save_factory_delivery`, `factory_delivery_only`), `desktop/profile_editor.py`.
- **G1-7 (replay được không cần GUI):** `SessionCatalog.load_run_snapshot_readonly(db_path, run_id)` trả về records + settings ở chế độ `mode=ro`, không Qt → dùng cho EX-01.

### Mô phỏng thiết kế trên bản sao catalog (script scratchpad `sim5.py`, xấp xỉ: xếp hạng theo vị trí đã lưu)

| | [dataset] (1689) | Album 844 (run [private-id]) |
|---|---|---|
| Đạt hiện tại | 323 (19,1%) | 241 (28,6%) |
| Sau luật trùng | 484 (28,7%) | 373 (44,2%) |
| Sau trần cứng 30% | 484 (28,7%, không cần cắt) | 253 (30,0%, cắt 120) |
| Đoạn 30 s mất hết Đạt (hiện tại → mới) | 72 → 13 / 250 | 61 → 46 / 220 |
| Cụm bàn mất hết Đạt | 1 (chính ca 5, cố ý) | 0 |

Số liệu là mô phỏng, không phải run thật. Bản code thật dùng `rank_group`, có thể lệch nhẹ.

## Acceptance (bộ ca của chủ, album `[dataset]`)

| # | Ca | Mong đợi | Mô phỏng |
|---|---|---|---|
| A1 | sample_245/sample_256 cùng tư thế | 1 Đạt; sample_257, sample_258, sample_259, sample_129 Đạt | ✅ |
| A2 | Gia đình anh A sample_241–sample_251 | Có ảnh trao quà **và** 1 ảnh chụp chung (sample_248/sample_249/sample_252) | ✅ (sample_241, sample_260, sample_261, sample_262, sample_248) |
| A3 | sample_246 (gia đình trước) | Vẫn Đạt | ✅ |
| A4 | sample_242/sample_253/sample_263 | Giữ 2: sample_263 + một trong sample_242/sample_253 | ✅ (sample_242, sample_263; sample_253, sample_264 → Dự phòng) |
| A5 | sample_247/sample_239/sample_265 (ảnh bàn) | 1 Đạt | ⚠️ 2 Đạt (sample_247, sample_265). sample_247 không cùng nhóm trùng, pHash 84–92 → không nối được an toàn. Ghi là giới hạn đã biết |
| A6 | sample_060/sample_061 bảng tên | 1 Đạt | ✅ |
| A7 | Toàn album | Đạt ≤ trần; cảnh báo khi vượt trần hoặc dưới mốc | ✅ |

**Hard negatives (không được xảy ra):**
- N1: sample_243/sample_254 (khác tư thế, khác nhóm) không bị coi là trùng.
- N2: Ảnh bàn của cụm bàn khác (ví dụ sample_266/sample_267, pHash 106) không bị gộp.
- N3: Snapshot cũ (marker v1, options v1) mở lại cho disposition giống hệt.
- N4: Giữ tay một ảnh Dự phòng → Đạt.

## Proposed decisions (chờ chủ duyệt)

- **PD-01 Luật trùng (thay cap mỗi loạt).** Ứng viên = ảnh `keep` trước ngân sách. Hai ảnh "trùng" khi:
  - (a) cách nhau ≤ 120 s **và** pHash Hamming ≤ 48; **hoặc**
  - (b) cách nhau ≤ 30 s **và** cùng `decision.group_id` (khác None) **và** cùng số mặt ≥ 2 **và** khoảng cách bố cục mặt ≤ 0,20.
  - Gom ứng viên thành cụm theo cạnh "trùng" (chỉ duyệt trong cửa sổ thời gian, không all-pairs). Mỗi cụm xếp bằng `ranker.rank_group(..., editorial=True)`. Đi theo thứ tự: ảnh trùng với một ảnh **đã giữ** → Dự phòng (`cause="SIMILAR"`, `anchor` = ảnh đó, `signal` = `PHASH`/`LAYOUT`); không trùng → giữ. Không bắc cầu: chỉ so với ảnh đã giữ.
  - **Khuyến nghị: DUYỆT.**
- **PD-02 Bảo vệ.**
  - Luôn bảo vệ: override Giữ tay, `merge_protected` (giống v11.8).
  - Ảnh bàn (`table_coverage`/`table_toast`): theo quyết định chủ "giữ 1". Ảnh bàn vào Dự phòng khi trùng với một ảnh bàn đã giữ theo luật bàn: cách ≤ 30 s và (pHash ≤ 48 hoặc cùng `group_id` và pHash ≤ 64). Ảnh bàn không bao giờ bị cắt theo trần.
  - **Khuyến nghị: DUYỆT.**
- **PD-03 Trần cứng.** `limit = floor(total × trần / 100)`, `total` = số ảnh của phiên.
  - Nếu Đạt > limit: cắt lần lượt ảnh có **nhiều Đạt nhất trong ±60 s** trước; hòa thì ảnh giống ảnh Đạt gần nhất hơn (pHash nhỏ hơn) trước; rồi hạng thấp hơn; rồi `asset_id`. Đếm lại mật độ sau mỗi lần cắt (sorted times + bisect, không all-pairs).
  - Không bao giờ cắt: ảnh bảo vệ (PD-02), ảnh bàn, ảnh Đạt **duy nhất trong ±60 s**, ảnh thiếu giờ chụp.
  - `cause="CEILING"`. Không cắt được nữa mà vẫn vượt → `over_ceiling=True`.
  - **Khuyến nghị: DUYỆT.**
- **PD-04 Cảnh báo.** Dòng trạng thái: "Ngân sách: Đạt X/Y (Z%) · Dự phòng N" + " · vượt trần (còn ảnh không thể cắt)" khi `over_ceiling`, + " · dưới mốc" khi Đạt < mốc dưới. Không bù ảnh khi dưới mốc. **Khuyến nghị: DUYỆT.**
- **PD-05 Cài đặt v2.** `keep_budget` của snapshot factory v4 mới = `{"version": 2, "enabled", "target_max_percent" 5–100 (30), "target_min_percent" 1–100 (25, ≤ max)}`.
  - Validate chấp nhận đúng hình dạng v1 (cũ) hoặc v2 (mới); hình dạng khác bị từ chối.
  - Bảng mới `factory_keep_budget_v2`: khi chưa có, lấy `enabled`/trần/mốc từ `factory_keep_budget_v1` nếu có, ngược lại mặc định. Bảng v1 không bị sửa.
  - "Thiết lập gu": nhóm "Ngân sách giữ ảnh" còn Bật, "Trần đầu ra", "Mốc dưới (cảnh báo)". Ba ô theo loạt chỉ hiện khi mở snapshot v1.
  - **Khuyến nghị: DUYỆT.**
- **PD-06 Tương thích.** Snapshot/phiên cũ có options v1 → chạy thuật toán v1 như cũ (khi Lọc lại) và đọc marker v1 như cũ. Thuật toán v1 không bị xóa. **Khuyến nghị: DUYỆT.**
- **PD-07 Hằng số nội bộ (không mở UI):** pHash 48, cửa sổ trùng 120 s, bố cục 0,20 trong 30 s, ảnh bàn 30 s / 64, mật độ ±60 s. Lý do: dựa trên dữ liệu G1, chưa đủ ca để chủ chỉnh có ý nghĩa. **Khuyến nghị: DUYỆT.**
- **PD-08 Giải thích trong chi tiết ảnh.** `SIMILAR`: "Dự phòng · Trùng với <anchor>. Bấm Giữ để đưa về Đạt." `CEILING`: "Dự phòng · Cắt theo trần đầu ra (đoạn nhiều ảnh Đạt). Bấm Giữ để đưa về Đạt." Marker v1 giữ câu cũ. **Khuyến nghị: DUYỆT.**
- **PD-09 Đo đạc.** `timing.mark("KEEP_BUDGET_SUMMARY", version=2, …)`: candidates, protected, table_kept, reserved_similar (phash/layout/table), reserved_ceiling, keep_before/after, denominator, over_ceiling, below_min, elapsed_ms. Không log tên file/đường dẫn. **Khuyến nghị: DUYỆT.**

## Exceptions (chủ ra lệnh 2026-12-08, auto-approved)

- **EX-01 (D004/D005):** AI chạy lại **fresh** 1689 ảnh `[dataset]` qua `MainWindow` thật (offscreen, `fresh=True`, đủ model như UI, chế độ JPG), driver theo mẫu `run576-v118/driver.py`, thư mục `mcp-workspace\run1689-v1111`, source checkout đã commit. Chủ vẫn nghiệm thu GUI.
- **EX-02 (D006):** trước EX-01, *move* `sessions-v3.db*`, `analysis-checkpoints.db*`, `analysis-fresh-*.db*` sang `mcp-workspace\backup-20261208-v1111` (theo mẫu `backup118_tmp.py`). Nghĩa là lịch sử lọc, thông báo và cài đặt Gu đã lưu được làm sạch; lượt chạy dùng mặc định factory (trần 30%, mốc 25%). Không đụng ảnh gốc, `thumbnails/`, `general-settings.ini`, `perf-profile.json`, `lane-profile.json`, `manual_overrides-v3.json`. Khôi phục = move ngược lại.
  - Hệ quả: lượt chạy không kiểm được migrate trần/mốc từ bảng v1 (DB mới) — phần đó chỉ có test non-Qt.
- Baseline so sánh: run `[private-id]…` (trong backup) — 323 Đạt / 327 Dự phòng.

## Gates

- **G0 Preflight** — DONE khi lập plan (PROGRESS).
- **G1 Impact** — DONE: `01-SOURCE-IMPACT-MAP.md` + G1 findings.
- **G2 Implement** — Task 1–3, chỉ file trong impact map, sau khi chủ duyệt.
- **G3 Lean verify** — `QA-MANIFEST.md`.
- **G4 Build** — DEV_CANDIDATE theo 03.
- **G5 Run + owner** — EX-02 → EX-01 → báo cáo `run1689-v1111/REPORT-1689-V1111.md` (số liệu so với [private-id], bảng Acceptance A1–A7, N1–N2, thời gian). Chủ làm checklist GUI.
- **G6 Delivery** — commit local. Không push, không handoff trừ khi chủ yêu cầu.

## Review Focus (dễ hỏng nhất)

1. Snapshot v1 mở lại / Lọc lại → giống hệt v11.8 → `test_v1_options_use_legacy_path`, fence `tests/test_keep_budget_logic.py` (16 test cũ).
2. Bố cục mặt khác nhóm không nối (N1) → `test_layout_requires_same_group`.
3. Ảnh bàn khác cụm, pHash xa, cùng nhóm → không gộp (N2) → `test_table_keep_one_only_near_identical`.
4. Trần không cắt ảnh duy nhất trong ±60 s, ảnh bàn, ảnh bảo vệ → `test_ceiling_spares_isolated_and_protected`.
5. Không bắc cầu: A~B, B~C, A≁C, giữ A → C vẫn được xét so với A, không bị loại qua B → `test_no_transitive_reserve`.

---

### Task 1: Thuật toán v2 (`culling/keep_budget.py`)

**Files:** Modify `src/otis_culling/culling/keep_budget.py`. Test mới `tests/test_keep_budget_v2_logic.py` (non-Qt, fake record theo mẫu `tests/test_keep_budget_logic.py`).

**Interfaces — Produces:**
- `KEY2 = "keep_budget_v2"`, `SUMMARY_KEY2 = "keep_budget_summary_v2"`; `REASON` giữ nguyên.
- `clear_keep_budget(record)`: xóa cả v1 và v2.
- `is_reserve(decision, quality)`: true nếu marker v1 (như cũ) **hoặc** marker v2 `role="reserve"`, với `decision.override is None` và không `merge_protected`.
- `apply_keep_budget(records, settings, should_cancel=None, *, rank=None)`: options v1 → đường v1 hiện tại không đổi; options v2 → `_apply_v2`.
- `budget_status(records)`: đọc summary v2 nếu có, ngược lại v1 (chuỗi v1 giữ nguyên).
- Marker v2: `{"version":2,"role":"keep"|"reserve"|"protected"|"table","cause":"SIMILAR"|"CEILING"|None,"signal":"PHASH"|"LAYOUT"|"TABLE"|None,"anchor_id","anchor_name"}`.

- [ ] **Step 1: Viết test lỗi trước** (`tests/test_keep_budget_v2_logic.py`):
  - `test_phash_duplicate_reserved_with_anchor` (A1, A6)
  - `test_distinct_moments_all_kept` (A1: sample_257/sample_258…)
  - `test_cross_series_duplicate_reserved` (cặp 0,7 s trước đây ở hai loạt)
  - `test_zoom_variant_layout_same_group` (A4)
  - `test_layout_requires_same_group` (N1)
  - `test_no_transitive_reserve`
  - `test_table_keep_one_only_near_identical` (A5 phần nối được, N2)
  - `test_ceiling_trims_densest_first`
  - `test_ceiling_spares_isolated_and_protected`
  - `test_over_ceiling_and_below_min_flags` (A7)
  - `test_manual_keep_beats_v2_reserve` (N4)
  - `test_v1_options_use_legacy_path` (N3)
- [ ] **Step 2:** `pytest tests/test_keep_budget_v2_logic.py -q` → FAIL đúng lý do.
- [ ] **Step 3: Cài đặt `_apply_v2`.** Sắp ứng viên theo giờ chụp; cạnh trùng chỉ xét trong cửa sổ; cụm → `rank(members, settings)`; đi theo thứ tự hạng, so với ảnh đã giữ; trần theo PD-03; `check(should_cancel)` trong vòng lặp; `_sync_final` như v1; `timing.mark` theo PD-09. Bố cục mặt lấy từ `quality_evidence["delivery_roster_v9"]["faces"]` + `asset.width/height`; thiếu → không dùng tín hiệu bố cục.
- [ ] **Step 4:** Chạy test mới + `tests/test_keep_budget_logic.py` → PASS.

### Task 2: Disposition + cài đặt

**Files:** `core.py` (`policy_disposition`: điều kiện khóa → v1 hoặc v2), `domain/settings.py` (`KEEP_BUDGET_V2_DEFAULTS`, validate hai hình dạng), `otis_profiles.py` (`_factory_keep_budget` → v2 + migrate, `save_factory_delivery` v4 ghi bảng v2).

- [ ] **Step 1: Test** (thêm vào `tests/test_keep_budget_v2_logic.py`):
  - `test_v2_reserve_disposition`
  - `test_validate_keep_budget_v1_and_v2_shapes`
  - `test_factory_v2_migrates_targets_from_v1` (`ProfileStore` trên sqlite `:memory:`, bảng v1 có trần 35 → snapshot v2 có trần 35; bảng v1 không đổi)
  - `test_factory_delivery_only_allows_keep_budget_v2`
- [ ] **Step 2:** FAIL → **Step 3:** cài đặt → **Step 4:** PASS + fence `tests/test_table_coverage_logic.py`, `tests/test_decision_profiles032.py`, `tests/test_v9_phase2_contracts.py`.

### Task 3: UI (Thiết lập gu, chi tiết, trạng thái, mô tả)

**Files:** `desktop/profile_editor.py` (trường theo version), `desktop/detail_decision.py` (câu PD-08), `desktop/review_filters.py` (`MEANINGS` chung cho v1/v2), `keep_budget.budget_status` (PD-04). `app.py`, `photo_grid.py`, `issue_presentation.py` READ_ONLY (đã dùng `REASON`/`budget_status`).

- [ ] **Step 1:** Test non-Qt: `test_budget_status_v2_flags`, `test_detail_text_v2_similar_and_ceiling` (gọi hàm tạo chuỗi không cần widget nếu có; nếu hàm cần Qt thì chỉ `py_compile` + GUI chủ).
- [ ] **Step 2:** Cài đặt. Widget chỉ `py_compile` (D004/D011).
- [ ] **Step 3:** Chạy lại toàn bộ node trong QA-MANIFEST → PASS.

### Task 4: Verify, commit, build, giao chủ

- [ ] `py_compile` file đã đổi, `git diff --check` → exit 0.
- [ ] Self-review một lần (D011). Commit local `feat(v11.11): keep budget v2 — similarity reserve, hard ceiling, no series`.
- [ ] G4 build DEV → receipt vào PROGRESS, commit docs.
- [ ] G5: EX-02 backup/move → driver `run1689-v1111` chạy nền → đọc log và DB → `REPORT-1689-V1111.md` (A1–A7, N1–N2) → PROGRESS, commit docs. Checklist GUI cho chủ.
