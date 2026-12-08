# OTIS v11.13 — Lọc lại tái hiện V10 từ thumbnail đã lưu: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (native, một agent theo D011) để thực hiện plan theo từng task. Các bước dùng checkbox (`- [ ]`).

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07 (bắt buộc đọc trước khi làm). `PLAN_CONTRACT_ACK=v1.1`. D áp dụng: D001–D004, D007, D009–D016. D005/D006 chỉ được ngoại lệ khi chủ duyệt EX-01/EX-02 bên dưới.

**Goal:** Lọc lại ngay sau một lượt phân tích phải cho V10 thả **đúng cùng tập ảnh** như lượt đó, mà vẫn không giải mã ảnh nguồn, không chạy model.

**Architecture:**
- Lượt phân tích lưu **thumbnail mà V10 đã đo** (đúng các byte đó) vào DB checkpoint của chính run, bảng mới `v10_preview_v1`, khóa theo mã băm họ file nguồn.
- Khi Lọc lại, V10 đọc lại thumbnail này (kiểm SHA-256), rồi **tính lại toàn bộ** phép đo và kết luận bằng code hiện có.
- Chỉ dữ liệu đầu vào đo được dùng lại; kết luận không được dùng lại. Nếu Gu hoặc bằng chứng khác đổi thì kết quả đổi theo, đúng như lượt mới.
- Thiếu thumbnail, nguồn chưa xác minh hoặc run cũ → V10 giữ hành vi hiện nay (`FRESH_REQUIRED`, không thả ảnh).

**Tech Stack:** Python 3.12, SQLite (DB checkpoint có sẵn), OpenCV/Pillow có sẵn. Không thêm thư viện, không thêm model.

**Spec:** chính plan này: Owner scope + G1 findings + PD-01..PD-08. Rút từ điều tra Lọc lại ngày 2026-12-08 (`run1689-v1112/REPORT-1689-V1112.md`, mục "Điều tra lệch khi Lọc lại").

## Global Constraints

- Contract v1.1, áp dụng đầy đủ theo điều khoản đã dẫn chiếu; không chép lại ở đây.
- Không đổi ngưỡng, ngân sách ORB, thứ tự xét cặp hay luật chọn của V10. Không đổi `shoot_selector_v3` (selector 3) và nhánh V9 cũ trong `delivery_context`.
- Lọc lại: không giải mã ảnh nguồn, không chạy model (SFace vẫn `cached_only`). Chỉ đọc thumbnail đã lưu từ DB của run, mở chỉ đọc.
- Không đổi catalog, snapshot, cache thumbnail chung hay schema các bảng checkpoint hiện có; chỉ thêm bảng mới.
- Không log tên file, đường dẫn hay byte ảnh (02-LEAN-QA-LOGS).
- Không có chữ UI mới.

---

## Trạng thái

**APPROVED 2026-12-08** — chủ: "Duyệt v11.13, thực thi đi". Áp dụng PD-01..PD-08, EX-01, EX-02.

## Owner scope (chủ nói trong phiên 2026-12-08)

- Sau điều tra lệch V10 khi Lọc lại, chủ chọn "Lập plan v11.13" cho hướng A: Lọc lại dùng lại bằng chứng V10 đã lưu, khi ảnh gốc không đổi.

**Ngoài phạm vi:**
- Ảnh sample_261: lượt mới dựng cảnh dần (`streamed_scenes`, v11.7), Lọc lại dựng một lần, nên so với ảnh khác. Đây là vấn đề riêng, cần plan riêng nếu chủ muốn sửa.
- Dọn các DB `analysis-fresh-*.db` cũ (hiện mỗi lượt mới giữ khoảng 173 MB, không có cơ chế dọn). Đây là vấn đề có sẵn, plan này chỉ ghi lại.
- Cho Lọc lại giải mã ảnh nguồn (hướng B), thông báo UI (hướng C).
- Sửa V10 về chất lượng chọn ảnh.

