# V11.3 — Độ khả thi và bằng chứng RAW 576

## Nguồn dữ liệu chỉ đọc

- [Receipt quyết định và cache](../../../../build/v11.2-qa-20261203/G5-raw576-cache-verified.json). Run `[private-id]`; trace `[private-id]`; generation 1; EXE SHA256 `[private-digest]`. [Trace gốc](../../../../build/v11.1-runs/v112-fresh-raw576-20261203/localappdata/OTIS_CULLING/diagnostics/v9-[private-id].jsonl), SHA256 `[private-digest]`.
- Factory OTIS Ít duyệt, RAW_ONLY, workflow 3 / selector 4, fresh, Auto bật. Cặp SHA/manifest liên kết receipt. `RUN_COMMITTED` có 576 ảnh, 419 Đạt, 157 Lỗi, 0 Duyệt, 0 override. `eligible_keep_ids` với mặt nạ mặc định có 301 Đạt hiển thị. Số này nối ảnh chụp GUI với snapshot và khác tổng phân loại. 576 raw observations và 576 checkpoint trong hồ sơ cách ly. Dữ liệu thật chỉ đọc từ snapshot/trace, không suy diễn chất lượng của bộ mới.
- `FINALIZE_START/END` và `DELIVERY_SELECTION_SUMMARY` thuộc cùng trace. Selector giảm 422 → 419. 157 ảnh Lỗi cuối gồm 66 EYES_CLOSED, 57 SAME_MOMENT, 26 BLUR, 4 EDGE_INTRUDER, 1 MOTION_BLUR và 3 SHOOT_CONTEXT_REDUNDANT. Selector thu 1.197 cặp, 844 vào hàng xét, 821 đối sánh sâu, 353 ORB_BUDGET. Các mã thống kê theo hướng có thể xuất hiện hai lần trong cùng một cặp.

## Đánh giá trước khi chọn cách làm

| Mục | Độ khả thi và căn cứ | Điều kiện cho phép quyết định tự động |
| --- | --- | --- |
| P1 · Một ảnh mỗi bàn | **Khả thi có điều kiện, rủi ro cao nhất.** Hạn chế thật đã thấy. Dải sample_202–sample_203 có 18 ảnh, 8 Đạt và 10 Lỗi, chia thành 18 scene riêng, 18/18 roster UNKNOWN. Trong mẫu, 6 EYES_CLOSED, 3 BLUR và 1 EDGE_INTRUDER. Vùng quyết định của sample_202 là một khách được gán PRIMARY. sample_204 có hai vùng mờ tiền cảnh. sample_205 dùng bằng chứng mép khung. Code đã có nhãn vai trò, vùng mặt, mắt, khoảng thời gian và kiểm chứng roster, nhưng không lưu bàn hay vai trò cô dâu/chú rể đã xác nhận cho loạt này. | Đo được đúng vai trò, nhận ra cùng bàn và tách bàn khác trên nhãn owner. Chọn một ứng viên đủ điều kiện khi chưa có ảnh Đạt của bàn. Không đủ tín hiệu thì HOLD P1; không suy ra chung bàn vì cô dâu/chú rể xuất hiện liên tục. |
| P2 · Rung nặng | **Khả thi cao cho hướng sửa hẹp.** sample_193 không có mặt, Đạt với NO_ISSUE. Global Laplacian 14,4474, thấp nhất trong 39 ảnh không mặt, vẫn trên ngưỡng 14,06 ở sensitivity 67. Motion Laplacian 11,189 và ratio 1,1312, dưới ngưỡng tỷ lệ 1,18. Phân loại lại cùng số đo ở 70/100 ra SUSPECTED với auto_reject=false. sample_195 có ratio 1,2313, Lỗi MOTION_BLUR. Nhánh relative blur ảnh tĩnh hiện chặn RAW, không có static_relative_blur trong snapshot. | Chỉ bật mạnh khi nhiều vùng có chi tiết xác nhận rung nhất quán và đối chứng ít chi tiết, nền mờ và chủ thể sắc đều giữ đúng. sample_193 là witness lọt lỗi chứ không phải mẫu duy nhất để chọn ngưỡng. |
| P3 · Siết ảnh trùng | **Khả thi từng phần, có đường đối sánh sẵn.** sample_206/sample_207 cách 14,05 s và sample_208/sample_209 cách 11,68 s đều Đạt, đã lên hàng xét nhưng chỉ có 13 và 19 khớp nền, dưới 60. sample_196/sample_197 HOLD do budget, đồng thời ảnh chụp cho thấy đạo cụ khác, nên chưa phải ca cần loại. sample_198/sample_199 cách 4,42 s, cùng scene khác moment set, cả hai Đạt. sample_198 có raw EYES_CLOSED nhưng final LESS_REVIEW_BEST_AVAILABLE; cặp có retrieval mà không có đối sánh sâu, phù hợp chốt bảo vệ fallback trong source. sample_200/sample_201 đã có đối sánh trực tiếp theo một hướng, với 714 matches, 487 inliers và bằng chứng roster. | Dùng ưu tiên tốt hơn trong cùng ngân sách. Chỉ giảm thêm với ảnh đích Đạt đã có bằng chứng trực tiếp về cùng người/cảnh/nội dung, chất lượng tốt hơn, không mất biến thể cần giữ. Cần chứng minh riêng đường thay đại diện dự phòng và phụ thuộc moment. |

