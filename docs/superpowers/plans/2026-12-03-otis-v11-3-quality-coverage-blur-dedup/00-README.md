# OTIS V11.3 — Giữ đủ ảnh mời bàn, bắt rung nặng và giảm ảnh trùng

[Shared Execution Contract v1.1](../../../engineering-contract/00-START-HERE.md) · [An toàn nguồn](../../../engineering-contract/01-SOURCE-SAFETY.md) · [QA và log](../../../engineering-contract/02-LEAN-QA-LOGS.md) · [Build](../../../engineering-contract/03-BUILD-HANDOFF.md) · [Template](../../../engineering-contract/04-PLAN-TEMPLATE.md) · [Audit](../../../engineering-contract/05-V5-V9-AUDIT.md) · [Decision Registry](../../../engineering-contract/06-DECISION-REGISTRY.md) · [Review Gates](../../../engineering-contract/07-REVIEW-GATES.md).
PLAN_CONTRACT_ACK=v1.1. Áp dụng D001–D016 và AGENTS.md. Một agent, một checkpoint.

**Trạng thái** Owner đã duyệt thực thi. P1a gợi ý đoạn mời bàn để owner xác nhận và áp quy tắc theo đôi chính. P1b gộp cùng bàn được hoãn. P2 và phần đối sánh có đủ điều kiện của P3 đã triển khai, xem checkpoint.
**Mục tiêu** Giữ ảnh mời bàn có thể dùng được sau khi owner xác nhận đoạn. Bắt rung nặng trên toàn ảnh, kể cả ảnh không có mặt. Giảm ảnh cùng nội dung khi có một ảnh thay thế trực tiếp tốt hơn.
**Baseline Git** `v9/update` tại `6070181fe16a39496f8a074a9c856a1178ee22d4`, cùng `origin/v9/update`, checkout sạch trước khi viết plan. Bằng chứng RAW 576 từ EXE source `[private-id]`; HEAD hiện chỉ thêm receipt docs so với source này.
**Build mode** `DEV_CANDIDATE` theo yêu cầu ngày 04/12, dùng commit source đã kiểm và models checkout. QA GUI, album và hiệu năng do owner thực hiện.
**Phạm vi áp dụng** Workflow 3, selector 4, factory OTIS mặc định · Ít duyệt, RAW_ONLY. P2/P3 dùng bằng chứng có phiên bản trên phiên mới. P1a có thể áp dụng cho phiên RAW đã lưu khi owner xác nhận ngay trong phiên đó. Các Gu khác, JPG/JPG+RAW, V12 Research, model/provider và ngưỡng cũ thuộc đường hiện hành. Mở rộng ngoài RAW_ONLY cần bằng chứng riêng và quyết định owner.
**QA/owner** [QA Manifest](QA-MANIFEST.md) là nguồn duy nhất cho selectors và giới hạn. Owner xác nhận nhãn clip kiểm chứng, nghiệm thu GUI và chạy thật. [PROGRESS.md](PROGRESS.md) là checkpoint duy nhất.
**Căn cứ** [Độ khả thi và bằng chứng](02-FEASIBILITY-AND-EVIDENCE.md) · [Source Impact Map](01-SOURCE-IMPACT-MAP.md). Blocker kích hoạt tự động P1 là thiếu nhãn bàn và vai trò trong run. P2 và P3 cần đối chứng định danh trước khi thay disposition.

## Quyết định nghiệp vụ và thứ tự

