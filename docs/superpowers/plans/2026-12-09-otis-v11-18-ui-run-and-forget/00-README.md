# OTIS v11.18 — Dọn UI và màn hình tiến độ "chạy rồi để đó" Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (một agent chính, D011). Bước dùng checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 04, 06, 07 (đọc lại 2026-12-09). `PLAN_CONTRACT_ACK=v1.1`.
**D IDs áp dụng:** D001–D006, D009–D016. **D007:** chỉ đổi mặc định hiển thị "Biến thể khác" (bộ lọc gallery, không phải quyết định lọc); không đổi ngưỡng, policy, nhóm, Gu, chế độ. **D012:** giữ nguyên toàn bộ quyết định, giao dịch, undo/redo. D008 không áp dụng (không HANDOFF).
**Trạng thái:** APPROVED 2026-12-09 ("Duyệt, làm luôn"). Chủ yêu cầu "Viết plan v11.18" sau bản rà 9 ý UI cùng ngày.
**Baseline:** `v9/update`, HEAD `f7fa606` (v11.17 owner GUI acceptance), đồng bộ `origin/v9/update` (0/0), cây sạch.
**Build mode:** `DEV_CANDIDATE` (`build.cmd`, models chung, `dist/` mới, không đè EXE gốc).
**GUI / real-run:** chủ nghiệm thu 100% GUI; AI đọc log của lượt chạy thật (02-LEAN-QA-LOGS).
**Known blockers:** Không. Ý 7 (dừng rồi không phân tích lại được) chưa có log tái hiện; xem T5.

**Goal:** Màn hình gọn cho quy trình của chủ: chọn thư mục → Phân tích → để đó → chuông báo xong (có tổng thời gian) → vào duyệt và xuất ảnh. Bỏ các nút/mục trùng hoặc không dùng.

**Architecture:** Chỉ sửa tầng desktop/UI và bản ghi thông báo. Engine, pipeline phân tích, policy, Gu, cache, catalog, giao dịch chuyển ảnh **không đổi**. Widget `LiveLanePanel` vẫn là "trang tiến độ" (shell dùng `live_lanes.isHidden()` để chuyển trang), nhưng ở workflow v3 chạy chế độ **tóm tắt**: không ảnh xem trước, không làn ảnh, không mở chi tiết. API `start/push/load_results/update_progress/set_speed/flush` giữ nguyên chữ ký để `app.py` không phải đổi luồng.

**Căn cứ:** Bản rà 2026-12-09 (phiên này): đường dẫn code, dữ liệu AppData đọc chỉ-đọc (`studio_*`: 0 buổi đặt tên, cổng học tắt), commit `98f001d` (v11.2 tắt "Biến thể khác").

## Owner scope

| # | Yêu cầu của chủ | Task |
|---|---|---|
| 1 | Double-click cây thư mục thì nhận thư mục (ô đường dẫn nhảy theo); bỏ nút "Chọn thư mục" | T1 |
| 2 | Không xem chi tiết ảnh trong lúc đang lọc | T3 |
| 3 | "Biến thể khác" trong "Thêm bộ lọc" mặc định bật lại | T2 |
| 4a | Bỏ mục "Thư mục JPG / RAW…" trong Cài đặt lọc | T2 |
| 4b | Bỏ "Ý nghĩa các nhãn" khỏi menu | T2 |
| 6 | Thanh phóng ảnh ở chế độ lưới có nấc, không lag khi kéo | T2 |
| 7 | Bấm Dừng xong phải phân tích lại được ngay | T5 |
| 8 | Bỏ "Duyệt ngay" | T3 |
| 9 | Màn hình tiến độ tối giản + đồng hồ đếm giờ + chuông báo xong kèm tổng thời gian | T3, T4 |
| + | Gọn menu Cài đặt lọc (bỏ mục trùng), ẩn nút duyệt/xuất trong lúc chạy | T2, T3 |

