# Phase 1 — Baseline 576 RAW và kiểm tra chất lượng A1

[PLAN-V2](PLAN-V2.md) · [Checkpoint](EVIDENCE-LOG.md) · [Đối chiếu 576 ảnh]([private-table-removed])

`PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD` · 27/12/2026, +07. Ngoại lệ D004/D005/D011 theo PLAN-V2 chỉ cho runner offscreen cách ly đêm nay. Chủ nghiệm thu GUI cuối.

**A1 hoàn tất trong 560,453 giây (1,028 ảnh/giây). Đạt đúng quota nhưng hụt độ phủ bàn.** Trong 26 lượt mời bàn nhận ra bằng mắt, 16 lượt có ảnh Đạt và 10 chỉ có ảnh Duyệt. Nhiều ảnh cười hoặc nhìn xuống bị loại vì mắt. Một số khung nét đúng chủ thể bị loại vì mặt khác mờ. Cắt theo quota còn làm mất cả loạt rót ly A516–A523.

**Đề nghị Muse ưu tiên** kiểm tra tín hiệu mắt và vai trò mặt, sau đó chọn đại diện theo hành động và kiểm tra lại coverage sau fit. Chưa có cơ sở thay model, giảm ngưỡng toàn cục hay chuyển toàn bộ sang Thận trọng.

## 1. Bốn nhóm và nguồn gốc quyết định

| Nhóm sau cùng | Số | % album | Phân rã |
|---|---:|---:|---|
| Đạt | 172 | 29,86% | 155 vai trò keep và 17 vai trò table |
| Dự phòng | 239 | 41,49% | RANGE 194, MOMENT 27, POSE 18, SIMILAR và khác 0 |
| Duyệt | 13 | 2,26% | 11 TABLE_COVERAGE_REVIEW, 2 GROUP_EDGE_REVIEW |
| Bỏ thật | 152 | 26,39% | EYES_CLOSED 60, BLUR 30, MOTION_BLUR 2, EDGE_INTRUDER 1, SAME_MOMENT 57, SHOOT_CONTEXT_REDUNDANT 2 |
| **Tổng** | **576** | **100%** | 576 ID duy nhất, trạng thái OK, 0 lỗi kỹ thuật, 0 manual, 0 merge-protected |

Catalog lưu **172 / 391 / 13** theo Đạt / Bỏ / Duyệt. Trong 391 Bỏ, 239 có lý do `KEEP_BUDGET_RESERVE`. Trong 152 còn lại, 93 có lý do lỗi hình ảnh và 59 dư thừa. Tên lý do mô tả kết luận của phần mềm. Tính đúng sai được đánh giá riêng dưới đây.

- `DELIVERY_SELECTION_SUMMARY` ghi 413 ứng viên Đạt, loại 2 theo ngữ cảnh còn 411. Bỏ marker budget trên bản đọc trong bộ nhớ cũng cho 411 Đạt / 152 Bỏ / 13 Duyệt.
- Budget v9 chuyển 27 cùng khoảnh khắc và 18 cùng tư thế sang Dự phòng, còn 366. Fit RANGE cắt tiếp 194, thêm 0, còn 172 trong giới hạn 144–172. `fit_short=fit_over=0`, `range_table_lost=0`.
- 212 series, 275 nhóm tư thế. 40 series không còn Đạt, gồm 35 series đơn, 2 series hai ảnh và 3 series ba ảnh, tổng 48 ảnh. Đây là mất đại diện theo nhóm của máy. Một số series khác vẫn có thể bao phủ cùng nội dung.
- 57/57 Bỏ SAME_MOMENT trỏ tới 51 đại diện đều nằm ở Dự phòng. Tính theo 57 liên kết, 47 trỏ RANGE, 6 MOMENT, 4 POSE. Hai Bỏ do ngữ cảnh A098→A096 và A206→A207 cũng vậy. Trong 45 ảnh MOMENT/POSE, 33 anchor nằm ở RANGE và 12 ở Đạt. Không suy ra mất 59 khoảnh khắc từ 59 liên kết này. Nên kiểm trực tiếp có đại diện Đạt phù hợp sau fit.

