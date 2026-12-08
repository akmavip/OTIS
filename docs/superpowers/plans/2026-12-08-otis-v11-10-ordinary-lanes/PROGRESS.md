# v11.10 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `999bc78`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đọc lại AGENTS.md và contract 00/01/02/03/04/06/07.
  - Git: HEAD `999bc78`, upstream `origin/v9/update` (+6 local), untracked `1`.
- [x] G1 Impact: DONE 2026-12-08. Xem `01-SOURCE-IMPACT-MAP.md` và G1 findings trong 00-README.
- [x] Owner approval: APPROVED 2026-12-08 (PD-01..PD-10, EX-01), lệnh chủ "Duyệt, thực thi".
- [x] Task 0 Probe baseline C0/C1: C0 384,1 s tuần tự, C1 72,9 s trúng cache 96/96 (HEAD `91137d4`, code = `999bc78`).
- [x] G2 Implement (Task 1–3): `b734190` (lần thử 1, không cần lần 2).
- [x] G3 Lean verify: RED 7 failed đúng lý do → GREEN 25 passed (7 mới + 18 fence); `py_compile`, `git diff --check` sạch.
- [x] G4 Build DEV: BUILD_PASS `dist\dev-candidate-b4c2f322e58d-27101-13835` từ `b4c2f32` (code = `b734190`), sha256 [private-id]…cdd6 khớp report.
- [x] G5 Probe D1/D2 + report: D1 −47%, D2 −20%, 96/96 = C0, D2 0 worker result. GUI_PENDING_OWNER; PERFORMANCE máy 64 GB = NOT_TESTED.
- [x] G6 Local commits only; không push, không handoff.

## Receipts
- Ruling: dòng mới trong `stream_analysis.py` (file lẫn CRLF/LF) viết bằng LF, giữ nguyên byte dòng cũ (tiền lệ v11.9).
  - Nếu sai: chỉ là vấn đề thẩm mỹ, `git diff --check` sạch.
- Ruling: harness probe thêm `-Mode ordinary` / `-Warm`, sửa `compare_probe_tmp.py` chọn trace mới nhất theo mtime (trước đây lấy theo thứ tự glob) và in thêm mode/worker/lookup/probe.
  - Lượt C1 cũ vẫn đúng trace (72,9 s khớp `report.json`).
- Ruling: D2 nhanh hơn C1 20% là quan sát, chưa tách nguyên nhân. Nhiều khả năng do `SceneStream` (PD-07) gom cảnh song song.
  - Nếu sai: không ảnh hưởng kết quả (96/96 giống nhau).
- Final review: self-review (một agent, D011). Đã xét:
  - Cổng FRESH tương đương điều kiện cũ.
  - Generator `score_batch` được mồi: đóng sớm vẫn bỏ (abandon) các seq đã nạp.
  - Ảnh `pair_conflict` vẫn đi tuần tự.
  - Store không có chữ ký đo thì không thăm dò (gửi hết cho lane, như FRESH).
  - Cancel trong lúc băm làm tắt executor.
  - Không phát hiện Critical/Important.