- **P1a · Mời bàn trước.** Gợi ý một đoạn để owner xác nhận cùng hai mặt đôi chính trên một ảnh mẫu. Ảnh bị loại vì mắt, mờ mặt hoặc người sát mép có thể chuyển Đạt. Nếu chưa xác minh được đôi chính hoặc chất lượng mặt, giữ kèm cảnh báo. Lựa chọn thủ công, chốt nguồn, rung nặng và lỗi kỹ thuật vẫn ưu tiên. **P1b** xác định và gộp ảnh cùng bàn được hoãn.
- **P2 · Rung nặng.** Dùng tín hiệu rung nhất quán ở nhiều vùng có chi tiết, cùng bằng chứng suy giảm độ nét toàn khung, để xác nhận ảnh RAW không dùng được. Luật mạnh phải phân biệt nền mờ có chủ ý, ảnh ít chi tiết và khách chuyển động trong khi chủ thể chính vẫn sắc. Tín hiệu không đủ chỉ giữ ở mức cảnh báo hiện hành. Veto rung nặng trước khi quyết định ảnh đủ điều kiện P1.
- **P3 · Ảnh dư.** Ưu tiên đối sánh ứng viên cùng người/cùng bố cục đang cùng được giữ. Chỉ chuyển Bỏ khi có quan hệ thay thế trực tiếp tới một ảnh Đạt khỏe hơn, phủ cùng nội dung và giữ đủ ảnh cho bàn. Bảo toàn góc rộng–cận, đạo cụ, bố cục hoặc biểu cảm có giá trị khác. Tỷ lệ giữ là số quan sát, không phải tiêu chí nghiệm thu.
- **Tương thích.** Đề xuất dấu phiên bản chất lượng rõ trong snapshot của lần phân tích mới. Snapshot thiếu dấu đi qua chính sách hiện hành. Nếu P2 bổ sung phép đo, lưu phiên bản bằng chứng riêng, dùng dữ liệu cũ cho các trường tương thích và chỉ làm phép đo mới khi workflow thực thi cho phép. Không trộn kết luận cũ với bằng chứng mới, không dọn cache. Giữ 0 Duyệt tự động trong Gu Ít duyệt. Với trường hợp chưa đủ tín hiệu, ghi lý do chờ xác nhận, giữ hướng xử lý mặc định của đường cũ.

## G0 · Preflight

### Cập nhật 04/12 · Mời bàn, ghép nhóm và khung đo rung

- P1a vẫn xác nhận một lần. Dùng cụm mặt gần tâm, cao hơn khách và dấu hiệu một hoặc hai hàng mặt phủ 90% để ưu tiên gợi ý. Hình học không xác định danh tính. Xét nhắm mắt, mờ mặt và quay đầu rõ trên trúng cả hai vai đã được xác minh. Đo thiếu chắc thì cảnh báo. Bảo vệ ảnh có phụ thuộc, lựa chọn thủ công, source và lỗi toàn khung.
- P1b chỉ nhận cùng bàn khi đã có đối sánh trực tiếp cùng người và nội dung, nền và vùng bàn có đồng thuận hình ảnh riêng, đủ phần bàn nhìn thấy. Đổi bàn, cảnh thiếu phần bàn hoặc có dấu hiệu khoảnh khắc khác thì giữ. Không gộp qua chuỗi bắc cầu.
- P3 nới cấp bằng chứng hình học cho cặp người chụp gần nhau có đủ khớp phân bố mạnh, chỉ trên RAW version mới. Ưu tiên một phần ngân sách đã có cho cặp gần thời gian nằm ngoài cùng cụm cũ. Vẫn yêu cầu cùng roster, cùng nội dung, phủ bố cục và khi mở rộng cổng phải có ảnh đích rõ hơn. Không hạ hàng loạt luật chất lượng.
- P2: phân tích thông thường đọc preview từ chính RAW giới hạn 1600px, đo rung toàn ảnh ở tối đa 1024px. Với ca nghi ngờ, đối chiếu các vùng ở 450 và 600px từ khung nguồn; thumbnail cache chỉ làm tín hiệu sàng lọc. Nhánh RAW mới có dấu phiên bản. Bằng chứng đọc cảm biến thu hẹp vào sample_193 và đối chứng sample_194. Đọc catalog cũ, model, cache cũ, source và COPY giữ các chốt hiện hành. Build dùng commit cục bộ đúng scope, không push trong yêu cầu build này.

- [x] Đọc AGENTS.md và contract 00–07. Kiểm checkout, HEAD, upstream, trạng thái sạch, đường đi của snapshot/cache, selector, resolver và build.
- [x] Nối ảnh chụp với `RUN_COMMITTED` của RAW 576. Đọc V10 selector, V11.2 checkpoint và V12 blink checkpoint. Dữ liệu đọc chỉ từ phiên đã lưu.
- [ ] Trước khi sửa source, cập nhật Git/owner approval và xác nhận riêng tài liệu đánh giá đã đủ cho từng nhóm.