## 2. Cách kiểm và đọc phụ lục

Mã A001–A576 theo thời điểm chụp EXIF tăng dần, trùng thời điểm thì theo tên nguồn. Mọi ID có fingerprint SHA-256, 576 hash nguồn khác nhau. Bảng nối tên gốc và asset_id chỉ ở máy. CSV chứa mã ảnh, loại và lý do thực, tầng trước budget, kết quả luật, series/pose, anchor, đại diện burst và delivery, mô phỏng Thận trọng, marker bàn, mẫu, đề xuất và ghi chú. Ô trống thể hiện không có liên kết/không áp dụng hoặc chưa có nhận xét riêng. `other_sharp_primary` chỉ tính cho BLUR. `lost_series` đánh dấu 48 ảnh ở 40 nhóm trên.

**Khóa mẫu trước tinh chỉnh.** Chọn theo nhóm lý do, sắp tên nhóm, dùng Python 3.12.10 `random.Random(27122026)` lấy 12 hoặc toàn bộ nhóm nhỏ hơn. Cột sample có 77 ảnh thuộc 9 nhóm. Mở rộng kiểm tra tới toàn bộ 172 Đạt, 13 Duyệt, 92 Bỏ mắt/mờ/rung, 48 ảnh mất series và toàn bộ chuỗi bàn. Các tập chồng lấp. Có 210 dòng nhận xét. Độ chắc của nhận xét được đọc theo `qc_suggestion`. Mức cao cho hai ảnh “Bỏ” vì có vệt kéo toàn khung. Mức vừa cho “Dự phòng” và “Dự phòng ưu tiên” vì có biến thể hoặc chi tiết đáng giữ, chưa đủ cơ sở chọn giao. Các nhãn “So lại”, “Đề cử Đạt”, “Chọn một”, “Duyệt” và “Bỏ có điều kiện” còn cần đối chiếu chủ thể, ảnh thay thế hoặc ý đồ. Chưa chấm mức chắc riêng cho dòng trống. Các đề cử là đánh giá của Codex cho Muse kiểm tra, chưa áp vào app, chưa cân lại quota.

- Đã xem 576 thumbnail chuẩn 450 px theo thứ tự chụp, gồm các khung liền trước và sau. Xem 92 ảnh bị loại vì mắt/mờ/rung qua ảnh toàn cảnh và crop từ JPEG cỡ lớn nhúng trong ARW. Ưu tiên vùng mặt do luật chỉ ra, thêm mặt khác hoặc vùng trung tâm để đối chiếu. Với ảnh không có mặt, dùng vùng giữa và lệch bên. Ảnh nhóm có thể có nhiều mặt hơn hai crop. Đây là kiểm tra ảnh nguồn qua preview, không phải đánh giá RAW hậu kỳ.
- Tệp riêng ở `build/overnight-20261227/visual/`. `all1.jpg` đến `all8.jpg` mỗi tờ 72 ảnh theo ID. K = Đạt, S = Dự phòng, V = Duyệt, X = Bỏ. `def1–10` theo thứ tự danh sách defect, `Axxx.jpg` là crop riêng khi có. `pairs1`, `checks1–6`, `priority1–2`, `peer1–2`, `last1–2`, `lost1`, `series1`, `table1–3`, `tableChecks` phục vụ QC. `refs1` dùng cho 12 cặp SAME_MOMENT và 2 cặp ngữ cảnh đầu tiên, dùng **anchors1** cho MOMENT/POSE vì bảng refs thử ban đầu ưu tiên đại diện burst kể cả khi trỏ chính ảnh. `range1` là 12 ca RANGE.
- `locked-sample.json` SHA-256 `[private-digest]`. Không dùng mẫu chọn theo rủi ro này để suy diễn độ chính xác toàn bộ hay tỷ lệ lỗi người dùng.