**Ngoài phạm vi (plan sau):** ý 4c Gu của studio (ẩn hay học theo từng Gu), ý 4d căn lại Tự động/Thận trọng theo Ít duyệt, đồng bộ nhánh chất lượng RAW giữa 3 chế độ nguồn (ý 5). Đây là thay đổi ngữ nghĩa quyết định, D007, cần plan riêng và lượt chạy thật. Cũng ngoài phạm vi: engine, model, ngưỡng, cache phân tích, chuyển ảnh, lịch sử, cửa sổ chi tiết ảnh (sau khi chạy xong vẫn mở bình thường).

## Quyết định kỹ thuật AI đề xuất (ghi để chủ tra)

| ID | Quyết định | Căn cứ / nếu sai |
|---|---|---|
| PD-01 | Double-click một thư mục trên cây (và trên danh sách kết quả "Lọc thư mục") gọi `confirm_selection` / `select`, giống Enter. Cây vẫn mở/đóng nhánh khi double-click như mặc định Qt. Xoá nút "Chọn thư mục" (`SourceFolders.choose`); Enter vẫn dùng được. | `SourceTree` chỉ phát `sourceSelected` khi Enter/nút. Nếu sai: double-click để đi sâu cũng chọn luôn thư mục cha. Vô hại vì chọn nguồn không chạy phân tích, chỉ đổi đường dẫn. |
| PD-02 | `DEFAULT_KEEP_EXCLUSIONS = frozenset()`: "Biến thể khác" hiện mặc định trong Đạt. Chỉ là mask hiển thị; `record_outcome`, số đếm lưu, chuyển ảnh **không đổi**. `reset_keep_exclusions(current, preserve_variant=True)` phải giữ lựa chọn tay của chủ về biến thể: trả `{"tag/VARIANT"} ∩ current` (hằng riêng `VARIANT_KEY`), không phải `DEFAULT ∩ current` (sẽ luôn rỗng). Test `tests/unit/test_v9_ui_export_hotfix.py::test_unified_filter_choices_and_mask` dòng 323/337 đang kỳ vọng mặc định ẩn → đổi kỳ vọng (CONDITIONAL). | Chủ yêu cầu bật lại (v11.2 `98f001d` tắt). Lưu ý: nút "Chuyển ảnh đạt · N" đếm theo mask (`eligible_keep_ids`), nên N sẽ tăng lên bằng số ảnh biến thể. Đây là hành vi trước v11.2. |
| PD-03 | Menu Cài đặt lọc: xoá "Phân tích lại" (cùng slot với nút "Lọc lại", trùng), "Thư mục JPG / RAW…" (trùng ô đường dẫn + nút RAW…), "Ý nghĩa các nhãn…" (ý nghĩa vẫn có ở tooltip bộ lọc). Giữ hàm `choose_sources`, `open_glossary` (có nơi khác gọi: `scene_review`, `issue_presentation`). Thêm separator chia 3 cụm: Gu/chế độ · Phân tích mới/Mở thư mục · Lỗi/Khôi phục. | Giảm từ ~13 mục. Nếu sai: chủ muốn giữ lại mục nào thì chỉ cần thêm lại một dòng. |
| PD-04 | Thanh phóng: 6 nấc đều `130, 188, 246, 304, 362, 420` (bước 58), `setTracking(False)` (chỉ dựng lại lưới khi thả chuột / bấm phím), hiện vạch nấc. Giá trị lưu `gallery/width-GRID` và giá trị mặc định 194 được làm tròn về nấc gần nhất khi khôi phục (194 → 188). Hàm thuần `snap_thumbnail_width(width)` để test non-Qt. | Hiện `valueChanged` → `set_thumbnail_size` mỗi pixel → `doItemsLayout` liên tục. Nếu sai: ô ảnh mặc định nhỏ hơn 6 px. |
| PD-05 | Trang tiến độ v3 = **chế độ tóm tắt** của `LiveLanePanel(summary_only=True)`: một thẻ giữa trang gồm tên thư mục · Gu/chế độ · nguồn; dòng `62% · x / N ảnh` (thanh tiến độ mảnh và nút Tạm dừng/Tiếp tục/Dừng ở `progress_panel` phía trên giữ nguyên); 3 bước Quét / Chấm ảnh / Dựng kết quả; dòng `⏱ Đã chạy mm:ss · Còn khoảng … · tốc độ`; ghi chú "Có thể để đó, xong sẽ báo ở chuông". Ẩn: ảnh xem trước, tên tệp đang chấm, "Ảnh gần đây", nút làn, dải Mờ/Nhắm mắt/Gần giống, "Xem thêm ảnh nhóm". Không nối `thumbnailRequested` / `openRequested` / `laneSelected` ở v3; `push()` chỉ cập nhật số đếm nội bộ, không giữ ảnh. Workflow v2 giữ nguyên giao diện cũ. | Ý 2, 9. Bỏ luôn `LivePhotoPreviewWorker` 512 px chạy song song lúc phân tích. Nếu sai: chủ muốn xem số Đạt/Lỗi tạm thời thì thêm một dòng đếm, không cần ảnh. |
| PD-06 | Bỏ nút "Duyệt ngay" (`review_now_button`) khỏi thanh tiến độ. Giữ `_review_now` / `first_ready_review` (không xoá logic, D010) nhưng không còn nút gọi. | Ý 8. |
| PD-07 | Đồng hồ: `app._run_clock_started` (monotonic) đặt khi worker phân tích/lọc lại bắt đầu; `QTimer` 1 s cập nhật nhãn khi trang tiến độ hiện; dừng đồng hồ khi COMPLETE / STOPPED / FAILED. Tính **thời gian thực từ lúc bấm đến lúc lưu xong, gồm cả lúc tạm dừng**. Định dạng `format_elapsed(s)`: `<1 giờ` → `mm:ss`, còn lại `h:mm:ss`; trong chuông: "19 phút 12 giây". | Chủ hỏi "chạy tổng bao nhiêu phút". Nếu sai: lượt có tạm dừng sẽ cộng cả thời gian dừng; ghi rõ trong tooltip. |
| PD-08 | Chuông: `result_json` thêm hai khoá **tuỳ chọn** `elapsed_s` (int ≥ 0) và `folder` (tên thư mục, không phải đường dẫn đầy đủ). `_validated` chấp nhận thiếu (bản ghi cũ hiển thị như cũ). `notification_text` (analysis/refilter COMMITTED): "Đã lọc xong <folder> trong 19 phút 12 giây." `snapshot_lines` giữ 2 dòng Gu + Tổng/Đạt/Duyệt/Lỗi. Toast khi xong giữ nguyên, thêm `QApplication.alert(window)` (nháy taskbar khi app bị thu nhỏ). | Lược đồ bảng không đổi (JSON thêm khoá, chỉ thêm). Không ghi đường dẫn riêng tư vào thông báo mới ngoài cái đã có. |
| PD-09 | Bấm Dừng: ghi một thông báo `kind="analysis", status="CANCELLED"`, `diagnostic` = "Đã dừng sau 12 phút 3 giây · 1.240/2.000 ảnh" (chuỗi hiển thị, không có đường dẫn). `notification_text` cho CANCELLED: "Đã dừng phân tích." + dòng diagnostic. | Ý 9 "xong thì báo ở chuông". Nếu sai: thêm một thông báo mỗi lần dừng; chủ có thể xoá trong chuông. |
| PD-10 | Trong lúc trang tiến độ hiện, ẩn các nút đầu trang: Nhóm cần ghép, Nhóm trùng, Lọc lại, Chuyển ảnh đạt (Cài đặt lọc vẫn hiện để xem, các mục chạy đã bị khoá như cũ). `update_merge_button` thêm điều kiện `live_lanes.isHidden()`. | Quy trình chủ: chạy xong mới duyệt và xuất. Các nút này vốn đã bị khoá lúc chạy; ẩn đi để bớt rối. |
| PD-11 | Ý 7, chẩn đoán trước khi sửa (systematic-debugging, D014): thêm timing marks không chứa dữ liệu riêng: `ANALYSIS_CANCEL_REQUESTED`, `ANALYSIS_POOL_CLOSE` (lanes, ms), `ANALYSIS_WORKER_FINISHED` (ms từ lúc yêu cầu dừng). Giả thuyết: H1 đóng lane **tuần tự** (mỗi lane đến 2+2+2 s, dispatcher join 5 s); H2 tấm đang dở được chấm nốt bằng đường serial; H3 đang nạp model (`_spawn_many` join) thì phải chờ nạp xong. | Logs hiện chưa có lần dừng nào. Không đoán, đo trước. |
| PD-12 | Ý 7, phần UX làm ngay (không phụ thuộc giả thuyết): khi đã yêu cầu dừng mà worker chưa thoát, nhãn tiến độ "Đang dừng… (chờ ảnh đang xử lý)", nút Phân tích **bật**; bấm thì đặt cờ `_start_after_stop` và trạng thái "Sẽ tự phân tích khi phiên trước dừng xong". Khi worker `finished` → nếu cờ còn và `can_analyze()` → `start_analysis()` một lần, xoá cờ. Đổi nguồn / đóng app / bấm lại Dừng → xoá cờ. Không bao giờ chạy hai worker phân tích cùng lúc (giữ cổng `_active_workers`). | Chủ không cần biết worker còn chạy. Nếu sai: lượt mới bắt đầu trễ vài giây sau khi bấm, có trạng thái báo rõ. |
| PD-13 | Ý 7, sửa tốc độ dừng **chỉ khi log G5 xác nhận** H1/H2/H3: H1 → đóng các lane song song (mỗi lane một thread, cùng hạn 2/2/2 s, tổng ≤ ~6 s); H2 → bỏ chấm serial phần còn lại khi `should_cancel()`; H3 → huỷ chờ spawn khi stop. Mỗi sửa là một lần thử trong budget D014 (tối đa 2). | Không đổi kết quả phân tích của ảnh đã chấm; checkpoint giữ nguyên để "Tiếp tục". |

