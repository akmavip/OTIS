# OTIS CULLING V9 — Phase 1 Implementation Plan (P1 / P2 / P3)

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

> PLAN-ONLY. Phong cách V8: một master plan + một checkpoint, ba nhóm code, một nhóm QA/build; 1 agent, QA chọn lọc, owner tự test GUI 100%. Có thể dùng Superpowers executing-plans inline nếu sẵn, không bắt buộc cài thêm.

**Repo duy nhất:** `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`.
**Baseline:** `v8/update`, HEAD đã quan sát `2b44693`; trước khi code phải so local/origin và status. **Nhánh thực hiện dự kiến:** `v9/update`.
**Trace đã xác minh:** `%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v8-three-pairs-trace-20261130\REPORT_3_CASES.md`, `pair_replay_trace.json`, `mini_replay_trace.json`, `zoom_geometry_trace.json`, `three_original_pairs.jpg`.
**Bộ ảnh tham chiếu:** `[private-album]`, run V8 `[private-id]` (845 JPG, baseline thực 407 Đạt / 377 Bỏ / 61 Duyệt). Mốc 326 Đạt / 289 scene trong nghiên cứu trước là mô phỏng khác, không được trộn.

## Ràng buộc chung

- **Chỉ sửa P1, P2, P3**. Không thêm SFace vào app, không tải model mới, không thay mặc định `burst_gap_s=2.0`, không bật `variant_policy_version=1` và không ép output xuống 25–30%.
- Phân biệt `scene_id` (cảnh), `set_id` (nhóm ảnh cùng khoảnh khắc), và **cụm lượt chụp dùng cho chọn gọn**. Có thể cùng scene mà vẫn khác set; không được xóa/chuyển đổi lịch sử set cũ.
- Tạo **recipe/feature marker V9 trong Gu**, mặc định OFF cho Gu cũ, custom Gu và snapshot lịch sử. Khi chưa bật, đường quyết định V8 không đổi. Không hạ ngưỡng DINO/pHash hoặc bỏ các điều kiện bảo vệ chủ thể toàn cục.
- Giữ quyền manual Keep/Reject, source/RAW+JPG, merge protection, technical/stale, nhận diện người lọt khung, lịch sử/Undo/Redo, Đạt/Duyệt/Bỏ, gallery/filter và copy ảnh. Mọi auto-reject mới phải có ảnh đại diện thay thế + lý do truy xuất được.
- Real AppData, nguồn JPG và DB V8 **READ-ONLY**; mọi replay/fixture ghi ở `OTIS_QA_V6` hoặc TEMP. Không reset/stash/rebase/force-push, không clone/worktree/repo mới, không thay đổi main.
- Mỗi nhóm có ít nhất một witness thật và hard-negative; không thay expected để ép PASS, không đoán log chưa lưu. V8 không lưu đủ pair audit lịch sử, trace trên là **direct replay** chứ không phải lịch sử đầy đủ.

## G1 — P1: Zoom/crop và dịch khung không làm tách scene sai

**Impact map:** `culling/scenes.py::apply_scenes` → `culling/similarity.py::scene_candidate`, cổng `service.verify_ambiguous`; tái dùng `culling/burst.py::framing_match` và hình học nguồn, chỉ đổi call-site thật sự cần.

- [ ] Với ứng viên `AMBIGUOUS` trong `_CandidateIndex` có DINO whole-frame hụt ngưỡng do zoom/crop, thêm **fallback giới hạn** bằng ORB/affine, vùng source overlap và đối chiếu chủ thể/sự kiện không mâu thuẫn. Dùng fingerprint ảnh gốc, bounded candidate, cache đúng version và `should_cancel`. **Không** mở rộng tìm ORB giữa mọi cặp (O(N²)).
- [ ] Trường hợp thật: **sample_024 ↔ sample_029**, cách 2.169s, pHash khác 124/256, DINO mean .823/min .740 dưới ngưỡng V8, nhưng ORB 614 matches/371 inliers, zoom ~1.391×, angle .582°. **Expected khi gate nguồn đạt:** có chung `scene_id`; không tự buộc chung `set_id` hay chuyển Bỏ chỉ bởi cùng cảnh.
- [ ] Đừng coi khuôn mặt trong ảnh chân dung treo hậu cảnh là người thật. Hard negatives: `sample_031/sample_032`, `sample_033/sample_034/sample_035`, `sample_036/sample_037` có cùng backdrop nhưng khác khách; không được tự tuyên bố cùng tổ hợp người/cùng khoảnh khắc.
- [ ] Nếu không đủ bằng chứng ⇒ không tự join, ghi `NOT_VERIFIED`; không hạ toàn cục ngưỡng DINO để làm xanh test.