## Baseline

`v9/update` @ `7a17be2`, trùng `origin/v9/update` (chủ đã push), ahead 0 / behind 0. Untracked: `1` (timing log cũ của driver v11.8; không đụng).

Code v11.12 = `2a2859a`. DEV build gần nhất: `dist\dev-candidate-2a2859a27f67-27554-8581` (BUILD_PASS). Build mode: **DEV_CANDIDATE**. Tooling (`build.cmd`, `tools/package_windows.py`, `models/installed.py`) không đổi kể từ `bd43134`.

## G1 findings (source @ `7a17be2` + run `[private-id]`, chỉ đọc)

- **G1-1 Chặn hiện tại:** `lean_pair_v10.LeanPairEvidence.background_pair` trả `FRESH_REQUIRED` cho mọi cặp khi `identity.cached_only`. Code có từ `7daf35a` (2026-12-02), theo luật plan v9-r3 "Lọc lại không decode, không suy luận model, không dùng lại bằng chứng cũ".
  - Log Lọc lại run `[private-id]`: 1882 cặp ứng viên, `deep_attempts 0`, `FRESH_REQUIRED 2538`, thả 0 ảnh. Lượt mới: 1303 lần so sâu, thả 19 ảnh.
- **G1-2 V10 không giải mã ảnh nguồn.** Mọi phép đo pixel đi qua `LeanPairEvidence.feature()` → `shoot_background_v3.extract_background(row)`, dùng `row.thumbnail_png` (thumbnail phân tích 450 px) và vùng mặt/người đã lưu. Các phép so nền ORB, vùng bàn, phần bị cắt khung, nội dung ngoài mặt, vùng mặt in (`_roi_same`) đều dùng preview trong đặc trưng này.
  - → Có lại đúng thumbnail là đủ để tính lại y hệt. Lưu kết luận là sai, vì kết luận còn phụ thuộc Gu và bằng chứng mà Lọc lại có thể đổi (contract 01, bất biến 5).
- **G1-3 Thumbnail phân tích hiện không bền:**
  - catalog lưu `thumbnail_png=b""`;
  - checkpoint bỏ thumbnail (`analysis_checkpoints._encode`);
  - bản duy nhất nằm trong cache thumbnail chung `thumbnails\v11.2`, giới hạn 512 MB, xóa file cũ nhất. Hiện tại: 499 MB, gồm 1684 thumbnail 450 px (220 KB/ảnh, 361 MB) và 60 preview 1600 px (2,2 MB/ảnh). Mỗi lần mở preview 1600 px trong gallery có thể xóa khoảng 10 thumbnail phân tích.
  - Khi mở lịch sử, app chỉ tạo thumbnail 256 px cho các ô đang hiển thị, đọc lại từ nguồn. Đây không phải thumbnail V10 đã dùng.
- **G1-4 Xác minh nguồn đã có sẵn trong Lọc lại:** `build_reclassification_contexts` băm lại toàn bộ họ file trong chính lần Lọc lại. `reclassify` gán `identity.validated_ids` = các ảnh khớp vân tay đã lưu. V10 hiện vẫn băm lại lần nữa qua `source_matches_saved`.
- **G1-5 Chi phí lượt mới (trace `[private-id]`):** V10 tổng 170 s; trích đặc trưng 1843 lần, 23,7 s; so ORB 1285 lần, 27,2 s. Đặc trưng nằm trong LRU 64 ảnh, nên một ảnh có thể được trích nhiều lần.

### Mô phỏng G1 (scratchpad `g1_v1113_sim.py`; chạy `CachedReclassifier` thật trên bản sao catalog `[private-id]`)

Script cho V10 đo bằng thumbnail phân tích lấy từ cache chung, và cho SFace đọc cache vector của run (chỉ đọc). Không decode ảnh nguồn, không ghi vào AppData.

