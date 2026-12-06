# QA Manifest · V11.4 Full-res zoom preview

Nguồn QA duy nhất của plan này (theo [04-PLAN-TEMPLATE](../../../engineering-contract/04-PLAN-TEMPLATE.md) và [02-LEAN-QA-LOGS](../../../engineering-contract/02-LEAN-QA-LOGS.md)). Nguyên tắc: AI chỉ chạy non-Qt cho logic đã đổi; GUI/hiệu năng do owner chạy thật, AI đọc logs. Không full suite, không Qt test, không benchmark, không chạy album (D004, D005, D011). Ngân sách xử lý lỗi theo D014.

## Selectors AI được chạy

| Selector / bằng chứng | Kích hoạt | Ngân sách | Trạng thái | Vì sao cần |
| --- | --- | --- | --- | --- |
| AST parse các file Python đã sửa + `git diff --check` | Mỗi batch sửa code | ≤60s | DONE — py_compile exit 0, diff --check exit 0 (2026-12-06) | Cú pháp/khoảng trắng; không phóng Qt |
| `pytest tests/test_full_preview_logic.py -q` (non-Qt: `required_side`, `true_zoom_percent`, `needs_full_frame`, chọn nguồn decode trên fixture JPEG nhỏ tự sinh ở thư mục tạm) | Task 1, và lại sau Task 2 nếu chữ ký hàm thuần đổi | ≤120s | DONE — 10 passed (2026-12-06) | Bất biến logic thuần duy nhất plan này tạo ra |
| `git status --porcelain` + `git diff --stat` đối chiếu Impact Map | Cuối G2, trước G4 | ≤30s | DONE — diff đúng 3 file trong map + module/test mới; file lạ v11.3 không bị stage | Chứng minh không sửa ngoài rào; file lạ của v11.3 không bị stage |
| `build.cmd --check` | G4, trước build | ≤120s | NOT_REQUESTED | Kiểm interpreter/PyInstaller/đường dẫn candidate theo 03 |
| Build DEV_CANDIDATE qua `build.cmd` + kiểm layout (không `models/` cạnh EXE, có build-report, ghi SHA256 EXE) | G4, sau code hoàn tất và commit sạch phần code | bounded theo 03 | NOT_REQUESTED | DEV dùng models chung, không đè EXE gốc (D002, D003) |

Không selector nào khác được chạy nếu chưa cập nhật manifest này kèm lý do.

## Nghiệm thu (acceptance facts + hard negatives)

1. **JPG zoom thật:** mở JPG ~7000px ở Chi tiết, bấm 100% → frame hiển thị có cạnh dài = cạnh dài gốc; nhãn zoom = 100% thật (PD-07); crop vùng mắt nét tương đương mở file bằng trình xem ngoài (owner phán quyết).
2. **RAW hết fallback:** mở ARW (bộ 576) ở Chi tiết → T1 là bản 1600 (không còn 450); zoom 100% → T2 từ JPEG nhúng hoặc sensor (PD-06), log có `FULL_PREVIEW_DECODE` với pixels tương ứng.
3. **Xem lớn:** vào LARGE → ảnh hiện T0 ngay, sau đó tự nét lên ở T1 1600 mà không cần thao tác thêm.
4. **Hard negative — stale frame:** đang chờ T2 mà chuyển ảnh → frame của ảnh cũ không bao giờ hiện lên ảnh mới (generation guard).
5. **Hard negative — nguồn đổi:** file nguồn bị thay giữa lúc decode → kết quả bị bỏ, dialog về đường `_source_stale` hiện hành, không hiện frame sai.
6. **Hard negative — đóng dialog khi đang tải T2:** đóng ngay lúc "Đang tải ảnh gốc…" → app thoát/đóng bình thường, không treo, không crash; owner lặp lại nhiều lần (bất biến vòng đời Qt).
7. **Không regression hiển thị/phân tích:** `thumbnail_png`, kết quả lọc, counts/reasons ở gallery giữ nguyên — bảo chứng bằng rào READ_ONLY ở Impact Map (engine/app/thumbnail service không sửa), không bằng chạy lại album.
8. **Trần tài nguyên:** tại một thời điểm tối đa 1 full frame ở pane chính (PD-10); chuyển ảnh liên tục khi zoom không làm RAM tăng tích lũy (owner quan sát Task Manager, ghi nhận vào PROGRESS).

## Checklist GUI cho owner (G5)

- [ ] Mở 1 JPG lớn → Chi tiết → Fit: hiện nhanh như trước; zoom +/Ctrl+wheel quá fit và bấm 100%: có dòng "Đang tải ảnh gốc…" rồi ảnh nét lên, pan/zoom không nhảy.
- [ ] Mở 1 ARW từ bộ 576 → lặp lại các bước trên; soi crop vùng mắt ở panel bằng chứng.
- [ ] Chế độ Xem lớn (LARGE): ảnh tự nét lên sau khi mở; chuyển ảnh liên tục không nhấp nháy sai ảnh.
- [ ] Chuyển ảnh ngay khi đang "Đang tải ảnh gốc…" (lặp ≥5 lần); đóng dialog khi đang tải (lặp ≥5 lần).
- [ ] So sánh hai ảnh (peer): peer vẫn hiện bình thường ở T1.
- [ ] Ghi lại: ảnh nào, thao tác nào, kết quả mong đợi vs thực tế, screenshot nếu có lỗi.

## Lượt đo hiệu năng của owner (G5)

- Bật biến môi trường `OTIS_CULLING_TIMING_LOG=<file jsonl>` rồi mở candidate, thực hiện: 1 JPG zoom 100%, 1 ARW zoom 100%, vào Xem lớn 3 ảnh.
- AI đọc đúng file log đó: các mark `FULL_PREVIEW_DECODE` (elapsed_ms, pixels, tier, format) và `THUMBNAIL_DECODE` hiện hữu; đối chiếu run/commit của candidate trong PROGRESS.md.
- Mục tiêu quan sát (không phải PASS do AI tuyên bố): T2 JPG < 2,5s, T2 RAW < 5s trên máy owner; T1/fit không chậm hơn baseline cảm nhận của owner. Số đo thật ghi vào PROGRESS.md kèm trạng thái PERFORMANCE_OBSERVED / NOT_VERIFIED theo 02.

## Trạng thái báo cáo (theo 02, cập nhật ở PROGRESS.md)

CODE: CODE_COMPLETE (e4ad07f, 61af563, 49fcd8c) · TARGETED_CHECKS: TARGETED_LOGIC_PASS · BUILD: BUILD_PACKAGE_VERIFIED (candidate de0b59d4f470-13936-10843) · GUI_OWNER: GUI_PENDING_OWNER · REAL_RUN: EFFECTIVENESS_NOT_TESTED · PERFORMANCE: PERFORMANCE_NOT_TESTED
