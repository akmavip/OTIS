# v11.12 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · D001–D004, D007, D009–D016 (+ D005/D006 chỉ theo EX-01/EX-02 nếu duyệt) · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `2d48e19`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đọc AGENTS.md, contract 00, 01, 02, 03 (phần định nghĩa và DEV), 04, 06, 07.
  - Git `v9/update` @ `2d48e19`, ahead 14 / behind 0, untracked `1` (không đụng).
  - Tooling build không đổi kể từ `bd43134`; BUILD_PASS gần nhất ở `153eb99`.
- [x] G1 Impact: DONE 2026-12-08. `01-SOURCE-IMPACT-MAP.md` + G1 findings và mô phỏng trong 00-README.
- [ ] Owner approval: PD-01..PD-12, EX-01, EX-02 — PENDING.
- [ ] G2 Implement (Task 1–3)
- [ ] G3 Lean verify
- [ ] G4 Build DEV
- [ ] G5 Run + owner
- [ ] G6 Local commit / dọn `g1_vectors.json`

Statuses:
- CODE_NOT_STARTED · TARGETED_LOGIC NOT_TESTED · BUILD NOT_RUN.
- GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED.

## Receipts

- (G1 2026-12-08) Dữ liệu đọc: bản sao catalog `mcp-workspace\run1689-v1111\catalog-copy\sessions-v3.db` (run `[private-id]`); trace `%LOCALAPPDATA%\OTIS_CULLING\diagnostics\v9-[private-id].jsonl`.
- (G1) Spike SFace ngoài app, chỉ đọc ảnh `[dataset]`, dùng YuNet + SFace trong `models/`, cắt mặt theo `SFaceAdapter.vector`.
  - 621 ảnh SOLO/DUO, 775 mặt, 80 thiếu vector, 167 s (gồm decode bằng script).
  - Script và kết quả trong scratchpad `%USERPROFILE%\AppData\Local\Temp\claude\s\451324073293\scratchpad\`: `sface_spike.py`, `g1_vectors.py`, `g1_sim.py`, `g1_sim2.py`, `g1_vectors.json` (vector, xóa ở G6), `sheet_1230.jpg`, `sessions.jpg`, `faces_2530.jpg`.
- Quyết định chủ 2026-12-08 (trong phiên):
  - 1–2 ảnh mỗi người mỗi chỗ;
  - luật áp cho cả app, phải tránh conflict với ảnh in, tượng, mặt mờ, người nền;
  - bỏ "cô dâu nhiều hơn" khỏi plan này;
  - dùng lại roster + `solo_cap`/`duo_cap`, không đồ thị toàn album.
