# OTIS v11.17 — Tách ảnh decor theo bố cục (keep budget v7) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (một agent chính, D011). Bước dùng checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 04, 06, 07 (đọc lại 2026-12-09). `PLAN_CONTRACT_ACK=v1.1`.
**D IDs áp dụng:** D001–D007, D009–D016 (D007: ngưỡng mới chỉ trong phạm vi dưới đây). D008 không áp dụng (không HANDOFF).
**Trạng thái:** APPROVED 2026-12-09. Chủ yêu cầu trực tiếp: "Cho vô thiết lập gu luôn nhé, Decor theo bố cục mặc định bật". Phương án đo và báo trước đó (ngưỡng thử 0,75 → chốt 0,80 sau hiệu chỉnh, PD-04).
**Baseline:** `v9/update`, HEAD `276b4e5` (v11.16 owner GUI acceptance), đồng bộ origin, cây sạch.
**Build mode:** `DEV_CANDIDATE` (`build.cmd`, models chung, `dist/` mới, không đè EXE gốc).
**GUI / real-run:** chủ nghiệm thu GUI và Lọc lại; AI đọc log + bản sao catalog (02-LEAN-QA-LOGS).
**Known blockers:** không có.

**Goal:** Trong series, ảnh không có người (decor) được tách nhóm theo bố cục toàn khung, thay vì chỉ theo ngang/dọc. Có ô gu bật/tắt, mặc định bật.

**Architecture:** Keep budget v7 = v6 + `decor_layout`. Cùng `_apply_v6` và cùng marker `keep_budget_v6` / `keep_budget_summary_v6` (ghi `version: 7`). `pose_groups` có thêm nhánh decor: ảnh không có box người/mặt dùng DINO CLS của **toàn khung** (cùng encoder, cùng model, cùng nguồn điểm ảnh v11.16). v6 snapshot giữ đúng hành vi v6.

**Spec / căn cứ:**
- Phiên 2026-12-09: [dataset] series `ks-0002` (14 ảnh decor, chỉ sample_315 + sample_316 Đạt).
- Đo trên 46 ảnh decor ở 3 album: script `decor_cal.py` và `decor2.py` trong scratchpad (PD-04).
- Receipt v11.16: `../2026-12-09-otis-v11-16-pose-dedupe/PROGRESS.md`.

## Owner scope

1. Ảnh decor không người tách theo bố cục.
2. Đưa vào Thiết lập gu, mặc định bật.

**Ngoài phạm vi:** `build_series`, MOMENT, PD-11 v11.16 (ngưỡng ảnh có người), bộ xếp hạng, pass bàn tiệc, rep-check, V10, SFace, model mới, cache phân tích.

## Quyết định kỹ thuật AI đề xuất (ghi để chủ tra)

| ID | Quyết định | Căn cứ / nếu sai |
|---|---|---|
| PD-01 | Gu `keep_budget` **version 7** = v6 + `decor_layout: bool` (mặc định `true`). Bump version thay vì thêm khoá tùy chọn vào v6. | Validator so khớp đúng tập khoá. Snapshot v6 cũ chạy lại vẫn ra kết quả v6 (mẫu v11.15/v11.16). |
| PD-02 | Gu gốc dùng bảng `factory_keep_budget_v7`, seed một lần: từ v6 lấy cả `enabled`, hai mốc, `pose_cap`, `moment_scope`, `keep_orientations`; nếu không có thì từ v5→v1 lấy 3 khoá cũ. Bảng v1..v6 chỉ đọc. | Giữ các lựa chọn chủ đã chỉnh ở v6. |
| PD-03 | v7 chạy `_apply_v6`, marker vẫn dùng khoá `keep_budget_v6` / `keep_budget_summary_v6`, `version` = 7. Summary thêm `decor_layout`, `layout_encoded`, `layout_missing`. | Lược đồ marker không đổi, nên các chỗ đọc (core, chi tiết ảnh, budget_status, timing) không phải sửa. |
| PD-04 | **Nhánh decor trong `pose_groups`** (chỉ khi `decor_layout`). "Decor" = `subject_box(row) is None`. Decor và ảnh có người không cùng nhóm. Hai ảnh decor khớp khi: (a) cùng hướng ảnh nếu `keep_orientations`; (b) độ giống toàn khung tối đa với 3 ảnh cuối nhóm `≥ DECOR_LAYOUT = 0,80`; (c) độ giống với ảnh đầu nhóm `≥ 0,70` (slack 0,10 như PD-11). Thiếu vector thì abstain như cũ. | Đo: cùng bố cục 0,82–0,95 (sample_317/15/16, sample_318/65, sample_319/35/36, sample_320/49); khác bố cục ≤0,79 (sample_321/sample_060 0,77, sample_322/sample_323 0,74, sample_315/sample_324 0,77). 0,75 gộp nhầm sample_321 với sample_060/75. Không album nào có series lẫn decor và người. |
| PD-05 | `SubjectEncoder.layout(row)`: DINO CLS hộp `(0,0,1,1)`, cache riêng, đếm `layout_encoded` / `layout_missing`, thời gian cộng vào `subject_ms`. | ~80 ms/ảnh decor; 46 ảnh decor trong series ở cả 3 album. |
| PD-06 | **UI:** checkbox "Tách ảnh decor theo bố cục" (Bật), chỉ hiện khi gu có khoá. Dòng tóm tắt gu thêm dòng tương ứng. Tooltip v7 = tooltip v6 + một câu về decor. | Chủ: đưa vào gu, mặc định bật. |

