# v11.9 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `4cc309c`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đã đọc AGENTS.md và contract 00/01/02/03/04/06/07.
  - Git: HEAD `4cc309c`, upstream `origin/v9/update` (+3 local), untracked `1`.
- [x] G1 Impact: DONE 2026-12-08. Xem `01-SOURCE-IMPACT-MAP.md` và G1 findings trong 00-README.
- [x] Owner approval: AUTO-APPROVED 2026-12-08 (PD-01..PD-10, EX-01), theo lệnh chủ "Tự động duyệt phương án lần này vì nó đang là feature mới".
- [x] G2 Implement (Task 1–3): `fd268cd` (lần thử 1), `0c9251f` (lần thử 2, D014 lần cuối).
- [x] G3 Lean verify: 18 passed (11 mới + 7 fence) trên `0c9251f`; `git diff --check` sạch.
- [x] G4 Build DEV: BUILD_PASS `dist\dev-candidate-0c9251fe6e1c-15707-32005` từ `0c9251f`, sha256 [private-id]…d3d3 khớp report. Bản `fd268cd` bị thay thế, không xoá.
- [x] G5 Probe A/B1–B4 + report (`probe-v119\REPORT-PROBE-V119.md`): B3/B4 nhanh hơn A 18,8–20,2%, 96/96 = A. GUI_PENDING_OWNER; PERFORMANCE máy 64 GB = NOT_TESTED.
- [x] G6 Local commits only; không push, không handoff.

## Receipts
- Ruling: probe dùng hardlink thay vì sao chép ảnh.
  - Lý do: ổ C chỉ còn ~10,8 GB; app chỉ đọc nguồn (`load_rgb` "never writes source"; không chạy chuyển ảnh trong probe).
  - Nếu sai: một thao tác ghi vào hardlink sẽ ghi vào ảnh gốc. Không có đường ghi nào trong probe.
- Ruling (D014, lần thử 2): admission dùng p90 RSS trung bình theo thời gian mỗi ảnh thay cho p90 đỉnh mỗi ảnh; đỉnh vẫn chừa cho k=2 lane.
  - Lý do: B1 cho thấy mọi ảnh RAW chạm đỉnh ~0,97 GiB rất ngắn, nên lần thử 1 chỉ nhanh hơn 4%.
  - Nếu sai: nhiều lane cùng lên đỉnh sẽ làm RAM tụt. Có chốt MEMORY_PRESSURE (<max(1 GiB, 5%)) bỏ lane ngay. B3/B4 thấp nhất 4,77 GiB, còn xa ngưỡng.
- Ruling: file nguồn có cả CRLF lẫn LF; dòng mới viết bằng LF, giữ nguyên byte của dòng cũ.
  - Lý do: tránh diff toàn file.
  - Nếu sai: chỉ là vấn đề thẩm mỹ, `git diff --check` sạch.
- Ruling: B2 seed_miss là lỗi harness (BOM do PowerShell). Đã sửa harness bằng Copy-Item; app đọc `utf-8-sig`.
  - Nếu sai: hồ sơ có BOM sẽ bị bỏ qua và app chạy như lần đầu (an toàn).
- Final review: self-review (một agent, D011). Đã xét: double count RSS (owned = Σ rss_now), seed sai media (spike tự tăng theo số pixel), chốt áp lực RAM, profile cần ≥8 mẫu. Không còn phát hiện Critical/Important.