## 3. Mắt, chủ thể và độ nét

### Mắt — cần tách định lượng mí khép khỏi lý do loại

60 ảnh Bỏ vì mắt có 64 vùng bị chỉ ra. Cả 60 có ít nhất một mặt đạt ≥2 phiếu khép mắt. **30/60 có smile ≥0,5**, 46/60 có ít nhất một vùng pitch ≤−15°. Hai nhóm giao nhau. Cả 64 vùng có `eye_gaze=UNKNOWN` và `posed_closed=false`. Không xác định được ý định chỉ từ những số này.

- Trong 1.556 quan sát mặt, 1.325 có giá trị cheek_squint, cao nhất **0,00002145**. Không quan sát nào đạt 0,4. Có 571 giá trị smile ≥0,5 trong 1.325 quan sát đó. [face.py](../../src/otis_culling/face.py) lấy cheekSquintLeft/Right. [face_observations.py](../../src/otis_culling/models/face_observations.py) có nhánh bảo vệ cười dùng cheek ≥0,4. Nhánh này không thể giúp với các số đo A1. Còn các nhánh khác và có 5 ảnh trạng thái SQUINT_SMILE. Chưa kết luận nguyên nhân do weights hay tiền xử lý.
- [scene_subjects.mark_posed_closed](../../src/otis_culling/models/scene_subjects.py) cần track ≥3 khung đều đủ phiếu, hoặc hai mặt khép gần nhau. Không thấy cờ true. [decision_policy](../../src/otis_culling/culling/decision_policy.py) kiểm chủ thể rồi chấp nhận ≥2 phiếu trong nhánh corroboration. Nên kiểm thêm quy ước dấu pitch và vai trò gaze trước khi sửa. Một số khung nhìn xuống có pitch âm trong khi nhánh HEAD_DOWN dùng pitch tương đối dương. Chưa đủ bằng chứng để đảo dấu đại trà.

| Ảnh | Bằng chứng trực quan và số đo | Đề xuất QC |
|---|---|---|
| A041, A049, A087–088, A100 | Mặt rõ, hướng nhìn trùng vật đang cầm. A049 pitch −34,30°, 2 phiếu. Cảnh hoa/quạt có nhiều dáng gần nhau. | Dự phòng theo dáng, xem A084/A094 làm đại diện quạt. |
| A104–105 | Hai khung cùng cười với quạt, smile 0,525/0,544, 3/2 phiếu. | Giữ một phương án dự phòng. Không gọi cả hai là chớp lỗi chắc chắn. |
| A218 | Cúi ôm sát vai, khác hôn má ở A217. Smile 0,768, pitch −27,96°. | Duyệt. |
| A293 | Cười rõ khi đeo trang sức, smile 0,937, squint 0,787, cheek 0,0000045, 2 phiếu. So A292/A294. | Duyệt, tránh mất biểu cảm. |
| A471, A540 | Hôn hoặc nghiêng sát khi nâng ly. A471 smile 0,914, 3 phiếu. A469/A472 và A541/A542 khác động tác. | Duyệt. |
| A208–209, A420 | Nhiều mí khép hoặc biểu cảm chuyển tiếp, có khung thay thế. | Đối chứng không cứu mọi ảnh có nụ cười. Không có nhãn chớp thật từ chủ. |

Trong 60 ca mắt, đề xuất thủ công 50 Dự phòng, 7 Duyệt, 3 Bỏ có điều kiện. Đây là phân loại để tranh luận về độ chắc của lỗi, chưa phải bộ quy tắc.

### Blur — mặt thực sự mờ có thể nằm ngoài điểm lấy nét

