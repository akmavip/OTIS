# OTIS — Ngân sách giữ ảnh theo loạt (hướng C) — Thiết kế

Ngày: 2026-12-08 · Trạng thái: ĐÃ DUYỆT (chủ auto-approve 2026-12-08; plan `docs/superpowers/plans/2026-12-08-otis-v11-8-keep-budget/`, các điều chỉnh khi lập plan ghi ở PD-03/PD-09 của plan) · Phiên bản đề xuất: **v11.8** (nối tiếp v11.7 pool optimization)
Nền: nhánh `v9/update` (tên nhánh cũ, giữ nguyên theo D001), HEAD 362b6f6 = `docs(v11.7): record G5 evaluation receipt`.
Lưu ý tên gọi: "bộ chọn V10" trong tài liệu này là tên module nội bộ `lean_selector_v10.py` (`delivery_selector_version == 4`) đang chạy trong v11.7, không phải phiên bản app.
Contract: `docs/engineering-contract/00-START-HERE.md` v1.1. D liên quan: D004, D005, D006, D007, D010, D011, D012, D013, D015.
Build mode dự kiến cho plan triển khai: DEV_CANDIDATE (chủ tự test GUI và chạy album thật).

## 1. Ý định và lý do

Chủ cần đầu ra khoảng **25–30%** số ảnh. Hiện OTIS chỉ loại ảnh *lỗi*: ảnh không lỗi thì gần như được giữ hết. Bộ 576 ARW (run `[private-id]`) đang có Đạt 427 (74%).

Nguyên tắc giữ ảnh của chủ:
- **Ảnh đi bàn:** phải giữ đủ, từ 90% trở lên.
- **Mỗi khoảnh khắc ở mỗi phông nền:** bắt buộc có ít nhất 1 tấm nếu có ảnh không lỗi.
- **Ảnh cùng khoảnh khắc (cùng loạt):** chỉ giữ những tấm đẹp nhất.
- Không ép cứng 25–30%. Đây là mục tiêu có thể chỉnh, và không được loại lố.

Chủ đã chốt:
- Số tấm giữ mỗi loạt nằm trong **Cài đặt lọc → OTIS mặc định – Ít duyệt**, mặc định **2 tấm/loạt**.
- Chọn **hướng C**: giới hạn mỗi loạt cộng thêm trần phần trăm.

## 2. Hiện trạng (đã kiểm tra trong code và log)

- Bộ chọn V10 (`culling/lean_selector_v10.py`, dùng khi `delivery_selector_version == 4`) có ghi `target_min=25, target_max=30` vào `delivery_summary_v9`, nhưng **không dùng hai số này**. Lý do: nó chỉ bỏ một tấm khi chứng minh được theo từng cặp ảnh (`editorial_pair` ra `ALTERNATIVE`, `_proof` ra `SAFE`). Ở run [private-id]: 1194 cặp ứng viên, 352 cặp `BUDGET_HOLD` chưa được xét, kết quả chỉ bỏ 3 ảnh.
- Giới hạn mỗi cụm đã có trong `SHOOT_DEFAULTS` (`solo_cap`, `duo_cap`, `group_cap`, `static_cap`, `context_gap_s=30`, `context_max_span_s=180`) và trong UI `desktop/profile_editor.py::SHOOT_FIELDS`. Bản chủ đang lưu (`factory_shoot_options_v4`) để tất cả cap = 1, nhưng cũng chỉ áp dụng khi có chứng minh cặp nói trên.
- Loạt trong ảnh chụp màn hình của chủ (sample_198–sample_278, khoảng 127 giây, 13 khung, 1 người, khoảng cách giữa hai khung ≤ 37 giây) đang bị chia thành 4 set nhỏ (`burst_v3.set_id`) và 4 ảnh lẻ, nên giữ 8 tấm.
- Ảnh đi bàn: `table_coverage` đánh dấu 28 ảnh (26 đang Đạt), `table_toast` 26 ảnh.
- Lý do của ảnh bị bỏ được hiển thị qua `core._policy_disposition_base`. Mã `SHOOT_CONTEXT_REDUNDANT` và `DELIVERY_BUDGET` (V1 cũ) đều được tính vào **Lỗi**.