## G1 · Chốt bằng chứng và phạm vi

- [x] G1.P1a. Chốt dải gợi ý và đối chứng ảnh tạo dáng trên RAW 576. Chốt luồng owner xác nhận đoạn và chọn đôi chính. G1.P1b hoãn đến khi có phạm vi mới.
- [ ] G1.P2. Chốt mẫu RAW rung nặng, ảnh tĩnh sắc, ảnh mờ có chủ ý và ảnh người chính sắc dù nền chuyển động. So rule hiện tại với phép đo đề xuất ở mức vùng. Khi chưa có mẫu thật kiểm chứng, giữ mức cảnh báo.
- [ ] G1.P3. Phân loại cặp cùng nội dung và cặp khác nội dung, xác nhận ảnh thay thế tốt hơn. Tách case không được xét vì budget, khớp nền yếu và đại diện dự phòng bị bảo vệ. Giữ positive control đã có bằng chứng trực tiếp.
- [ ] Chốt cách đặt phiên bản cho bằng chứng, caller cần sửa, hard negative, đường đọc ảnh cũ và rollback. Nhóm nào thiếu tín hiệu thì HOLD riêng. Các nhóm còn lại được tiếp tục trong phạm vi duyệt, giữ chốt bảo toàn ảnh cuối của P1.

## G2 · Thực thi sau khi owner duyệt

- [x] **P1a.** Áp quy tắc ở quyết định cuối sau xác nhận và source check, lưu theo phiên bằng transaction có kiểm tra revision, dùng chung cho lịch sử, bộ đếm và Chuyển ảnh. G2.P1b được hoãn.
- [ ] **P2.** Tạo phép đo nặng nhẹ từ RGB đã có ở phân tích, tránh đổi decode/nguồn dùng cho inference. Chỉ áp loại mạnh trên profile được duyệt khi bằng chứng đủ và đối chứng không lỗi. Recheck ở cổng P1 cuối, giữ các lý do cảnh báo có sẵn và đường đọc legacy.
- [ ] **P3.** Chỉnh ưu tiên trong ngân sách cặp hiện hữu trước. Với nhóm khớp nền yếu, thử bổ sung bằng chứng trực tiếp từ bố cục/vùng chủ thể trong ngân sách xác định. Đại diện dự phòng chỉ có thể bị thay như một nguồn ứng viên, khi ảnh đích Đạt độc lập và mọi phụ thuộc của nhóm đã được xác minh. Chốt nguồn, commit quyết định và hoàn tác qua đường hiện có. Trường hợp thiếu chứng cứ giữ nguyên nhãn.
- [ ] Các đường build, model, COPY, UI, Gu khác và V12 Research chỉ đọc. Thay đổi ngoài map cần chứng cứ call path, cập nhật map và duyệt phạm vi trước.

## G3–G6 · Kiểm chứng và trạng thái

- [ ] G3 AST/diff, một self-review theo 07, đúng các selector non-Qt đã chốt, replay nhỏ trên chứng cứ đã lưu. Mỗi thay đổi có hard negative. D014 một witness và tối đa hai lần xử lý có lý do. Không báo tốc độ hay độ chính xác từ fixture.
- [ ] G4 DEV_CANDIDATE theo yêu cầu 04/12. Qua gate commit sạch, EXE SHA/PE, frozen resolver, models chung và không có model sidecar.
- [ ] G5 owner kiểm thật theo QA Manifest. Báo riêng kết quả từng bàn, rung nặng, cặp thay thế và chi phí chạy. Phải nối đúng run mới để kết luận.
- [ ] G6 commit cục bộ đúng phạm vi để build theo yêu cầu 04/12. Không push hoặc HANDOFF_PORTABLE. Rollback bằng tắt dấu phiên bản cho lần phân tích mới hoặc dùng build cũ.
