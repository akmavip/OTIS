# OTIS V11.4 — Xem lớn và zoom nét theo ảnh gốc (full-res on zoom)

> **For agentic workers:** Thực thi bằng superpowers:executing-plans, MỘT agent chính duy nhất (D011). Không dùng subagent-driven-development — contract của repo nghiêm hơn Superpowers ở điểm này, áp dụng rule nghiêm hơn theo AGENTS.md §4 và ghi nhận xung đột tại đây.

[Shared Execution Contract v1.1](../../../engineering-contract/00-START-HERE.md) · [An toàn nguồn](../../../engineering-contract/01-SOURCE-SAFETY.md) · [QA và log](../../../engineering-contract/02-LEAN-QA-LOGS.md) · [Build](../../../engineering-contract/03-BUILD-HANDOFF.md) · [Template](../../../engineering-contract/04-PLAN-TEMPLATE.md) · [Decision Registry](../../../engineering-contract/06-DECISION-REGISTRY.md) · [Review Gates](../../../engineering-contract/07-REVIEW-GATES.md).
PLAN_CONTRACT_ACK=v1.1. Áp dụng D001–D007, D009–D016; D008 áp dụng dạng phủ định: KHÔNG HANDOFF_PORTABLE. Một agent, một checkpoint ([PROGRESS.md](PROGRESS.md)).

**Trạng thái** Plan chờ owner duyệt các quyết định PD-01…PD-10 ở cuối file. Chưa sửa source.
**Mục tiêu** Hết mờ khi xem lớn/zoom: (1) màn Xem lớn không còn phóng thumbnail ≤450px lên toàn màn; (2) màn Chi tiết khi zoom thật (100% hoặc vượt fit) decode ảnh gốc full-res thay vì phóng bản preview ≤1600px; (3) RAW hết bị fallback về thumbnail 450px ở màn Chi tiết.
**Owner scope** Đúng yêu cầu owner 2026-12-06: lập plan theo contract + Superpowers, load gốc khi zoom. Ngoài phạm vi: thay đổi thuật toán lọc/ngưỡng/Gu (D007), nới trần fit-preview 1600px, T2 cho pane so sánh, tile/region decode, benchmark do AI chạy.
**Baseline Git** Nhánh `v9/update` tại `524b263` (feat(v11.3): improve wedding coverage, motion and direct selection), ahead 1 so với `origin/v9/update` (chưa push — không push trong plan này, D015). Working tree có 1 thay đổi không thuộc plan: `M docs/superpowers/plans/2026-12-03-otis-v11-3-quality-coverage-blur-dedup/PROGRESS.md` — READ_ONLY, không stage, không đụng.
**Build mode** `DEV_CANDIDATE` (owner đã yêu cầu): build bằng `build.cmd` ra thư mục mới `dist/dev-candidate-<commit12>-<suffix>`, dùng chung `models/` của checkout, không ghi đè EXE gốc, không sidecar models (D002, D003). Chỉ build ở G4 sau khi code xong.
**GUI/real-run** Owner tự nghiệm thu GUI 100% và chạy app kiểm tra chức năng/hiệu năng (D004, D005). AI chỉ đọc logs của đúng run owner chạy để phân tích.
**QA** [QA-MANIFEST.md](QA-MANIFEST.md) là nguồn duy nhất cho selectors. Chỉ non-Qt cho logic mới; không Qt test, không full suite, không chạy album (D011).
**Căn cứ** [Source Impact Map](01-SOURCE-IMPACT-MAP.md). Mọi symbol trong map đã đối chiếu source tại baseline `524b263`.

## Nguyên nhân đã xác minh (baseline 524b263)