Ngưỡng hiện hành trả về 0,0516. Trong **19/30** ảnh bị loại BLUR có một mặt PRIMARY khác, VALID, đạt ít nhất ngưỡng này. [measured_blur_faces](../../src/otis_culling/media/subject_quality.py) có thể trả nhiều mặt, [evaluate](../../src/otis_culling/culling/decision_policy.py) lọc PRIMARY rồi xét bằng chứng loại. Bảo vệ có mặt nét ở nhánh MOTION_BLUR không bao trùm toàn bộ BLUR.

| Ảnh | Crop và kiểm tra | Hướng xử lý |
|---|---|---|
| A263 | Ảnh chi tiết bó hoa và tay, vùng được gắn face-0 PRIMARY ở nền tối phía trên trái (x 0,205, y 0,006, w 0,280, h 0,204), điểm 0,037. Crop không cho thấy mặt rõ. | Kiểm false positive vùng mặt trước khi loại. |
| A253, A274 | Cặp PRIMARY mờ/nét 0,018/0,302 và 0,021/0,702. A274 người đứng nói rõ nét, khách ngồi tiền cảnh mềm. | Ưu tiên Duyệt nếu thiếu người hoặc hành động thay thế. |
| A306 | Mặt bên 0,017, mặt đang cười 0,260 và smile 0,924. Cả BLUR và EYES_CLOSED cùng kích hoạt. | Duyệt. Sửa riêng một luật có thể vẫn bị loại. |
| A395, A438, A489 | Mặt rìa/nền có điểm 0,015/0,022/0,030. Cùng ảnh có PRIMARY khác 0,289/0,524/0,333. | A438 cần đối chiếu A437 đang ở RANGE. A489 có A490 thay thế. |
| A030–031, A160, A163 | Hai ảnh đầu kéo vệt trên cả chữ lẫn hoa. Hai ảnh sau mặt chính mềm rõ, không đủ chứng cứ quy cho rung. | Giữ Bỏ hai ca MOTION_BLUR. Dùng A160/A163 làm đối chứng không cứu nhầm mặt chính mờ. |

30 BLUR được đề xuất 18 Dự phòng, 9 Duyệt, 3 Bỏ có điều kiện. Có sáu ca đồng thời vướng BLUR và mắt A244, A306, A366, A372, A391, A397. Cần kiểm toàn bộ luật áp dụng khi thử cứu.

### Đối chứng Ít duyệt

Đã đối chiếu cả `final_action` và `final_reason` trong từng snapshot với `policy_disposition` dựng trực tiếp từ payload và từ `SessionCatalog.load_run_snapshot_readonly`. **0/576 khác biệt**. Tổng khớp catalog, report và RUN_COMMITTED. Chỉ sau đó mới thêm `cautious_review_version=1` lên bản sao profile trong bộ nhớ, giữ nguyên mọi phép đo và nhóm.

| Replay bước cuối | Đạt | Dự phòng | Duyệt | Bỏ thật |
|---|---:|---:|---:|---:|
| Ít duyệt A1 | 172 | 239 | 13 | 152 |
| Thận trọng mô phỏng | 172 | 221 | 124 | 59 |

Chuyển 60 mắt + 30 BLUR + 2 rung + 1 mép + 18 POSE sang Duyệt. 124/576 = 21,53%, vượt cảnh báo QC 5%. Xác nhận chế độ ảnh hưởng **đường ra**. Không chứng minh Thận trọng đo mắt tốt hơn hay 111 ảnh đều đáng cứu. Chưa chạy lại inference ở chế độ khác. Không ép Duyệt về Bỏ để né cảnh báo.

## 4. Đạt, trùng và độ phủ khoảnh khắc

**Đã quét 172/172 Đạt.** Dùng pHash 256 bit có sẵn để xếp 246 cặp trong cửa sổ tối đa 9 ảnh Đạt tiếp theo và 90 giây. Xem lại 18 cặp gần nhất cùng các nghi vấn trực quan. Không có hash SHA nguồn trùng. Không có hai ảnh Đạt chung series trong 212 series này. Hai điều đó không loại trừ trùng cảm nhận giữa các series.