| | Lượt mới | Lọc lại hiện nay | Lọc lại theo plan (mô phỏng) |
|---|---|---|---|
| Ảnh V10 thả | 19 | 0 | **19, trùng từng ảnh** |
| Lần so sâu | 1303 | 0 | 1301 |
| Đạt | 414 | 413 (22 ảnh đổi kết luận) | 413 (**1 ảnh đổi: sample_261**, ngoài phạm vi) |
| Thời gian V10 | 170 s | 0,3 s | 63,6 s (ORB 26,6 s; đặc trưng 23,0 s; còn lại chủ yếu băm lại nguồn) |

Thumbnail: 1831 lần đọc trúng, 6 lần trượt; kết quả vẫn không đổi.

## Acceptance (album `[dataset]`, run sạch sau build)

| # | Ca | Mong đợi |
|---|---|---|
| B1 | Lọc lại ngay sau lượt mới | V10 thả cùng tập ảnh như lượt mới (19 = 19, trùng từng ảnh) |
| B2 | Đạt sau Lọc lại so với lượt mới | Chỉ lệch ở ảnh có kết luận trước V10 khác (đã biết: sample_261) |
| B3 | Tập Dự phòng SESSION (v11.12) | Không đổi qua Lọc lại |
| B4 | Thời gian Lọc lại | Tăng ≤ 90 s so với 281 s hiện nay (mô phỏng +64 s, kể cả băm lại nguồn) |
| B5 | DB `analysis-fresh` của lượt mới | Tăng ≤ 160 MB; thời gian lượt mới tăng không đáng kể (chỉ ghi thêm) |

**Hard negatives:**
- N1: Run cũ (không có bảng `v10_preview_v1`) → Lọc lại cho kết quả như hôm nay.
- N2: Ảnh nguồn đổi hoặc không xác minh được trong lần Lọc lại → cặp đó vẫn `FRESH_REQUIRED`.
- N3: Thumbnail lưu bị hỏng hoặc sai SHA-256 → coi như thiếu, không dùng.
- N4: Lọc lại không giải mã ảnh nguồn, không chạy SFace (vẫn chỉ đọc cache).
- N5: Selector 3 (`shoot_selector_v3`) và các chế độ không dùng V10 không đổi.
- N6: Hủy giữa chừng khi Lọc lại vẫn hoạt động; không có ghi dở.

## Proposed decisions (chờ chủ duyệt)

- **PD-01 Lưu gì:** chỉ lưu **thumbnail V10 đã đo** (đúng byte), không lưu kết luận. Khi Lọc lại, V10 tính lại mọi phép đo và kết luận bằng code hiện có.
  - Đây là nới hẹp luật v9-r3 "không dùng bằng chứng cũ": được dùng lại **dữ liệu đầu vào** đã lưu (có SHA-256), vẫn cấm decode nguồn, cấm model, cấm dùng lại kết luận.
  - **Khuyến nghị: DUYỆT.**
- **PD-02 Lưu ở đâu:** DB checkpoint của chính run, bảng `v10_preview_v1(source_key TEXT PRIMARY KEY, png BLOB, png_sha256 TEXT, bytes INTEGER, written INTEGER)`.
  - Lượt mới: `analysis-fresh-<token>.db`. Lượt thường: `analysis-checkpoints.db`. Lọc lại đã mở đúng file này (chỉ đọc) để lấy vector SFace.
  - `source_key` = SHA-256 của `family_digest(row)` (mọi file trong họ RAW+JPG). Thumbnail là sản phẩm xác định của nguồn đã băm, nên khóa theo nguồn là đủ.
  - **Khuyến nghị: DUYỆT.**