## Acceptance và hard negatives

- **A1 (T1):** Double-click thư mục trên cây → ô đường dẫn hiện thư mục đó, trạng thái "Nguồn đã chọn. Bấm Phân tích để bắt đầu." Không còn nút "Chọn thư mục". Enter vẫn chọn được.
- **A2 (T2):** Mở phiên mới → "Biến thể khác" đã tick trong Thêm bộ lọc; ảnh VARIANT hiện ở Đạt.
- **A3 (T2):** Menu Cài đặt lọc không còn Phân tích lại / Thư mục JPG/RAW / Ý nghĩa các nhãn.
- **A4 (T2):** Kéo thanh phóng không lag; thả ra thì lưới nhảy đúng một trong 6 nấc; mở lại app giữ nấc.
- **A5 (T3):** Trong lúc phân tích: không có ảnh nào trên trang, không có nút Duyệt ngay, không mở được chi tiết ảnh; đồng hồ chạy theo giây; các nút Nhóm cần ghép/Nhóm trùng/Lọc lại/Chuyển ảnh đạt bị ẩn.
- **A6 (T4):** Xong → toast + chuông: "Đã lọc xong <thư mục> trong X phút Y giây." kèm Gu và Tổng/Đạt/Duyệt/Lỗi; taskbar nháy nếu thu nhỏ. Lọc lại cũng báo như vậy.
- **A7 (T4/T5):** Bấm Dừng → chuông "Đã dừng phân tích." + "Đã dừng sau … · x/N ảnh".
- **A8 (T5):** Bấm Dừng rồi bấm Phân tích ngay → không bị khoá; trạng thái báo sẽ tự chạy; lượt mới tự bắt đầu khi worker cũ thoát. Log có `ANALYSIS_CANCEL_REQUESTED` → `ANALYSIS_WORKER_FINISHED` với số ms.
- **N1:** Số Đạt/Lỗi/Duyệt lưu trong catalog, kết quả `record_outcome`, file chuyển ảnh **không đổi** so với trước (chỉ mask hiển thị đổi).
- **N2:** Thông báo cũ (không có `elapsed_s`/`folder`) vẫn hiện đúng như trước.
- **N3:** Không có hai worker phân tích chạy cùng lúc; đổi nguồn trong lúc đang dừng thì huỷ lệnh tự chạy.
- **N4:** Sau khi chạy xong, double-click ảnh trong lưới vẫn mở chi tiết (chỉ chặn lúc đang chạy).
- **N5:** Workflow v2 (nếu còn dùng) giữ giao diện tiến độ cũ.