### Mô phỏng ngoài app (chỉ đọc bản sao catalog, NOT_VERIFIED với logic thật)

Mô phỏng chỉ tính trên 427 ảnh đang Đạt. Mục tiêu 25–30% = 144–173 tấm.

| Cách cắt loạt (khoảng cách ≤ 30 giây) | 1/loạt | 2/loạt | 3/loạt |
|---|---|---|---|
| Chỉ theo thời gian | 125 (22%) | 197 (34%) | 254 (44%) |
| Tách khi số người trong khung đổi | 215 (37%) | 292 (51%) | 333 (58%) |

Kết luận:
- Chỉ dùng cap 2/loạt thì không đạt mục tiêu.
- Kết quả phụ thuộc mạnh vào cách nhận diện loạt.
- Vì vậy cần thêm trần phần trăm, và cần hiệu chỉnh cách nhận diện loạt trên chính album này.

Script mô phỏng nằm ở `%USERPROFILE%\AppData\Local\Temp\claude\s\188984936523\scratchpad\cat\` (`dump.py`, `sim.py`). Đây là bằng chứng tạm, không phải receipt.

## 3. Mục tiêu / Không làm / Chống mục tiêu

**Mục tiêu**
1. Có cài đặt "Số ảnh giữ mỗi loạt" (mặc định 2) và "Trần đầu ra" (mặc định 30%, kèm mốc dưới 25% chỉ để báo) trong Ít duyệt.
2. Mỗi loạt có ảnh không lỗi luôn giữ ít nhất 1 tấm, là tấm tốt nhất.
3. Ảnh đi bàn đang Đạt giữ từ 90% trở lên. Mặc định là bảo vệ toàn bộ.
4. Ảnh bị bớt vì ngân sách vào nhóm mới **"Dự phòng"**, tách khỏi Lỗi, và khôi phục được bằng 1 thao tác.
5. Với bộ 576 ảnh, đầu ra dự kiến khoảng 30% (khoảng 170 tấm), cần chủ xác nhận bằng run thật.

**Không làm**
- Không đổi ngưỡng phát hiện lỗi, model, cách chấm nhắm mắt/mờ, logic V10 chứng minh cặp, hay bảng ảnh đi bàn.
- Không bổ sung ảnh Lỗi/Duyệt vào Đạt khi đầu ra dưới 25%. Chỉ báo.
- Không áp dụng cho chế độ Tự động và Thận trọng, hay Gu tùy chỉnh khác Ít duyệt (trừ khi chủ yêu cầu sau).

**Chống mục tiêu** (có chạy nhưng vẫn là thất bại)
- Một khoảnh khắc ở một phông nền mất trắng dù có ảnh không lỗi.
- Ảnh bị bớt nằm lẫn trong Lỗi, khiến chủ không phân biệt được ảnh hỏng với ảnh dư.
- Ảnh chủ đã tự giữ (manual), ảnh bảo vệ ghép cặp (`merge_protected`), ảnh Duyệt bị ngân sách tác động.
- Mở lại phiên cũ mà kết quả bị đổi.
- Cắt sai mà không có lý do hiển thị (thiếu "giữ X thay cho tấm này").

## 4. Các hướng đã xét

| Hướng | Mô tả | Đánh đổi |
|---|---|---|
| A | Chỉ cap N tấm/loạt | Đơn giản, nhưng với bộ này đầu ra 34–51%, không đạt mục tiêu, và dao động theo cách cắt loạt |
| B | Xếp hạng toàn album, giữ đúng X% | Luôn đúng số, nhưng có thể mất trắng khoảnh khắc và bỏ qua cài đặt cap/loạt |
| **C (chủ chọn)** | Sàn 1/loạt + ảnh đi bàn → lấp tới cap/loạt → nếu vượt trần thì bớt dần các tấm thứ 2 trở đi | Đạt mục tiêu khi có thể, không mất khoảnh khắc. Đổi lại phải nhận diện loạt tốt và thêm trạng thái Dự phòng |

## 5. Thiết kế (hướng C)

### 5.1 Vị trí trong pipeline
- Một bước hậu xử lý mới, chạy **sau** `apply_shoot_selector_v10` trong `culling/delivery_context.py::apply_delivery_contexts`.
- Chỉ chạy khi: `delivery_selector_version == 4`, Gu OTIS factory, mode `less_review`, và cài đặt ngân sách bật.
- Chỉ dùng bằng chứng đã có trong record (thời gian, `color_signature`, `phash`, số mặt/vai trò chủ thể, `burst_v3`, điểm xếp hạng). **Không giải mã lại ảnh, không gọi model.** Chi phí O(n log n), có kiểm tra hủy (`should_cancel`).
- Kết quả lưu vào một khóa riêng trong `quality_evidence` (ví dụ `keep_budget_v1`). `core._policy_disposition_base` đọc khóa này giống cách đang đọc `delivery_v9`.

### 5.2 Nhận diện loạt
Một loạt là chuỗi ảnh liên tục theo thời gian chụp, cùng phông nền, cùng nhóm chủ thể. Đề xuất ban đầu (builder hiệu chỉnh ở gate G1):
- Ngắt loạt khi khoảng cách giữa hai khung > `context_gap_s` (đang có, mặc định 30 giây).
- Ngắt khi phông nền đổi rõ (`color_signature`/`phash` vượt ngưỡng hiệu chỉnh).
- Ngắt khi nhóm chủ thể đổi ổn định: 1 người / 2 người / nhóm, có chịu sai số. Ảnh 0 mặt hoặc dao động ±1 người ở ảnh nhóm không được tự ngắt loạt.
- Gộp: các ảnh cùng `burst_v3.set_id` luôn cùng một loạt.

Tiêu chí hiệu chỉnh trên bộ 576 ảnh (chủ xác nhận):
- sample_198–sample_278 phải là 1 loạt.
- Các đoạn đổi phông hoặc đổi người (ví dụ cô dâu đơn sang chụp đôi) phải tách ra.
- Builder xuất danh sách loạt (tên file đầu–cuối, số ảnh) để chủ soát vài loạt mẫu trước khi code phần cắt.

### 5.3 Chọn ảnh trong loạt
- Chỉ xét ảnh có `final_action == keep` sau V10, và không thuộc các nhóm được bảo vệ: override thủ công, `merge_protected`, ảnh đi bàn.
- Thứ tự trong loạt dùng bộ xếp hạng có sẵn (`ranker.rank_group` / `shoot_selector_v3.rank_editorial`: mắt, độ nét, che khuất, biểu cảm, chân dung). Không tạo tiêu chí chấm mới.
- Tấm #1 của mỗi loạt là sàn, không bao giờ bị bớt. Tấm #2..#cap là "phần thêm". Tấm vượt cap vào Dự phòng.

### 5.4 Trần phần trăm
- Mẫu số là tổng số ảnh của phiên (576). Đếm Đạt = sàn + ảnh được bảo vệ + phần thêm.
- Nếu vượt `target_max_percent`: bớt dần phần thêm theo thứ tự "dư nhất trước":
  1. Tấm có độ giống với tấm #1 cùng loạt cao nhất (phash/hình gần trùng).
  2. Nếu bằng nhau thì xét chất lượng tương đối thấp nhất so với #1 của loạt.
  3. Tấm #3 trở đi bị bớt trước tấm #2.
- Khi sàn + bảo vệ đã > trần: giữ nguyên và báo "vượt trần X% vì đủ phủ N khoảnh khắc".
- Khi đầu ra < `target_min_percent`: không làm gì thêm, chỉ báo.

### 5.5 Trạng thái "Dự phòng"
- Lý do mới: `KEEP_BUDGET_RESERVE`. Về giao ảnh/chuyển file, ảnh Dự phòng **không** được xuất (như Lỗi).
- Trên lưới: có chip riêng "Dự phòng N" cạnh Đạt/Duyệt/Lỗi, và **không** cộng vào Lỗi.
- Chi tiết ảnh hiển thị "Dư so với ngân sách · đã giữ <tên file #1>".
- Khôi phục: dùng thao tác Giữ thủ công đang có (override), 1 click. Ảnh được khôi phục không bị ngân sách bớt lại. Undo/redo và lịch sử dùng cơ chế hiện có (D012).
- *(Quyết định của AI, chủ soát lại)* Dự phòng là một lý do loại riêng, có chip riêng, không phải trạng thái thứ 4 trong core. Như vậy không phải đổi mọi chỗ đọc keep/review/reject.

### 5.6 Cài đặt
Trong khu "Cấu hình cụm nội dung" của Ít duyệt (`profile_editor.py`), thêm:
- "Giữ ngân sách đầu ra" (bật/tắt, mặc định bật cho OTIS mặc định – Ít duyệt).
- "Số ảnh giữ mỗi loạt" (1–10, mặc định 2).
- "Trần đầu ra" (%, mặc định 30) và "Mốc dưới để báo" (%, mặc định 25).
- "Ảnh đi bàn giữ tối thiểu" (%, mặc định 90). Bản đầu bảo vệ toàn bộ ảnh đi bàn đang Đạt; con số này chỉ dùng khi sau này cho phép bớt ảnh bàn.

Tương thích:
- Gu/phiên cũ không có khóa ngân sách thì giữ nguyên kết quả cũ khi mở lại (không tự tính lại).
- Kết quả ngân sách chỉ có ở lượt lọc mới hoặc khi bấm "Lọc lại" trên phiên.
- Validate trong `domain/settings.py` theo kiểu `validate_shoot_options`. Lưu theo namespace riêng, không sửa `SHOOT_DEFAULTS` cũ.

### 5.7 Báo cáo
- `delivery_summary` (hoặc summary riêng) ghi: số loạt, sàn, phần thêm, số bị bớt vì cap, số bị bớt vì trần, % cuối, cờ "vượt trần vì phủ khoảnh khắc".
- Dòng trạng thái kết thúc lọc thêm "Ngân sách: giữ X/Y (Z%), Dự phòng N".

## 6. Ràng buộc
- Contract v1.1:
  - AI không chạy GUI/Qt hay album (D004/D005).
  - Catalog/cache của chủ chỉ đọc (D006).
  - Không đổi ngưỡng/model ngoài phạm vi (D007).
  - Kiểm tra non-Qt có mục tiêu (D011).
  - Bảo vệ manual/merge/lịch sử (D012).
- Contract 01 mục 4 cấm "chỉnh ngưỡng để đạt %". Thiết kế này không chỉnh ngưỡng lỗi: nó là tính năng chọn ảnh mới chủ đã yêu cầu. Cần ghi thành quyết định tính năng trong plan.
- Hiệu năng: không thêm truy vấn cặp toàn album, không decode lại ảnh.

## 7. Để lại cho builder (plan triển khai)
- Ngưỡng ngắt loạt theo phông/chủ thể và cách chịu sai số số người: hiệu chỉnh trên bộ 576 ảnh, chủ duyệt danh sách loạt mẫu.
- Chọn độ đo "độ giống với #1" (phash Hamming hoặc `group_embedding` khi có) và cách hòa điểm.
- Vị trí chính xác của chip Dự phòng và chuỗi hiển thị, theo UI hiện có (`review_filters.py`, `issue_presentation.py`, `photo_grid.py`).
- *(Quyết định của AI)* Các cap cũ của V10 (`solo/duo/group/static_cap`) vẫn giữ nguyên ý nghĩa: chỉ dùng cho bước V10 chứng minh cặp. Trên UI, các cap này được gom vào mục "Nâng cao (V10)" để chủ không nhầm với "Số ảnh giữ mỗi loạt".
- Ảnh `LESS_REVIEW_BEST_AVAILABLE` được xét như ảnh Đạt bình thường khi xếp hạng trong loạt. Loạt chỉ có ảnh đi bàn thì sàn đã được thỏa bởi ảnh bàn.
- Đường tính lại khi chủ đổi cài đặt: dùng luồng "Lọc lại" / `workflows/reclassify.py` hiện có, không decode lại ảnh.
- Bản đồ ảnh hưởng chi tiết (G1), QA manifest, checkpoint theo `04-PLAN-TEMPLATE.md`.

## 8. Câu hỏi mở cho chủ (không chặn plan)
- Ảnh Duyệt có tính vào mẫu số/đầu ra không? Đề xuất: không tính vào Đạt, không bị ngân sách tác động.
