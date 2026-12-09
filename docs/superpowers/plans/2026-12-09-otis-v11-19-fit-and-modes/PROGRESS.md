# v11.19 PROGRESS (checkpoint + ledger)

PLAN_CONTRACT_ACK=v1.1 · D001–D007, D009–D016 · DEV_CANDIDATE · baseline sau v11.18 (`b83cfcf`+)

- [x] G0 Preflight 2026-12-09: contract đọc trong phiên; số liệu `KEEP_BUDGET_SUMMARY` v7 từ log (chỉ đọc); rà `keep_budget._apply_v6`, `keep_series.select_pose`, `otis_profiles` gating, `raw_quality_revision_enabled` callers.
- [x] OD-1..OD-4 chủ đã chọn (2026-12-09, hộp hỏi trong phiên).
- [x] G1 Plan APPROVED 2026-12-09 ("Làm v11.19").
- [x] G2 code: T3 `88433f4` · T1 `b956539` · T2 `09827b1` · T4 `770a6b3`.
- [x] G3 Verify lean 2026-12-09: py_compile PASS; diff --check PASS; EOL đối chiếu HEAD giữ nguyên (table_toast.py vẫn 1 dòng CRLF).
  - Test mới: `tests/test_keep_fit_logic.py` (12), `tests/test_v11_19_modes_logic.py` (9).
  - Test cũ cập nhật do đổi có chủ đích: factory keep budget v7→v8 (6 file test_keep_*), danh sách chế độ (`test_profiles_two_modes.py`), phạm vi revision RAW (`test_v11_3_quality.py`).
  - Cụm v11.19 + keep budget + RAW + v11.18 UI: 158 PASS.
  - Cụm chế độ/Gu cũ: 144 PASS, 3 FAIL **có sẵn từ trước** (cũng FAIL khi chạy với src của `6159b78` và `b956539`): `test_named_policy_outcomes::test_natural_missing_face…[less_review]`, `::test_group_missing_tracked_member…`, `test_g05_modes_quota::test_new_factory_modes_and_legacy`.
- [x] G4 `build.cmd` DEV_CANDIDATE exit 0: `dist/dev-candidate-770a6b3b6222-5796-4144/OTIS_CULLING.exe`, source `[private-id]`, PACKAGE_CONTENTS_VERIFIED, SHARED_CHECKOUT, không có `models/` cạnh EXE, exe_sha256 `[private-id]…`, 171.074.428 byte. native_gui_smoke NOT_RUN.
- [ ] G5 Owner run (GUI_PENDING_OWNER).
  - Fit: Thiết lập gu → Số ảnh Đạt = Fit đúng % (25) → Lọc lại [dataset], [dataset], `576 file`; AI đọc `KEEP_BUDGET_SUMMARY` (`fit_target`, `fit_added`, `fit_removed`, `fit_short`, `fit_over`).
  - Thận trọng: chọn Thận trọng → Lọc lại một album; ảnh lỗi rõ và ảnh "Cùng tư thế, khác khoảnh khắc" nằm ở Duyệt, ảnh trùng vẫn ở Dự phòng.
  - Nhánh RAW (T4) chỉ áp dụng khi **Phân tích** mới (không phải Lọc lại). EX-01 replay chỉ đọc 3 album NOT_RUN (là phân tích lại cả album, ngoài mặc định contract); thay bằng lượt phân tích thật của chủ ở chế độ JPG + RAW.

**Quyết định kỹ thuật khi thực thi (bổ sung PD-F1..F3 trong README):**
- PD-F4: Thận trọng chạy pipeline Ít duyệt **chỉ với Gu gốc** (snapshot mode `less_review` + `cautious_review_version = 1`). Gu tự tạo chọn Thận trọng giữ luật cũ.
- PD-F5: bước xếp cuối của Thận trọng: EYES_CLOSED, BLUR, MOTION_BLUR, DARK_IMAGE, EDGE_INTRUDER, POSSIBLE_OUTSIDER (những lỗi Ít duyệt tự bỏ) → Duyệt; Dự phòng POSE → Duyệt (`CAUTIOUS_POSE_REVIEW`). MOMENT, FIT, trùng giữ nguyên. Giữ/Bỏ tay và nguồn ghép không đổi.
- PD-F6: lựa chọn mặc định đã lưu là "Tự động" mở thành Ít duyệt. Kết quả/Gu cũ mode `automatic` vẫn hiện nhãn "Tự động" và lọc lại theo luật cũ.
- PD-F7: Gu gốc v8 seed từ bảng v7 (giữ mọi lựa chọn v7); `factory_keep_budget_v1..v7` chỉ đọc.

Statuses: CODE_DONE · TARGETED_LOGIC_PASS (non-Qt) · BUILD_PASS · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED.