## Review Focus

1. Shell chuyển trang bằng `live_lanes.isHidden()`: chế độ tóm tắt phải giữ đúng `setVisible(True/False)` ở `start`, complete, fail, cancel (app.py 1393, 1640, 1941, 1990, 2018, 2089).
2. Bỏ nối `thumbnailRequested` không được để `_request_live_thumbnail` / `_live_preview_worker` treo; `_cancel_live_preview` vẫn an toàn khi worker là `None`.
3. `_start_after_stop` không được kích hoạt sau khi đóng app, đổi nguồn, mở lịch sử, hay khi worker kết thúc vì lỗi.
4. Mask "Biến thể khác" bật: nút Chuyển ảnh đạt đếm khớp với gallery và với tệp được chép.
5. Thông báo: `_validated` không được loại bỏ bản ghi cũ; `elapsed_s` không âm, `folder` là tên ngắn.
6. Thanh phóng: `view()` trong `ShellState` và `_restore_width` đặt giá trị không đúng nấc → phải qua `snap_thumbnail_width`.

## Tasks

### Task 1: Cây thư mục (ý 1)

**Files:** `desktop/otis_shell.py` (`SourceTree`), `desktop/otis_actions.py` (`SourceFolders`).

- [ ] `SourceTree.__init__`: `self.doubleClicked.connect(lambda index: self.confirm_selection())` sau khi `setCurrentIndex` theo index được bấm (Qt đặt current trước khi phát doubleClicked).
- [ ] `SourceFolders`: `self.results.itemDoubleClicked.connect(self.select)`; xoá `self.choose` + `_update_choice` / `_confirm` chỉ còn phục vụ Enter (giữ `_choose_result`).
- [ ] py_compile + diff --check. Commit `feat(v11.18): double-click folder to select source`.