- `desktop/large_review.py:320` hiển thị thẳng `record.thumbnail_png`; giá trị này chỉ 256px (JPG quét thư mục, `app.py:193`), 400px (RAW), 256px (mở lịch sử, `get_verified` mặc định) hoặc tối đa 450px sau phân tích (`engine.py` `_make_thumbnail(max_side=450)`).
- `desktop/detail_dialog.py`: giữ một `_preview_pixmap` duy nhất từ frame ≤1600px; `zoom_in`/`_scale_pane` chỉ scale pixmap đó (SmoothTransformation) — "100%" hiện tại là 100% của bản 1600, không phải của gốc. Docstring dòng 110: "all images are locally decoded <=1600px".
- RAW ở Chi tiết: `_load_upright` (dòng 470–471) và `_VerifiedDetailWorker.decode` (dòng 44–53) đều fallback về `record.thumbnail_png`.
- Đường decode gốc đã có sẵn và chưa được dùng cho hiển thị: `analysis.load_rgb(path, max_side=0)` (không resize; RAW ưu tiên JPEG nhúng qua rawpy `extract_thumb`, thiếu thì postprocess) và `analysis.load_raw_sensor_rgb()` (tự cap 80MP).

## Thiết kế 3 tầng (PD-01)

- **T0 Thumbnail ≤450px** — grid, giữ nguyên tuyệt đối.
- **T1 Fit preview ≤1600px** — hiện ngay khi mở Chi tiết/Xem lớn, qua ThumbnailService và disk cache hiện hành (không nới trần 1600 ở cache — PD-09).
- **T2 Full-res** — chỉ decode khi zoom thật ở Chi tiết; giữ ở RAM, không ghi disk cache, không encode PNG; tối đa 1 frame/pane; hủy theo generation khi chuyển ảnh/đóng dialog.

## G0 · Preflight
- [x] Đọc AGENTS.md, contract 00/01/02/03/04/06/07, Superpowers `writing-plans`.
- [x] Kiểm Git: branch/HEAD/upstream/status như Baseline ở trên; ghi nhận thay đổi lạ của v11.3 PROGRESS (READ_ONLY).
- [x] Đối chiếu source các symbol trong Impact Map tại baseline.
- [ ] Owner duyệt PD-01…PD-10 → mở G2. Chưa duyệt = PREFLIGHT chờ, không sửa code.

## G1 · Impact
- [x] [01-SOURCE-IMPACT-MAP.md](01-SOURCE-IMPACT-MAP.md): file/symbol/caller, EDIT/READ_ONLY/CONDITIONAL, bất biến bảo vệ, rollback.
- [x] Hàng regression theo 07: Source/RAW+JPG/stale = EDIT có guard fingerprint; Model/worker lifecycle = EDIT (worker mới phải vào drain đóng dialog); Gallery/reasons = EDIT hiển thị thuần túy; Cache/history, Manual/ledger, Quality/grouping, Gu/settings, COPY = READ_ONLY/NOT_APPLICABLE kèm lý do trong map.
- [ ] Acceptance facts + hard negatives: chốt tại QA-MANIFEST (mục Nghiệm thu).

## G2 · Tasks (serial, một agent; mỗi task kết thúc bằng checkpoint ở PROGRESS.md)

### Task 1: `media/full_preview.py` — logic thuần + worker decode gốc
**Files:** Create `src/otis_culling/media/full_preview.py`; Test `tests/test_full_preview_logic.py` (non-Qt).
**Interfaces (task sau dùng đúng tên này):**
- `required_side(original: tuple[int,int], viewport: tuple[int,int], zoom: float, fit: bool) -> int` — cạnh dài cần decode; thuần, không Qt.
- `true_zoom_percent(rendered_w: int, original_w: int) -> int | None` — None khi không biết kích thước gốc.
- `needs_full_frame(frame_w: int, original_w: int, zoom: float, fit: bool) -> bool`.
- `decode_full_frame(asset, cancel) -> QImage` — JPG: decode gốc không draft-scale; RAW: `load_rgb(path, max_side=0)`, nếu cạnh dài JPEG nhúng < cạnh dài gốc trong header thì `load_raw_sensor_rgb()` (PD-06); cap 80MP, vượt cap thì hạ về cap (PD-04); xác minh fingerprint trước/sau decode theo mẫu `ThumbnailService.get`; phát `timing.mark("FULL_PREVIEW_DECODE", elapsed_ms, pixels, tier="T2", format=...)` không chứa đường dẫn (PD-08).
- `FullPreviewWorker(QThread)` theo mẫu `_VerifiedDetailWorker`: giữ kết quả QImage trên attribute của worker, main thread chỉ đọc sau `finished`; có `is_cancelled()`.
- [ ] Viết test non-Qt cho 3 hàm thuần + chọn nguồn RAW/JPG trên fixture JPEG nhỏ tự sinh (PIL, thư mục tạm).
- [ ] Chạy selector Task 1 trong QA-MANIFEST — đạt mới sang Task 2.

