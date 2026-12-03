# OTIS V12 — Chọn ảnh đại diện khi có dấu hiệu chớp mắt

PLAN_CONTRACT_ACK=v1.1
Baseline: v9/update @ 3bbf46462a505e62f296085c03b22d6667c33834.
BUILD_MODE=DEV_CANDIDATE. Một agent. Owner yêu cầu commit, push và build EXE DEV. Phần gỡ Qwen có commit riêng.

## Mục tiêu và bằng chứng

- Đổi ảnh đại diện trong nhóm hai ảnh đã xác nhận cùng khoảnh khắc, chỉ ở Gu Ít duyệt (OTIS).
- Kiểm lại JPG 1723 → 1725 và RAW 1223 → 1217. Đối chứng RAW 714/717 (đổi góc đầu), JPG 1716/1711 (thiếu bằng chứng trên cùng mặt) và cặp không có tín hiệu đồng thuận từ cả hai mắt.
- Nguồn: build/v12-evidence-20261203/PROGRESS.md và model-eval-r1/rank-policy-replay-results.json, snapshot JPG 844 và RAW 576 ở chế độ chỉ đọc.
- Phạm vi loại trừ: phát hiện lỗi mắt, phân nhóm, zoom, quota, ảnh singleton, lịch sử, GUI, cache, model và EXE.

## Quyết định và Source Impact Map

- D007, D009, D010: owner yêu cầu vá hẹp. Xét hai điểm mắt sẵn có trên cùng người, ảnh đầu có tín hiệu chớp từ hai mắt và ảnh thay thế xác nhận mở. Chỉ xếp lại, giữ nhãn ban đầu.
- Rào chất lượng: độ nét mặt thay thế tối thiểu 85%, góc đầu chênh tối đa 12°, chênh điểm trung bình hai mắt tối thiểu 2. Mọi mặt chính ở ảnh thay thế cần điểm hai mắt theo hướng mở, miệng thấy rõ và ít nhất một mắt thấy rõ. Cho phép cảnh báo vùng mặt chưa chắc nếu vẫn đủ phép đo này và ảnh đạt policy. Tách ca thiếu dữ liệu, nheo có chủ ý, nhìn xuống và override khỏi tiêu chí mới.
- D004–D006, D011, D012: DEV_CANDIDATE trong thư mục dist mới với models chung và DirectML đã dùng ở V11.1. Nghiệm thu GUI thuộc owner. Không chạy album, tải model hoặc tạo handoff.
- D013–D016: dùng checkpoint dưới đây, QA tĩnh và replay có giới hạn. Khôi phục bằng bỏ đúng diff bản vá, bảo toàn các diff có trước.

| Tệp | Thay đổi |
| --- | --- |
| src/otis_culling/culling/scenes.py | Bật tiêu chí mới khi xếp hạng lần lọc, sau đánh giá điều kiện giữ. |
| src/otis_culling/culling/ranker.py | Đổi thứ tự hai ứng viên khi đủ bằng chứng về mắt và chất lượng. |
| build/v12-evidence-20261203/model-eval-r1/ | Bằng chứng QA cục bộ, giữ các kết quả thử nghiệm cũ. |
| Tài liệu này | Plan, checkpoint và kết quả. |

## Gates và QA

- G0/G1: đọc AGENTS.md, Shared Execution Contract, Git và checkpoint V12, khoanh phạm vi theo yêu cầu owner.
- G2: sửa hai file production, kiểm Git diff, đảm bảo giữ quyết định thủ công.
- G3: parse Python, replay cặp bằng chứng và đối chứng bằng mã xếp hạng/chọn đại diện thật, kiểm manual lock và veto chất lượng.
- G4: build.cmd --gpu-runtime qua supervisor, kiểm báo cáo, hash EXE, commit và models chung. G5: GUI_OWNER NOT_TESTED. G6: báo giới hạn replay và trạng thái.

## Checkpoint duy nhất

- CODE PASS. G0–G3 hoàn tất. Hai tệp source như Impact Map. Python parse và Git diff check PASS (tôn trọng CRLF có sẵn).
- Replay thực tế ở bước rank_group → resolve_set → policy_disposition: 162 nhóm hai ảnh, lấy từ 1.420 bản ghi chỉ đọc. Chỉ hai nhóm đổi kết quả, JPG 1723 → 1725 và RAW 1223 → 1217. Đối chứng 1716/1711, 714/717, 1232/1237 giữ kết quả.
- Kiểm bổ sung trên cả hai ca chính: giữ thủ công, ảnh thay thế mang cờ BLUR, tắt độ nhạy mắt và Gu Thận trọng đều không bị tiêu chí mới đổi kết quả.
- Receipt: build/v12-evidence-20261203/model-eval-r1/blink-hotfix-replay-confirm.receipt.json (exit=0, 11.752s, timeout 40s). Chi tiết: blink-hotfix-replay-results.json trong cùng thư mục.
- G5 GUI_OWNER NOT_TESTED; replay chỉ dùng tín hiệu đã lưu, bỏ đọc lại vùng mặt để chấm tư thế hàng người ở cả hai nhánh. REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE NOT_TESTED. Receipt G4/G6: build/v12-evidence-20261203/model-eval-r1/v12-blink-dev-build.receipt.json và v12-blink-dev-build.verified.json.