### Task 2: Bộ lọc, menu, thanh phóng (ý 3, 4a, 4b, 6, gọn menu)

**Files:** `desktop/review_filters.py`, `desktop/otis_actions.py` (`GalleryActions.__init__`, `prepare_menu`), `desktop/studio_menu.py`, `desktop/otis_shell.py` (`make_toolbar`, `ShellState.view`), `desktop/general_settings.py` (`_restore_width`, `_gallery_width_changed`), `photo_grid.py` (chỉ nếu cần dùng hằng nấc). Test mới non-Qt `tests/test_v11_18_ui_logic.py`.

- [ ] RED: test `DEFAULT_KEEP_EXCLUSIONS == frozenset()`, `reset_keep_exclusions(...)` không còn trả `tag/VARIANT`; `snap_thumbnail_width` (130→130, 194→188, 210→188, 230→246, 999→420, 0→130; hoà thì lấy nấc nhỏ hơn).
- [ ] GREEN: PD-02, PD-03, PD-04. `snap_thumbnail_width` + `THUMB_STEPS` đặt trong module không phụ thuộc Qt (ví dụ `desktop/thumb_steps.py`).
- [ ] Chạy test + fence (QA-MANIFEST). Commit `feat(v11.18): variants shown by default, slimmer menu, stepped zoom`.

### Task 3: Trang tiến độ tối giản (ý 2, 8, 9 phần UI, PD-10)

**Files:** `desktop/live_lanes.py` (`LiveLanePanel`), `desktop/otis_shell.py` (`make_progress`, `ShellState.sync`), `desktop/merge_review.py` (`update_merge_button`), `app.py` (đồng hồ, chặn mở chi tiết khi đang chạy, gỡ `review_now_button`).