## G2 — P2: Phục hồi body-count bị đo thiếu/thừa ở ảnh gần giống

**Impact map:** `culling/variants.py::_compare_people`, `culling/moments.py::_body_change`, `culling/burst.py::significant_change` / `_verify_deduplicated_pair`, `culling/scenes.py::refresh_scene_variants`. Chỉ sửa các symbol có call path cần thiết; ưu tiên một helper nhỏ, không refactor engine.

- [ ] Khi cùng scene, rất gần thời gian, DINO/pHash và ORB hình học đồng thuận, thêm kiểm tra vùng người thực trên **JPG căn chỉnh** để phân biệt detector báo dư/thiếu body với người thật sự mới. So vùng mặt/người quan trọng, ROI tay/hành động; kết quả không chắc ⇒ giữ/review, không coi là trùng.
- [ ] Trường hợp thật: **sample_025 ↔ sample_030**, 1.352s, 7 mặt V8 mỗi ảnh, raw body **2 vs 4**, selected body **2 vs 3**, DINO mean .9873, ORB 959 inliers. V8 để sample_030 ở `VARIANT/body`, Đạt riêng. **Expected khi source chứng minh cùng người/hành động:** đưa vào cùng set có một đại diện tốt; nếu người hoặc action thật khác ⇒ không auto-reject và nêu lý do.
- [ ] Không vô hiệu hóa `EDGE_INTRUDER` hay quy tắc người ở mép khung. Ảnh có người mới, che mặt, face/body lệch không đủ kiểm chứng, source stale, RAW companion/mối ghép đặc biệt vẫn được bảo vệ.

## G3 — P3: Gu chọn gọn thu gọn nhiều set_id trong cùng lượt chụp

**Impact map:** `otis_profiles.py` (PARAMS/ProfileStore/snapshot), `domain/settings.py::validate_decision_policy`, `desktop/profile_editor.py`, `culling/scenes.py` / selector post-set, `culling/decision_policy.py` và consumer detail/counters khi cần. Không thêm một cửa sổ cài đặt lọc thứ hai.

- [ ] Trong `Thiết lập Gu` thêm **Thu gọn cùng lượt chụp** (bật/tắt) và **Tối đa 2 ảnh/lượt**. Phase 1 chỉ cap=2. Dùng versioned recipe/marker; Gu cũ mặc định OFF, Gu custom/archived không tự đổi. Lưu/copy/reopen/profile snapshot phải đúng.
- [ ] Sau scene/set V8, xét các **set_id khác nhau trong cùng shoot episode**, so thời gian + background + chủ thể/hành động có giá trị. Không đánh đồng toàn scene/sân khấu với một lượt chụp, không nối bắc cầu A~B~C khi A và C khác nhau. Giữ provenance `set_id`, tạo metadata riêng `compact_shoot_id` và lý do ảnh thay thế; không viết lại lịch sử.
- [ ] Mỗi **cụm đã xác nhận** giữ một ảnh chất lượng cao + tối đa một ảnh khác biệt đáng giữ. Nếu người/hành động đáng kể khác nhau ⇒ tách cụm. Manual Keep nhiều hơn 2 được phép vượt cap; không đổi manual override để áp quota.
- [ ] Case thật **sample_019/sample_038/sample_039** (Set A) và **sample_026/sample_022** (Set B): `sample_019↔sample_022` có thể cùng moment, nhưng `sample_019↔sample_026` đổi tay nên complete-link tách set. Expected: xác minh được cùng `compact_shoot_id` khi đủ bằng chứng, không viết lại set. **Lưu ý:** V8 hiện chỉ có 2 ảnh Đạt ở hai set này, nên cap=2 có thể không loại thêm ảnh nào; không được báo đạt mục tiêu giảm số lượng chỉ từ ca này.
- [ ] Witness giảm số lượng thật cho P3: `sample_021/sample_040/sample_041/sample_042` (4 ảnh Đạt trong cùng scene V8, nhiều biến thể/set) hoặc `sample_020/sample_027/sample_023/sample_028` (4 ảnh Đạt). Khi xác minh cùng lượt chụp và không có action/nhân vật cần giữ riêng, chọn tối đa 2; nếu khác action có giá trị thì tách context hoặc giữ/review, không ép cap để xanh test.
- [ ] Trả kết quả Đạt/Bỏ/Duyệt, `replacement_asset_id`, lý do ở detail, counts/filters/history/Undo/Redo/transfer chính xác. Không thêm toggle tắt tag rồi bỏ ảnh hàng loạt; không ép tỷ lệ album.

