# v11.14 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · D001–D004, D007, D009–D016 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `ff89ac8`.

- [x] G0 Preflight: DONE 2026-12-09. Contract đã đọc trong phiên này (v11.13 G0). Git `v9/update` @ `ff89ac8`, sạch.
- [x] G1 Impact: DONE 2026-12-09. `01-SOURCE-IMPACT-MAP.md`, G1 findings + mô phỏng trong 00-README.
- [x] Owner approval: APPROVED 2026-12-09, chủ: "Chỉ là sửa nhỏ, thêm plan và làm liền đi".
- [x] G2 Implement (Task 1–2): DONE 2026-12-09. Test mới RED 5 fail → 24 passed.
  - Ruling: 3 fence cũ đổi kỳ vọng factory v3 → v4 (`test_factory_v4_seeds_from_v2_then_v1` đổi tên từ v3, `test_factory_snapshot_v4_has_keep_budget_defaults`, `test_factory_v2_migrates_targets_from_v1`) — factory lên v4 theo PD-02; nếu sai: chỉ là kỳ vọng test, không đổi luật.
  - Ruling: chặn lăn chuột chỉ áp cho ô trong bảng Thiết lập gu và tab Quyết định theo gu; không đổi ô chọn gu/chế độ ở đầu hộp thoại và cửa sổ chính — nếu sai: các ô đó vẫn đổi được bằng lăn chuột.
  - Ruling: hộp "Cấu hình của phiên" (xem gu của run) cũng bỏ 2 dòng lượt chụp với gu có selector cụm và thêm dòng ngân sách (trước đây thiếu) — cùng mục tiêu PD-06; nếu sai: chỉ là chữ hiển thị.
  - Ruling: tóm tắt ngân sách ghi `session_cap` cả với snapshot v3 (= 6) để log luôn có số này; nếu sai: thêm một trường log.
  - Chặn lăn chuột và ẩn ô không có test tự động (không chạy Qt automation) → GUI_OWNER.
- [x] G3 Lean verify: DONE 2026-12-09. py_compile 5 file OK; `git diff --check` sạch; CR=0. Test + fence: 112 passed, 4 subtests (keep session/budget v1–v3, V10 lean, phase2 contracts, preview store, refilter previews, cached reclassification, review-only cached, snapshot persistence, editorial disposition).
- [x] G4 Build DEV: BUILD_PASS 2026-12-09 — `dist/dev-candidate-c16e33191638-24320-27280`, PACKAGE_CONTENTS_VERIFIED, DEV_CANDIDATE, SHARED_CHECKOUT, không có `models/` cạnh EXE, exe_sha256 `[private-id]…`.
- [ ] G5 Owner GUI

Statuses: CODE_DONE · TARGETED_LOGIC PASS (112) · BUILD_PASS · GUI_PENDING_OWNER.

## Receipts

- (G1) Mô phỏng `sessioncap_sim.py` trong scratchpad `%USERPROFILE%\AppData\Local\Temp\claude\s\451324073293\scratchpad\` trên run `[private-id]` (catalog + `analysis-fresh` chỉ đọc): cap 6/4/3/2/1 → Đạt 413/407/403/397/390.