| Mã | Đánh giá khi so ảnh và crop | Đề nghị |
|---|---|---|
| A222/A223 | Gần nhất, Hamming 28/256, cách khoảng 6 giây. Một khung nhìn máy, một khung quay sang người bên cạnh. | Không tự gộp bằng pHash. Tương tự A216/217, A220/221, A227/228, A386/387 và A541/542 đều có đổi cử chỉ. |
| A140/142, A238/239, A430/431 | Các cặp cùng dáng gần, bắt tay, hoặc cùng góc đôi. Có thay đổi nét mặt và hướng tay. | Ứng viên cân nhắc bớt một mỗi cặp khi cần suất. Ưu tiên kiểm A238 thay A239, A430/431 so với A469. Chưa đủ căn cứ gọi ảnh trùng tuyệt đối. |
| A289 với A287/A288 | A289 nhìn xuống và mềm hơn. A287 cười nhìn máy bị SAME_MOMENT, trỏ A288 ở RANGE. | Xem lại chất lượng đại diện, không chỉ số lượng. |
| A472, A479 | Tay gần máy che góc phải A472. A479 hậu trường bị nhiều thân người chắn. | So lại giá trị khoảnh khắc. Không tự loại A479 khi chưa biết ý đồ. |
| A317, A322, A339, A193, A467 | Nằm trong nhóm sharpness thấp. Có chi tiết nhẫn, móng tay, chữ, mắt hoặc bàn tay còn rõ trên nền mờ. | Đối chứng chống loại dựa trên nét toàn khung. |

### Mất nội dung dù quota đạt

- **A083–A105, 0 Đạt trong 23 ảnh**. Có 13 Dự phòng và 10 Bỏ. Chân dung có quạt A084/A094 rõ và khác nhau. Series ks-0013 kéo từ A033 đến A122, khoảng 19 phút 35 giây, 55 ứng viên và 13 nhóm tư thế, chỉ A073 Đạt, 44 RANGE, 6 POSE, 4 MOMENT. A042 cầm vật đứng nhưng neo vào A057 ngồi. A155 tạo hình tay, A157 giơ tay theo dáng khác. Cần kiểm bảo vệ đạo cụ và động tác.
- **A516–A523, 0 Đạt trong 8 ảnh**. A516/518/522 bị RANGE, A519 MOMENT, A517/520/523 SAME_MOMENT, A521 BLUR. Ảnh mở chai A515 khác hành động rót và khói. Đề cử A518, so A516/522 và ảnh tương tác A520.
- **A531/532** đều không Đạt. A531 ở RANGE có người khép mắt, A532 bị SAME_MOMENT lại có biểu cảm tốt hơn ở cặp cầm hoa. **A410–A423** có 7 Bỏ và 7 Dự phòng. A424 còn Đạt nhưng động tác giơ tay khác A414 hôn má và A423 hôn tay.
- **ks-0132** gom A390, A393, A402, A404, A406 ở cổng chung với A407–409 là chân dung trẻ trong nhà. Chỉ A407 Đạt. Ở ks-0157, A474/476 và A479 cũng khác bối cảnh. [build_series](../../src/otis_culling/culling/keep_series.py) thử các liên kết gần cuối series, chặn theo nền đầu nhóm khi có số đo và đủ tin cậy. [hard range](../../src/otis_culling/culling/keep_budget.py) cắt theo mật độ và nhóm tư thế. Bằng chứng xác nhận nhóm trộn. Cần trace từng liên kết trước khi kết luận điều kiện cụ thể gây trộn.
- **Người có nguy cơ mất ảnh riêng** gồm chân dung A259/A262, nhóm A437/438 và cặp đi vào A491/492. A490 không thay được A491 vì khác người. A352 cười bị POSE trong khi A353 nhìn xuống còn Đạt. A354 có khung riêng phát biểu, cần so A257/A508. Chưa có danh sách nhân vật được chủ xác nhận để tính tỷ lệ người mất hoàn toàn.
- **Đối chứng mẫu còn lại** nằm trong CSV. A085/A084 và A152/A151 rất gần. A380/A382 đổi từ tạo dáng sang hôn, A281/A282 đổi hướng nhìn. A501/A500 khác thời điểm pháo giấy, A502 còn Đạt. A098/A096 khác hướng mắt, A206/A207 có cử chỉ tay khác nhau. A436 trung tâm nét nhưng mép cắt người, có phương án A437. Chỉ nên giảm ảnh giống sau khi kiểm đại diện cuối.

