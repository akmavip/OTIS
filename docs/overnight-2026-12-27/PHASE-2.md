# Phase 2 — Đối chứng trước và sau sửa

[PLAN-V2](PLAN-V2.md) · [A1](PHASE-1.md) · [Checkpoint](EVIDENCE-LOG.md)
PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. Muse chấp nhận A1 ở HEAD tài liệu 9764e16. Phạm vi D004/D005/D011 giữ nguyên. Chỉ QA riêng, tuyệt đối không đưa ảnh hoặc dữ liệu nhận diện vào Git.

## G1 — Tác động

- EDIT otis_profiles.enable_raw_quality_revision (app.start_analysis), snapshot_settings, culling/decision_policy.evaluate, core.policy_disposition, culling/context_review.py, tests/test_context_review.py. Gắn context_review_version riêng trên snapshot phân tích mới của otis selector 4 Ít duyệt. Bảo toàn phép đo, model, cache đo, hồ sơ lưu, Thận trọng và phiên cũ. Chỉ cho phép Bỏ vì mắt hoặc BLUR thành Duyệt khi mọi lỗi loại đang áp dụng đều mơ hồ. Không thêm Bỏ từ identity. Rủi ro mất cảnh báo khác, thay đổi đại diện, Duyệt quá 5%, tràn sang profile khác. Kiểm đối chứng mắt, mờ, luật kép và snapshot.
- CONDITIONAL keep_budget.finish_fit → _hard_range, diagnostics/timing.mark và shoot_trace_v3._append. Bổ sung tác động trước sửa. READ_ONLY face, eye_votes, face_observations, subject_quality, table_coverage, keep_series, engine và model. Không đổi ngưỡng chung. Mỗi bước chạy pytest đúng node non-Qt ≤120 giây, AST và diff, đối chiếu từng ảnh với A1 gồm 77 mẫu khóa, lý do, nhóm, anchor. So hiệu năng chỉ khi có cặp tương đồng. Mỗi diff mô phỏng giữ nguyên các tầng không chạy lại.
- EDIT hồ sơ này, phụ lục diff đã lọc, EVIDENCE-LOG và QA trong build/overnight-20261227. Nhật ký gốc giữ cục bộ. Trước fresh cần QC quyền riêng tư, PID và môi trường như A1.

## Mắt — bằng chứng trước sửa

1.556 quan sát, 1.325 đủ blendshape và 231 thiếu. Python đọc trực tiếp snapshot A1 từ catalog riêng. Không gán 0 cho phần thiếu.

| Tín hiệu | p25 | p50 | p75 | p95 | max |
|---|---:|---:|---:|---:|---:|
| cheek_squint | 2,174e−7 | 6,571e−7 | 1,467e−6 | 3,604e−6 | 2,1445e−5 |
| squint | 0,479 | 0,593 | 0,714 | 0,837 | 0,939 |
| smile | 0,0046 | 0,334 | 0,751 | 0,909 | 0,977 |
| eye_look_down | 0,074 | 0,151 | 0,277 | 0,552 | 0,889 |

- face.py đọc category_name cả đường thường và crop, lấy max hai bên trực tiếp. Enum cài sẵn cheek 7/8, eyeSquint 19/20, mouthSmile 44/45. Đọc FlatBuffers của face_blendshapes.tflite trong task SHA-256 `[private-digest]`. Đầu ra sigmoid 52 kênh. Tensor 44 FP16 hàng 7/8 có chuẩn L2 1,364/1,470, bias tensor 19 −0,126/−0,0445. Loại trừ trọng số toàn 0 và phép chia lại ở OTIS. Không có bằng chứng nhầm index. Không đủ dữ liệu huấn luyện để kết luận vì sao kênh má bão hòa gần 0 trên album này.
- Lỗi quyết định có thể tái hiện trong scene_eye_status. Có số má cực nhỏ vẫn được coi là có dữ liệu, nên nhánh ≥2 phiếu kết luận CLOSED trước nhánh xét eyeSquint. Không đổi số đo mí mắt. Tách việc đánh giá lý do loại ở bước quyết định cuối.
- A104/105 smile 0,53/0,54, squint 0,88/0,81 và yaw 25/27°. A293 và A471 cười 0,94/0,91, nheo 0,79/0,83, yaw −15,8/+14,3°. A209 cười 0,83 và nheo 0,80 nhưng chính diện yaw 4,6°, ba phiếu nhất trí. A208 và A420 cũng chính diện, không cười mạnh. Đây là đối chứng trực quan, chưa có nhãn chớp thật của chủ.

### E1 — Mô phỏng mắt

- Quyết định cuối chuyển Bỏ sang Duyệt khi mọi mặt lỗi đều có bằng chứng đối lập. Một nhánh yêu cầu cười ≥0,5, eyeSquint ≥0,70 và hai bên blink không cùng vượt 0,5 hoặc mặt xoay 10–45°. Nhánh kia cần đồng thời pitch ≤−20° theo dấu đo A1 và eyeLookDown hai bên ≥0,5. Các điều kiện là giả thuyết bảo vệ, chưa hiệu chuẩn ngoài album. Không thay công thức EAR, số phiếu, quyền người dùng hay tự nâng Đạt. Không dùng danh tính.
- `python -B -m pytest -q -p no:cacheprovider tests/test_context_review.py tests/test_v11_19_modes_logic.py::test_raw_quality_revision_3_all_source_modes` qua 4 ca trong 0,68 giây. QA cục bộ `eyes-tests1.json`. `python -B build/overnight-20261227/phase2.py eyes` với PYTHONPATH như A1 chạy lại evaluate và policy_disposition. Bản chưa bật cờ khớp 576/576, sau bật 172/239/42/123. [E1]([private-table-removed]) có 77 mẫu và mọi ảnh thay đổi, các cột trước/sau lần lượt nhóm/lý do/series/pose/anchor/đại diện/vai trò/tín hiệu, bỏ dấu phân cách cuối nếu trống. Giữ cố định nhóm, liên kết và marker bàn. A575 có thể đổi lý do Duyệt khi dựng lại marker.
- 29 ảnh Bỏ mắt sang Duyệt, 6 trong mẫu khóa. A104/105, A293, A471 chuyển Duyệt. A208/209/420 giữ Bỏ. Sáu ca kép vẫn bị BLUR chặn. Cảnh báo QC 42/576 = 7,29%. Chưa chứng minh từng ảnh đáng giao, chưa có lượt fresh mới.
