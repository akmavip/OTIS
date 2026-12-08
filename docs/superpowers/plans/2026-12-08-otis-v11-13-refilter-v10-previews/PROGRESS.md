# v11.13 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · D001–D004, D007, D009–D016 (+ D005/D006 chỉ theo EX-01/EX-02 nếu duyệt) · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `7a17be2`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đọc AGENTS.md, contract 00, 01, 02, 03, 04, 06, 07.
  - Git `v9/update` @ `7a17be2`, trùng `origin/v9/update` (chủ đã push), untracked `1` (không đụng).
  - Tooling build không đổi kể từ `bd43134`; BUILD_PASS gần nhất ở `2a2859a`.
- [x] G1 Impact: DONE 2026-12-08. `01-SOURCE-IMPACT-MAP.md` + G1 findings và mô phỏng trong 00-README.
- [x] Owner approval: APPROVED 2026-12-08, chủ: "Duyệt v11.13, thực thi đi" (PD-01..PD-08, EX-01, EX-02).
  - Ruling: PROGRESS.md là ledger duy nhất, không tạo `.superpowers/sdd` hay worktree (D001/D013) — nếu sai: chỉ mất khả năng resume bằng script của skill.
  - Ruling: review cuối là self-review của agent chính (D011) — yếu hơn reviewer độc lập; chủ quyết có cần review thêm.
  - Ghi chú: 2026-12-08 chủ cho dọn mcp-workspace; G1 scratchpad vẫn còn, `run1689-v1112` chỉ còn script + báo cáo (mẫu cho EX-01), `backup1112_tmp.py` giữ làm mẫu EX-02.
- [x] G2 Implement (Task 1–2): DONE 2026-12-08.
  - Task 1: `storage/v10_preview_store.py` + `tests/test_v10_preview_store.py` (RED → 5 passed).
  - Task 2: `extract_background(row, png=None)`, `LeanPairEvidence` (cached/validated/previews/pending, `flush_previews`), mốc `V10_PREVIEW_STORE` trước `DELIVERY_SELECTION_SUMMARY`; `tests/unit/test_v10_refilter_previews.py` (RED 7 fail → 8 passed).
  - Ruling: giải mã PNG đã lưu bằng chính `_thumbnail` qua `SimpleNamespace(thumbnail_png=png)` thay vì sửa `shoot_evidence_v2` — giữ file đó ngoài phạm vi; nếu sai: chỉ là vỏ bọc, không đổi cách giải mã.
  - Ruling: lượt mới lưu thumbnail của mọi ảnh V10 đã gọi `feature()` khi có thumbnail, kể cả khi đặc trưng ra `None` — để lý do phát lại giống lượt mới (`BACKGROUND_FEATURES_MISSING` thay vì `FRESH_REQUIRED`); nếu sai: tốn thêm vài KB/ảnh.
  - Ruling: test Task 2 dùng fixture có nội dung nguồn riêng cho từng ảnh (fixture chung `rows4` cho 3 ảnh cùng SHA → cùng khóa). Ngoài đời ảnh trùng byte cho thumbnail trùng nên khóa theo nội dung vẫn đúng; nếu sai: không ảnh hưởng code.
  - Ruling: `flush_previews` chỉ bắt `sqlite3.Error` (đúng plan); lỗi khác là bug và để nổ. Lời gọi đặt sau publish nên không làm hỏng thứ tự chọn; nếu sai: một lỗi lạ không phải SQLite sẽ dừng bước chọn sau khi đã publish.
- [x] G3 Lean verify: DONE 2026-12-08.
  - py_compile 4 file OK; `git diff --check` sạch; CR=0 cả 6 file.
  - Test đích + fence: 76 passed, 4 subtests (store, refilter previews, v10 lean, v11.3 quality, v9 phase2, keep session, shoot r2/r21/r3, cached reclassification, review-only cached, snapshot persistence).
  - Pre-existing, ngoài phạm vi: `tests/test_v9_ab_patch.py::test_worker_entry_without_gpu_setting` fail (kiểm `app.py::AnalysisWorker.run`, file không đổi). `test_reclassification_evidence.py` dùng Qt → không chạy (NOT_RUN).
  - Self-review: kết nối checkpoint mở autocommit (`isolation_level=None`), cùng kết nối `IdentityRun` đã ghi vector trong cùng luồng → ghi bảng mới commit bình thường; DB Lọc lại `mode=ro` chỉ đọc.
- [x] G4 Build DEV: BUILD_PASS 2026-12-08 — `dist/dev-candidate-580df54dfa30-12182-19646`, PACKAGE_CONTENTS_VERIFIED, DEV_CANDIDATE, SHARED_CHECKOUT, không có `models/` cạnh EXE, exe_sha256 `[private-id]…`.
- [x] G5 Run (AI phần EX): DONE 2026-12-08. Báo cáo `mcp-workspace\run1689-v1113\REPORT-1689-V1113.md`.
  - EX-02: DB v11.12 → `mcp-workspace\backup-20261208-v1113` (BACKUP_MOVE_OK).
  - EX-01 lượt mới run `[private-id]`: PASS, Đạt 414, V10 giảm 19, 1992,5 s; `V10_PREVIEW_STORE` write 625 / 142,8 MB / 0 lỗi / 2,5 s.
  - EX-01 Lọc lại: PASS 344,5 s; replay 624 trúng / 0 trượt; V10 19 = 19 trùng từng ảnh; SESSION 69 = 69; Đạt 414 → 413 (chỉ sample_261); 0 vector SFace mới; DB không bị ghi.
  - B1–B5 PASS. N1–N5 PASS ở test đơn vị (N4 thêm bằng chứng lượt thật); N1 trên run cũ thật và N6 NOT_RUN.
  - Ruling: script Lọc lại v11.13 đánh giá PASS theo SESSION + tập V10 thả (B1/B3) và liệt kê lệch Đạt để chấm B2 bằng tay — v11.12 đòi Đạt trùng tuyệt đối, điều plan đã biết là không đạt được vì sample_261; nếu sai: chỉ ảnh hưởng nhãn PASS của script, số liệu vẫn đầy đủ.
  - Owner GUI: GUI_PENDING_OWNER.
- [x] G6 Local commit: commit code `580df54` + commit tài liệu này. Không push.

Statuses:
- CODE_DONE · TARGETED_LOGIC PASS (76) · BUILD_PASS.
- GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS PASS (EX-01, B1–B5) · PERFORMANCE_NOT_TESTED (thời gian EX-01 không phải benchmark).

## Receipts

- (G1 2026-12-08) Dữ liệu đọc:
  - bản sao catalog `mcp-workspace\run1689-v1112\catalog-copy\sessions-v3.db` (run `[private-id]`);
  - trace lượt mới `%LOCALAPPDATA%\OTIS_CULLING\diagnostics\v9-[private-id].jsonl`, trace Lọc lại `run1689-v1112\timing-refilter.jsonl`;
  - DB `analysis-fresh-[private-id]….db` mở chỉ đọc; cache thumbnail `thumbnails\v11.2` chỉ đọc (`ThumbnailCache.get` không ghi đĩa, đã đọc code).
- (G1) Mô phỏng `g1_v1113_sim.py` trong scratchpad `%USERPROFILE%\AppData\Local\Temp\claude\s\451324073293\scratchpad\`: contexts 1689/1689 hợp lệ; thumbnail 1831 trúng / 6 trượt; V10 thả 19 = 19 (trùng từng ảnh); Đạt 413 (chỉ sample_261 khác lượt mới); V10 63,6 s. Kết quả `g1_v1113_sim.out`, log `g1_v1113_timing.jsonl`.
