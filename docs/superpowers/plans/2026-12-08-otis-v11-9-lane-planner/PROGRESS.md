# v11.9 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `4cc309c`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đã đọc AGENTS.md và contract 00/01/02/03/04/06/07.
  - Git: HEAD `4cc309c`, upstream `origin/v9/update` (+3 local), untracked `1`.
- [x] G1 Impact: DONE 2026-12-08. Xem `01-SOURCE-IMPACT-MAP.md` và G1 findings trong 00-README.
- [x] Owner approval: AUTO-APPROVED 2026-12-08 (PD-01..PD-10, EX-01), theo lệnh chủ "Tự động duyệt phương án lần này vì nó đang là feature mới".
- [ ] G2 Implement (Task 1–3)
- [ ] G3 Lean verify
- [ ] G4 Build DEV
- [ ] G5 Probe A/B1/B2 + report; owner GUI/log máy 64 GB pending
- [ ] G6 Local commits (no push / no handoff)

## Receipts
- Ruling: probe dùng hardlink thay vì sao chép ảnh.
  - Lý do: ổ C chỉ còn ~10,8 GB; app chỉ đọc nguồn (`load_rgb` "never writes source"; không chạy chuyển ảnh trong probe).
  - Nếu sai: một thao tác ghi vào hardlink sẽ ghi vào ảnh gốc. Không có đường ghi nào trong probe.