## Acceptance và hard negatives

- **B1:** 3 ảnh decor cùng hướng, layout 0,9 / 0,3 → 2 Đạt khi bật; 1 Đạt khi tắt.
- **B2:** decor layout 0,77 với ảnh đầu nhóm → tách (ngưỡng 0,80).
- **B3 (EX-01, quan sát):** replay chỉ đọc [dataset] với v7. [dataset] series `ks-0002`: sample_322, sample_323, sample_325 Đạt. Ghi số Đạt từng album.
- **N1:** snapshot v6 chạy lại → hành vi v6 (decor chỉ tách theo hướng).
- **N2:** ảnh có người không đổi nhóm so với v6 (test cùng dữ liệu: v6 và v7 cho cùng nhóm khi không có decor).
- **N3:** model DINO thiếu → decor abstain, không lỗi, `layout_missing` đếm.
- **N4:** gu v6 tự tạo vẫn hợp lệ và chạy v6; factory seed từ v6 giữ `pose_cap` / `moment_scope` / `keep_orientations`.

## Review Focus

1. Ảnh có người nhưng detector bỏ sót ở một khung → thành "decor" và tách khỏi nhóm tư thế. Quan sát: không có series lẫn ở 3 album; rep-check (pHash ≤40 / DINO ≥0,97) vẫn là lưới an toàn.
2. Decor gần như giống hệt nhau, chênh nhẹ góc chụp → vẫn 1 nhóm (≥0,80).
3. Gu v6 đã lưu / snapshot v6 → không đổi hành vi.
4. Hủy giữa chừng trong `layout()` → kiểm tra hủy như `vector()`.
5. Đổi ô gu → dòng diff/tóm tắt đúng, lưu vào factory v7.

## Tasks

### Task 1: Gu v7 (settings, factory, editor) + nhánh decor + summary

**Files:** `domain/settings.py`, `otis_profiles.py`, `desktop/profile_editor.py`, `culling/keep_series.py`, `culling/keep_budget.py`; test mới `tests/test_keep_decor_logic.py`. CONDITIONAL: các test factory đang kỳ vọng v6 đổi sang v7 (`test_keep_budget_logic.py`, `test_keep_budget_v2_logic.py`, `test_keep_series_logic.py`, `test_keep_session_logic.py`, `test_keep_pose_logic.py`).

- [ ] RED: `tests/test_keep_decor_logic.py` gồm: v7 shape/validate; factory seed từ v6 (giữ 6 khoá); editor lines; B1; B2; N1; N2; N3; summary có `decor_layout` / `layout_*`, `version` 7.
- [ ] GREEN: code theo PD-01..PD-06.
- [ ] Chạy test mới + fence (QA-MANIFEST). Commit `feat(v11.17): keep budget v7 - decor layout groups`.

### Task 2: EX-01 + build DEV + receipt

- [ ] Replay chỉ đọc 3 album (bản sao `db3` + checkpoint copies) với v7.
- [ ] `build.cmd` DEV_CANDIDATE, kiểm build-report.
- [ ] Ghi PROGRESS/QA-MANIFEST, commit docs.