- [ ] `LiveLanePanel(summary_only=...)`: dựng thẻ tóm tắt; khi `summary_only` thì không tạo cột phải/làn/danh sách; `push` chỉ ghi `_lane_members`/`_group_of` (để `lane_counts` vẫn đúng), không giữ `PhotoAnalysis`/ảnh; `accept_thumbnail`/`hover_photo`/`open_photo` trả về sớm. Thêm `set_elapsed(seconds)` và `set_source_line(text)`.
- [ ] `make_progress`: v3 tạo `summary_only=True`, không nối `thumbnailRequested`/`openRequested`/`laneSelected`; bỏ `review_now_button` (gỡ 4 chỗ `setEnabled` trong app.py).
- [ ] app.py: `_run_clock_started` + `QTimer` 1 s (PD-07); `_open_live_photo` trả về sớm khi đang chạy; `open_photo` từ grid không bị ảnh hưởng (N4).
- [ ] `ShellState.sync` + `update_merge_button`: PD-10.
- [ ] py_compile + diff --check (UI thuần, D004: không test Qt). Commit `feat(v11.18): summary progress page with elapsed clock`.

### Task 4: Chuông báo xong / dừng (ý 9 phần thông báo)

**Files:** `storage/notification_snapshot.py` (`_validated`, `result_snapshot`), `desktop/background_tasks.py` (`notification_text`), `app.py` (`_notify_committed_result`, `cancel_analysis`, `_task_finished` → `QApplication.alert`). Test trong `tests/test_v11_18_ui_logic.py`.

- [ ] RED: `_validated` nhận/loại `elapsed_s` (âm, float, bool → bỏ khoá, không loại cả bản ghi), `folder`; bản ghi cũ không có khoá vẫn hợp lệ (N2); `format_elapsed(1152) == "19 phút 12 giây"`, `format_elapsed(45) == "45 giây"`, `format_clock(754) == "12:34"`, `format_clock(3725) == "1:02:05"`; `notification_text` cho COMMITTED có/không `elapsed_s`, cho CANCELLED.
- [ ] GREEN: PD-08, PD-09. `result_snapshot(entry, settings, *, elapsed_s=None, folder=None)`.
- [ ] Chạy test + fence. Commit `feat(v11.18): bell reports elapsed time and stops`.

### Task 5: Dừng rồi phân tích lại (ý 7)

**Files:** `app.py` (`cancel_analysis`, `_analysis_idle`, `start_analysis` lối vào, đổi nguồn/đóng/mở lịch sử xoá cờ), `desktop/otis_actions.py` (`_refresh_gates`, `can_analyze`), `workflows/stream_analysis.py` + `performance/analysis_pool.py` (chỉ timing marks ở bước này).

- [ ] PD-11: timing marks (không đường dẫn, không asset id).
- [ ] PD-12: trạng thái "Đang dừng…", cờ `_start_after_stop`, cổng nút Phân tích cho phép khi worker duy nhất đang chạy là worker phân tích **đã yêu cầu dừng**. Hàm thuần quyết định cổng (ví dụ `stop_gate(analysis_stopping, other_workers, has_sources)`) để test non-Qt.
- [ ] Test non-Qt cho hàm cổng (N3).
- [ ] Commit `feat(v11.18): queue analysis after stop and trace stop latency`.
- [ ] **Sau G5:** đọc log lượt dừng thật của chủ → chọn sửa PD-13 (H1/H2/H3) nếu có bằng chứng; mỗi sửa là commit riêng `fix(v11.18): ...`, có test non-Qt nếu chạm `analysis_pool`.

### Task 6: Build DEV + receipt

- [ ] `build.cmd` DEV_CANDIDATE, kiểm build-report (models chung, không có `models/` cạnh EXE, D002/D003).
- [ ] Ghi PROGRESS/QA-MANIFEST, commit docs. Đưa chủ checklist GUI (QA-MANIFEST §Owner).

## Thứ tự và phụ thuộc

T1, T2 độc lập. T3 trước T4 (T4 dùng `format_elapsed` và đồng hồ của T3). T5 sau T3 (dùng nhãn "Đang dừng…" trên trang tóm tắt). T6 cuối. Một agent, làm tuần tự trên `v9/update`, không worktree (D001).
