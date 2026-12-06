# PROGRESS · V11.4 Full-res zoom preview — checkpoint duy nhất

PLAN_CONTRACT_ACK=v1.1
D áp dụng: D001–D007, D009–D016; D008 dạng phủ định (không HANDOFF_PORTABLE).
Build mode: DEV_CANDIDATE (chỉ ở G4, models chung, không đè EXE gốc).
Superpowers: writing-plans để lập plan; thực thi sau này bằng executing-plans, một agent (D011 ghi đè gợi ý subagent-driven của Superpowers).

## Baseline (G0, 2026-12-06)
- Repo: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING
- Branch: v9/update · HEAD: 524b263 feat(v11.3): improve wedding coverage, motion and direct selection · Upstream: origin/v9/update, ahead 1 (chưa push; không push trong plan này — D015)
- Working tree lúc lập plan: ` M docs/superpowers/plans/2026-12-03-otis-v11-3-quality-coverage-blur-dedup/PROGRESS.md` (không thuộc plan, READ_ONLY) + thư mục plan này (untracked, thuộc plan).
- Đã đọc: AGENTS.md; contract 00, 01, 02, 03, 04, 06, 07; Superpowers skills/writing-plans/SKILL.md.
- Đã đối chiếu source tại baseline: media/thumbnail_service.py, media/thumbnail_cache.py, ui.py, desktop/large_review.py, desktop/detail_dialog.py, desktop/live_photo_preview.py, engine.py (_make_thumbnail), app.py (_decode_source_card, HistoryPreviewWorker), analysis.py (load_rgb, load_raw_sensor_rgb).

## Duyệt
- Owner duyệt PD-01…PD-10 và ra lệnh thực thi ngày 2026-12-06. G2 mở cùng ngày.

## Trạng thái gates
- G0 Preflight: DONE
- G1 Impact: DONE (01-SOURCE-IMPACT-MAP.md, QA-MANIFEST.md)
- G2 Implementation: DONE — Task 1 `e4ad07f`, Task 2 `61af563`, Task 3 `49fcd8c` (commit cục bộ trên v9/update, không push — D015)
- G3 Lean verification: DONE — py_compile 5 file exit 0; `git diff --check` exit 0; `pytest tests/test_full_preview_logic.py` 10 passed (môi trường dưới đây). Không chạy Qt test/full suite theo D011.
- G4 Build DEV_CANDIDATE: DONE — candidate `dist/dev-candidate-de0b59d4f470-13936-10843` (build source commit de0b59d4f470), EXE 170,298,428 bytes, SHA256 [private-digest] (khớp build-report), report status PACKAGE_CONTENTS_VERIFIED, runtime_model_layout=SHARED_CHECKOUT (../../models), không có models/ cạnh EXE, native_gui_smoke=NOT_RUN (việc của owner — D004). Owner đã ủy quyền commit file PROGRESS v11.3 (commit de0b59d) để cây tracked sạch trước build.
- G5 Owner acceptance/log diagnosis: GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED
- G6 Handoff: NOT_APPLICABLE (owner chưa yêu cầu — D008)

## Receipts
- Test: `tests/test_full_preview_logic.py` — 10 passed, 0.49s, exit 0 (chạy 2 lần: sau Task 1 và sau Task 2/3). Lần chạy đầu có 1 test sai kỳ vọng của chính test (cap_dimensions với ngân sách nhỏ hơn ảnh) — đã sửa test, code không đổi; đúng ngân sách D014.
- Môi trường test: `.venv-build\Scripts\python.exe` hỏng (trỏ base Python312 đã bị gỡ). Đã dùng đúng fallback của build.cmd: `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe` + PYTHONPATH=`.venv-build\Lib\site-packages;src`, PySide6 6.9.3, pytest 9.2.0.
- Ghi chú line-ending: source repo dùng CRLF; `git diff --check` chỉ đạt khi các dòng MỚI thêm dùng LF (đã áp dụng riêng cho dòng thêm ở 3 file desktop; dòng cũ giữ CRLF, diff tối thiểu).

## Blockers
- Không còn blocker. G5 chờ owner chạy candidate và nghiệm thu GUI theo QA-MANIFEST; AI đọc timing log (FULL_PREVIEW_DECODE) khi owner gửi/chỉ định.
- Ghi chú môi trường build: hai lần chạy build.cmd qua phiên Desktop Commander thường bị chết giữa chừng (tiến trình bị dọn cùng phiên, log dừng ở hook QtGui); lần chạy detached (breakaway khỏi phiên) hoàn tất bình thường. Lần build sau nên chạy detached hoặc owner tự chạy build.cmd.