- **PD-03 Lưu ảnh nào:** chỉ ảnh mà V10 thật sự trích đặc trưng trong lượt đó (≤ số ảnh đủ điều kiện, 669 ở album này). Ước tính ≤ 150 MB cho 1689 ảnh. Ghi một lần ở cuối bước V10, trong một transaction. Lỗi ghi không làm hỏng lượt chạy (chỉ ghi log). **Khuyến nghị: DUYỆT.**
- **PD-04 Giới hạn dung lượng:** tối đa **256 MB** mỗi DB; vượt thì xóa bản ghi cũ nhất. Ảnh bị xóa → Lọc lại `FRESH_REQUIRED` cho cặp đó (an toàn, không thả). Album rất lớn có thể chỉ tái hiện được một phần.
  - Lựa chọn khác: không giới hạn (DB lớn theo album), hoặc 512 MB.
  - **Khuyến nghị: DUYỆT 256 MB.**
- **PD-05 Tin nguồn khi Lọc lại:** V10 dùng `identity.validated_ids` (vừa băm lại trong chính lần Lọc lại), không băm lần hai. Ảnh không có trong tập này → không dùng lại thumbnail. **Khuyến nghị: DUYỆT.**
- **PD-06 Run cũ (v11.12 trở về trước):** giữ nguyên như hôm nay, **không** lấy tạm từ cache thumbnail chung. Muốn có tác dụng thì chạy lại lượt mới.
  - Lựa chọn khác: lấy tạm từ cache chung, khóa theo nguồn đã băm + phiên bản pipeline. Mô phỏng G1 cho kết quả đúng, nhưng có tác dụng hay không tùy cache còn hay đã bị xóa.
  - **Khuyến nghị: DUYỆT giữ nguyên.**
- **PD-07 Log:** mốc `V10_PREVIEW_STORE` với `mode` (`write`/`replay`), `stored`, `bytes`, `hits`, `misses`, `evicted`, `elapsed_ms`. Không tên file. Bộ đếm `FRESH_REQUIRED` hiện có trong `DELIVERY_SELECTION_SUMMARY` cho biết còn bao nhiêu cặp không tái hiện được. **Khuyến nghị: DUYỆT.**
- **PD-08 Không UI:** không thêm chữ hay cài đặt. Lọc lại chỉ khác ở chỗ V10 có tác dụng. **Khuyến nghị: DUYỆT.**

## Exceptions (cần chủ duyệt riêng; không tự gia hạn từ v11.12)

- **EX-01 (D004/D005):** AI chạy lại **fresh** 1689 ảnh `[dataset]` qua `MainWindow` offscreen, theo mẫu `run1689-v1112/driver.py`, thư mục `mcp-workspace\run1689-v1113`. Sau đó chạy **Lọc lại** trên chính run đó bằng `refilter_saved_run()` (mẫu `run1689-v1112/refilter.py`) để kiểm B1–B5.
- **EX-02 (D006):** trước EX-01, move các DB hiện tại (chứa run v11.12 `[private-id]`) sang `mcp-workspace\backup-20261208-v1113`, theo mẫu `backup1112_tmp.py`.
- Mô phỏng G1 là đọc ngoài app, không ghi gì vào AppData.

## Gates

- **G0 Preflight** — DONE khi lập plan (PROGRESS).
- **G1 Impact** — DONE: `01-SOURCE-IMPACT-MAP.md` + G1 findings.
- **G2 Implement** — Task 1–2, sau khi chủ duyệt.
- **G3 Lean verify** — `QA-MANIFEST.md`.
- **G4 Build** — DEV_CANDIDATE theo 03.
- **G5 Run + owner:**
  - Nếu EX được duyệt: EX-02 → EX-01 → báo cáo `run1689-v1113/REPORT-1689-V1113.md` (B1–B5, N1–N6).
  - Nếu không: chủ tự chạy, AI đọc log.
  - Chủ làm checklist GUI.
- **G6 Delivery** — commit local; không push, không handoff trừ khi chủ yêu cầu.

## Review Focus (dễ hỏng nhất)

