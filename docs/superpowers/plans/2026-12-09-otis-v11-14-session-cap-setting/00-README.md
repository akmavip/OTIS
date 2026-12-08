# OTIS v11.14 — Ô "Tối đa Đạt mỗi phiên tạo dáng" + sửa lệch bảng Thiết lập gu: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (native, một agent theo D011). Các bước dùng checkbox (`- [ ]`).

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07. `PLAN_CONTRACT_ACK=v1.1`. D áp dụng: D001–D004, D007, D009–D016. Không có EX (không chạy lại album).

**Goal:**
- Chủ chỉnh được số Đạt tối đa của một phiên tạo dáng ngay trong Thiết lập gu.
- Bảng Thiết lập gu chỉ hiện và chỉ đổi đúng những thông số mà bước lọc thật sự dùng.

**Architecture:**
- Ngân sách giữ ảnh có bản thiết lập version 4: v3 + `session_cap`, mặc định 6. Thuật toán, marker và tóm tắt vẫn là v3; chỉ con số 6 đọc từ gu.
- Bảng factory mới `factory_keep_budget_v4`, seed một lần từ v3 với `session_cap` 6. Các bảng v1–v3 chỉ đọc.
- Run cũ (snapshot v3) vẫn dùng hằng số 6 → Lọc lại run cũ không đổi.
- Bảng Thiết lập gu: chặn lăn chuột làm đổi số, ẩn các ô V10 không dùng, sửa chữ tóm tắt sai.

**Tech Stack:** Python 3.12, PySide6 (chỉ editor), SQLite. Không thêm thư viện, không thêm model.

**Spec:** chính plan này (Owner scope + G1 findings + PD-01..PD-06).

## Global Constraints

- Contract v1.1 áp dụng đầy đủ.
- Không đổi luật phiên (20 ảnh, 60 s, nhận người, tách cảnh, số ảnh mỗi cảnh), không đổi V10, không đổi ngưỡng nào khác.
- Mặc định 6 → kết quả lọc giữ nguyên cho tới khi chủ đổi.
- Không log tên file, đường dẫn hay vector.

---

## Trạng thái

**APPROVED 2026-12-09** — chủ: "Chỉ là sửa nhỏ, thêm plan và làm liền đi" (kèm yêu cầu kiểm tra kĩ thông số Thiết lập gu).

## Owner scope (2026-12-09)

- "Mỗi phiên tạo dáng giữ tối đa 6 Đạt chỗ nào? sao không thấy có trong thiết lập gu" → "thêm plan và làm liền đi".
- "Nếu tôi muốn 6 → 1 có hợp lí không?"
- "Kiểm tra lại các thông số ở Thiết lập gu có phải là thông số để đem đi lọc không? … chưa đồng bộ … Kiểm tra kĩ nhé" (ảnh chụp: ô "Tối đa ảnh nhóm / cụm (V10)" hiện 10, khung tóm tắt liệt kê dòng đó như thay đổi chưa lưu).

## G1 findings (đã kiểm @ `ff89ac8`)

**Đường đi của thông số (đồng bộ):**
- Gu đã lưu → `ProfileStore.snapshot` → `snapshot_settings` chép `params` sang settings và gắn nguyên snapshot vào `decision_policy`. Lượt mới và Lọc lại (`refilter_saved_run` → `configure_run`) đều dùng gu **đã lưu** đang chọn.
- Run v11.13 `[private-id]` đã lọc bằng: V10 đơn/đôi/nhóm/tĩnh = 1/1/1/1, ngân sách 25–30%, các `params` trùng gu mặc định. DB đang lưu `factory_shoot_options_v4` nhóm = **1**.
- Mọi ô số/chọn/bật trong Thiết lập gu đều có code lọc đọc (dò từng khóa): mắt, mờ, tương tự, nghiêng, vùng tối, cụm người, ý đồ cảnh, vai trò, đại diện, khoảnh khắc, loạt, cạnh khung, 4 cap V10, trần/mốc ngân sách.

**Lệch tìm thấy:**
- L1 — Lăn chuột đổi số: ô số và ô chọn trong bảng không chặn lăn chuột. Cuộn trang khi con trỏ nằm trên ô sẽ đổi giá trị (ô nhóm 1 → 10 chỉ sau vài nấc). Rất có thể là nguồn của số 10 trong ảnh chụp; khung tóm tắt liệt kê dòng đó vì bản nháp khác bản đã lưu.
- L2 — Ô hiện nhưng V10 không dùng: "Thu gọn cùng lượt chụp", "Số ảnh tối đa mỗi lượt" (chỉ gu đời cũ), "Khoảng gián đoạn cụm", "Thời lượng tối đa cụm" (V10 không có ranh giới thời gian; tooltip lại bằng tiếng Anh).
- L3 — Chữ tóm tắt sai: "Mục tiêu tham khảo 25–30% (không ép bỏ hoặc bù ảnh)" trái với ngân sách giữ ảnh (trần thật). Dòng "R2 · Thu gọn theo cụm chụp" khác tên ô "Thu gọn theo cụm nội dung".
- L4 — Hằng số 6 Đạt/phiên không có ô chỉnh (đúng PD-05 của v11.12, nay chủ muốn mở).