### Task 2: `detail_dialog.py` — nối T2 vào zoom và vòng đời dialog
**Files:** Modify `src/otis_culling/desktop/detail_dialog.py` (các vùng: `_VerifiedDetailWorker.decode` 44–53, `_load_upright` 470–476, `_render`/`_start_verified_frame`/`_verified_frame_ready`, `_show_decoded_frame`, `_scale_pane` 800–820, `zoom_in`/`zoom_out`/`show_preview_at_100_percent` 955–972, `has_pending_workers`, `_begin_close`).
- [ ] Trigger T2: bấm "100%", hoặc zoom settle 250ms (QTimer single-shot theo mẫu `_fit_resize`) với `needs_full_frame(...) == True`. Chuyển ảnh/đóng → `requestInterruption` + tăng `_frame_generation`; kết quả stale bị bỏ.
- [ ] Khi T2 về: thay `_raw_frame` bằng frame gốc rồi gọi lại `_show_decoded_frame(rec, frame)` để overlay mặt/mắt chiếu lại theo kích thước mới; giữ nguyên pan/zoom hiện tại.
- [ ] RAW: bỏ fallback thumbnail ở `_load_upright`/`_VerifiedDetailWorker` cho đường T1 — RAW dùng `ThumbnailService.get(size=1600)` như JPG (service đã decode RAW qua `load_rgb(max_side=size)`); thumbnail chỉ còn là fallback khi decode lỗi.
- [ ] Nhãn zoom: % thật theo `asset.width` khi `source_dimensions_known`, fallback % theo frame như hiện nay (PD-07). Thêm trạng thái một dòng: "Đang tải ảnh gốc…" / "Ảnh gốc WxH" / "Không tải được ảnh gốc — đang hiện bản 1600".
- [ ] `FullPreviewWorker` bắt buộc nằm trong `has_pending_workers()` và `_begin_close()` (bất biến vòng đời, xem map).
- [ ] Chạy selector Task 2 trong QA-MANIFEST (AST/diff + test logic thuần; phần GUI để owner).

### Task 3: `large_review.py` — Xem lớn dùng T1
**Files:** Modify `src/otis_culling/desktop/large_review.py` (`PreviewLabel`, `_show_record` 315–321); CONDITIONAL Modify `src/otis_culling/desktop/live_photo_preview.py:42` — thêm tham số `size: int = 512` cho `LivePhotoPreviewWorker`, mặc định giữ nguyên hành vi caller hiện tại (PD-03).
- [ ] Vào LARGE hoặc chuyển ảnh: hiện T0 ngay; worker nền `get_verified(size=1600)`; kết quả về đúng asset+generation mới thay pixmap; stale bị bỏ; lỗi → giữ T0 + placeholder hiện hành.
- [ ] Chạy selector Task 3 trong QA-MANIFEST.

## G3 · Lean verification
- [ ] AST + `git diff --check` cho file đã sửa; đúng các selector non-Qt trong QA-MANIFEST; một self-review cuối theo 07. Không Qt test, không full suite (D011). Trạng thái tách theo 02: CODE / TARGETED_CHECKS / BUILD / GUI_OWNER / REAL_RUN / PERFORMANCE.