1. Run cũ hoặc DB không có bảng → Lọc lại y như hôm nay → `test_cached_without_store_stays_fresh_required`.
2. Ảnh nguồn đổi sau lượt chạy → không dùng thumbnail đã lưu → `test_unvalidated_source_not_replayed`.
3. Lọc lại lỡ đọc thumbnail gallery 256 px còn trong `row.thumbnail_png` thay cho thumbnail đã lưu → kết quả sai lệch → `test_replay_ignores_row_thumbnail`.
4. Lọc lại lỡ giải mã nguồn hoặc gọi SFace mới → `test_cached_refilter_never_decodes_source`.
5. Ghi thumbnail lỗi (DB khóa, đầy) làm hỏng lượt phân tích → `test_store_write_failure_does_not_fail_selection`.

---

### Task 1: Kho thumbnail V10 (`storage/v10_preview_store.py`, mới)

**Files:** Create `src/otis_culling/storage/v10_preview_store.py`. Test mới `tests/test_v10_preview_store.py` (non-Qt, SQLite `:memory:` và file tạm).

**Interfaces — Produces:**
- `TABLE = "v10_preview_v1"`, `MAX_BYTES = 256 * 1024 * 1024`, `MAX_PNG_BYTES = 4_000_000`.
- `preview_key(row) -> str | None`: SHA-256 hex của `json.dumps(family_digest(row))`; `None` nếu `family_digest` là `None`.
- `class V10PreviewStore(connection, *, create: bool, max_bytes: int = MAX_BYTES)`:
  - `create=False` không tạo bảng (kết nối chỉ đọc khi Lọc lại);
  - `get(key) -> bytes | None`: chỉ trả byte khi SHA-256 và độ dài khớp, ≤ `MAX_PNG_BYTES`; lỗi SQLite hoặc thiếu bảng → `None`;
  - `put_many(entries: dict[str, bytes]) -> dict` với `stored`, `bytes`, `evicted`: một transaction `atomic_write`, `INSERT OR REPLACE`, rồi cắt theo `max_bytes`, xóa `written` cũ nhất trước.

- [ ] **Step 1: Viết test lỗi trước:**
  - `test_put_get_roundtrip_verifies_sha`
  - `test_readonly_missing_table_returns_none` (N1)
  - `test_corrupt_row_is_missing` (N3)
  - `test_cap_evicts_oldest` (PD-04, `max_bytes` nhỏ: ghi 3 ảnh vượt giới hạn → ảnh ghi sớm nhất bị xóa, `evicted` = 1)
  - `test_key_requires_full_family_digest` (RAW+JPG khác companion → khác khóa; thiếu SHA → `None`)
- [ ] **Step 2:** `pytest tests/test_v10_preview_store.py -q` → FAIL đúng lý do (module chưa có).
- [ ] **Step 3:** Cài đặt. Theo mẫu `storage/identity_cache.py` (`atomic_write`, `CREATE TABLE IF NOT EXISTS` chỉ khi `create`).
- [ ] **Step 4:** PASS.

### Task 2: Nối V10 (ghi khi phân tích, phát lại khi Lọc lại)

**Files:**
- Modify `culling/shoot_background_v3.py::extract_background(row, png=None)`: có `png` thì đọc ảnh từ byte này (qua `_thumbnail` với một đối tượng chỉ có `thumbnail_png`), không đọc `row.thumbnail_png`. Gọi không có `png` → y hệt hiện nay.
- Modify `culling/lean_pair_v10.py::LeanPairEvidence`:
  - `__init__`: `self.previews = V10PreviewStore(identity.connection, create=not cached_only)` khi identity có `connection`, ngược lại `None`; `self.pending = {}`, `self.preview_stats = Counter()`.
  - `feature(row)`: lượt mới thì như cũ, trích được đặc trưng thì thêm `pending[preview_key(row)] = row.thumbnail_png`. Lọc lại thì chỉ dùng `previews.get(key)` → `extract_background(row, png=...)`; không bao giờ dùng `row.thumbnail_png`.
  - `background_pair`: khi `cached_only`, chỉ đi tiếp nếu cả hai ảnh nằm trong `identity.validated_ids` **và** có thumbnail lưu; nếu không thì `FRESH_REQUIRED` như cũ.
  - `source(row, refresh=...)`: khi `cached_only` thì `valid_source(row) and asset_id in validated_ids` (PD-05), không gọi `source_matches_saved`, kể cả lần kiểm lại `refresh=True` trước khi publish.
  - `flush_previews() -> dict`: lượt mới thì `put_many(pending)`, bắt `sqlite3.Error` (ghi log, không ném lỗi). Trả thống kê cho PD-07.