### Lượt mời bàn

Đếm độc lập bằng cách xem cả chuỗi, nhận dạng bối cảnh đoàn đứng nâng ly với nhóm ngồi quanh bàn, tách lượt theo thay đổi người ngồi, vị trí, đồ ăn và khung kế tiếp. **A551–576 là 26 lượt quan sát được** trong khoảng 968 giây. Không xác minh được số bàn vật lý hoặc các bàn chưa chụp. Loại A273 (bàn ngồi trước lễ), A401 (ở cổng) và A530 (sân khấu) khỏi mẫu số mời bàn dù đều mang marker. Vì A530 Đạt, con số 17 table kept của engine chỉ gồm 16 ảnh mời bàn thực tế theo cách đếm này.

| Kết quả | Lượt | Nhận xét |
|---|---:|---|
| Có Đạt | 16/26 = 61,54% | Thấp hơn 90%. Đây là độ phủ theo trạng thái, chưa chứng minh từng ảnh đều không lỗi. |
| Chỉ Duyệt | 10/26 | 6 mắt, 3 BLUR, 1 EDGE_INTRUDER. Không lượt nào rơi thẳng vào Bỏ hoặc Dự phòng. |
| Đạt hoặc Duyệt | 26/26 | Tất cả vẫn có thể được chủ chọn lại. Không dùng con số này để báo đạt mục tiêu Đạt. |

Muốn đạt ≥90% cần tối thiểu 24/26, tức thêm tám lượt và nhường ít nhất tám suất khác vì đang đủ 172 Đạt. **Tám ca đề nghị Muse xem**, đều còn ở Duyệt.

- A558, A560, A561, A575 có người cười, nheo hoặc nhìn xuống khi nâng ly. Phải xem người bị đánh dấu và chủ thể chính trước khi chốt.
- A562, A564, A572 bị BLUR ở mép hoặc lớp gần ống kính. A571 đông người nâng ly, cần xét người sát biên có thật sự phá bố cục.
- Giữ Duyệt A565/A569 vì một người khép mắt rõ. Không nâng ảnh thiếu bằng chứng chỉ để đủ tám. Khóa bảo vệ Duyệt hiện tại khi không có lựa chọn khác.

## 5. Hiệu năng A1

| Chặng tính từ log chính | Giây |
|---|---:|
| Bấm đến FINAL_VERIFY_START | 423,096 |
| Kiểm cuối | 52,398 |
| Chuyển pha | 0,001 |
| FINALIZE | 80,746 |
| Từ cuối FINALIZE tới RUN_COMMITTED | 3,162 |
| Từ commit tới DONE_SHOWN | 1,050 |
| **DONE_SHOWN.since_click_ms / 1000** | **560,453** |