## G4 · Build DEV_CANDIDATE
- [ ] Điều kiện: source commit sạch cho phần code (không tính thay đổi lạ của v11.3 PROGRESS — không stage file đó). Chạy `build.cmd --check` rồi `build.cmd`; xác minh: thư mục candidate mới, không `models/` cạnh EXE, resolver trỏ `repo/models`, EXE hash + build-report ghi vào PROGRESS.md. Sai layout = BUILD_BLOCKED_CONTRACT.

## G5 · Owner nghiệm thu + AI đọc logs
- [ ] Owner chạy candidate theo checklist trong QA-MANIFEST (JPG zoom 100%, ARW zoom 100%, Xem lớn, chuyển ảnh nhanh khi đang tải, đóng dialog khi đang tải), bật `OTIS_CULLING_TIMING_LOG` cho lượt đo hiệu năng.
- [ ] AI đọc đúng logs của lượt đó: `FULL_PREVIEW_DECODE` (ms, pixels, tier, format) + `THUMBNAIL_DECODE` hiện hữu; báo cáo số đo thật, không tự kết luận PASS hiệu năng/nét thay owner (D005).

## G6 · Handoff
- [ ] KHÔNG thực hiện (D008; owner chưa yêu cầu). Không tạo thư mục handoff, không copy models.

## Quyết định kỹ thuật đề xuất — chờ owner duyệt

| ID | Đề xuất | Lý do / đánh đổi |
| --- | --- | --- |
| PD-01 | Mô hình 3 tầng T0/T1/T2 như trên; T2 chỉ kích hoạt khi zoom thật | Giữ tốc độ mở ảnh; chỉ trả chi phí decode gốc khi cần soi nét |
| PD-02 | T2 giữ QImage ở RAM qua attribute của worker (mẫu `_VerifiedDetailWorker`), không PNG bytes, không disk cache | PNG full-res encode chậm và phình cache 512MB; QImage bất biến sau finished là an toàn theo mẫu hiện hành |
| PD-03 | `LivePhotoPreviewWorker` thêm `size=512` mặc định, LargeReview gọi size=1600 | Tái dùng worker đã có thay vì thêm worker mới; caller cũ không đổi hành vi |
| PD-04 | Cap T2 = 80MP (khớp `load_raw_sensor_rgb`); vượt cap hạ xuống cap và ghi trạng thái | RAM tối đa ~320MB/frame ở 80MP RGBA; ảnh 100MP+ hiếm và vẫn nét hơn 1600 rất nhiều |
| PD-05 | Nhãn phiên bản feature: v11.4; thư mục plan `2026-12-06-otis-v11-4-fullres-zoom-preview` | HEAD hiện tại là v11.3 (524b263); đây là feature hiển thị mới |
| PD-06 | RAW T2: JPEG nhúng trước; sensor postprocess chỉ khi JPEG nhúng nhỏ hơn kích thước gốc | Nhúng = đúng màu nhà sản xuất và nhanh; postprocess chậm hơn và màu có thể lệch nhẹ — chỉ dùng khi bắt buộc |
| PD-07 | Nhãn % zoom tính theo kích thước gốc khi biết; không biết thì theo frame | Sửa % "ảo" hiện nay; không bịa số khi `source_dimensions_known=False` |
| PD-08 | Thêm timing marks `FULL_PREVIEW_DECODE` (ms, pixels, tier, format; không đường dẫn) qua `diagnostics/timing` hiện hữu | Owner chạy thật, AI đọc logs theo 02; không thêm framework log mới |
| PD-09 | Giữ nguyên trần T1/cache = 1600px trong plan này | Nới trần cache là thay đổi storage riêng (D006/D007), không cần cho mục tiêu zoom |
| PD-10 | Pane so sánh (peer) giữ T1 1600px; T2 chỉ cho pane chính | Trần RAM: tối đa 1 full frame tại một thời điểm thay vì 2 (~150–300MB) |
