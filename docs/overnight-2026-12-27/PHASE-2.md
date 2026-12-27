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

### B1 — Điểm nét và lỗi đồng thời

**Đính chính Phase 1, mục 3 và cách gọi sáu ca ở E1.** Lọc policy_result.rules với enabled, applies và action=reject cho thấy A244 có BLUR + MOTION_BLUR. A273 mới là ca thứ sáu BLUR + EYES_CLOSED, đã ở Duyệt nhờ bàn. A244 giữ Bỏ vì không có bằng chứng đủ chắc để gỡ rung. Ảnh cho thấy người bên phải còn nét nhưng vai trò UNKNOWN. Xem lại crop riêng A244, A366, A372, A391, A397, A263.

- B1 yêu cầu khuôn mặt khác thuộc danh sách chủ thể, VALID, mũi rõ, tâm x trong 25–75%, y trong 20–75%, nét ít nhất gấp đôi ngưỡng cũ. PRIMARY phải rộng ít nhất 60% mặt lỗi rộng nhất. SECONDARY cần tín hiệu COMPARABLE_SCALE và ≥80%. Không áp dụng cho PINNED, relative blur hoặc quyết định tay. Vai trò chỉ dựa trên hình học với cả bốn vùng mắt/mũi/miệng UNCERTAIN cũng cần Duyệt. A263 thỏa điều này, chưa sửa detector hay khẳng định chắc chắn không có mặt. A160/163 mặt chính mềm và A030/031 rung vẫn Bỏ.
- A306 cười nheo, cả hai blend blink 0,447/0,498 đều dưới 0,5 dù EAR và CNN khép. Thử đầu chỉ xử lý hai bên khác phía 0,5 nên A306 vẫn Bỏ. Sửa để kiểm đúng phiếu bilateral bị thiếu khi đủ hai số và đúng hai phiếu khép. A391 quay 30,4°, pitch −19,9°, CNN hai bên −0,73 và 2,62. Khi quay ≥25°, cúi ≥15° và CNN một bên âm, bên kia ≥1 thì chuyển đánh giá mắt sang bất định. A088/A125 cũng thỏa. Đối chứng chính diện không đổi. A366 người bên cạnh nét 0,427 so với 0,035, kích thước tương đương. A372 có hai người nét. A397 mờ mép và cười nhắm mắt. A306/366/372/391/397 đều chuyển Duyệt sau khi kiểm cùng lúc hai luật. A273 vẫn Duyệt.
- Chạy pytest như E1 với riêng tests/test_context_review.py, 4 qua trong 0,63 giây (blur-tests2.json). `phase2.py fit0` dựng lại cả finish_fit từ marker trước RANGE, khớp toàn bộ A1 khi tắt cờ. [B1 cộng dồn]([private-table-removed]) 172/239/67/98. 54 chuyển Bỏ sang Duyệt gồm 31 mắt và 23 BLUR, 15 trong 77 mẫu. Không đổi nhóm, anchor, suất Đạt. Tỷ lệ Duyệt **11,63%** là rủi ro thực tế. Không đạt mục tiêu ít thao tác, cần tách ca có phương án dự phòng đáng tin cậy. Marker bàn đóng băng trong mô phỏng, A562/564/572/575 có thể đổi lý do Duyệt khi chạy mới.

### C1 — Tác động fit trước sửa

EDIT culling/keep_budget.finish_fit → _hard_range và culling/range_coverage.py, tests/test_range_coverage.py. Chỉ otis Ít duyệt mới có cờ phiên, budget 9, range dư. Giữ nguyên preview và xử lý đầy đủ qua cùng finish_fit. Chỉ trao đổi 1:1 trong ứng viên vốn Đạt trước RANGE. Không chạm bảng, thủ công, merge, kỹ thuật, Duyệt hay ảnh Bỏ. Không dùng identity. Không đổi cache, store hoặc liên kết gốc. Rủi ro hai người khác nhau có bố cục gần, mất khác biệt cử chỉ hoặc tăng số series trống. Kiểm cặp âm thay đổi yaw, donor có phụ thuộc, bảo vệ, số lượng và từng ID. Chạy tests/test_range_coverage.py và tests/test_keep_range_hard_logic.py non-Qt.

### C1 — Kết quả đổi suất

- Phát hiện _fit_warnings tính SAME_MOMENT ở cả ảnh đại diện. A1 không có ảnh Đạt nào mang rule reject, kể cả đại diện tốt. Thay vì bỏ ưu tiên chất lượng trên toàn album, xét riêng series có ít nhất hai đại diện trực tiếp bị RANGE cắt ở hai pose. Khôi phục tối đa một ảnh mắt OPEN có pose chưa có Đạt, xếp theo thứ tự chất lượng hiện có. Chỉ đổi với ảnh Đạt độc lập, liền kề một ảnh có người phụ thuộc theo anchor, tương tự về khung mặt, màu, biểu cảm, hướng và cách ≤30 giây. Không khẳng định đồng nhất nhân vật, không đánh dấu trùng, không sửa anchor.
- `phase2.py fit2` với cờ tắt khớp A1 toàn bộ, bật cờ cho [diff C1]([private-table-removed]). 58 ảnh đổi so A1, 16 trong 77 mẫu. Chỉ thêm bốn thay đổi so B1. A140 → Dự phòng, giữ A142 có A141 phụ thuộc. A430 → Dự phòng, giữ A431 có A429 phụ thuộc. A084 và A518 → Đạt, phục hồi quạt và rót ly. Đối chiếu trực quan tại visual/fitChecks1.jpg. A430 có tay đặt khác A431, A140 có tiền cảnh khác A142. Cần Muse cân nhắc giá trị hai biến thể. Cặp A222/223 giữ nguyên vì quay mặt. Không dùng pHash để tự loại.
- 172/239/67/98, 144–172, thiếu/vượt 0. Bàn 16/26. 55/57 SAME_MOMENT vẫn neo Dự phòng, hai neo A085→A084, A520→A518 có Đạt. Số series máy không còn Đạt tăng 40 → 41 do mất hai series cũ và hồi một series, còn A084 cùng series với A073. Đánh đổi có chủ ý, chưa giải quyết phân nhóm trộn cảnh. Dùng burst_rep của CSV A1 để đối chiếu liên kết SAME_MOMENT. Cột đại diện trong các diff là replacement_asset_id nếu có, không thay thế burst_rep.
- `pytest -q tests/test_range_coverage.py tests/test_keep_range_hard_logic.py` 7 qua trong 1,08 giây. Đã kiểm manual, bàn, thiếu neo và khác hướng. Không đo tốc độ từ replay.

### T1 — Tác động bàn trước sửa

EDIT culling/table_coverage.apply_table_coverage → core._table_coverage_disposition, tests/test_table_coverage_logic.py. Cùng cờ phiên mới, chỉ cụm bàn đã được nhận diện, một luật loại, không can thiệp toast thủ công, lỗi rung, nguồn, merge hoặc quyết định tay. Rủi ro che lỗi quan trọng hoặc lấy suất của khoảnh khắc khác. Kiểm mép so với trung tâm, A565/569, lỗi kép và từng suất mất đi. Áp lại table_coverage trên snapshot trước fit, so A1 trước bật. Tách mô phỏng khỏi fresh vì chưa tạo lại nhóm.

**T1 thử đầu bị loại.** table_sim.py fitT1 khớp A1 khi tắt cờ. Nếu nâng A560/561 theo dấu hiệu mắt và A562/564/572 theo mặt nét giữa bàn, đạt 21/26 nhưng RANGE cắt A325 khấn lễ, A365/367 mời hai người khác nhau, A477 phụ nữ đứng cùng nhau và A480 tiếp khách. 46 series trống. Kiểm visual/slots1.jpg và tableChecks.jpg. Không chấp nhận mất nội dung này. Thu hẹp giả thuyết thứ hai sang đổi suất sau fit, chỉ BLUR hoàn toàn ở rìa, phải có ít nhất hai mặt PRIMARY rõ gần giữa bàn, có khung thay thế tương tự đủ bằng chứng trong cùng nhóm. Bổ sung EDIT range_coverage và keep_budget cho việc giới hạn suất, không thay phép đo mắt. Kiểm lại cả ứng viên bị đẩy đi.

### T2 — Bàn sau kiểm đối chứng

- Không đưa thử nghiệm T1 vào sản phẩm. table_coverage giữ nguyên. Chỉ tiêu một suất nếu có một biến thể độc lập trong cùng group hai người cách ≤10 giây, hình học và màu gần nhau, một mặt thiếu đo, mặt đo được có hướng và biểu cảm gần nhau, ảnh thay thế OPEN đã làm neo. Bàn phải là thành viên cụm đã nhận diện, chỉ mờ rìa, không bị rung, có ít nhất hai PRIMARY rõ ở giữa. Ảnh ngoài bàn không được hưởng điều kiện này. Không gỡ cờ lỗi thật bằng điểm cười.
- `table_sim.py fitT2b` dựng lại cả apply_table_coverage và finish_fit, giữ nhóm A1, không chạy identity. Tắt cờ khớp A1, bật cờ cho [diff T2]([private-table-removed]) với trường burst_rep bổ sung cuối chuỗi. 63 ID thay đổi kể cả lý do, 16 trong 77 mẫu. 54 ca sang Duyệt như B1, bốn đổi suất như C1, A562/564/575 chỉ đổi lý do Duyệt do dựng lại marker. A572 → Đạt, chỉ mờ góc dưới phải, hai mặt giữa nét 0,57 và 0,16. A238 → Dự phòng, giữ A239 bắt tay cùng hai người cách 6 giây, khác hướng nhìn. A565/569 giữ Duyệt. A558/560/561/575 chưa đủ chắc về mắt, A571 còn cảnh báo người ở mép. A562/564 thiếu suất đổi đủ tin cậy.
- 172/240/66/98, 42 series trống, Duyệt 11,46%. **17/26 Đạt ở bàn (65,38%), thiếu 7 lượt so với 24/26**. Không lấy số member làm số lượt. Biên nhận fit mô phỏng bắt đầu summary rỗng nên table_kept trong đó chỉ phản ánh phần cộng thêm. Chưa đối chiếu fresh.
- Chạy pytest trên tests/test_range_coverage.py, tests/test_keep_range_hard_logic.py và hai node test_apply_no_rescue_for_non_rescuable_combo, test_stale_marker_is_stripped của test_table_coverage_logic.py. Lần đầu NameError vì chèn nhầm đoạn test, đã đặt lại đúng hàm, giữ các assertion. 10 qua trong 1,50 giây, receipt table2b.json.

### L1 và P1 — Tác động trước sửa

03:42 +07, git status -sb -uall sạch, git log -5 và HEAD/upstream cùng 14d8342, chỉ OTIS cũ 22040, không có Python chạy dở. Tiếp tục từ probe đã ghi cục bộ, không chạy lại A1.

- L1 EDIT diagnostics/timing.mark và diagnostics/shoot_trace_v3.RunTraceV3._append, tests/test_mixed_trace.py. Hai writer đang giữ hai lock khác nhau khi mở cùng JSONL. Dòng A1 9770 JSON V11_ANALYSIS_PLAN dài 1.003 byte CRLF, 9771 còn 10 byte cuối `initial"}\n`, 9772 ASSET_DONE. Kiểm tái hiện ghi lẫn rồi dùng một khóa trong tiến trình khi mở/ghi/đóng. Không khóa khi gọi observe_timing, không đổi trường, cap hoặc nuốt lỗi mới.
- P1 EDIT face._ensure, models/variant_landmarks và models/local_inference.py, tests/test_local_inference.py. Trước tạo Task trên Windows buộc WinINet dùng địa chỉ loopback riêng được giữ độc quyền, không listen, chỉ trong tiến trình, thất bại cấu hình thì không tạo Task. Rủi ro ảnh hưởng mọi WinINet trong tiến trình, chậm do retry hoặc mất model, kiểm dữ liệu giả, quan sát TCP trên cây QA, đối chiếu model health, thời gian và diff fresh. Không dùng tùy chọn hệ thống hay sửa DLL, cache, model hoặc phiên cũ. Hai mốc kiểm AST, pytest non-Qt giới hạn 90 giây và replay từng ID như T2.

### L1 — Ghi JSONL

Hai luồng cùng file, timing.mark payload 1.000 ký tự và RunTraceV3.emit ASSET_STAGE_TIMING. 800 dòng chưa tái hiện, 8.000 dòng tái hiện JSONDecodeError trước sửa (mixed-before-long.txt). Hai đường nay dùng timing.append_jsonl giữ cùng lock khi mở binary append, ghi UTF-8 LF và đóng. Không giải quyết nhiều tiến trình trực tiếp ghi chung file. Không sửa trace A1, không suy diễn nguyên nhân duy nhất từ lỗi tái hiện.