## So sánh các hướng

- Hạ đồng loạt độ nhạy mắt hoặc ngưỡng ảnh trùng thao tác đơn giản, nhưng dữ liệu chỉ ra lỗi vai trò, thiếu bằng chứng thay thế và một đường rung nặng chưa được đo đủ. Giảm số ảnh theo quota cũng có thể làm mất đại diện cuối của bàn.
- Chọn ba cổng hẹp và có version. Dùng logic hiện hành làm đối chứng, tận dụng ảnh/số đo đã có để xác định nguyên nhân, bổ sung bằng chứng đúng chỗ thiếu. Thứ tự P1 → P2 → P3 nhằm ưu tiên độ phủ và chất lượng trước khi giảm số lượng. Tại runtime, một ảnh được P1 giữ vẫn phải qua veto rung nặng của P2.
- Nếu P1 cần tín hiệu nhận biết bàn hoặc vai trò mà dữ liệu hiện hành không có, yêu cầu chốt mẫu thật trước. Việc thêm model, nhận diện mới hay thay workflow ngoài mục tiêu là quyết định khác. Với P3, thiếu khớp nền không chứng minh hai ảnh khác nội dung và cũng không đủ chứng minh trùng.

## Mẫu thật đề xuất cho G1

| Nhóm | Mẫu hiện có | Nhãn còn cần xác nhận |
| --- | --- | --- |
| P1 | sample_202, sample_204, sample_205 làm mẫu sai vai trò/veto. sample_210, sample_211, sample_212 là ảnh Đạt trong cùng đoạn số file. | Gán bàn theo người ngồi/bối cảnh, xác nhận vai trò và mắt đôi chính. Chọn một cặp thực sự cùng bàn, một cặp bàn gần nhưng khác và một ca bàn đã có ảnh Đạt. Thứ tự tên file không tự suy ra bàn. |
| P2 | sample_193 là ca lọt; sample_195 là ca rung đã bắt. sample_213, sample_214, sample_194 là ứng viên RAW không mặt có điểm nét cao hơn. | Owner xác nhận ảnh đối chứng sắc, ảnh ít chi tiết và nền mờ có chủ ý. Không lấy trạng thái Đạt cũ làm nhãn chuẩn. |
| P3 | sample_206/sample_207, sample_208/sample_209 để kiểm nhánh khớp yếu; sample_198/sample_199 cho fallback; sample_200/sample_201 để hồi quy quyết định đã có bằng chứng. | Xác nhận ảnh đích đủ thay thế. sample_196/sample_197 có đạo cụ khác là ứng viên hard negative; thêm một cặp rộng–cận và một cặp khác bàn. |

Đánh giá hiện tại dựa trên số đo và code path. Chưa chạy bộ lọc sửa đổi, chưa đo xác suất lỗi, chưa xác nhận độ chính xác tự động hay tốc độ sau sửa.
