# Sửa lỗi khi chốt nhóm ảnh cần SFace

[Contract](../../../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v2.1 · DEV_CANDIDATE · D001–D018, D019–D027, D028, D030–D035.
Điểm vào T3 ghi PLAN_CONTRACT_ACK=v1.2. Áp dụng thêm các yêu cầu chặt hơn của v2.1 ở checkout chính. Đã đọc AGENTS, 00–10, hướng dẫn AI, brief, trạng thái, SPEC 01/03–06 và hướng dẫn đóng góp.

## G0–G1 · Phạm vi và bằng chứng

Chủ dự án duyệt sửa lỗi, commit cục bộ trên main và build một DEV mới. Không push. Mốc sạch 026756e khớp origin/main. Chỉ báo cáo tổng hợp, giữ log riêng ngoài Git.

- Lượt workflow 3 đã qua xác minh nguồn, vào chốt nhóm rồi thất bại sau tra cứu SFace trượt cache. Chưa có kết quả cuối. So với trước 9b1d1f2, hàm con measured có thể đọc timing trước khi hàm bao gán biến.
- Luồng đọc từ AnalysisWorker._analyze_with qua analyze_stream, finalize_groups, DuplicateService, selector 4 và LeanPairEvidence.collect tới IdentityRun.collect hoặc prefetch/resolve. Cache trúng hết trả sớm nên không chứng minh được đường lỗi.
- Chỉ sửa thời điểm nạp công cụ đo trong src/otis_culling/models/face_identity.py. Giữ kiểm nguồn trước và sau giải mã, từ chối nguồn đổi, hủy, công bố bằng chứng theo thứ tự, khóa cache, model, Gu, ngưỡng và lựa chọn tay. Không ghi dữ liệu thật hay thay gói cũ.
- Tệp còn lại là tests/unit/test_refilter_parity.py, CHANGELOG.md, CURRENT_STATE.md và trang này. Đính chính R08 trong [sổ rủi ro](../../../RISKS.md) vì import đầu tiên đã bị coi nhầm là thừa. Giữ brief và SPEC vì đây là khôi phục hành vi đã mô tả. Không có thay đổi kiến trúc. Dừng nếu lệch nguồn, có xung đột hoặc kết quả kiểm tra không đạt.

## G2–G6 · Kiểm tra và nghiệm thu

- G2–G3 dùng pytest non-Qt với dữ liệu giả, 60 giây mỗi lượt. Chạy test_sface_replay_distinguishes_no_match_from_missing cả tuần tự và song song trước và sau sửa. Xác minh dấu đo nguồn và kết quả khi thiếu một khuôn mặt trong cache. Đối chứng bằng test_sface_replay_rejects_unverified_attempt và tests/test_sface_overlap.py. Kiểm AST, Ruff so với mốc gốc, diff và index theo D017/D030.
- G4 dùng build.cmd với giới hạn 600 giây. Đối chiếu commit, EXE x64, SHA-256, mã SFace nhúng, thư viện, model dùng chung và biên nhận hàng đợi. Chỉ tạo thư mục mới trong build và dist. Bản có lỗi vẫn được giữ để đối chiếu.
- G5 chủ dự án chạy bản mới, giữ nguồn và Gu, kiểm tra phân tích qua bước chốt nhóm, lưu và mở lịch sử. Đối chiếu log đúng EXE và lượt nếu cần. GUI, ảnh thật và hiệu năng chờ nghiệm thu. G6 không đóng gói bàn giao.

## Checkpoint

Trên 026756e, cả hai cách gọi đều tái hiện NameError trong measured khi bắt đầu kiểm nguồn. G2 chuyển import duy nhất của _collect lên trước lần gọi đầu tiên. G3 đạt 7/7 ca trên dữ liệu giả, gồm kiểm nguồn trước và sau giải mã, hủy công bố khi nguồn không khớp, cache trúng và ghi sau resolve. Không đo độ chính xác của model.

Sau kiểm tra index và commit cục bộ, đối chiếu G4 với build-report.json của đúng commit sửa lỗi trước khi nghiệm thu G5. Không dùng biên nhận của bản cài cũ.