Pytest tests/test_mixed_trace.py, bản 8.000 dòng cục bộ test_mixed_long.py, test_timing_concurrent_marks_no_corrupt_lines và test_linked_trace_budget_and_nonfatal_errors qua 4/4 trong 6,04 giây. table_sim.py fitL1 và fitT2b giống từng byte cho 576 ID, SHA-256 `[private-digest]`. Cần kiểm số dòng và ID trên fresh.

### P1 — Clearcut trong MediaPipe 0.10.35

- [Thông báo của MediaPipe](https://github.com/google-ai-edge/mediapipe#privacy-notice) nêu có gửi số liệu sử dụng và hiệu năng. Không thấy công tắc tắt trong binding Python cài ở máy. DLL chứa chuỗi WinINet, portable_clearcut_uploader và play.googleapis.com/log. 105 lỗi A1 là FAILED_PRECONDITION do chưa tới thời gian upload. Không thể kết luận các lần khác đã gửi gì.
- `python -B build/overnight-20261227/probe.py` trên ảnh đen 256×256. Proxy loopback nhận CONNECT play.googleapis.com:443 rồi trả 403, không chuyển tiếp. deny.py giữ cổng độc quyền không listen, nhận 12029. Đây là bằng chứng Task cố mở kết nối. Không có yêu cầu test dùng ảnh thật.
- Theo [Microsoft, INTERNET_OPTION_PER_CONNECTION_OPTION](https://learn.microsoft.com/en-us/windows/win32/wininet/option-flags), dùng handle InternetOpenW khác NULL áp dụng cho tiến trình. Giữ socket 127.0.0.1 độc quyền suốt đời tiến trình. Không chạm thiết lập máy. Áp dụng cả face, pose và hand trước tạo Task. Giới hạn là mọi WinINet dùng cấu hình mặc định trong tiến trình đều bị ảnh hưởng, có thể có thời gian chờ. Không tắt bộ thu nội bộ, không bảo đảm chặn mọi giao thức. Nếu không cài được giới hạn thì báo model không khả dụng theo đường lỗi cũ.
- `product-probe/probe.py` trên ảnh đen chạy cả ba Task thành công, exit 0. 3 lỗi kết nối 12029, 80 mẫu TCP cách nhau ít nhất 150 ms không thấy peer. Không có bằng chứng truyền ra ngoài trong probe, lấy mẫu có thể bỏ sót kết nối ngắn. Giữ nguyên stderr. 2 test tests/test_local_inference.py qua trong 0,64 giây. table_sim.py fitP1 khớp từng byte fitT2b, SHA như L1.
- A/B kế tiếp dùng hai thư mục mới, cùng code chất lượng và chặn WinINet, quy trình A1 có thêm đếm TCP trong cây con. A đo trước thay đổi tốc độ, B sau thay đổi. So 576 ID, lý do, nhóm, đại diện và thời gian. Không dùng median cũ làm đối chứng.

### S1 — G1 trước thử hiệu năng

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. PA tại d5c08f0 đang chạy trong vùng riêng. A1 dùng tìm điểm nghẽn. FINALIZE 80,746 giây, delivery 56,327 giây, 52 decode preview SFace 23,99 giây và 104 kiểm nguồn 14,42 giây. 48 cặp so roster, 25 cặp có cả hai ảnh mới. FINAL_VERIFY 52,398 giây cần đo riêng. Không cộng thời gian song song để suy ra wall time.

- EDIT engine.finalize_groups gọi từ workflows/stream_analysis, models/face_identity.IdentityRun, culling/lean_pair_v10.LeanPairEvidence và tests/test_sface_overlap.py. Giả thuyết S1 là ghép kiểm nguồn và giải mã hai ảnh độc lập trong cùng cặp đã xác minh nền. Chỉ tự bật khi fresh RAW_ONLY, Auto song song selector 4, đủ RAM và CPU. Tôn trọng OTIS_SFACE_WORKERS=1. Không đổi thuật toán, giới hạn, SHA trước/sau, định dạng cache hay model. Tránh khởi chạy SFace trên mọi cặp ứng viên trước bằng chứng nền.
- Rủi ro SQLite sai luồng, chạm trần vector, hai file cùng nội dung, log mất ngữ cảnh, hủy và rò worker. Đọc và ghi cache tại luồng điều phối, nhận kết quả đúng thứ tự, có đường tuần tự và đóng pool. Kiểm pytest non-Qt cache SQLite, hủy, trần, cặp, AST, replay 576 và fresh PB. Yêu cầu không đổi quyết định, nhóm và đại diện 576/576, không lỗi trace, ghi tải máy, worker, RAM, phiên cũ, thời gian cùng điều kiện. Chưa kết luận nếu nhiễu.

### PA — xác minh fresh trước S1

- `python -B build/overnight-20261227/paired.py pa` tại d5c08f0, 03:46:02–03:56:11 +07. FRESH_POOL Auto Boost, RAW_ONLY 576, selector 4, Ít duyệt, context_review_version=1, profile còn lại như A1. PID 8080, exit 0, clean_close, 0 PID còn lại. Trace [private-id] generation 1, catalog [private-id] trong overnight-576-pa/localappdata/OTIS_CULLING. Manifest trước/sau, SHA model và từng fingerprint khớp. RUN_COMMITTED, ANALYSIS_END, report và 576 snapshot nhất quán.
- L1 kiểm 35.607 dòng, 0 lỗi JSON, errors=0, omitted rỗng, ASSET_STAGE_TIMING và ASSET_DONE đủ 576 ID mỗi pass kể cả A260. 576 worker result, 576 selection, CPU 576, store 576. P1 có 132 lỗi 12029, 0 FAILED_PRECONDITION. 286 mẫu TCP, 137 lượt thấy peer loopback, 0 peer khác, 0 lỗi lấy mẫu. Không suy rộng thành không thể egress.
- [[private-table-removed]]([private-table-removed]) chứa hợp của 77 mẫu khóa và mọi ID đổi với A1, 126 dòng. 21 trường đối chiếu trong paired_check.py, SHA-256 pa-field.json `[private-digest]`. Nhãn 9 phần so T2 đúng 576/576. 60 ảnh đổi nhóm (16 trong mẫu). 54 Bỏ sang Duyệt do mơ hồ, A084/A518 từ RANGE và A572 từ Duyệt vào Đạt, A140/A430/A238 trả suất về RANGE. A562/A564/A575 đổi lý do Duyệt, A310/A316 chỉ thêm ngữ cảnh mắt. Không đổi group, đại diện burst, anchor, manual. 172 Đạt, 240 Dự phòng (195 RANGE, 27 MOMENT, 18 POSE), 66 Duyệt (11,46%), 98 Bỏ. Bàn 17 Đạt và 9 Duyệt trên A551–576, còn thiếu 7. Giữ A565/A569 Duyệt.
- Bấm → DONE_SHOWN 602,296 giây (0,956 ảnh/s), supervisor 608,641 giây, ANALYSIS_START → FINAL_VERIFY_START 461,062 giây, verify 54,728, finalize 81,370, delivery 57,229, budget 21,472. 104 kiểm SHA 14,528 giây, 52 preview 24,594 giây. Trước chạy CPU máy 9,6%, RAM trống 8,16 GiB, OTIS 22040 CPU 0%, RSS 45.498.368 byte. Peak cây 5.694.574.592 byte, CPU mẫu ANALYSIS trung vị 47,7%. Số plan theo worker 8/7/6 là 289/15/144.

### S1 — triển khai và kiểm tập trung

Trước sửa test_coordinator_lookup_and_order tái hiện cache miss ở worker SQLite và thiếu close khi dọn. Sau sửa test_sface_overlap.py cùng test_sface_prefetch_workers_and_resolve_cancel và test_direct_pair_recovery_and_protection qua 6/6 trong 2,18 giây (S1after.json). Pool chỉ nhận ảnh thứ hai, tối đa một future đang chờ. Cả hai ảnh phải có mặt quan sát, SHA khác nhau, còn dư sức chứa 2 × MAX_FACES. Truyền context timing, giữ hai lần kiểm SHA, xử lý TimeoutError do worker ném, đóng pool trong finally. fitS1.csv khớp fitT2b từng byte, SHA như L1. Replay không thực thi SFace. Chờ PB để đo và xác nhận.

### PB — cặp tốc độ S1

`python -B build/overnight-20261227/paired.py pb`, 7006f98, PID 20156, 03:58:22–04:07:56 +07, exit 0, clean_close, không còn PID con. Trace [private-id] generation 1, catalog [private-id] tại overnight-576-pb/localappdata/OTIS_CULLING. 35.701 dòng hợp lệ, errors=0, omitted rỗng, 576/576 initial INFERENCE và final OK, 576 selection, store, worker result và snapshot. 130 lỗi kết nối 12029, 271 mẫu TCP thấy 140 peer loopback, 0 khác, 0 lỗi. Không khẳng định tuyệt đối bằng lấy mẫu.

- PA/PB cùng cấu hình, profile, mode FRESH_POOL max, plan C CPU 70%, 2 luồng ONNX và 2 decode, I/O 6, CPU provider 576, submitted/completed 576, không retry hoặc stale, manifest và model khớp. OTIS cũ nhàn rỗi cả hai. PB bắt đầu CPU máy 4,8%, trống 8,39 GiB, RSS OTIS cũ 45.465.600 byte. Peak cây 5.970.993.152 byte. CPU mẫu ANALYSIS trung vị 41,2%. Plan 8/7/6 worker có 296/0/173 lần. Cả hai spawn 11, pop 6, chi phí spawn 20,077 → 13,219 giây.
- [[private-table-removed]]([private-table-removed]) chỉ có 77 mẫu khóa vì **0/576 đổi**. Hai JSON chuẩn hóa giống SHA-256 pa-field.json, 21 trường gồm lý do, group, burst, anchor, series, pose, role, signal, delivery, issues, manual, merge và quyết định. Không chứng nhận byte toàn bộ DB hoặc vector. Kết quả và rủi ro chất lượng như PA.

| Thời gian giây | PA | PB |
|---|---:|---:|
| Bấm đến DONE_SHOWN | 602,296 | 568,609 |
| Supervisor | 608,641 | 574,219 |
| ANALYSIS_START đến verify | 461,062 | 443,537 |
| FINAL_VERIFY | 54,728 | 54,705 |
| FINALIZE | 81,370 | 66,486 |
| Trong đó delivery | 57,229 | 41,264 |
| Trong đó budget | 21,472 | 21,897 |
| Từ đầu trace tới worker result thứ 144/288/432/576 | 111,644 / 221,041 / 338,444 / 454,481 | 108,621 / 211,540 / 320,379 / 437,167 |

PB 1,013 ảnh/s. **Giảm quan sát 33,687 giây (5,59%) toàn lượt, riêng FINALIZE 14,884 giây (18,29%)**. Trước SFace đã lệch 17,525 giây, tải máy và số lane thực tế khác, chỉ một cặp. Không gán toàn bộ cải thiện cho S1. 23 cặp thực sự chạy song song. Số lần từng stage SFace trên từng ID trùng nhau, tổng 104 kiểm SHA, 52 preview, 114 vector, 10 kiểm fallback. Hợp các khoảng [t − elapsed_ms/1000, t] của bốn stage xấp xỉ 40,320 → 24,324 giây, phù hợp delivery giảm 15,965 giây. Sai số do thời điểm log.

FINAL_VERIFY có 23,398/21,389 giây ASSET_DONE và 3,592/3,894 giây coordinator. Chênh từ V11_COORDINATOR_ASSET trước tới ASSET_DONE kế trừ elapsed_ms kế cộng thành 27,330/29,120 giây. 77/80 khoảng >100 ms chiếm 23,412/24,960 giây. Thiếu thời gian callback, dọn object, ghi log nên chưa gán nguyên nhân.

### S2 — G1 thời gian chờ WinINet

Hai lần đóng ba Task trong mỗi process, ảnh đen 256², `python -B build/overnight-20261227/synthetic.py compare`, thư mục riêng từng lần, thứ tự ABBA. P1 19,688/17,406 giây với 6 lỗi 12029 mỗi lần. Trả 403 trên chính cổng loopback độc quyền mất 4,453/4,687 giây, mỗi lần 6 yêu cầu bị chặn, 6 PERMISSION_DENIED. 408 mẫu TCP không thấy peer ngoài loopback. Chỉ tính thời gian process thử, không ngoại suy cho 576 ảnh.

EDIT models/local_inference.restrict_metrics và tests/test_local_inference.py. Thay chờ kết nối bằng từ chối 403 cố định, chỉ bind 127.0.0.1, giữ độc quyền suốt process, một luồng daemon, không chuyển tiếp, không lưu, không parse, đọc giới hạn với timeout. Rủi ro có cổng listen nội bộ, lỗi thiết lập, client chậm, thoát tiến trình. Kiểm giả trước fresh PC, giữ hạn chế WinINet, quan sát peer, diff 576. Không sửa máy. G1 tiếp theo chỉ đo chi phí giữa hai ảnh nếu còn cần.

### S2 — từ chối tại loopback

- EDIT đúng G1. Chỉ Windows, endpoint riêng theo tiến trình bind 127.0.0.1 với SO_EXCLUSIVEADDRUSE. Một daemon nhận từng kết nối với timeout 250 ms, bỏ tối đa 512 byte, đáp cố định 403 rồi đóng. Không đọc toàn bộ request, không xác lập tunnel, không chuyển tiếp. Khác P1 ở việc listen tại cổng cục bộ. Client nội bộ có thể chiếm hàng chờ, ảnh hưởng tốc độ. Vẫn giữ giới hạn WinINet theo tiến trình, không chứng nhận mọi giao thức. Không đổi cấu hình máy.
- pytest tests/test_local_inference.py, 3 qua trong 0,76 giây (S2after.json). `synthetic.py product` trên dữ liệu giả, 4,688 và 4,672 giây, exit 0, stderr mỗi lần 6 HttpResponse[403] và 0 lỗi 12029, 60 mẫu TCP không thấy peer ngoài loopback. served chỉ đếm tại proxy probe tự tạo ở nhánh reject, kiểm bản sản phẩm bằng stderr. fitS2.csv giống từng byte fitT2b, 576/576. So PB với PC sau push.

### PC — cặp tốc độ S2

- `paired.py pc` tại 57edfc2, 04:11:41–04:20:52 +07, PID 24328, exit 0, clean_close, không còn PID con. Trace [private-id] generation 1, catalog [private-id] trong overnight-576-pc/localappdata/OTIS_CULLING. 35.781 dòng hợp lệ, errors=0, omitted rỗng. Hai pass đủ 576 ID, selection, worker result, store, snapshot 576, provider CPU, không retry/stale. So PB bằng paired_check.py và so trực tiếp hai JSON chuẩn hóa, SHA trùng PA, **0 diff 576/576**. [[private-table-removed]]([private-table-removed]) chứa mẫu khóa 77 và các cột như PB. Vẫn 172/240/66/98, bàn 17/26. Chưa đạt hai mục tiêu QC.
- Stderr 131 HttpResponse[403] và 131 PERMISSION_DENIED tương ứng, 30 FAILED_PRECONDITION chưa đến hạn, 0 lỗi 12029. 261 lần lấy mẫu TCP, không thấy peer, 0 lỗi. Chính các phản hồi 403 cục bộ cũng không hiện trong mẫu nên lấy mẫu không thể chứng minh chặn tuyệt đối.
- Cấu hình PB, cùng SHA nguồn/model. CPU máy đầu lượt 4,6%, RAM trống 8,47 GiB, PID 22040 CPU 0%, RSS 45.465.600 byte, I/O 0. Peak cây 5.644.529.664 byte, CPU mẫu trung vị 40,3%. Plan 8/7/6 worker 234/0/244, FRESH_POOL max C CPU 70%, 2/2 luồng và I/O 6. 11 spawn 13,266 giây, 4 pop 5,532 giây. Cột mốc worker result 144/288/432/576 tại 96,391/196,346/300,326/416,534 giây từ đầu trace.
- Bấm → DONE_SHOWN 546,125 giây (1,055 ảnh/s) so PB 568,609, giảm 22,484 giây (3,95%). Supervisor 551,016 giây, đến verify 423,048, verify 53,876, finalize 65,311, trong đó delivery 40,194 và budget 21,778. Vẫn 23 cặp SFace. Mức chờ giảm đã tái hiện độc lập trên ảnh đen. Tổng chênh lệch cả lượt còn chịu nhiễu điều phối, số lần pop và worker thực tế khác nhau.

### G1 — Đo chi phí FINAL_VERIFY

PC vẫn còn 26,070 giây giữa hai lượt score sau trừ thời gian ASSET_DONE, 71 khoảng >100 ms chiếm 22,104 giây. Chưa đủ bằng chứng sửa. Chỉ EDIT cục bộ script QA trong build/overnight-20261227, READ_ONLY sản phẩm. PD dùng sys.monitoring Python 3.12 giới hạn theo code object điều phối, thời gian dòng và GC tổng hợp, không ghi biến hoặc dữ liệu ảnh. Cùng điều kiện fresh và kiểm 576, có overhead đo nên không lấy PD để kết luận cải thiện. Tuyệt đối giữ xác minh nguồn, callback tiến độ, thứ tự, khả năng hủy và cache. Nếu không tách được thì lưu giới hạn đo.

### PD — đo riêng đường signal

- 4f11381, `diagnose.py pd` dùng pdmon.py gọi cùng main offscreen, giám sát cục bộ từ dòng 337 đến 350 của workflows/stream_analysis.py. PID 24340 04:22:58–04:32:08 +07, clean_close exit 0. Trace [private-id] generation 1, run [private-id]. JSONL hợp lệ, đủ hai pass và 576 snapshot. 21 trường trên 576 ID trùng PA, SHA như trên. Bấm tới DONE_SHOWN 545,265 giây, có phí đo.
- supervisor-pd/lines.json ghi 56,522 trong 56,525 giây verify. Dòng 349 gọi on_progress 576 lần mất 30,389 giây, 88 lần >100 ms chiếm 27,496 giây, max 493 ms. Tổng thời gian dòng mở/đóng JSONL 1,655 giây, GC ba thế hệ 0,366 giây lồng trong các dòng. Chứng cứ định vị chờ tại callback, chưa tách scheduler, GIL hay Qt. AnalysisWorker truyền self.progress.emit, slot _analysis_progress không dùng i khi tín hiệu đến từ worker đang chạy, chỉ đặt tổng còn thiếu và lên lịch hiển thị 2 giây/lần.

### S3 — G1 giới hạn tín hiệu lặp

- EDIT app.AnalysisWorker, desktop/progress_page.py, tests/unit/test_v6_progress.py. Giữ nguyên mọi callback thư viện, kiểm nguồn, sample, photo, manifest, pause/cancel và phân tích legacy. Chỉ gộp tín hiệu Qt gửi từ đường streaming mỗi 2 giây trong final verify, giữ lần đầu, đổi tổng và lần cuối. Không chia sẻ state giữa run. Rủi ro chậm nhận tổng ban đầu, mất tín hiệu cuối, thay đổi thời điểm hủy. Kiểm đồng hồ giả, trường hợp 1/576 ảnh, đổi tổng, luồng mẫu, render cadence, stat fallback, replay và fresh PE so PC không gắn monitor.

### S3 — tín hiệu giao diện

- Mỗi lượt streaming tạo callback riêng, phát lần đầu, lần cuối, đổi tổng hoặc khi đủ 2 giây theo monotonic, dùng cùng chu kỳ ProgressCadence. Legacy giữ nguyên. Không can thiệp stream_analysis, không gộp kiểm tra, dữ liệu hoặc sample. File progress_page.py cũ CRLF đã chuyển LF theo brief, git diff --ignore-space-at-eol cho 20 dòng thêm và 1 thay thế tại file đó.
- S3after.json, pytest 8 qua trong 1,39 giây với test_verification_progress_preserves_boundaries_and_total_changes, test_render_cadence_consumes_only_dirty_events_and_forces_transitions, test_stream_publishes_early_and_counts_canonical_manifest_once, test_pause_excludes_only_wall_time_when_all_workers_wait, test_single_decimal_and_durable_save_gate và test_tail_stat_verify_logic.py. fitS3.csv khớp fitT2b 576/576 từng byte, SHA như L1. Chưa nghiệm thu giao diện.

### PE — cặp tốc độ S3

- `paired_next.py pe` chỉ thay danh sách tag cho phép của paired.py. c5ca932, PID 18648, 04:34:16–04:42:55 +07, exit 0, clean_close, hết PID. Trace [private-id] generation 1, catalog [private-id] trong overnight-576-pe/localappdata/OTIS_CULLING. 35.738 dòng, 0 lỗi, 0 omitted. Hai pass 576 OK, đủ store, selection, worker result, snapshot. CPU provider, không stale/retry. 137 phản hồi 403, 24 chưa tới hạn, 0 lỗi 12029, 245 mẫu TCP thấy 1 loopback, 0 khác. [[private-table-removed]]([private-table-removed]) gồm 77 mẫu khóa. **0 diff 576/576** so PC, 21 trường cùng SHA như PA. 172/240/66/98, 17 bàn Đạt, 9 Duyệt.
- Như PC, Boost C, FRESH_POOL, CPU 70%, 2/2 luồng, I/O 6. Plan 8/7/6 worker 223/0/228. Trước chạy CPU 3,9%, trống 8,48 GiB, OTIS cũ CPU 0,2%, I/O 0, RSS 45.465.600 byte. Trung vị CPU mẫu 40,95%, peak cây 5.714.534.400 byte. 11 spawn 13,047 giây, 4 pop 4,046 giây. Cột mốc 144/288/432/576 tại 97,247/198,466/304,046/419,172 giây.
- PC → PE không monitor. Bấm đến DONE_SHOWN 546,125 → 513,813 giây (1,121 ảnh/s), giảm **32,312 giây (5,92%)**. Supervisor 519,469 giây. Trước verify 423,048 → 425,166. **FINAL_VERIFY 53,876 → 19,866 giây**, chênh 34,010 giây. Khoảng giữa các ảnh sau trừ ASSET_DONE giảm 26,070 → 1,155 giây, khoảng >100 ms giảm 71 → 3. ASSET_DONE 23,149 → 14,480 giây, dao động ngay trong xử lý ảnh cũng đóng góp, không quy toàn bộ cho signal. Vẫn 576 put observation, 491 put checkpoint. FINALIZE 65,311 → 64,947 giây, delivery 40,581, budget 21,679. Một cặp, chưa xác nhận cảm nhận UI của chủ.
- So PA tới PE giảm quan sát 88,483 giây (14,69%), có cả nhiễu tải máy và thay đổi nhịp worker, không so với median Boost lịch sử.

### S4 — G1 điều phối

PE có CPU trung vị mẫu 40,95%, 228/451 lần lên kế hoạch 6 worker, 11 spawn và 4 pop. Giả thuyết đổi độ phức tạp cảnh làm nhiễu so sánh cửa sổ throughput. Chỉ thử nghiệm có sẵn OTIS_LANE_EXPERIMENT=D riêng cây PF. D bỏ tác động gợi ý giảm theo throughput, giữ cap CPU, RAM và planner an toàn. READ_ONLY analysis_pool và perf_planner. Không tăng trần, không đổi mặc định nếu không có bằng chứng bền vững. Kiểm thời gian, RAM, worker, hash và diff PE/PF.

### PF — không chọn D

- Riêng QA `OTIS_LANE_EXPERIMENT=D`, paired_next.py pf tại c40e2ce, PID 24480 04:44:14–04:53:01 +07, clean_close exit 0, không còn PID con. Trace [private-id] generation 1, catalog [private-id]. 35.522 dòng sạch, không omitted/errors, 576 initial và final OK, 576 store, selection và snapshot, 0 retry/stale. 149 từ chối 403, 24 chưa tới hạn, 244 mẫu TCP không thấy peer. [[private-table-removed]]([private-table-removed]) và so 21 trường JSON chuẩn hóa trùng SHA với PE trên 576/576.
- Như PE trừ biến D. CPU trước 4,6%, RAM trống 8,52 GiB, OTIS cũ nhàn rỗi. 463/463 plan 8 worker, 7 spawn, 0 pop. CPU mẫu 46,45%, peak 6.089.719.808 byte, tăng 358 MiB. Các mốc 94,962/197,798/304,571/420,688 giây. Tổng 520,578 giây, chậm hơn PE 6,765 giây (1,32%), trong đó trước verify 427,240, verify 22,225, finalize 66,302. Supervisor 526,906 giây. Chưa có bằng chứng D cải thiện, giữ mặc định C, không đổi cap.

### S5 — G1 bỏ tính trước không có cặp

- PE có 212 series trên 411 ảnh, 52 series nhiều ảnh, **160 series đơn**. keep_budget gọi keep_series.pose_groups cho từng series. Với workers >1 hiện lên lịch encoder.prefetch cho cả phần tử đầu tiên dù không có ai để so. Giá trị này không được tiêu thụ, chiếm tài nguyên và slot chờ. Không dùng subject_encoded để suy số lần prefetch, chỉ đếm vector đã dùng.
- EDIT culling/keep_series.pose_groups và tests/unit/test_tail_parallel.py. Chỉ trả về nhóm hiển nhiên khi còn một phần tử sau sắp thứ tự. Không đổi caller, check hủy, model, cache, ngưỡng, scoring, quyền chọn. Kiểm 0/1/nhiều ảnh, decor, resolve/cancel, fitS5 và PE → PG (C). Đòi 0 diff.

### S5 — số tác vụ DINO

Test trước sửa bắt được một yêu cầu subject trên chuỗi đơn (S5before.json). Sau sửa test_singleton_pose_never_prefetches_dino, test_dino_prefetch_resolves_same_value_and_cancel, test_pose_split_by_subject, test_pose_split_by_zoom và test_decor_split_by_layout qua 5/5 trong 1,05 giây (S5after.json). fitS5.csv trùng byte T2, chưa chạy DINO trong replay. Tiếp theo PG C đối chiếu PE C.

### PG — cặp tốc độ S5

- `paired_next.py pg`, 8815e40, PID 19084, 04:54:54–05:03:30 +07, exit 0, clean_close, không còn PID con. Trace [private-id] generation 1, catalog [private-id]. 35.759 dòng hợp lệ, 0 errors/omitted, đủ 576 ảnh cả hai pass, selection, store và snapshot. 132 phản hồi 403, 31 chưa tới hạn. 243 mẫu TCP không thấy peer. [[private-table-removed]]([private-table-removed]) gồm 77 mẫu khóa. So 21 trường trùng SHA PE, **0 diff 576/576**.
- Lại dùng C như PE. Trước lượt CPU 3,9%, RAM trống 8,38 GiB, OTIS cũ CPU và I/O 0, RSS 29.212.672 byte. Plan 8/7/6 worker 248/0/226. Mẫu CPU trung vị 42,1%, peak cây 5.762.007.040 byte, 11 spawn, 4 pop, không retry/stale. Mốc 144/288/432/576 tại 96,164/202,876/303,756/420,749 giây.
- Bấm đến DONE_SHOWN **510,547 giây** (1,128 ảnh/s). Supervisor 515,687 giây. Trước verify 426,855, verify 20,096, finalize 59,617, delivery 40,306. Budget từ 21,679 xuống 16,595 giây. Chênh toàn lượt PE → PG −3,266 giây (−0,64%), dưới 1%, chưa đủ kết luận tốc độ tổng. Giữ sửa vì bỏ công việc chắc chắn không có bên tiêu thụ. PA → PG giảm quan sát 91,749 giây (15,23%). Không ép Duyệt 66/576 hay bàn 17/26.

### S6 — G1 kiểm DINO và SQLite

READ_ONLY storage/v10_preview_store.V10PreviewStore.get, workflows/reclassify và storage/analysis_checkpoints. EDIT culling/keep_series.SubjectEncoder.prefetch và tests/unit/test_tail_parallel.py nếu tái hiện. Khi không có thumbnail, Pixels._fetch có thể gọi SQLite trên worker khác luồng tạo connection rồi coi exception là thiếu preview. Kiểm bằng PNG giả và DB RAM, so đường tuần tự, preview thiếu/hỏng, cancellation, ảnh đủ thumbnail. Chỉ để tra preview ở luồng sở hữu nếu có DB, giữ nguồn và cache cũ, không ghi lại lịch sử. PG có 411 thumbnail nên không đo được lỗi refilter này bằng fresh. Cần test riêng. Rủi ro giảm tốc đường cache-only, kết quả phân loại lại có thể khác nếu trước đó thiếu bằng chứng.

### S6 — preview trên luồng sở hữu

- S6before.json tái hiện vector None với PNG đặc màu (11,24,33) còn nguyên trong SQLite :memory: ở luồng gọi. V10PreviewStore.get bắt sqlite3.Error rồi trả None. Khóa tuần tự không chuyển quyền sở hữu connection. SubjectEncoder.prefetch nay bỏ qua enqueue nếu thiếu thumbnail và có connection, để vector/layout chạy đường đồng bộ hiện có. Không ghi DB mới vào phiên cũ.
- S6after.json, 5 qua trong 1,26 giây. test_dino_prefetch_reads_stored_preview_on_connection_thread xác minh cả subject/layout, digest sai hoặc thiếu trả None, kèm test_singleton_pose_never_prefetches_dino, test_dino_prefetch_resolves_same_value_and_cancel, test_source_fallback_v6_only, test_source_missing_file_counts_missing. Dùng encoder giả cô lập đường pixel, chưa đo chất lượng refilter thật. fitS6 trùng từng byte fitT2b. PH chạy C kiểm đường fresh không hồi quy.

### PH — hồi quy sau S6

- `paired_next.py ph`, 6286912, PID 5640, 05:05:54–05:14:35 +07, exit 0, clean_close, 0 PID còn lại. Trace [private-id] generation 1, catalog [private-id]. 35.649 dòng hợp lệ, 0 omitted/errors, 576/576 initial và final OK, đủ selection/store/snapshot, không stale/retry. TCP 243 mẫu không thấy peer. 136 từ chối 403, 37 chưa đến hạn. [[private-table-removed]]([private-table-removed]), 21 trường 576 ID giống từng byte với PE và PG, gồm 77 khóa. 172/240/66/98, 17/26 bàn.
- Cùng Boost C. CPU đầu 5,3%, trống 8,46 GiB, OTIS cũ CPU và I/O 0, RSS 29.212.672 byte. CPU mẫu trung vị 45,3%, peak cây 6.143.279.104 byte. Plan 8/7/6 worker 328/0/131, 11 spawn, 6 pop. Mốc 144/288/432/576 tại 96,230/199,242/306,247/426,337 giây. Bấm đến DONE_SHOWN 515,719 giây (1,117 ảnh/s), supervisor 521,437 giây. Trước verify 431,292, verify 21,070, finalize 59,302, budget 16,241. So PG +5,172 giây (1,013%), riêng trước verify +4,437 giây. S6 nhằm sửa tính đúng trên nhánh thiếu thumbnail, không có kết luận speedup. Không làm tròn xuống dưới cổng 1%.
- `s6real.py` exit 0, checkpoint đúng PH mode=ro, không fallback nguồn. Bỏ thumbnail trên bản sao RAM, lấy PNG có SHA hợp lệ qua V10PreviewStore và so với bản sao dùng chính PNG trong RAM. A084/A518/A140, subject và layout, 6/6 vector DINO 384 phần tử khớp chính xác, CPUExecutionProvider, db.total_changes=0. Không đẩy vector. A572 không có preview phù hợp trong checkpoint nên vòng kiểm chuyển tiếp. Đây là kiểm đường pixel và encoder, chưa chứng nhận toàn quy trình refilter GUI.

### S7 — G1 thử chế độ chờ ONNX

READ_ONLY performance/session_factory.make_session. Thử OTIS_ONNX_SPIN_OFF=1 cục bộ riêng PI bằng đúng runner như PH, C, không đổi CPU target, số luồng hay model. Nhiều session cùng chờ có thể tốn CPU hoặc tắt spin có thể làm chậm. Đánh giá CPU, RAM, worker, thời gian và từng ID. Chỉ xem xét mặc định nếu cải thiện lặp lại được và không đổi kết quả. Sau thử chuyển sang kiểm QC nếu không có lợi rõ.

### PI — không đổi mặc định ONNX

- `OTIS_ONNX_SPIN_OFF=1` trong process chạy paired_late.py pi, C như PH, 97f3928, PID 18232 05:16:15–05:24:56 +07, exit 0, clean_close, không còn PID con. Trace [private-id] generation 1, catalog [private-id]. 35.789 dòng, errors=0, omitted rỗng, 576 initial và final OK, store, selection, snapshot. 134 phản hồi 403, 27 chưa tới hạn, 246 mẫu TCP không thấy peer. [[private-table-removed]]([private-table-removed]), 21 trường trùng SHA PH trên 576 ảnh.
- CPU trước 3,9%, trống 8,55 GiB, PID cũ nhàn rỗi. CPU mẫu trung vị 40,55%, peak cây 5.602.574.336 byte. Plan 8/7/6 worker 236/0/247, spawn 11, pop 4, 0 stale/retry. Mốc 98,238/198,263/302,809/422,317 giây. Bấm đến DONE_SHOWN 515,328 giây, supervisor 521,219 giây, trước verify 428,451, verify 22,339, finalize 60,490. So PH giảm 0,391 giây (0,076%). Chưa chứng minh tác động riêng lên CPU/RAM khi lịch worker khác. Không đổi mặc định, chuyển sang QC theo PLAN-V2.

### Q1 — G1 kiểm bốn nhóm khi mở lại

- Đã tái hiện report-final.json → actions[-1].result ở PA/PE/PH chỉ có KEEP 172, REVIEW 66, REJECT 98. Tổng 336 dù total 576, thiếu đúng RESERVE 240. validate_scenario từ chối RESERVE với CATEGORY. Đây là lỗi runner QA, catalog đủ. EDIT desktop/offscreen_automation.validate_scenario, Runner.snapshot và Runner.begin, tests/unit/test_v11_1_automation.py. READ_ONLY app và desktop/otis_shell, review_filters, filter index và transfer. Chỉ thêm khóa nhóm và nhãn vào kết quả QA, cho phép click đúng nút có sẵn. Không cho phép chọn thuộc tính tùy ý, không chuyển file, không đổi số rejected cấp catalog.
- PJ dùng C mặc định sau khi bỏ biến ONNX, kịch bản PH cộng bốn tab, kiểm bộ lọc, mở lịch sử, kiểm lại bốn tab và chụp cục bộ. So tổng, tập ID từng tab, nhãn và số chuyển với catalog. Thêm test non-Qt allowlist, AST, diff và fit. Rủi ro runner phụ thuộc đủ ba khóa, điểm kiểm có thể bộc lộ lỗi UI độc lập. Chưa thay đổi giao diện thật.

Q1 thêm RESERVE trong danh sách cố định, category_labels, từ chối nút ẩn/vô hiệu và mọi khóa lạ. test_scenario_allowlist, test_unique_run_scope qua 2/2 trong 0,81 giây (Q1after.json). fitQ1.csv trùng byte fitT2b. Kịch bản thực tế PJ sau push.

### PJ — kiểm Q1

- `qa_categories.py pj`, C như PH, b5eb42c. PID 9844 05:26:52–05:35:39 +07, exit 0, clean_close, không còn PID con. Trace [private-id] generation 1, catalog [private-id]. 35.790 dòng sạch, errors=0, omitted rỗng, initial/final, store, selection, snapshot đều đủ 576 ID, không stale/retry. 136 từ chối 403, 31 chưa tới hạn, 249 mẫu TCP không thấy peer. [[private-table-removed]]([private-table-removed]), 21 trường 576 ID khớp PH, SHA như PA.
- CPU trước 5,6%, trống 8,59 GiB, OTIS cũ CPU 0,2%, I/O 0. Mẫu CPU trung vị 41,0%, peak cây 5.901.975.552 byte. Plan 8/7/6 worker 235/0/248. Mốc 99,799/199,368/306,264/419,195 giây. DONE_SHOWN 510,625 giây, verify 20,444, finalize 60,492. Supervisor 527,406 giây gồm kiểm giao diện. Không gán chênh thời gian cho thay đổi ở runner sau DONE_SHOWN.
- 17 bước. So trực tiếp visible_ids với catalog trước và sau reopen đúng cả 8 lần click. Đạt 172, Duyệt 66, Bỏ 98, Dự phòng 240. Nhãn và nút chuyển Đạt 172 khớp. Thử bỏ hai bộ lọc giao nhau EYES_CLOSED và tag/AWAY_FROM_CAMERA rồi bật lại và reset, số ảnh thấy và số đề nghị chuyển trùng 90/85/90/172/90/172. Không chuyển file thật. 82 ảnh Đạt có nhãn mắt là chỉ dấu cần kiểm ý nghĩa bộ lọc, không tự suy 82 lỗi.
- Logo ICO SHA-256 `[private-digest]`, 26.822 byte, PIL đọc đủ 10 cỡ RGB 16–256. Shell lấy 34 px, app, automation và spec cùng nguồn. ui-005.png và ui-016.png cục bộ có logo, thấy nhãn bốn nhóm và hai lỗi Q2/Q3. Chưa kiểm độ nét màn hình Windows hay nghiệm thu GUI.

### Q2 — G1 trạng thái Gu

PJ sau fresh và reopen báo Chờ lọc lại dù không thao tác Gu. So analysis[0].profile với actions[4/11].result.profile chỉ lệch raw_quality_version=4 và context_review_version=1, hai cờ đóng dấu khi chạy trong enable_raw_quality_revision. EDIT otis_profiles và desktop/profile_editor.ProfileController.update_status chỉ ở phép so nhãn, test non-Qt và Runner.snapshot thêm trạng thái hiển thị để QC. Bỏ qua đúng hai cờ chỉ có ở bản chạy, bảo toàn khác biệt Gu, mode, rule, version và tham số. Không sửa snapshot lưu, logic phân tích hoặc cache. Kiểm ca âm và chạy cùng Q3.

Q2 sửa riêng phép so và thêm pending_profile vào snapshot QA. test_picker_compares_user_settings_without_run_stamps và test_freeze qua 2/2 trong 0,85 giây, fitQ2 khớp T2 từng byte. Chờ kiểm màn hình lại sau Q3.

### Q3 — G1 số đếm trên thẻ và lịch sử

Ở PJ thẻ lịch sử ghi 338 bỏ. SessionCatalog._counts lưu rejected gộp Bỏ và Dự phòng, OtisActions._render_history lấy số chuyển đã trừ mặt nạ thay cho số Đạt trong phiên. Còn 82 ảnh Đạt khớp khóa EYES_CLOSED của bộ lọc tổng “Mắt · nhóm” gồm 78 UNKNOWN và 4 SQUINT_SMILE, không phải 82 chớp đã xác nhận.

- EDIT desktop/review_filters, otis_actions._render_history, history_dialog.refresh, otis_shell.counts, app._refresh_counters, storage/notification_snapshot.snapshot_lines và offscreen_automation.Runner.snapshot, tests/test_history_counts.py. Đang mở lấy số bốn nhóm từ index chưa trừ mask. Nếu chỉ có metadata gộp, ghi rõ Bỏ + dự phòng. Không cập nhật DB, không đọc thêm từng ảnh khi khởi động. Rủi ro nhầm số đếm khi lọc, thiếu nhóm ở phiên cũ, thay đổi nhãn lịch sử. Kiểm thuần Python cho hai trạng thái và snapshot cũ, kiểm mở lại cùng Q2.
- Q4 CONDITIONAL nhãn chuyển. Đọc PJ mode=ro qua select_export_records, keep=False cho 338 gồm 98 REJECT và 240 RESERVE, keep=True đúng 172 KEEP. Không COPY, không thay đổi tập chọn hoặc journal.

Q3 thẻ active lấy từ index, gỡ biến đếm review thừa không còn caller, footer thêm dự phòng. Thẻ chưa mở, danh sách lịch sử và thông báo chỉ có metadata gộp ghi “Bỏ + dự phòng”. history_dialog.py chuyển mixed sang LF. Q3after.json qua 4 test trong 1,17 giây gồm tests/test_history_counts.py, test_snapshot_optional_elapsed_and_folder_pd08 và test_notification_snapshot_migration_and_same_run_history. fitQ3 trùng byte T2, chưa nghiệm thu GUI.

### Q4 — G1 nhãn phạm vi chuyển ảnh

- EDIT desktop/transfer_dialog.TransferPlanDialog.__init__ và _target_changed, otis_actions._refresh_gates, review_filters và tests/test_history_counts.py. REJECT gộp cả Dự phòng theo select_export_records đã xác minh trên PJ. Ghi đúng nhóm trong lựa chọn, tiêu đề, xem trước và xác nhận khi có Dự phòng. Không thay đổi bool, thứ tự, đường dẫn, đích, giữ nguyên tập file và guard. READ_ONLY COPY/journal và model. Kiểm nhãn âm/dương, test giữ nguyên tập chọn và chạy lại đối chiếu PJ không chuyển ảnh. Nếu chỉ có nhãn legacy, vẫn dùng nhãn cũ khi không có dự phòng.

Q4after.json, 2 test qua trong 1,03 giây với test_transfer_names_both_groups_only_when_included và test_tag_exclusion_export_exact_ids_and_revalidation. Đọc PJ mode=ro sau sửa đối chiếu từng ID, nhãn “ảnh đạt” với đúng 172 và “ảnh bỏ và dự phòng” với đúng 338. fitQ4 trùng byte T2. transfer_dialog.py chuyển mixed sang LF, diff bỏ qua EOL chỉ 5 dòng thêm và 2 dòng gỡ. Không chạm thao tác COPY. Cần chủ xem hộp thoại thật.

### Q5 — G1 nút trong shell tối

Ở ui-005 và ui-016 của PJ, “Chi tiết” và “Gợi ý ảnh mời bàn…” nền trắng kiểu hệ thống trong shell tối. EDIT desktop/otis_shell.button và make_heading, desktop/otis_actions.GalleryActions khởi tạo TableToastController. Dùng chung BUTTON_STYLE, cursor và chiều cao tối thiểu shell cho đúng hai nút khi gắn vào cửa sổ. Giữ callback, quyền hiện/ẩn, tiêu đề trợ năng, vị trí, model, icon và “This PC” đã chốt ở V6. Không đổi style toàn app. Rủi ro giảm chiều cao cây hoặc cắt thẻ lịch sử. Kiểm AST, diff, replay và xem ảnh chụp PK kết hợp Q2–Q5. GUI cuối do chủ nghiệm thu.

Q5 là style thuần, kiểm AST và diff khi commit, fitQ5 trùng byte T2. PK dự kiến 22 bước như PJ cộng đổi sang Thận trọng, kiểm cờ Chờ lọc lại, trả lại Ít duyệt, kiểm lần nữa và mở chi tiết A084. Không lưu thay đổi Gu.

### PK — kịch bản FAIL tại bước 18/22

- qa_profile.py pk tại 901b603, 05:44:32–05:53:13 +07. PID 2412, exit 1, clean_close, 0 PID còn lại, PROFILE_SELECTION_MISMATCH khi đổi sang Thận trọng. Không coi toàn kịch bản đã qua. Giữ receipt gốc. Trace [private-id] generation 1, catalog [private-id] đã commit trước lỗi. audit_pk_failed.py yêu cầu đúng lỗi và exit 1, kiểm hai pass 576/576, JSONL hợp lệ và [diff PK]([private-table-removed]) 0/576 so PJ, cùng SHA 21 trường. DONE_SHOWN 506,031 giây, verify 20,218 và finalize 59,895. Không lấy lượt lỗi làm mốc kết luận tốc độ.
- 17 bước đầu gồm mở lại, filter và bốn tab. pending_profile=False sau fresh và reopen, thẻ 576 ảnh · Đạt 172 · Duyệt 66 / Bỏ 98 · Dự phòng 240. ui-016.png 1440×900 có hai nút cùng nền tối shell, thẻ đọc đủ, không còn cảnh báo “Chờ lọc lại” giả. Chưa thử đổi Gu thành công hoặc detail.

### Q6 — G1 nhận diện chế độ của runner

- EDIT desktop/offscreen_automation.Runner.begin kiểm profile bằng otis_profiles.mode_key, tests/unit/test_v11_1_automation.py. Với selector 4, ProfileStore.snapshot lưu Thận trọng là mode=less_review cùng cautious_review_version=1. Combo đã đi qua kiểm currentData, phép so raw mode sai. Giữ nguyên id, snapshot và trường hợp legacy. Không bỏ qua mismatch. Kiểm cờ thiếu, mode khác và sai ID. PL sẽ thử lại đúng 22 bước có thêm pause và resume qua control riêng nên không so tốc độ.

Q6after.json, 3 test qua trong 1,03 giây gồm test_profile_selection_uses_effective_mode, test_factory_cautious_is_less_review_pipeline_plus_marker và test_picker_compares_user_settings_without_run_stamps. fitQ6 trùng byte T2. Chưa xác nhận PL.

### PL — kiểm lại Q6 và tạm dừng

- e71436a, qa_profile.py pl, 05:55:12–06:04:09 +07. PID 16560 exit 0, 22/22 bước, clean_close, 0 PID còn lại. Trace [private-id] generation 1, catalog [private-id], fresh 576 snapshot. Pause tại ảnh 16, ở 37,031 và 42,344 giây cùng paused=True và 16 ảnh. Sau resume ở 47,359 giây đã tới ảnh 35. Không dùng PL đo tốc độ.
- Từng tập ID và nhãn 4 tab đúng hai lượt, số Đạt có thể xuất 172, filter_regression PASS. Cờ Chờ lọc lại trước và sau reopen đều tắt, bật đúng khi chuyển sang Thận trọng rồi tắt khi về Ít duyệt, lịch sử vẫn 172/240/66/98, mở chi tiết đúng A084. [PL]([private-table-removed]) đối chiếu 21 trường với PA trùng byte trên 576 ảnh, gồm 77 đã khóa, SHA256 [private-digest]. 254 mẫu TCP, một quan sát loopback, 0 ngoài, 0 lỗi đọc. Lấy mẫu không loại trừ kết nối ngắn.
- G1 PM chỉ ghi sandbox mới overnight-576-pm và supervisor-pm. Đưa lệnh cancel khi đang chạy, kiểm lý do kết thúc, tiến trình, catalog mode=ro và manifest. Kỳ vọng exit khác 0 có CONTROL_CANCEL, không có phiên hoàn tất. Không tính lượt hủy là benchmark hay PASS trọn kịch bản.

### PM — hủy trong lúc xử lý và kiểm chứng lỗi

- 90abd85, paired_late.py pm, PID 1960, 06:07:26–06:08:08 +07, cây 41,953 giây. Lệnh cancel tại bước 3/5, 31,719 giây, processed=19, catalog_run_id=null. Supervisor FAIL exit 1 đúng kịch bản âm. report-final.json state=CANCELLED, error=CONTROL_CANCEL, clean_close=true, analysis rỗng. 0 PID còn lại, stderr không Traceback. Đọc sessions-v3.db riêng với mode=ro, session_catalog và run_photo_snapshots đều 0 dòng. Manifest trước/sau khớp. Không có kết quả ảnh hoàn tất để đối chiếu. PID 22040 trước chạy CPU 0%, đọc/ghi 0 byte, không can thiệp.
- G3 kiểm thêm 3 node non-Qt trong tests/unit/test_v11_1_automation.py về cô lập khi khởi chạy, lỗi ghi trạng thái và lỗi biên nhận cuối. Mục đích bảo đảm kịch bản âm và PN frozen không bị báo thành công khi mất log cuối. Không thử trên thư mục thật. Giữ giới hạn pytest 90 giây.

Q7errors.json exit 0, 3/3 trong 0,58 giây. test_isolation, test_telemetry_io_failure_is_nonfatal, test_terminal_evidence_failure_is_not_success.

### G3 → G4 — đóng băng đầu vào DEV

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE. Đã rà đường thay đổi từ 2ac045e đến 90abd85. git diff --check 2ac045e HEAD -- src tests sạch, 25 source và 9 test qua AST, LF. Dùng lại biên nhận từng mục trên. Kiểm lại giữ manual và merge ở policy_disposition, context chỉ ở lần phân tích RAW mới của Gu mặc định Ít duyệt, không đổi các Gu đã lưu. SFace đọc cache qua coordinator, kiểm nguồn trước/sau, đóng pool. Đường chuyển ảnh chỉ đổi nhãn, không thay selection. PL kiểm reopen và PM kiểm hủy. Rủi ro còn lại gồm dữ liệu ngoài album, 66 Duyệt, chỉ 17/26 bàn và giao diện thật. Không dùng mức coverage chưa đạt để tuyên bố nghiệm thu hoặc thay luật.
- READ_ONLY build.cmd → tools/package_windows.py, OTIS_CULLING.spec, models/installed.model_directory, launch.py và desktop/offscreen_automation.checkout_root/prepare_run/isolate. build.cmd --check exit 0, .venv-build 3.12.10. verify_build_inputs, verify_runtime_assets và verify_runtime_backend qua 37 pin, 5 asset, 12 file runtime gồm manifest, license và provenance SFace, bản CPU. dist, models, build không redirect. SHA256 EXE gốc 156c4890a9b63fbfb0fb5477d80033dc1d97ca6a1985ab56c34a6a3bb3df9326.
- Chỉ ghi dist/dev-candidate mới và build tương ứng, biên nhận trong build/overnight-20261227. Dùng build.cmd qua run_child tối đa 1.200 giây, TEMP và cache PyInstaller riêng, không cài gói. Kiểm commit sạch không đổi, process, report, PE, SHA, icon, import mới, resolver nhúng, không models cạnh EXE và không đổi EXE gốc. Lỗi thì giữ nguyên bằng chứng, không phát hành. PN chỉ khi kiểm artifact qua, đúng 22 bước PL không pause, mở bằng EXE --automation trong sandbox mới, 1.800/1.920 giây, cùng manifest, profile và SHA model, so 576 ID. Không so thời gian Python và frozen để quy công thay đổi. Chủ vẫn nghiệm thu GUI cuối, không handoff.

### G4 — kiểm tra bản DEV đầu tiên

- Nguồn 42e6c9f5294d9b76ac397c91abeda421d5dc4371. Lần gọi tên ngắn build.cmd trong run_child, PID 4768 exit 1 trong 0,828 giây, không tạo candidate. NoDefaultCurrentDirectoryInExePath=1, cmd không tìm thấy lệnh. Phép lấy một thư mục mới sau lỗi cũng báo ValueError vì không có thư mục. Giữ biên nhận g4-42e6c9f5294d. Dùng đường dẫn đầy đủ của chính build.cmd, không sửa thiết lập máy. g4b-42e6c9f5294d/receipt.json, PID 18952 exit 0 trong 199,875 giây, 0 tiến trình còn lại.
- dist/dev-candidate-42e6c9f5294d-28332-11428 chỉ có OTIS_CULLING.exe 163.731.263 byte SHA256 f5f8bbb6c455f2220283c8dcf6366d61d475328e938c291dd6fc452ba8a3c23a và build-report.json SHA256 6e7a90468f68f9de4eb6bef807640d3752e502c0d00aa72bd7e60142311cd80e. PACKAGE_CONTENTS_VERIFIED, PE AMD64, 1.0.0, NotSigned. SHA lock 9a830621ba6172f13788451fef17fcb711f0ddefb1d3ab9265e09856980dd876, spec [private-digest]. Resolver nhúng ../../models. 12 tệp runtime trùng hash, 25/25 module đã sửa có trong PYZ, icon đóng gói trùng byte. PyInstaller cảnh báo thiếu thư viện cho MediaPipe genai.converter dùng chuyển đổi LLM ngoài luồng ảnh. Không cài thêm. EXE gốc trùng SHA, thời điểm sửa thư mục candidate cũ không đổi. BUILD_PASS giới hạn DEV, không thay phiên chủ.

### PN — xác minh bản đóng gói

- qa_frozen.py pn gọi EXE 42e6c9f --automation pn.json, bỏ PYTHONPATH của child, cùng 22 bước PL, không pause. PID 16256, 06:14:40–06:23:38 +07. exit 0, clean_close, 0 PID còn lại. Trace [private-id] generation 1, catalog [private-id] trong overnight-576-pn. Model_dir thật là repo/models. CPU 576, 576 inference + 576 final OK, 576 store, selection và snapshot. Không stale/retry, 35.774 dòng JSONL hợp lệ, errors=0, omitted rỗng. 254 mẫu TCP có 2 lượt loopback, 0 ngoài, 0 lỗi, stderr có 4 phản hồi 403. Không suy ra hoạt động nền qua số dòng stderr của bản windowed.
- 22/22 bước, 8 tập ID khớp catalog, filter, lịch sử, Gu và chi tiết A084 đúng. [PN]([private-table-removed]) 0 diff với PA trên 576 × 21 trường, cùng SHA. 172/240/66/98, bàn 17/26. Manifest khớp. Trước chạy CPU 3,8%, trống 8,43 GiB, PID chủ CPU 0,3%, I/O 0. Auto C, plan 8/7/6 ở 219/0/248 sự kiện. CPU mẫu trung vị 42%, peak RSS cây 5.897.883.648 byte. Bấm tới DONE_SHOWN 516,047 giây, verify 21,932, finalize 60,558, tổng supervisor 538,657 giây. Không đồng nhất thời gian chạy EXE với A/B Python.

### Q8 — chênh lệch giữa tư thế cúi và nhãn FRONT

- Sau G4 kiểm chéo [private-table-removed] với 21 trường PA. Trong các đề xuất Duyệt ban đầu còn 4 Bỏ gồm A244, A332, A333, A359. Đối chiếu lại visual/[sample], [sample], [sample], [sample] và [sample] cục bộ. A332 cúi nhìn trẻ, A359 có người cúi trong lúc trao nhận và người bên cạnh cười. Hai khung có giá trị riêng. A333 là tương tác khác với A332, hai khuôn mặt được đo ở nền mờ 0,042 và 0,027. Người gần tâm có vùng mặt UNKNOWN. Không đủ bằng chứng nâng. A244 còn MOTION_BLUR. A531 có một mặt chính OPEN, mặt bên cạnh UNKNOWN. A532 ngược lại, có thể là lựa chọn tốt hơn nhưng chưa có bằng chứng đủ để thay đại diện hoặc đẩy một khoảnh khắc khác khỏi quota.
- Lỗi độc lập ở hướng đầu. subject_measurements.measure_face gán DOWN khi pitch dương ≥15 và FRONT nếu yaw nhỏ. Dấu của matrix ở hai ảnh cúi có chiều ngược lại. A332 pitch −40,13°, blink L/R 0,211/0,726, eye_look_down 0,008. A359 mặt cúi pitch −43,54°, blink 0,462/0,515 và eye_look_down 0,024. Chính hướng cúi có thể đi kèm mắt nhìn thẳng tương đối so với đầu. Mặt cười còn lại A359 đủ điều kiện E1. Không lật dấu pitch chung vì còn tác động hướng nhìn, Gu, cache và các model khác.
- Truy vấn 1.556 quan sát A1 tìm FRONT, pitch ≤−20° (độ lớn PITCH_LOOKDOWN_EXCLUDE), blink hai bên khác phía BLEND_BLINK 0,5. Có 13 quan sát, 6 CLOSED, còn lại UNKNOWN. Chỉ thử bất định khi số phiếu khép là 1 hoặc 2, mọi mặt khác cũng mơ hồ. Probe trong RAM trước sửa, table_sim.py fitBowProbe tái tạo A1 576/576, sau bật chỉ đổi A332 (mẫu khóa) và A359 sang Duyệt so T2, SHA256 [private-digest]. Giữ neo A359→A361. Chi phí thêm 2 Duyệt, không tự động Đạt.
- G1 Q8 EDIT otis_profiles.enable_raw_quality_revision/snapshot_settings, culling/decision_policy.evaluate, context_review.ambiguous_defect, core.policy_disposition/_table_coverage_disposition, keep_budget.finish_fit, tests/test_context_review.py. V2 cho phân tích mới đúng phạm vi Gu factory Ít duyệt workflow 3 selector 4 như v1. Lưu ý raw_quality_version=4 áp dụng cả các chế độ nguồn khác, chỉ album RAW_ONLY có kiểm thực. V1 giữ nguyên, không nâng phiên khi mở lại hoặc lọc lại. READ_ONLY mô hình, công thức đo, cache, identity, cài đặt và quota. D014 một giả thuyết lỗi FRONT, không nới ngưỡng nếu không khớp. Kiểm phiên cũ/mới, thiếu dữ liệu, mắt cùng phía, PINNED, đồng lỗi, mẫu âm, replay 576 đối chiếu T2 và probe. Nếu đạt, build DEV mới, kiểm frozen với kịch bản PN và diff trước/sau, không ghi đè bản trước.

### Q8 — version 2 chỉ thay kết luận mơ hồ

- Q8before.json exit 1 ở test_bowed_head_requires_conflicting_blinks_and_new_revision vì hàm cũ chưa nhận revision. Bằng chứng lỗi hành vi là PN và crop ở trên. Sau sửa Q8after.json, tests/test_context_review.py, tests/test_range_coverage.py và test_raw_quality_revision_3_all_source_modes qua 9/9 trong 1,29 giây. Phân biệt mắt đo cùng phía, khác phía, góc thiếu, PINNED, có mặt thứ hai rõ lỗi, manual, merge, profile và chế độ. Không đổi model, số phiếu, dấu pitch ghi trong cache, ngưỡng hoặc hành động của luật khác.
- [Replay Q8]([private-table-removed]) gồm 77 mẫu và mọi thay đổi nhãn so A1. table_sim.py fitQ8legacy gắn phiên v1, trùng byte fitT2b ([private-id]…a4a) trên 576 ảnh. fitQ8 v2 trùng byte probe trên 576 ảnh. A332 và A359 Bỏ → Duyệt vì mắt, 1/77 mẫu khóa thay đổi so T2. Không đổi neo, Đạt hay bàn. A208/209/420, A160/163 và A030/031 vẫn Bỏ. Dự kiến 172/240/68/96, Duyệt 11,81%, tăng 0,35 điểm phần trăm so PN, bàn vẫn 17/26. Chưa khẳng định effectiveness trên ảnh ngoài album.
- G4 tiếp theo cùng quy trình build.cmd đường dẫn tuyệt đối, deadline 1.200 giây, dist mới, shared models và kiểm PE/SHA như trên. PO phỏng theo PN, 1.800/1.920 giây, chỉ thay EXE và run_id, kỳ vọng snapshot context_review_version=2, đối chiếu 21 trường và mô phỏng trước khi kết luận.

## PO — kết quả trên EXE đề nghị chủ kiểm tra

**172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ thật.** Tổng 576, Đạt 29,86% nằm trong 144–172. **Chưa đạt mục tiêu chất lượng** ở lượt bàn 17/26 và còn cảnh báo Duyệt 11,81%. Bản này dành cho kiểm tra tại checkout. [Đối chiếu đủ 576 ảnh]([private-table-removed]) · [Nhãn QC trước tinh chỉnh]([private-table-removed]).

### G4 và nguồn dữ liệu

- Nguồn `036014ff989587c1e2b77a65aa25866b98a72e8c`, đã push, cây sạch trước build. build.cmd --check rồi đường dẫn đầy đủ build.cmd qua run_child như G4. build/overnight-20261227/g4b-036014ff9895/receipt.json, PID 21744, 184,296 giây, exit 0, 0 PID còn lại.
- Chạy tại **dist/dev-candidate-036014ff9895-31388-12160/OTIS_CULLING.exe**. SHA-256 `a0a1cb004727c89264be46585536b2accfd6c7daf6fda07b8cd9aaf65c68a7e1`, 163.732.073 byte. build-report.json bên cạnh SHA-256 `642d3ce2e6b8c431d56da24e5bea969ff449b9f3fe387da6dc81047cbbd87ea6`. PACKAGE_CONTENTS_VERIFIED, PE AMD64 1.0.0, **chưa ký**. Lock và spec khớp G4 trước. 25 module thay đổi đủ, icon trùng byte, 12 hash runtime đúng, resolver nhúng và EXE lúc chạy đều dùng ../../models. Không có thư mục models cạnh EXE. Cùng cảnh báo tùy chọn genai.converter. SHA EXE gốc sau PO vẫn 156c4890a9b63fbfb0fb5477d80033dc1d97ca6a1985ab56c34a6a3bb3df9326. Không tạo bộ cài hay handoff.
- `python -B build/overnight-20261227/qa_frozen_v2.py po` gọi EXE --automation với po.json. Kịch bản PN và PO giống hệt sau loại run_id. Không PYTHONPATH trong child. PID 17600, 06:30:07–06:38:57 +07, exit 0, clean_close, không còn PID do supervisor tạo. OTIS cũ PID 22040 đúng giờ tạo, trước chạy 0% CPU, I/O 0, sau chạy còn sống. Không đọc DB chủ.
- Trace `[private-id]`, generation 1, catalog `[private-id]`. Log và DB riêng trong build/v11.1-runs/overnight-576-po/localappdata/OTIS_CULLING. Manifest trước sau và fingerprint từng ảnh khớp A1. Gu otis/less_review, RAW_ONLY, workflow 3, selector 4, range v9, context_review_version=2, FRESH_POOL force_cold không resume. Không tuyên bố cache hệ điều hành lạnh.
- 35.666 dòng JSONL hợp lệ, 0 errors và omitted rỗng. 576/576 initial INFERENCE và final_verify đều OK, có cả A260. 576 worker result, selection, raw store và snapshot, 0 stale, 0 retry. RUN_COMMITTED khớp catalog. SHA trace `[private-digest]`. Cây PO có 247 mẫu TCP, không thấy peer ngoài loopback, stderr có 4 phản hồi 403. Không thể loại trừ kết nối ngắn, giao thức khác hoặc kết luận A1 đã gửi gì. L1 chỉ đồng bộ hai đường ghi trong cùng tiến trình.
- Runner 22/22 bước, tập ID hiện trên bốn tab khớp trước và sau reopen, lịch sử 172/240/68/96, số chuyển Đạt 172, bộ lọc đúng, chuyển Gu có cờ chờ rồi tắt khi về Gu cũ, chi tiết A084 đúng. Chưa chuyển file thật. Kiểm pause/resume và cancel theo PL/PM ở mã trước, không gán hai kiểm tra đó cho PO.

### Diff chất lượng và giới hạn

- paired_check.py trên PO với kỳ vọng version 2 và fitBowProbe, so từng ID từ DB mode=ro, 21 trường chuẩn hóa. SHA-256 po-field.json `[private-digest]`. Đối chiếu nhãn và context với mô phỏng 576/576. [CSV PO]([private-table-removed]) ghi A1, PN, PO theo thứ tự nhóm/lý do/series/pose/anchor/delivery/role/signal/burst, bỏ dấu phân cách trống ở cuối. changed_vs_PN so đủ 21 trường. Không đưa ảnh, đường dẫn nguồn, ID thật hay vector lên Git.
- PN → PO chỉ A332 và A359 đổi category và context. A1 → PO **62 ảnh đổi nhóm, 17 trong 77 mẫu khóa**. 56 Bỏ → Duyệt, gồm 33 mắt và 23 mờ. A084 và A518 từ Dự phòng vào Đạt, A572 từ Duyệt vào Đạt. A140/A430/A238 rời Đạt sang Dự phòng, còn A142/A431/A239 tương ứng. Không đổi manual, merge, group, anchor hay đại diện burst. Ba lý do Duyệt A562/A564/A575 và hai marker thêm ở A310/A316 đã giải thích tại PA.
- Dự phòng 195 RANGE, 27 MOMENT, 18 POSE. Bỏ thật gồm 27 mắt, 7 mờ mặt, 2 rung, 1 người ở mép và 59 dư thừa (57 SAME_MOMENT, 2 SHOOT_CONTEXT_REDUNDANT). Duyệt gồm 34 mắt, 20 mờ, 5 mờ kèm mắt, 7 bàn và 2 mép nhóm. A565/A569 vẫn Duyệt. Không dùng Duyệt tính vào Đạt.
- Trong 57 liên kết SAME_MOMENT, A085→A084 và A520→A518 có đại diện Đạt. 55 còn lại trỏ Dự phòng, gồm 45 RANGE, 6 MOMENT, 4 POSE. 17 liên kết trỏ vào 15 series không có Đạt. **42/212 series máy không còn Đạt**, A1 là 40. Series máy không đồng nhất với khoảnh khắc thực. 172 suất không thể đại diện hết 212 series. A469/A491 còn Dự phòng, A532 Bỏ theo A531 Dự phòng. Cần soi lại A289/A472/A479 trong Đạt theo ghi chú A1.
- Hai kiểm tra tiếp trên po-field.json cho 0 đề xuất tự động an toàn trong phạm vi này. (1) Giao các ID anchor, burst và delivery của 68 Duyệt với tập Đạt rỗng. Chỉ A129→A128 và A189→A188 có peer ở Đạt, đều VARIANT. Có 10 ảnh cùng nhóm với Đạt, kể cả A359 khác hành động. 42 gợi ý Dự phòng thủ công ở A1 chưa có chứng cứ để áp tự động. (2) Đếm các pose_id khác rỗng trong Đạt, không có mã lặp. Chỉ ks-0013 có hai Đạt, A073 và A084 khác pose p4/p8. Không dùng lại suất vừa khôi phục. Chín lượt bàn A558/560/561/562/564/565/569/571/575 còn Duyệt. Cần thêm bảy để đạt 24/26. Không đẩy lỗi lên cho đủ số hoặc chuyển Duyệt sang Bỏ.

### Hiệu năng và điểm dừng của các hướng đã thử

- PO bấm đến DONE_SHOWN **508,172 giây, 1,133 ảnh/s**, trong đó trước verify 423,077 giây, FINAL_VERIFY 20,187 và FINALIZE 61,273 (delivery 41,861 và budget 16,359). Supervisor 530,328 giây gồm khởi động và các bước sau khi đã hiện kết quả. Plan C Auto Boost max, CPU target 70%, I/O 6, ONNX/decode 2/2, plan 8/7/6 worker ở 339/0/134 sự kiện, spawn 9, pop 4. CPU provider 576. CPU máy trước chạy 4,3%, RAM trống 8,45 GiB, CPU mẫu trung vị 43,05%, RSS peak cây 5.818.273.792 byte. 144/288/432/576 worker result tại 101,262/203,115/308,576/418,649 giây. 23 cặp SFace overlap, 104 kiểm nguồn và 52 preview. So với PN có hai quyết định đổi, lịch worker khác, chênh −7,875 giây không chứng minh Q8 tăng tốc.
- **Cặp đo tốc độ thuần** trên Python cùng cấu hình và 0 diff/576 từng bước. PA→PB 602,296→568,609 giây, FINALIZE 81,370→66,486. PB→PC 568,609→546,125. PC→PE 546,125→513,813, FINAL_VERIFY 53,876→19,866. PE→PG 513,813→510,547. Tổng quan sát PA→PG −91,749 giây (15,23%). Chỉ dùng để mô tả các lượt này. Lịch Auto, tải và chi phí spawn biến động. Không dùng A1, EXE, lượt pause, lượt lỗi hay median cũ làm đối chứng tốc độ.
- Dừng hướng tinh chỉnh luồng trên máy này. Hai bước đổi cờ rồi trả lại trong PH→PI→PJ có |Δ| 0,076% và 0,913%, cùng SHA 21 trường, không phát hiện lỗi mới ở tầng suy luận. PJ thêm kiểm tab sau DONE_SHOWN, do đó đây là một phép thử đảo chiều có nhiễu. Không gọi đây là hai lần xác nhận độc lập. Cũng đã thấy S5 chỉ −0,636% toàn lượt và S4 chậm hơn 1,32%. Không đổi cờ spin/lane. Sau đó đã xử lý lỗi QC Q1–Q8. Hai kiểm tra tìm suất bằng quan hệ trực tiếp và pose trên PO đều hết ứng viên. Đây là giới hạn của các hướng đã kiểm, chưa chứng minh tối ưu toàn cục. Nếu Muse có đối chứng mới thì tiếp tục theo brief. Mốc 08:00 chỉ dùng báo cáo.

### Trạng thái và kiểm tra của chủ

| Hạng mục | Kết luận |
|---|---|
| CODE | CODE_COMPLETE trong phạm vi các sửa đã ghi, nguồn 036014f. Không merge hoặc phát hành. |
| TARGETED_CHECKS | TARGETED_LOGIC_PASS cho node đã chọn. Có lưu các lỗi trước sửa và lỗi kịch bản PK. Không chạy toàn bộ suite. |
| BUILD | BUILD_PASS DEV_CANDIDATE 036014f, model chung, chưa ký, không portable. |
| GUI_OWNER | GUI_PENDING_OWNER. Qt offscreen chỉ xác nhận kịch bản đã nêu. |
| REAL_RUN_EFFECTIVENESS | REAL_RUN_OBSERVED trên 576 ARW, còn thiếu 7 lượt bàn, Duyệt vượt mức cảnh báo, chưa thử album JPG hoặc xác nhận từng khoảnh khắc với chủ. |
| PERFORMANCE_EVIDENCE | PERFORMANCE_OBSERVED, các cặp Python và thời gian EXE ghi riêng. Chưa đo phiên tương tác của chủ. |

Khi nghiệm thu, mở EXE 036014f tại checkout. Kiểm logo và hai nút ở DPI thật, đổi Gu rồi quay lại, mở lại lịch sử, xem đủ bốn nhóm, kiểm phạm vi chuyển ảnh trước xác nhận. Đối chiếu A332/A359, A244/A333, cặp A531–A532 và chín lượt bàn trong danh sách trên. Nếu chạy mới, giữ nguyên phiên cũ, ghi giờ bắt đầu, mode và nguồn. Dùng run_id, generation, trace, profile thực tế và catalog cùng phiên để kiểm tiếp.

## PP — G1 thời gian coverage bàn

- Yêu cầu bổ sung Muse 06:48 +07. PLAN_CONTRACT_ACK=v1.1, D001–D016, NO_BUILD, GUI_PENDING_OWNER. Git 265f4d1 trùng upstream, cây sạch. PO trace [private-id], thời gian từ DELIVERY_SELECTION_SUMMARY đến TABLE_COVERAGE 53,00 ms gồm cả chi phí khác. TABLE_COVERAGE chỉ ghi số lượng, không có elapsed_ms. KEEP_BUDGET_SUMMARY 16.358,98 ms, fit_ms 305,19 ms gồm cả RANGE. Không gán toàn bộ cho bàn.
- READ_ONLY src, tests, ảnh, model, EXE và phiên đã lưu. EDIT docs Phase 2, checkpoint, số liệu đã lọc và runner cục bộ trong build/overnight-20261227. Đo perf_counter_ns trong RAM tại apply_table_coverage, _clusters, _apply_v6, _hard_range và range_coverage.exchanges, kể cả phần generator chạy khi đổi suất. Tách đoạn dùng chung khỏi nhánh cuối riêng cho bàn. Không đổi điều kiện, thứ tự, cache hay snapshot. Kiểm replay table_sim 576 và mẫu khóa, so byte fitQ8 trước fresh.
- PP một lượt fresh offscreen theo ngoại lệ D004/D005/D011 của brief, cùng kịch bản PO, chạy Python có đo, 1.800/1.920 giây. Tách chi phí chung và phần lồng nhau, không lấy số PP gán cho EXE PO. Dừng nhận kết quả nếu khác quyết định, nhóm, anchor, profile, nguồn hoặc model. Không suy diễn mức tăng tốc nếu tắt bàn.

### PP — chi phí coverage bàn trên fresh 576 ARW

**Khoảng 0,sample_043 giây, tương đương 0,sample_044% của 486,141 giây từ lúc bấm đến DONE_SHOWN.** Nếu quy cả khâu tách các ảnh còn lại và toàn bộ đổi suất chung cho bàn thì 0,sample_045 giây (0,sample_046%). Không có cơ sở tắt coverage bàn để tăng tốc. Đây là phép đo các đoạn xử lý, không dự báo mức tiết kiệm khi thay thuật toán.

| Đoạn không chồng nhau | ms | % wall | Phạm vi |
|---|---:|---:|---|
| apply_table_coverage | 19,1027 | 0,003930 | Trước keep_budget. Gồm gom 11 cụm, cứu 7 ảnh, 0 guest_edge, 2 group_edge, cập nhật quyết định và ghi sự kiện |
| table_partition | 0,5201 | 0,000107 | _apply_v6 tạo danh sách và tập ID ảnh bàn |
| table_dedup | 6,9563 | 0,001431 | _components, _table_link, xếp hạng, _greedy và đánh dấu. 17 vào, 17 ra |
| table_tail | 2,0940 | 0,000431 | Cuối exchanges, từ if alternates đến hết generator. 3 ảnh bàn đủ điều kiện, 1 suất, phục hồi A572 |
| **Tổng trực tiếp** | **28,6731** | **0,005898** | Bốn khoảng đã kiểm không giao nhau |

- **Riêng trong keep_budget** có 0,0095704 giây trực tiếp cho bàn, bằng **0,0566%** của 16,90936 giây budget và 0,sample_047% toàn lượt. Toàn bộ budget chiếm 3,4783% wall. look_ms 3.005,62 và series_ms 13.181,41 là công việc chung, subject_ms 12.913,15 có lồng nhau. Bộ đếm table_kept=18 ghi số ảnh theo marker của máy, khác phép chấm 17/26 lượt bàn độc lập.
- **Tách RANGE.** fit_ms 455,49 bao gồm _hard_range 455,3222 ms. Bên trong đó exchange_block 7,5342 ms gồm cả chuẩn bị và gọi range_coverage.exchanges. Riêng generator 7,2112 ms (0,sample_048% wall) đã bao gồm table_tail 2,0940 ms và thời gian bên gọi nhận từng cặp. Phần còn lại tìm neo và suất đổi chung cho các loạt ảnh, có xét cả ứng viên nhường suất cho bàn. Cách tính rộng thay table_partition bằng partition_with_free 0,7141 ms và table_tail bằng exchange_block 7,5342 ms. Không cộng thêm các hàng lồng nhau.
- **Giới hạn.** apply_table_coverage gồm _clusters 11,7786 ms, một lần _vectors 0,0898 ms và cả vòng kiểm mép nhóm ngoài bàn 0,2794 ms. Do dùng chung phép tính quyết định và đồng bộ marker, không thể tách tuyệt đối riêng bàn. Không tính khởi nạp module trước chạy, suy luận mặt dùng chung, nhánh ưu tiên bàn xen trong vòng cắt quota, các lần đọc marker ở bước khác hay gợi ý tương tác TableToastController. Khoảng DELIVERY_SELECTION_SUMMARY → TABLE_COVERAGE là 50,673 ms ở PP, lớn hơn thời gian hàm đo trực tiếp. Không lấy khoảng giữa hai sự kiện làm thời gian hàm. Đồng hồ ngoài _apply_v6 ghi 16,98699 giây, còn elapsed_ms nội bộ bắt đầu sau import và chốt trước _sync_final, ghi summary và thoát hàm.
- **Kiểm chứng.** [Số đo gốc theo ns]([private-table-removed]) gồm mốc bắt đầu/kết thúc và số lượt. SHA-256 [private-digest]. Probe Python dùng perf_counter_ns, chèn mốc trong bộ nhớ ở hàm gốc và bao cả lúc tiêu thụ generator. Thu số liệu trong RAM, ghi file sau runner. Một lượt đo, có chi phí đồng hồ và nhiễu điều phối. Không gán kết quả cho EXE PO hay so tốc độ chéo Python/EXE.
- **Lệnh cục bộ** trong build/overnight-20261227, Python 3.12.10 -B. pp_probe.py replay qua table_sim.py fitPPcheck tái tạo A1 rồi khớp byte fitQ8, 576 ID gồm 77 mẫu, SHA-256 9b669a6150f98a67a7bab42e2fe8a8ec56060c7f83af0bc9f3529b378d12450c. Replay giữ dữ liệu nhóm, không đo lại toàn bộ _apply_v6 hay identity. Số liệu trong bảng lấy từ **fresh** qa_pp.py pp → pp_probe.py --automation pp.json tại 9a63ec4, source [private-id]. SHA probe [private-digest]. Không thay src hoặc build lại.
- **Liên kết PP.** PID 15480, 06:50:48–06:59:02 +07, supervisor-pp/receipt.json 493,860 giây, exit 0, 22/22 bước, clean_close, 0 PID còn lại. Trace [private-id] generation 1, catalog [private-id]. 35.881 dòng JSON hợp lệ, errors=0, omitted rỗng. 576 INFERENCE và 576 final_verify OK, 576 store, selection và snapshot. Auto Boost C 70%, 2/2, CPU 576, 276/273 lần plan 8/6 worker. CPU trước 2%, trống 8,12 GiB, OTIS cũ nhàn rỗi. 229 mẫu TCP không thấy peer ngoài, 128 phản hồi 403 và 33 chưa tới hạn, không suy rộng ngoài mẫu.
- **0 diff** với [PO]([private-table-removed]) trên 576 × 21 trường kể cả nhóm, lý do, neo, manual và merge. pp-field.json và po-field.json trùng byte, SHA-256 [private-digest]. Profile v2, kịch bản trừ run_id, manifest, fingerprint và model khớp. 172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ, bàn 17/26. Rủi ro chất lượng và GUI_PENDING_OWNER giữ nguyên.

## PRQ — G1 mô phỏng trần Duyệt sau PO

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. HEAD 3acf9b2 sạch, trùng upstream trước mô phỏng. READ_ONLY SessionCatalog.load_run_snapshot_readonly, core.policy_disposition, otis_profiles.less_review_v7, culling/review_quota.quota_strategy, review_priority, protects_review và culling/groups.DuplicateService. EDIT chỉ báo cáo, diff đã lọc, checkpoint và script cục bộ mới trong build/overnight-20261227. Không sửa Gu, model, ảnh, cache, mã ứng dụng, snapshot hoặc EXE. Không chạy fresh.
- Xác minh PO 576/576 bằng 21 trường, mẫu khóa 77, so nguyên trạng khi không cap. Sau fit mô phỏng trên bản đồ nhãn độc lập. Mỗi trần chỉ đổi Duyệt vượt suất sang Dự phòng với lý do riêng REVIEW_CAP. Khóa tập Đạt/Bỏ thật, liên kết, lý do gốc, manual, merge, lỗi kỹ thuật và quyết định được bảo vệ. Tính sàn trên 576 ảnh OK. Cùng thứ tự cho cả ba mức để so từng ID.
- Trước khi tính kết quả, chốt ưu tiên lượt bàn theo audit A1, dấu vết chủ thể không có lựa chọn khác, khoảnh khắc A1 đề nghị Duyệt, đại diện cho dấu vết chỉ có ở nhiều ảnh Duyệt, rủi ro cao, lỗi kép, cảnh thiếu ảnh thay thế. Tách thêm đối chứng chỉ dùng metadata PO để không nhầm lợi ích từ nhãn QC với khả năng app tự phát hiện. Chỉ xét track cục bộ theo cảnh, dấu vết thiếu không chứng minh người đã có ảnh khác. Không ghi dữ liệu nhận diện. Báo cả series không Đạt và scene mất khung cuối còn trong Đạt hoặc Duyệt.

### PRQ — chọn mức Duyệt cho Gu Ít duyệt

**Đề xuất chủ và Muse cân nhắc 10% trước. Chưa áp dụng mức nào.** Ở 10% còn 57 Duyệt, giảm 11 thao tác so với PO và giữ đủ 37 khung duy nhất của cảnh theo cách xếp có QC. 7,5% giảm thêm 14 thao tác nhưng chuyển 6 khung như vậy sang Dự phòng. **Nếu chỉ dùng dữ liệu app, ngay cả mức 10% vẫn đưa A359, A438, A540 ra khỏi hàng Duyệt.** Cần xem ba ca đó trước khi chốt luật tự động.

[Diff từng ảnh ở cả ba mức]([private-table-removed]) · [PO đủ 576 ID]([private-table-removed]) · [Nhận xét A1]([private-table-removed]). CSV có đúng 68 dòng thuộc Duyệt PO, kể cả các ảnh giữ nguyên ở cả ba mức. 508 ảnh ngoài hàng Duyệt không đổi. cap5/cap7_5/cap10 là mô phỏng có thông tin QC, auto5/auto7_5/auto10 chỉ dùng dữ liệu trong PO. RESERVE là Dự phòng do trần Duyệt, lý do mô phỏng REVIEW_CAP. Cột original_reason và context giữ nguyên cảnh báo gốc. Chưa tạo marker thật trong DB.

| Trần | Đạt | Dự phòng | Duyệt | Bỏ thật | Sang Dự phòng | Bàn Đạt / Duyệt | Series trống |
|---|---:|---:|---:|---:|---:|---:|---:|
| PO hiện tại | 172 | 240 | 68 (11,81%) | 96 | 0 | 17 / 9 | 42/212 |
| 5% | 172 | 280 | 28 (4,86%) | 96 | 40 | 17 / 9 | 42/212 |
| 7,5% | 172 | 265 | 43 (7,47%) | 96 | 25 | 17 / 9 | 42/212 |
| 10% | 172 | 251 | 57 (9,90%) | 96 | 11 | 17 / 9 | 42/212 |

- Cả hai cách xếp có cùng tổng bốn nhóm. Lấy phần nguyên của 576 × tỷ lệ, nên 28/576 thấp hơn 5% nếu hiểu 5% là sàn. Đạt giữ 29,86%. Bàn đo độc lập A551–A576, **17/26 Đạt (65,38%)** vẫn thiếu 7 lượt để đạt 24/26. A558/560/561/562/564/565/569/571/575 đều còn Duyệt, không tính Duyệt vào Đạt. Mọi ảnh tăng thêm ở Dự phòng nằm ngoài 195 RANGE, 27 MOMENT và 18 POSE có sẵn.
- Kiểm mã [review_quota.py](../../src/otis_culling/culling/review_quota.py) và settings thực. Workflow 3, factory otis, less_review_v7 đúng, quota_strategy trả none dù params.review_quota_percent=10. Standard dùng _hard_quota với len(ok)//10, có bảo vệ và báo xung đột. Mốc 5% là cảnh báo QC. Mô phỏng đặt **sau** quyết định cuối của PO, không gọi lại _hard_quota hoặc fit, không ép sang Bỏ hay tự nâng Đạt.
- **Series và cảnh khác nhau.** 68/68 ảnh Duyệt không có series_id trong keep_budget_v6. Bất kể cap, 42 series không có Đạt và cũng không có Duyệt. Để thấy phần có thể bị khuất, đếm thêm 397 scene_id ở burst_v3. PO có 232 cảnh không có Đạt, trong đó 176 không còn cả Đạt lẫn Duyệt. “Cảnh trống thêm” là cảnh vừa mất ảnh Duyệt cuối cùng khi không có Đạt. 37 ảnh sole_scene là khung duy nhất trong cảnh còn thuộc Đạt, Duyệt hoặc Dự phòng trước cap. Đây là cách nhóm của máy, không chứng minh khoảnh khắc thực bị mất.

#### Thứ tự và chi phí khi có ghi chú QC

Dùng một bảng xếp hạng lồng nhau, lấy 28, 43 hoặc 57 dòng đầu. Ưu tiên 9 lượt bàn đã quan sát, 2 ảnh có dấu vết chủ thể duy nhất A411/A391, rồi 17 ảnh ngoài bàn A1 đề nghị Duyệt. Tiếp đến chọn ảnh phủ nhiều dấu vết còn thiếu nhất (A240 và A400), ưu tiên cao, lỗi kép, khung duy nhất, cảnh không có Đạt, cuối cùng cảnh đã có Đạt. Trong mỗi tầng xếp giảm dần theo review_priority, photo_risk rồi mã A tăng dần. Điểm priority ≥80 là mốc báo cáo rủi ro của mô phỏng, không phải xác suất hoặc luật loại. Không dùng nhãn khóa mẫu để tăng thứ hạng.

| Trần | Cảnh trống thêm / tổng trống | Khung duy nhất chuyển đi | Track mất Đạt + Duyệt | Giữ rủi ro cao | Giữ lỗi kép | Ảnh khóa chuyển đi |
|---|---:|---:|---:|---:|---:|---:|
| 5% | 30 / 206 | 16 | 13 | 5/6 | 3/5 | 12/16 |
| 7,5% | 18 / 194 | 6 | 9 | 6/6 | 5/5 | 6/16 |
| 10% | 5 / 181 | 0 | 3 | 6/6 | 5/5 | 2/16 |

- **5%** hết chỗ sau đúng 28 ưu tiên đầu. A401 điểm 100, A372/A397 lỗi kép, cả A104/A105 cười với quạt xuống Dự phòng. Trong 40 ảnh chuyển có 25 mắt, 15 mờ. Còn A293/A332/A359/A471 ở Duyệt nhờ QC.
- **7,5%** đưa 19 mắt và 6 mờ sang Dự phòng. Giữ A105, A240, A400, A401 và toàn bộ lỗi kép. Sáu khung duy nhất chuyển đi là A088, A263, A395, A452, A489, A527. A263 nghi nhận nhầm vùng mặt, A527 có A528–529 để so, nên không diễn giải cả sáu là mất người.
- **10%** chuyển 10 mắt và 1 mờ. A125/A311/A378/A417/A448 tạo thêm 5 cảnh không có Đạt hoặc Duyệt nhưng đều có ảnh Dự phòng khác cùng cảnh. A129/A189/A241/A297/A371/A475 có Đạt cùng cảnh, chưa xác nhận tương đương biểu cảm. Hợp các ưu tiên qua lỗi kép và 37 khung duy nhất chiếm 49 suất (8,51%), vượt 43. Đây là lý do ưu tiên 10% trong ba lựa chọn.
- **Độ tin cậy về người.** Chỉ dùng scene_person_id trong cùng scene, match_confidence HIGH, VALID, có trong subject_context và là SUBJECT hoặc PINNED. 22/68 ảnh Duyệt có ít nhất một dấu vết đủ điều kiện, 46 ảnh còn lại chưa xác định. 116 track trong PO, 61 đã không có Đạt hoặc Duyệt. Trong 6 track chỉ có ở Duyệt khi xét ba nhóm ngoài Bỏ, 5% đẩy 3 track xuống Dự phòng (hai ở cặp A240–241, một ở A399–400). Hai mức kia giữ ít nhất một ảnh cho cả 6. Cột track mất tính cả trường hợp đã có Dự phòng khác. Không đồng nhất track với số người duy nhất trong album, không đưa định danh lên Git.

#### Đối chứng không dùng nhãn QC

Thay 9 lượt đã kiểm bằng 11 marker table_coverage trong Duyệt (thêm A273/A401), bỏ tầng 17 đề xuất của A1. Các tầng còn lại như trên. Phần này là mô phỏng thứ tự bằng metadata, không chứng nhận luật đã triển khai.

| Trần | Cảnh trống thêm | Khung duy nhất chuyển đi | Track mất Đạt + Duyệt | Đề xuất Duyệt ngoài bàn của A1 chuyển đi |
|---|---:|---:|---:|---|
| 5% | 32 | 16 | 11 | 9 gồm A218/A246/A293/A332/A359/A438/A471/A511/A540 |
| 7,5% | 17 | 1 | 11 | 5 gồm A293/A359/A438/A471/A540 |
| 10% | 4 | 0 | 2 | 3 gồm A359/A438/A540 |

Cả ba mức tự động giữ 6/6 priority ≥80, 5/5 lỗi kép và đại diện cả 6 track chỉ có ở Duyệt. Tuy nhiên A359 có hành động trao nhận khác tư thế của ảnh Đạt cùng cảnh, A438 có A437 chỉ ở Dự phòng và A540 có biểu cảm khác A541–542. Nhãn QC được dùng để xếp ở bảng đầu, nên mức giữ 17/17 ở đó là do thiết kế. Nếu triển khai, cần phân biệt nhãn Dự phòng do trần và cảnh báo gốc trên gallery, lịch sử và phạm vi chuyển file. Chưa có quyết định đổi mặc định.

#### Biên nhận

- Python 3.12.10 -B, script cục bộ build/overnight-20261227/prq.py, timeout 90 giây, exit 0. Đọc duy nhất snapshot PO [private-id], trace [private-id]. 576 OK, 0 manual/merge, 0 Duyệt có protects_review. Không mô phỏng cưỡng ép trần nếu sau này xuất hiện xung đột bảo vệ.
- Trước và sau so với po-field.json trên 576 × 21 trường, 0 diff khi không cap. Kiểm độc lập từ CSV với [PO]([private-table-removed]) đủ 576 ID, 77 mẫu khóa, 16 mẫu trong hàng Duyệt. Sáu phương án cùng bảo toàn chính xác tập Đạt và Bỏ, chỉ chuyển REVIEW → RESERVE, suất và bảng lồng nhau đúng. SHA-256 CSV [private-digest], script [private-digest]. Không chạy model hay ghi lại catalog.