**Mô phỏng `session_cap` trên run `[private-id]`** (script `sessioncap_sim.py` trong scratchpad, chạy lại ngân sách với cache SFace chỉ đọc; 8 phiên tạo dáng, 23 cảnh):

| Tối đa / phiên | Đạt | Dự phòng SESSION | Cảnh còn 0 Đạt |
|---|---|---|---|
| 6 (hiện nay) | 413 (24,5%) | 69 | 0 |
| 4 | 407 (24,1%) | 75 | 2 |
| 3 | 403 (23,9%) | 79 | 5 |
| 2 | 397 (23,5%) | 85 | 9 |
| 1 | 390 (23,1%) | 92 | 15 |

- Với 1: mỗi phiên chỉ còn 1 Đạt (ảnh đầu của cảnh nhiều khung nhất). 15/23 cảnh không còn Đạt nào; ảnh vào Dự phòng, bấm Giữ để lấy lại.
- Một số phiên vượt số này khi có ảnh được bảo vệ (giữ tay, ảnh bàn tiệc).
- **Khuyến nghị:** không dùng 1 cho album cưới, vì mất trọn các góc/trang phục khác trong cùng phiên. Nếu muốn gọn hơn, dùng 3–4.

## Quyết định (PD)

- **PD-01:** Thêm `session_cap` vào ngân sách version 4 (`{version 4, enabled, target_max_percent, target_min_percent, session_cap}`), khoảng 1–20, mặc định 6. Ô "Tối đa Đạt mỗi phiên tạo dáng" nằm cạnh trần/mốc. Gu tự tạo có ngân sách cũng dùng version 4 khi lưu từ editor (giữ version cũ nếu gu là v2).
- **PD-02:** `factory_keep_budget_v4` seed một lần từ v3 (+ `session_cap` 6), else defaults. v1–v3 không bị ghi lại. `save_factory_delivery` yêu cầu version 4.
- **PD-03:** Thuật toán v3 giữ nguyên; settings v4 chạy đúng nhánh v3 (marker `keep_budget_v3`, tóm tắt `keep_budget_summary_v3`) và thêm `session_cap` vào tóm tắt. Snapshot v3 dùng 6.
- **PD-04:** Bảng Thiết lập gu: ô số và ô chọn chỉ nhận lăn chuột khi đang có focus (bấm vào ô trước). Lăn chuột ngoài ô vẫn cuộn trang.
- **PD-05:** Gu V10: ẩn 4 ô không dùng (L2). Giá trị cũ vẫn giữ nguyên trong snapshot.
- **PD-06:** Chữ tóm tắt: "R2 · Thu gọn theo cụm chụp" → "Thu gọn theo cụm nội dung". Bỏ câu "Mục tiêu tham khảo 25–30%…" khi gu có ngân sách (dòng ngân sách đã ghi số thật). Tooltip ngân sách nhắc giới hạn phiên.

## Acceptance

- B1: Gu mặc định (6) → kết quả lọc giống v11.13 (test: v3 và v4 cap 6 cho cùng marker).
- B2: Đổi ô thành 1 rồi Lọc lại → mỗi phiên tạo dáng ≤ 1 Đạt tự động (chủ kiểm GUI; mô phỏng 390 Đạt).
- B3: Lăn chuột trên bảng không đổi số khi chưa bấm vào ô (chủ kiểm GUI).
- B4: Gu V10 không còn hiện 4 ô L2; khung tóm tắt không còn câu "không ép".
- Hard negatives: N1 Lọc lại run cũ (snapshot v3) không đổi. N2 bảng v1–v3 không bị ghi. N3 `session_cap` ngoài 1–20 bị từ chối.

## Tasks

- [ ] Task 1 — Ngân sách v4 + factory v4 + `session_cap` vào phiên. Test: `tests/test_keep_session_logic.py` thêm `test_session_cap_from_settings`, `test_validate_keep_budget_v4_shape`, `test_factory_v4_seeds_from_v3`; sửa fence v3 → v4 nơi cần.
- [ ] Task 2 — Editor: ô mới, chặn lăn chuột, ẩn ô L2, sửa chữ. Test không Qt: `delivery_lines`/`keep_budget_lines` trong `tests/test_keep_session_logic.py` (`test_editor_text_matches_budget`).
- [ ] G3 lean verify, commit. G4 build DEV. G5 chủ duyệt GUI.