- Modify `culling/lean_selector_v10.py::apply_shoot_selector_v10`: gọi `evidence.flush_previews()` sau vòng publish, ngay trước `timing.mark("DELIVERY_SELECTION_SUMMARY", ...)`; hủy trước đó thì không ghi. Thêm `timing.mark("V10_PREVIEW_STORE", ...)`.
- Test mới `tests/unit/test_v10_refilter_previews.py` (fixture `rows4`, `V10Identity`, `settings4` từ `tests/unit/test_v10_lean_culling.py`).

**Interfaces — Consumes:** Task 1 `V10PreviewStore`, `preview_key`. `identity.connection`, `identity.cached_only`, `identity.validated_ids` (có sẵn từ `IdentityRun` / `reclassify`).

- [ ] **Step 1: Viết test lỗi trước:**
  - `test_fresh_run_persists_used_previews`: lượt mới với identity có `connection` → bảng có đúng các ảnh đã trích, byte = `row.thumbnail_png`.
  - `test_cached_refilter_replays_same_proofs`: cùng hàng, identity `cached_only` + `validated_ids` + cùng DB → `background_pair`, `subject_pair`, `editorial_pair` giống lượt mới (state, reason, route).
  - `test_cached_without_store_stays_fresh_required` (N1)
  - `test_unvalidated_source_not_replayed` (N2)
  - `test_replay_ignores_row_thumbnail`: khi Lọc lại, gán `row.thumbnail_png` = ảnh khác → kết quả vẫn bằng lượt mới.
  - `test_cached_refilter_never_decodes_source` (N4): vá `source_matches_saved`, `load_rgb`, `identity.collect` mới để ném lỗi nếu bị gọi ngoài cache.
  - `test_store_write_failure_does_not_fail_selection`: kết nối đóng / chỉ đọc khi ghi → `apply_shoot_selector_v10` vẫn xong, log có `V10_PREVIEW_STORE`.
  - `test_selector_v10_same_drops_fresh_vs_refilter`: `apply_shoot_selector_v10` trên fixture, lượt mới rồi phát lại → cùng tập ảnh thả.
- [ ] **Step 2:** FAIL đúng lý do.
- [ ] **Step 3:** Cài đặt theo các điểm ở **Files**. Không đổi ngân sách, thứ tự hay ngưỡng.
- [ ] **Step 4:** PASS, cộng fence:
  - `tests/unit/test_v10_lean_culling.py`
  - `tests/unit/test_v11_3_quality.py`
  - `tests/test_v9_phase2_contracts.py`
  - `tests/test_keep_session_logic.py`

### Task 3: Verify, commit, build, run, giao chủ

- [ ] G3 theo `QA-MANIFEST.md`: `py_compile`, `git diff --check` + kiểm LF, test Task 1–2 + fence. Self-review theo Review Focus.
- [ ] Commit `feat(v11.13): refilter replays V10 from saved previews`.
- [ ] G4 `build.cmd` (nền); kiểm build-report, không có `models/`.
- [ ] G5 theo EX nếu được duyệt. Báo cáo B1–B5, N1–N6, `V10_PREVIEW_STORE`, kích thước DB và thời gian Lọc lại.
- [ ] Cập nhật PROGRESS, QA-MANIFEST; commit docs. Không push.