- CPU_ONLY, FRESH_POOL, Boost max, target CPU 70%. 504 kế hoạch, effective workers theo chuỗi 8→6→8→6→8→6, I/O 6. 12 PID worker khác nhau qua cả lượt. 576 submitted/completed, 0 retry tuần tự, 0 stale. Worker p50/p90 3,734/7,750 giây. Thời gian supervisor 564,156 giây gồm khởi động và đóng.
- 17 mẫu tài nguyên ở mốc 32–544, CPU toàn máy p50 43,6%, p90 50,0%. RAM trống thấp nhất trên mẫu log 3,98 GiB. Đỉnh RSS cây trên mẫu app 4,81 GiB, supervisor lấy mẫu dày hơn thấy 5,66 GiB. RSS có thể đếm chung trang nhớ. Không suy ra nghẽn RAM từ một chỉ số.
- Tốc độ đoạn 32–192 / 192–384 / 384–544 lần lượt **2,053 / 1,346 / 1,284 ảnh/s**. Theo ordinal 1–192, 193–384, 385–576 có 192/191/192 dòng stage hợp lệ. Số raw sensor decode tương ứng 21/117/109. FACE_DETAIL bình quân 263/1.611/1.908 ms trên mỗi dòng hợp lệ. FACE_STACK 606/1.017/1.402 ms. Nội dung và khối lượng đo mặt thay đổi nhiều. Chưa tách được tác động lane, I/O và số người.
- FINALIZE chứa delivery 56,327 giây, 1.174 cặp ứng viên, 805 deep attempts, 764 sự kiện SHOOT_BACKGROUND_ORB, giảm 2 ảnh. Budget 21,367 giây gồm 17,445 giây subject encoding, 210 ảnh. Không cộng thời gian các phần lồng nhau. Chưa đủ bằng chứng tắt model chỉ từ số ảnh giảm.
- Tổng đọc logic theo PERF_SOURCE_READ khoảng 68,89 GB, 576 final_stat_skip, 104 hash verify. Kiểm cuối 52,398 giây so với mốc lịch sử 17,7 giây là dấu hiệu cần tách thời gian ghi raw observations, checkpoint và chi phí I/O. Hai lượt chưa ghép cặp. Không coi đây là kết luận hồi quy.
- Ưu tiên điều tra FACE_DETAIL/RAW theo độ phức tạp cảnh, sau đó thời gian verify và chọn ảnh. Mọi sửa tốc độ phải so từng ID, nhóm, lý do, anchor và lựa chọn cuối với bản đối chứng cùng cấu hình, không chỉ tổng 172/391/13.

## 6. Biên nhận và giới hạn