## G4 — QA trọng điểm + Windows candidate giống V8

- [ ] **Chỉ khi owner gửi lệnh thực thi:** preflight local/origin/status; tạo `v9/update` trên repo hiện tại, bảo toàn thay đổi owner. Ghi checkpoint `docs/V9_EXECUTION_PROGRESS.md`, commit theo G1/G2/G3 và normal push `origin/v9/update`; tuyệt đối không force/main.
- [ ] Test non-Qt ngắn theo từng footprint, tận dụng `tests/unit/test_burst_rule.py`, `tests/integration/test_v3_scene_duplicates.py`, `tests/integration/test_editorial_moments033.py`, `tests/test_decision_profiles032.py` và viết thêm đúng witness thiếu. Tối thiểu: zoom sample_024/sample_029; body sample_025/sample_030; hai set sample_019/sample_026/sample_022; khác khách hard-negative; manual override; profile OFF/ON; persisted old Gu; copy/transfer decision.
- [ ] Replay trên bản sao/ảnh nguồn read-only. Bảng chứng cứ trước-sau: filename, scene_id, set_id, compact_shoot_id, action, representative, reason, status `PASS/NOT_VERIFIED/BLOCKED`. Không full suite, không chạy toàn bộ 845 ảnh/model lại nhiều lần, **không chạy Qt GUI tự động**. Owner test GUI 100%.
- [ ] AST, `git diff --check`, một lượt self-review; giữ hiệu năng candidate gate và cancellation. Không mở rộng QA không liên quan hoặc loop test khi Qt/hang. Test fail vì không đủ source proof ⇒ báo blocker có bằng chứng, không siết ngưỡng để ép pass.
- [ ] Khi code/data PASS: commit/normal push, build **một** `dist/v9-candidate-<build_commit12>/` bằng tool đóng gói V8 sẵn có; không ghi đè V8/root EXE. Kiểm tra exit, hash, manifest và các file `OTIS_CULLING.exe`, `build-report.json`, `README.md`, `REPORT.md`, `MANUAL_REVIEW.md`.
- [ ] Bàn giao CODE / DATA / BUILD / UI theo checkpoint; nếu đạt cả ba mục đầu ⇒ `READY_FOR_OWNER_UI_TEST`, `UI_PENDING_OWNER`, **không báo PRODUCT_PASS** trước khi owner nghiệm thu.

## Checklist nghiệm thu và điều kiện dừng

- [ ] P1: sample_024/sample_029 nhận cùng scene khi proof đạt; không gộp nhầm khác nhóm khách.
- [ ] P2: sample_025/sample_030 xử lý detector body noise có căn cứ; không vô tình bỏ ảnh mới người hoặc EDGE_INTRUDER thật.
- [ ] P3: Gu bật chọn gọn ⇒ giảm ảnh đại diện trùng xuyên set_id khi hợp lệ; Gu OFF, Gu cũ, lịch sử và override không đổi.
- [ ] Số đếm, reason, Undo/Redo, source protection, copy ảnh; build candidate riêng, owner GUI test.

**Trạng thái:** PLAN_READY / CODE_NOT_STARTED / DATA_REPLAY_NOT_RUN / BUILD_NOT_STARTED. Không bắt đầu code, tạo nhánh, commit hoặc push trong lượt lập plan này.
