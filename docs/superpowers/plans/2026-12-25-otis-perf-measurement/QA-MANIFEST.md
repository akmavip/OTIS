# Quy trình đọc bằng chứng và thiết kế các đợt sau

[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · `PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD`
[Quay lại hướng dẫn chủ máy](00-README.md) · [Checkpoint](PROGRESS.md)

Đây là phụ lục kỹ thuật của cùng kế hoạch. Chủ máy chỉ cần làm phần A/B trong hướng dẫn chính. Các phần 4–6 là đề xuất sau khi có số đo và được duyệt riêng. Chưa có nút khóa lane hoặc chạy lại riêng phần đuôi trong giao diện.

## 1. Xác thực từng lượt A/B trước khi tính

1. Ghi mã máy, mã lượt, ngày giờ có múi giờ, bản chạy, tình trạng mã nguồn cục bộ, đường dẫn bộ dữ liệu và thiết lập. Đối chiếu tên tệp chính với `trace_id` trong dòng `ANALYSIS_START`. Đọc theo từng dòng JSON, thống kê dòng hỏng, lọc đúng `trace_id` và `generation`. Ghi `run_id` của `RUN_COMMITTED` riêng. Không dùng tên phiên để đoán tên tệp. Một số dòng có thể thiếu mã, chỉ dùng nếu liên kết chắc chắn. Ghi `N/A` khi thiếu dữ liệu, không điền 0.
2. Chờ `workflow=3`, `source_mode=RAW_ONLY`, `fresh=true`, `force_cold=true`, `resume_cached=false`, `cpu_fallback=false`, `performance_auto=true`, `selector_revision=V10`. Đối chiếu `selector_version`, `policy_sha256`, gu, mục tiêu, lựa chọn mô hình và danh sách 576 ảnh trùng khớp giữa lượt. Nếu khác hash, đối chiếu trường thay đổi trước khi ghép. `build_commit=UNKNOWN` có thể xảy ra, cần xác minh bản nguồn và thay đổi cục bộ độc lập. Nếu không xác minh được, chỉ báo quan sát. Phân tích mới loại trừ việc dùng lại lựa chọn cũ theo luồng này. Cache hệ điều hành và trạng thái các mô hình vẫn có thể khác nhau.
3. `V11_ANALYSIS_MODE.mode=FRESH_POOL`. Kiểm tra chuỗi `V11_ANALYSIS_PLAN.resource_mode` bằng `balanced` ở A và `max` ở B. Ghi thay đổi `workers`, `onnx_threads`, `decode_threads`, `reason`, `limit`, `budget_bytes`, `cpu_target` và `effective_workers` nếu có. So với `LANE_THROUGHPUT_LIMIT`. Ghi thay đổi theo thời gian, tránh chỉ lấy dòng cuối. Nếu thiết lập hoặc cách chạy sai, dừng ghép cặp và nêu lý do.
4. Yêu cầu `ANALYSIS_END.success=true`, `RUN_COMMITTED.kind=analysis`, `assets=576`, `DONE_SHOWN.photos=576` và `successful=576`. Kiểm tra tổng `counts.keep + counts.review + counts.reject` bằng 576, ghi ba số riêng. Ghi số lỗi/ảnh thiếu, fallback, cache bất thường và trạng thái công bố. Đối chiếu số trên màn hình theo đúng cách nhóm. Nếu bị hủy hoặc văng, lấy sự kiện cuối cùng, bước, giờ, tiến độ, cảnh báo và tài nguyên gần nhất. Không tính ảnh/giây hoàn thành cho lượt dở.
5. Để xác nhận đầu ra, dùng bản đọc an toàn của kết quả từng `run_id` khi có quyền và dữ liệu. Ghép theo ID ảnh ổn định hoặc khóa nguồn đã kiểm tra duy nhất, đối chiếu tập ID hai chiều, trùng lặp, hạng Đạt/Duyệt/Loại, Dự phòng, lý do, thay thế, đại diện, thành viên nhóm và lựa chọn tay. Chuẩn hóa ID phiên phát sinh, giữ nguyên quan hệ giữa ảnh. Báo số ảnh khác theo từng trường và vài ví dụ ID đầu tiên. Khi chỉ có số đếm, ghi **chưa kiểm được từng ảnh**. Dừng xét tối ưu khi xuất hiện sai khác chưa giải thích.

## 2. Bảng phải trả lại cho chủ máy

Mỗi máy một bảng, một cột mỗi lượt, thêm cột chênh A−B theo cặp và tóm tắt trung vị. Tính trên số chưa làm tròn. Hiển thị thời gian đến 0,1 giây và tốc độ đến 0,01 ảnh/giây. Với 2 quan sát, trung vị là trung bình của 2 giá trị. Giữ từng lượt gốc và khoảng nhỏ nhất đến lớn nhất.

| Dòng báo cáo | Cách lấy |
|---|---|
| Mã và độ tin cậy | Tệp, giờ, build, bộ dữ liệu, gu, trace, run, hợp lệ hay lý do loại, điểm gõ, lỗi, số lượng, so từng ảnh được hay chưa. |
| T tổng và tốc độ | `T = DONE_SHOWN.since_click_ms / 1000`, `v = 576 / T`. Đây là chỉ số chính. Mốc đồng hồ tay chỉ đối chiếu. Nếu mất DONE_SHOWN ghi ước lượng thủ công tách riêng. |
| P trước đuôi | `P = T − (t_DONE_SHOWN − t_FINAL_VERIFY_START)`, bao gồm chuẩn bị từ khi bấm. Có thể đối chiếu thêm từ ANALYSIS_START. |
| V kiểm tra cuối | `t_FINAL_VERIFY_END − t_FINAL_VERIFY_START`. |
| F gom nhóm và chọn | `t_FINALIZE_END − t_FINALIZE_START`. Ghi riêng quãng chuyển tiếp `G = t_FINALIZE_START − t_FINAL_VERIFY_END`. |
| Lưu và hiển thị H | `t_DONE_SHOWN − t_FINALIZE_END`. Nếu cần, chia tại RUN_COMMITTED. |
| Kiểm tổng và mục tiêu | `đuôi = V + G + F`, `P + đuôi + H = T`. Các `t` trong tệp tính bằng giây. Kiểm tra mốc tăng dần, không ghép các đồng hồ khác gốc trực tiếp. Nếu thiếu mốc hoặc đồng hồ hệ thống nhảy, đánh dấu phần không xác minh được. |
| Tốc độ từng đoạn chính | Từ `RESOURCE_SAMPLE` pha `ANALYSIS`, dùng cùng mốc `processed` hai bên. Xét 32→192, 192→384, 384→544 bằng `(n2−n1)/(t2−t1)`. Nếu thiếu, chọn cùng hai mốc gần nhất có thật và ghi rõ. Đoạn chậm có thể do nội dung ảnh. |
| CPU toàn máy và RAM | Với mẫu `status=OBSERVED` cùng pha, 32 đến 544, báo số mẫu, trung vị, p90, tỷ lệ mẫu trên 75% của `cpu_percent`. p90 là mốc mà khoảng 90% quan sát không vượt quá. Tỷ lệ mẫu không phải tỷ lệ thời gian. Trên toàn lượt báo RAM trống thấp nhất `available_bytes`, RSS cây tiến trình lớn nhất quan sát `tree_rss_bytes`, chia cho 2^30 để ra GiB. RSS có thể đếm trùng trang dùng chung. Mẫu thưa có thể bỏ lỡ đỉnh. |
| Hoạt động của worker | `V11_WORKER_RESULT.elapsed_ms` cho p50, p90, trung bình, số ảnh, PID và số lần thử lại nếu có. Đối chiếu `PERF_QUEUE_SUMMARY`, `PERF_LANE_SUMMARY`, giới hạn, thay đổi lane, số chờ. `child_count` và số PID khác nhau không chứng minh có bấy nhiêu lane liên tục làm việc. |
| Khâu nặng | `MODEL_STAGE_SUMMARY.stage_counts` và `stage_elapsed_ms`, `ASSET_STAGE_TIMING.analysis_pass` tách initial khỏi final_verify. Báo số lần, bình quân và biến động FACE_STACK, giải mã, đọc nguồn nếu có. Không cộng giây các worker song song hoặc đếm ASSET_DONE hai lượt thành 1.152 ảnh. |
| Chi tiết đuôi | `DELIVERY_SELECTION_SUMMARY.elapsed_ms`, `V10_PREVIEW_STORE`, `KEEP_BUDGET_SUMMARY`, số cặp, số ảnh đủ điều kiện, số vector, cache trúng/trượt. Tách riêng thời gian lưu preview nếu có. `subject_ms` nằm trong keep-budget. Dùng F cho toàn khâu, không cộng phần lồng nhau. |

Tính `Δ1 = T_A1 − T_B1`, `Δ2 = T_A2 − T_B2`. Số dương là B nhanh hơn. Ghi riêng `100 × (1 − median(T_B)/median(T_A))` cho phần trăm giảm thời gian và `100 × (median(T_A)/median(T_B) − 1)` cho phần trăm tăng tốc độ quy từ thời gian. Phân rã chênh theo P, V, G, F, H từng cặp. Đối chiếu biến động giữa hai lần cùng cài đặt. Nếu biến động lớn bằng lợi ích hoặc hai cặp trái dấu thì ghi chưa rõ. Có thể thêm tối đa một cặp cân bằng sau khi khắc phục nhiễu cụ thể. Ghi cả lượt bị loại và lý do. Không suy diễn khoảng tin cậy từ hai cặp.

Báo hai kịch bản cho lượt hợp lệ. **Hiện tại** còn `T − 288` giây cần cắt, giá trị âm là dư thời gian. **Sau giả định đuôi 48–53 giây** lấy `T_dự_kiến = P + 48…53 + H`. Để đạt đích, `P_cho_phép = 288 − đuôi_dự_kiến − H`, tốc độ phần đầu cần `576 / P_cho_phép` nếu mẫu số dương. Nếu riêng P đã trên 288 giây thì dù bỏ hoàn toàn đuôi vẫn chưa đủ. Kết luận bằng một khâu ưu tiên và một thử nghiệm tiếp theo.

## 3. Đọc A/B đúng giới hạn

Trên Xeon E5-2680 v4 14 nhân/28 luồng, RAM khoảng 16 GiB, mã nguồn cục bộ dự tính trần A 6 lane và B 8 lane với 2 luồng ONNX và 2 luồng giải mã mỗi lane khi tài nguyên cho phép. B còn đổi ưu tiên tiến trình, giới hạn đọc ảnh đầy đủ và I/O. Bộ tự điều chỉnh có thể hạ số lane. CPU 70% là mục tiêu mềm, dùng phản hồi toàn hệ thống. So mức CPU cùng tốc độ, RAM và độ trễ. Không kết luận nghẽn RAM, ổ đĩa hoặc CPU chỉ từ một biểu đồ.

Mốc lịch sử `run576-v1120-fix` có hai trace đầu `[private-id]` và `[private-id]`. Cặp này khác bản hiện tại. Mốc `tail-profile-20261225` là phép đo Lọc lại, giúp xếp thứ tự việc cần thử. Thời gian riêng từng hàm ở đó chưa chứng minh mức tiết kiệm trong Phân tích mới. Không chạy `tail_profile.py` cũ vì có thao tác xóa thư mục dữ liệu.

## 4. Thử riêng số lane trên mỗi máy, chỉ sau khi có công cụ khóa cấu hình

**Điều kiện mở đợt** — Có công cụ nội bộ tách khỏi dữ liệu vận hành, cho phép khóa số lane, đo mức bận và thời gian chờ mà vẫn giữ cơ chế bảo vệ bộ nhớ và hủy. Chủ máy duyệt rồi mới chạy. Chưa có lệnh cho chủ máy ở bước này.

1. Chốt một danh sách 192 ảnh có thứ tự. Ví dụ chia 576 ảnh theo thứ tự nguồn thành 6 khối 96 ảnh, chọn 32 ảnh liên tiếp giữa mỗi khối, vị trí 33–64 tính từ 1 trong từng khối. Kiểm tra phân bố ảnh ít/nhiều mặt, độ phân giải và giá xử lý theo A1. Nếu lệch rõ, chọn lại các đoạn trước khi đo và khóa danh sách ID. Dùng danh sách đọc, giữ nguyên file gốc. Đây là bài đo tốc độ khâu đầu. Đánh giá lựa chọn chung vẫn dùng đủ album vì chuỗi bị cắt.
2. Giữ nguyên mã nguồn, mô hình, luồng giải mã 2, ONNX 2, mức ưu tiên, giới hạn đọc và số ảnh đầy đủ đồng thời, dung lượng hàng đợi, số tác vụ nền, đầu vào và trạng thái khởi tạo. Khóa tự dò lane và phản hồi CPU riêng trong công cụ. Nếu giới hạn an toàn phải can thiệp thì dừng, ghi số thực tế và loại khỏi nhóm khóa cố định. Tạo tiến trình mới mỗi lượt, cùng quy trình chờ. Tách thời gian khởi tạo, xử lý giữa lượt và chờ ảnh cuối.
3. Máy hiện tại thử 4 → 6 → 8, sau đó 8 → 6 → 4 nếu ổn định. Máy ít nhân chỉ dùng các mức nằm trong ngân sách. Trên máy mạnh, chỉ xét 10 rồi 12 nếu trần an toàn cho phép, cấu hình trước có lợi ích rõ và RAM còn đủ. Nếu tốc độ không tăng hoặc giật nặng thì dừng mở rộng. Không tự ép trần máy 16 GB. Đo riêng từng máy, so mức cải thiện trong cùng máy trước khi so giữa máy.
4. Mỗi lượt ghi giây thực cho 192 ảnh đến trước kiểm tra cuối, tốc độ 32→160, p50/p90 giây mỗi ảnh, tốc độ riêng các khối, thời gian chờ nhận việc, chờ kết quả của ảnh đứng đầu hàng, chờ quyền đọc, thời gian giải mã và FACE_STACK. Bổ sung CPU theo thời gian, RAM trống nhỏ nhất, RSS, phân trang, độ trễ và lượng đọc đĩa nếu công cụ có đo. Tách quan sát trực tiếp khỏi suy đoán. So quyết định hoặc đầu ra trung gian theo cùng tập con để phát hiện sai lệch.
5. Chọn số lane ít nhất đạt ít nhất 95% tốc độ tốt nhất trong nhóm ổn định. Tại số lane đó, giữ nguyên giải mã 2 và so ONNX 1 → 2 → 3 rồi đảo lại khi cần, trong giới hạn phần cứng. Có thể thử thêm hai cấu hình cùng tích lane × ONNX để chẩn đoán tranh chấp. Gắn nhãn rõ đây là phép so thay hai biến.
6. Nếu p90 tăng nhưng ảnh/giây cả lô vẫn tăng, kiểm tra thêm độ trễ dùng máy. Nếu CPU tăng còn ảnh/giây giảm, tìm khâu có thời gian chờ hoặc chi phí mỗi ảnh tăng. Tốc độ gần đúng khi các lane đều bận là số lane bận trung bình chia giây phục vụ trung bình mỗi ảnh. Ví dụ từ 6 lên 8, thời gian phục vụ tăng hơn 33% có thể xóa sạch lợi ích. Đối chiếu bằng thời gian thực và số lane bận quan sát được. Xác nhận cấu hình thắng trên 576 ảnh với chính sách tự động dự kiến dùng thật.

## 5. Đánh giá kế hoạch đuôi theo từng thay đổi

Đầu vào cố định từ cùng phiên mới ngay trước finalize, bao gồm thứ tự ứng viên, bằng chứng đã có, ngân sách, trạng thái cache đầu kỳ và ảnh nguồn bất biến. Cần công cụ phát lại có bản sao trạng thái độc lập cho mỗi lượt và nơi lưu thử riêng. Đo đến khi đã lưu, đóng tài nguyên, trả kết quả, gồm cả tạo phiên mô hình và chờ công việc cuối. Tách V khỏi F. Nếu chỉ phát lại F thì ghi rõ V chưa đo. Không lấy Lọc lại thay cho phép đo này.

| Thứ tự | Đối chứng và thay đổi duy nhất | Kết quả cần có |
|---|---|---|
| T0 | Chạy cùng thuật toán nối tiếp hai lần trên cùng đầu vào. | F, các khâu con, RAM, thứ tự cặp và bằng chứng phải ổn định. Nếu sai khác, giải quyết mốc trước. |
| T1 | ORB cache 64 → 256 → đủ số ảnh thực dùng trong lượt, có trần byte. | Số ảnh riêng, lượt trích xuất, trúng/trượt/loại cache, byte đỉnh và giây tiết kiệm. 396 là ước lượng từ một chuỗi cặp RAW, 413 là số ảnh đủ điều kiện. Đo lại số thực dùng. |
| T2 | Cố định cache thắng. DINO nối tiếp gốc, rồi 1, 3, 6 phiên × 2 luồng, mỗi lần một ảnh. | Đo cả thời gian mở phiên, số subject/layout thực dùng, vector thừa, RAM, giây và so từng bit trên toàn bộ vùng cắt thật. Lượt cũ có 210 + 25. Tránh tính hết 411 ứng viên khi chưa cần. Không gộp nhiều ảnh. |
| T3 | SFace nối tiếp so với 2, 4, tối đa 6 worker khi đủ RAM. Chỉ giải mã ảnh còn thiếu sau khi xét nền và cache. | Số ảnh thực đọc, cache trúng, kiểm nguồn trước/sau, thời gian giải mã/ghi, sai khác vector, RAM. Một bộ điều phối giữ SQLite, thứ tự, hạn mức và công bố. |
| T4 | Hình học ORB chỉ thử nếu còn đáng kể. So tuần tự với tính trước cặp đủ điều kiện, đọc theo thứ tự cũ. | Ghi danh sách cặp thực xét, cặp phụ thuộc, ngân sách, phép biến đổi, inlier và quyết định. Lặp ba lần. Sai bằng chứng RANSAC thì giữ tuần tự. Không tự đổi seed. |

Mỗi biến thể so với cấu hình ngay trước có cùng mọi điều kiện khác. Chạy sàng lọc một lượt mỗi mức, đảo thứ tự đối chứng và ứng viên tốt nhất để xác nhận. Ghi riêng tiết kiệm tăng thêm và tổng so T0, tránh cộng chồng các thời gian con. Dừng biến thể có sai khác, vượt ngân sách RAM hoặc hủy lỗi. Thử hủy giữa các nhóm việc, mô phỏng máy ít nhân và nguồn thay đổi bằng dữ liệu thử cô lập. Xác nhận không công bố dở, không ghi nhầm phiên và lần mở sau dùng được.

## 6. Nghiệm thu khi đã có bản ứng viên được duyệt

- Khóa bản đối chứng C và bản thử D cùng dữ liệu, mã mô hình, lựa chọn, đường chạy và cấu hình tài nguyên. Chỉ khác phần cần nghiệm thu. Lưu định danh cả thay đổi chưa commit. Chạy 576 RAW mới theo C1 → D1 → D2 → C2 → C3 → D3. Tính trung vị ba chênh lệch theo cặp C−D, báo cả sáu thời gian và phân rã. Đối chiếu từng ảnh và bằng chứng qua cả ba lần D.
- Sử dụng bộ 1.689 JPG qua đường kiểm thử nội bộ đã xác minh, vì GUI hiện ẩn chế độ này. So một cặp C/D đầy đủ, lặp đảo chiều nếu cần kết luận về tốc độ JPG. Đo V riêng, không suy từ RAW. Khi thiếu đường chạy hoặc dữ liệu thì ghi chưa nghiệm thu JPG.
- Giữ ngưỡng **giảm trung vị ít nhất 25 giây cả lượt 576**, sai khác từng ảnh bằng 0 trên cả hai bộ, hủy sạch, không vượt ngân sách RAM đã thỏa thuận cho máy 16 GB. Nếu dưới ngưỡng chỉ xem xét lại bước rẻ đã chứng minh riêng. Không tự merge. Đạt 25 giây và đạt 2 ảnh/giây là hai kết luận độc lập.
- Không thêm ghi log trong đường lọc ở đợt này. Nếu sau này phải thêm đo chi tiết, đo bật/tắt trên cùng cấu hình trước khi dùng số liệu. Báo mức tốn thời gian và dung lượng. Khi ảnh hưởng đến kết luận thì giữ cách ghi hiện tại.

## 7. Phạm vi kiểm tra và thời lượng

| Công việc | Ai thực hiện và thời lượng | Bằng chứng |
|---|---|---|
| `git status --short --branch`, `git rev-parse HEAD`, đọc nguồn liên quan | AI, tối đa 30 giây/lệnh | Mốc Git và đường chạy trong checkpoint |
| `git diff --check` và đọc UTF-8 bốn tệp mới, liên kết, thứ tự, công thức | AI, tối đa 30 giây/lệnh | Ghi kết quả bên PROGRESS. Git diff bỏ qua tệp mới chưa theo dõi nên kiểm tra riêng. |
| AST và kiểm thử non-Qt | Không áp dụng cho thay đổi chỉ có tài liệu | Không có mã sản phẩm thay đổi trong đợt này |
| A1/B1 và B2/A2 nếu cần | Chủ máy, dự trù 20–25 phút mỗi cặp. Xem điều kiện dừng trong hướng dẫn chính | Phiếu, tên tệp thật, ngày giờ, thiết lập và trạng thái thành công, lỗi hoặc hủy |
| Đọc đúng tệp mới sau khi chủ máy cung cấp | AI, đọc cục bộ có giới hạn, dự kiến tối đa 120 giây/tệp mỗi lần phân tích | Bảng số liệu, phần thiếu và quyết định tiếp theo. Không chạy lại album tự động. |
| Đợt 4–6 và build | Chưa mở, cần xác định lại công cụ, phạm vi và thời lượng sau đo | Không dùng số giả định làm bằng chứng |

D014 áp dụng cho kiểm tra kỹ thuật, tối đa hai lần cho cùng lỗi, ghi nguyên nhân trước khi thử lại. Lặp A/B theo thiết kế là các quan sát độc lập. Với mỗi lượt lưu mã thao tác, định danh nguồn, dữ liệu, trạng thái thoát nếu có, đường dẫn bằng chứng và mức độ đầy đủ.