- HEAD nguồn `6b5014fd01dae6ccbdcfe62b66026fa44d923360` đã push trước A1. Git sạch ngay trước khi chạy. Trace source báo `build_commit=UNKNOWN`. Định danh dựa trên supervisor ghi HEAD, manifest và kiểm Git, không gán hash EXE. Kịch bản `overnight-576-a1` SHA-256 `284eb7f40fef44bfe21dfbabc3525a19bdc78efc7157c030df2d0a538825d243`.
- 02:44:31 +07 kiểm tiến trình OTIS cũ PID 22040, DEV candidate abe638f2c713-6366-32529 từ 08:52:28 ngày 26/12. 6 giây đo thấy 0% CPU, RSS 43,56 MiB, 0 byte I/O tăng, không con. Máy CPU 9,5%, RAM trống 8,13 GiB, C còn 52,53 GiB. Không đóng GUI hay đọc DB chủ. PID và giờ tạo vẫn khớp sau A1. A/B cần đo lại điều kiện tương tự.
- Tại gốc repo, chạy `.venv-build\Scripts\python.exe -B build/overnight-20261227/baseline.py` với repo và src trên PYTHONPATH. Supervisor [run_child](../../tools/qa_v5.py) gọi `python -B launch.py --automation build/overnight-20261227/a1.json`. 02:44:32–02:53:56 +07, PID 2512, exit 0, không timeout, không còn PID con. Runner offscreen clean_close=true. Profile otis/less_review, workflow 3, RAW_ONLY, selector 4 V10, budget v9, fresh=true, force_cold=true, resume_cached=false, cpu_fallback=false.
- Nguồn 576 ARW. SHA-256 manifest tên, dung lượng, mtime_ns sắp xếp trước và sau khớp `[private-digest]`. Policy SHA-256 `[private-digest]`.
- Run ID `[private-id]`, trace `[private-id]`, generation 1. ANALYSIS_END success, RUN_COMMITTED kind analysis, DONE_SHOWN 576/576 successful, 576 snapshot, raw observations published. 576 ID initial INFERENCE OK, 576 final_verify OK với origin UNKNOWN. 345 GROUP_VECTOR_LOOKUP misses, 34 identity_cache_hits trong budget. Không khẳng định cache OS lạnh hoặc không có tái sử dụng nội bộ.
- Cục bộ `build/v11.1-runs/overnight-576-a1/` có report-final.json, progress.json, scenario.json, appdata và localappdata/OTIS_CULLING. Dưới gốc dữ liệu đó có general-settings.ini, sessions-v3.db, analysis-fresh-[private-id].db và diagnostics/v9-<trace>.jsonl. Model dir là repo/models. Hash từng model nằm trong MODEL_STAGE_SUMMARY và supervisor-a1/before.json. Chín mục health OK, CPU 576, không suy ra CLIP đã chạy từ trạng thái có file.
- Cục bộ `build/overnight-20261227/` có supervisor-a1/{before,manifest,receipt}.json, stderr.log trong cùng thư mục supervisor, mapping.json, rows.json, locked-sample.json và visual/. Dùng Python -B với PYTHONPATH gồm repo, src và thư mục QA. Đọc kết quả bằng measure.py, audit.py, crosscheck.py, screen.py, signals.py và appendix.py. Đã dùng sheets.py sau kiểm replay để khóa mẫu và tạo bảng ảnh. Không chạy lại baseline.py để đọc evidence.
- SHA-256 trace `[private-digest]`, report-final `[private-digest]`, receipt `[private-digest]`.
- **Lỗi log cần QC**. Dòng 9771 JSONL hỏng, thiếu ASSET_STAGE_TIMING initial của A260 dù V10_TRACE_SUMMARY báo errors=0. ASSET_DONE initial, V11_WORKER_RESULT và SELECTION_DECISION vẫn đủ 576 ID mỗi loại. [timing.mark](../../src/otis_culling/diagnostics/timing.py) và [RunTraceV3._append](../../src/otis_culling/diagnostics/shoot_trace_v3.py) có khóa ghi riêng. Cạnh tranh ghi là giả thuyết, chưa chứng minh nguyên nhân. Không nội suy dòng thiếu.
- **Cần kiểm quyền riêng tư trước A/B.** Stderr supervisor có 105 dòng `Failed to send to clearcut: FAILED_PRECONDITION`, cảnh báo feedback tensors và OpenCV target. Chưa có bằng chứng về nội dung, gói tin thực sự ra mạng hay lần gửi thành công. Không dùng exit 0 để kết luận runtime hoàn toàn ngoại tuyến. Cần kiểm dependency và giới hạn egress riêng cho lượt thử nếu có phương án trong phạm vi. Không đổi cấu hình máy của chủ. Cũng ghi nhận MODEL_PROVIDER_UNCALIBRATED_REVIEW_ONLY trên 576 ảnh và MODEL_REVIEW_ONLY_NO_AUTO_REJECT trên 94. Cần phân biệt chẩn đoán model với quyết định cuối của luật có chứng cứ bổ trợ.
- **Trạng thái**. CODE_UNCHANGED, kiểm đối chiếu A1 đạt 576/576, không chạy lại pytest G0. BUILD_NOT_RUN, GUI_PENDING_OWNER, REAL_RUN_OBSERVED trên runner cách ly, PERFORMANCE_OBSERVED một lượt. Chất lượng có rủi ro đã nêu, chưa được chủ nghiệm thu. Dừng ở checkpoint cho Muse QC trước khi sửa sản phẩm.
