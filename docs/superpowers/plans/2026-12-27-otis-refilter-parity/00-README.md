# Tối ưu Lọc lại và đối chiếu với Phân tích mới

[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE
[Phạm vi mã](01-SOURCE-IMPACT-MAP.md) · [Kiểm thử và nghiệm thu 576 RAW](QA-MANIFEST.md) · [Tiến độ](PROGRESS.md)

**Yêu cầu của chủ máy** — Tối ưu Lọc lại, giữ kết quả như Phân tích mới, kiểm chung Thiết lập Gu và kế thừa Gu trên 576 RAW khi hoàn thành. Kế hoạch này nối tiếp [sửa kế thừa Gu](../2026-12-27-otis-gu-inheritance/00-README.md). Chủ máy đã duyệt triển khai và build EXE để tự test 576 RAW. Khi triển khai, một người thực hiện lần lượt theo `executing-plans`, tự rà một lần, theo quy tắc repo về QA và quyền Git.

**Mốc G0** — Nhánh `overnight/2026-12-27-quality-perf`, HEAD `8da04bf56659853e625759d42949e50ac8467070`, cây sạch trước khi viết. Upstream `origin/overnight/2026-12-27-quality-perf` ở `f3f1f17`, sau máy hai commit. Giữ cả hai commit. Không push, merge, tạo worktree, cài thêm thư viện hoặc dùng lại quyền build của lần trước.

**Thiết kế** — Python 3.12.10, SQLite, worker và cache RAM hiện có. Xác minh đầu vào trước khi tái sử dụng. Dùng lại từng phần tính toán đã xác minh, chạy các bước còn lại bằng hàm sản phẩm hiện hành. Không đổi ngưỡng, model, Gu mặc định, thuật toán chọn ảnh, định dạng catalog hoặc dữ liệu phiên cũ.

## Tiêu chí bắt buộc

- So cùng tập và thứ tự ảnh, tệp đi kèm, bản chạy, model, cách tiền xử lý, nguồn, Gu hiệu lực, chế độ và trạng thái người dùng. Chuẩn là **Phân tích mới** có bằng chứng đo mới, không phải một lượt Lọc lại khác. Mọi ảnh phải khớp trạng thái, lý do, thành viên nhóm, đại diện, ảnh thay thế, dự phòng và bảo vệ. Lệch một ảnh là FAIL. Tổng số khớp chưa đủ.
- Gu nhân bản có cùng giá trị phải cho cùng quyết định. Khi đổi Gu thực sự, so với phân tích dùng **Gu đích**. Không lấy kết quả Gu cũ làm chuẩn. Lưu đúng tên, ID và phiên bản riêng của Gu đích. Không loại ID khỏi chữ ký bảo vệ.
- Phân tích mới độc lập bỏ lựa chọn cũ. Đối chiếu tự động trước khi có sửa tay. Sau đó thử riêng khóa tay, cặp ghép và lịch sử với cùng trạng thái ban đầu. Không xóa quyết định thật để tạo phép so.
- Thiếu bằng chứng, nguồn đổi hay phiên cũ không tương thích thì không công bố kết quả tương đương. Phân biệt mất cache tăng tốc với mất số đo cần thiết. Bảo toàn phiên hiện tại khi không thể xác minh.
- Nhanh hơn chỉ được ghi nhận khi kết quả đúng và thời gian từ bấm đến lưu/thông báo giảm trên ca so được. Không đặt tỷ lệ giữ hay thời gian giả định làm mục tiêu chất lượng.

## Các bước thực hiện

### G0–G1 · Kiểm lại phạm vi

- [x] Đọc hợp đồng, kế hoạch Gu, Git, mã, [số đo Phase 10](../../../overnight-2026-12-27/PHASE-10-QC.md) và lập bản đồ tác động.
- [x] Khi bắt đầu sửa mã, kiểm tra lại HEAD, upstream, trạng thái và thay đổi đồng thời. Dùng nguồn có bản sửa Gu. Nếu khác mốc, đối chiếu từng đường gọi trước khi tiếp tục.

### G2.1 · Tạo phép đối chiếu trước khi tăng tốc

- [x] Viết ca T1 trong manifest. Hai ảnh tráo nhãn dù tổng số bằng nhau, hoặc chỉ khác đại diện, phải bị phát hiện.
- [x] Tạo hàm thuần `decision_snapshot(records, settings)` trong `diagnostics/refilter_parity.py` trả bản ghi chuẩn hóa theo khóa ảnh. Tách nhận dạng cấu hình khỏi kết quả. Kiểm tra ID trùng, thiếu, thừa trước khi lập bảng. Chốt danh sách trường trong manifest.
- [x] Nối vào đường lưu thành công của phân tích, lọc lại và áp dụng Gu trong đợt QA. Giữ bản chuẩn độc lập trước lượt tiếp theo vì Lọc lại cập nhật cùng run ID. Gắn từng lần bấm với trace riêng. Không ghi ảnh, đường dẫn, vector hoặc bí mật. Lỗi thu chứng cứ làm phép so NOT_VERIFIED, không làm hỏng giao dịch.
- [x] Kiểm tra khác biệt sau gom nhóm. Phân tích mới còn gọi `stage_review_plans`, `resolve_manual_choices` và `reconcile_delivery` trước lưu. Chỉ dùng chung bước còn thiếu khi đã có ca tái hiện và chứng minh không chạy hai lần hoặc tạo lại lựa chọn tay.

### G2.2 · Ngăn dùng dữ liệu thiếu hoặc sai

- [x] T2. Bổ sung `SourceFamilyScope.matches_all(records, *, cancel)` cho **toàn phiên**. Dùng cùng lần quét để kiểm cả hai chiều tập ảnh chính, cặp đi kèm và xung đột. Giữ `matches` kiểm tập con cho thao tác ghép tay. Ảnh độc lập mới thêm phải làm mất hiệu lực đường nhanh kể cả khi số lượng hiển thị còn cũ.
- [x] T3. Theo dõi nhu cầu bằng chứng thực tế tại nơi so cặp, nhận diện, chọn đại diện và hạn mức. Phân biệt không có khuôn mặt hợp lệ hoặc luật chủ động bỏ qua với mất vector cần dùng, thiếu preview V10, lỗi đọc hoặc sai phiên bản. Không coi thiếu dữ liệu là hai ảnh khác nhau.
- [x] Nếu chỉ mất cache RAM, chạy lại đầy đủ từ số đo hợp lệ. Nếu thiếu thumbnail, chỉ phục hồi bằng đường nguồn đã xác minh và đúng kiểu ảnh phân tích. Nếu không tái tạo được bằng chứng cần thiết, dừng trước ghi và nêu lý do cần phân tích mới. Không tự suy ra v4 từ Gu, không dùng thumbnail gallery thay bằng chứng V10.
- [x] Tách trường hợp không thể đối chiếu khỏi hủy và lỗi kỹ thuật. Giữ hợp đồng `True/False/None` của `refilter_saved_run`. `False` hiện có thể khởi động phân tích thường có cache. Không gọi đó là phân tích độc lập. Nếu cần đo mới hoặc có nguy cơ mất khóa tay, giữ phiên và hướng tới lệnh Phân tích mới do chủ chọn. Thử và Áp dụng cũng không ghi kết quả thiếu căn cứ.

### G2.3 · Tối ưu theo phần thay đổi

- [x] T4. Trong `culling/preview_budget.py` tạo `refilter_path(previous, target, *, verified)` chọn nhánh theo bảng. Mặc định tính đầy đủ khi gặp trường chưa biết. Trước hết tạo mốc từ lần lọc lại đầy đủ đã xác minh. Không nhận trực tiếp kết quả Thử làm kết quả chính thức.

| Thay đổi | Tái sử dụng và tính lại |
|---|---|
| Không đổi cấu hình, đúng phiên và trạng thái | Dùng mốc trước Fit đã kiểm để chạy phần kết thúc như dòng dưới. Nếu không có Fit, dùng mốc trước giới hạn hợp lệ hoặc tính đầy đủ. Không trả ngay kết quả đang hiển thị. |
| Cùng Gu, chỉ đổi đích phần trăm, số lượng hoặc khoảng, có mốc trước Fit hợp lệ | Sao tách dữ liệu trước Fit, chạy lại `finish_fit` gồm bù đại diện v9 và kiểm liên kết cuối. Không áp Fit chồng lên kết quả đã cắt. |
| Đổi giới hạn ảnh đơn, đôi, nhóm, tĩnh hoặc dáng | Khôi phục dữ liệu trước giới hạn khi đủ chứng cứ. Chọn lại V10, lập lại chữ ký, phủ bàn và ngân sách theo thứ tự gốc. Đổi tập ứng viên phải tính lại phần phụ thuộc. |
| Gu NEW, nhân bản hoặc đổi tên | Chỉ chia sẻ số đo bất biến có khóa khớp. Áp lại Gu đích, lý do, chữ ký, lựa chọn và hạn mức. Không dùng chung bản ghi quyết định theo tên Gu. |
| Đổi luật, độ nhạy, chế độ, thời gian gom cảnh, khóa tay hay ghép | Bỏ mốc quyết định liên quan, chạy phân loại và gom nhóm đầy đủ trên số đo tương thích. Nếu phép đo phụ thuộc thiết lập đã thay đổi thì yêu cầu đo mới. |
| Phiên cũ, nguồn hoặc model thay đổi | Áp G2.2. Mở lịch sử chỉ đọc, không tự di trú. |

- [x] T5. Khóa mốc theo run, generation, revision, trạng thái tay/ghép, dấu vân tay tập nguồn và thứ tự, cấu hình hiệu lực, phiên bản đo và ngữ cảnh, chữ ký model và dữ liệu phụ trợ. Với DINO/ORB, thêm định danh pixel chuẩn, vùng cắt, loại đặc trưng và phiên bản xử lý. Chỉ giữ dữ liệu bất biến trong RAM có giới hạn. Thiếu RAM thì bỏ cache. Không thay schema hay tự mở rộng ngân sách bộ nhớ.
- [x] Tận dụng `PreviewBudget` và `QuantityPreview` với mốc riêng có nguồn gốc đã kiểm. Sau commit, chỉ gắn mốc sang revision mới khi đầu vào liên quan không đổi. Nếu không chứng minh được, hủy mốc. Không nới kiểm tra của `config_key`, `session_key` hoặc chữ ký V10 để ép trúng cache.
- [x] Giữ SHA-256 theo cặp RAW. Có thể dùng lại chứng cứ `SourceProof` còn hiệu lực khi đúng tập tệp và giữ khóa tới commit. Nếu hết hạn hoặc thiếu khóa thì băm lại. Không chỉ dựa vào kích thước và mtime. Không giữ khóa tệp giữa các lần lọc.
- [x] T6. Kiểm lại phiên, Gu, nguồn, model và revision trước ghi nguyên tử. Hủy, đổi phiên hay xung đột phải bỏ kết quả tạm, giải phóng tài nguyên và giữ trạng thái cũ. Đối chiếu sau mở lại, bộ đếm, lý do, đại diện và danh sách dự kiến chuyển ảnh.

### G3–G6 · Kiểm chứng và giới hạn

- [x] G3 chạy đúng [manifest](QA-MANIFEST.md), tự rà phạm vi một lần. Nhánh nhanh sai thì vô hiệu hóa nhánh đó, giữ kiểm tra đầy đủ và lưu ca sai đầu tiên.
- [ ] G4 đã được yêu cầu. Trước đợt nghiệm thu cần bản chạy chứa cả hai thay đổi. Đã duyệt triển khai, commit cục bộ phục vụ build và DEV_CANDIDATE theo hợp đồng 03. Xác nhận bằng build-report.json cạnh EXE mới. Không dùng EXE cũ làm bằng chứng cho tối ưu mới.
- [ ] G5 kiểm chung Gu và Lọc lại trong một đợt 576 RAW sau khi hoàn tất triển khai. Chủ máy thao tác GUI, AI đối chiếu log và snapshot đúng phiên. G6 không có yêu cầu bàn giao.

### Sửa lỗi SFace sau G5

Chủ yêu cầu sửa, build DEV_CANDIDATE và test GUI lại trên bộ 576 RAW. Giữ mục tiêu tương đương ở trên. Chỉ chấp nhận trường hợp không có vector đã xác minh trong phiên, không nới ngưỡng hay suy diễn cho phiên cũ. Căn cứ, tệp và kiểm tra trong bản đồ, manifest và checkpoint cùng thư mục.

### Tối ưu xác minh nguồn sau G5 SFace

Yêu cầu mới của chủ máy chỉ thay lịch đọc SHA-256 khi Lọc lại. Giữ SHA-256 đầy đủ từng tệp trong từng lượt và giữ kiểm tra danh tính, tệp đi kèm, mô hình, thứ tự, hủy và giao dịch. Mốc 809e79a. Chủ duyệt commit cục bộ, DEV_CANDIDATE và GUI 576 RAW trong phiên riêng. Bản đồ và manifest bổ sung dưới mã T2H.

### T2I · Điều chỉnh số luồng kiểm nguồn theo lượt đọc thực

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE. Chủ yêu cầu tối ưu tiếp và giữ kết quả, duyệt commit cục bộ, build và GUI 576 RAW biệt lập. Mốc a297608 trên overnight/2026-12-27-quality-perf, upstream f3f1f17, chỉ 7 dòng checkpoint G4–G5 chưa commit. G0–G6 và T2H vẫn áp dụng với ngoại lệ lịch đọc T2I cho Lọc lại RAW lớn. Dùng hai phần đầu của chính lượt xác minh để đo khả năng đọc. Chỉ tăng mức song song khi có bằng chứng, giữ nguyên SHA-256 đầy đủ và mọi phép kiểm sau đó. Không thay thuật toán phân tích, cache, Gu, model hay dữ liệu thật. Không push hoặc bàn giao.
