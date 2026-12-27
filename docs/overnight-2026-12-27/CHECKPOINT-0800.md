# OTIS · Báo cáo 08:00 ngày 27/12/2026 (+07)

**Bản DEV giữ đúng 172 ảnh, chuyển 56 ảnh có tín hiệu mâu thuẫn từ Bỏ sang Duyệt và khôi phục hai cảnh bị cắt.** Đổi lại, trên 576 RAW chủ phải xem 68 ảnh (11,81%). Độ phủ bàn tăng từ 16 lên 17/26, còn thiếu 7 lượt để đạt 90%. Trên 1.689 JPG chỉ 4,74% cần Duyệt, nhưng gần nửa album bị xếp cùng khoảnh khắc. Chưa có cơ sở coi mọi ảnh đó đều thừa.

Mốc báo cáo tiếp diễn. Số liệu chốt trên nhánh riêng `overnight/2026-12-27-quality-perf` tại `c1377a2`. Mã sản phẩm cuối `036014f`. [Nhật ký](EVIDENCE-LOG.md) · [A1 và kiểm ảnh](PHASE-1.md) · [Thử nghiệm, kiểm thử và bản DEV](PHASE-2.md) · [J1R](JPG-1689.md).

## 1. Từ bấm phân tích đến hiện kết quả

Các lượt đều fresh, Gu OTIS Ít duyệt, Boost Auto, phạm vi Đạt 25–30%, Qt offscreen cách ly. Thời gian lấy từ DONE_SHOWN.since_click_ms. Bỏ bên dưới đã tách Dự phòng.

| Lượt | Giây | Đạt | Dự phòng | Duyệt | Bỏ | Đạt + Dự phòng | Bàn có Đạt |
|---|---:|---:|---:|---:|---:|---:|---:|
| A1 · 576 ARW, Python | 560,453 | 172 | 239 | 13 (2,26%) | 152 | 411 (71,35%) | 16/26 |
| PO · 576 ARW, EXE DEV | 508,172 | 172 | 240 | 68 (11,81%) | 96 | 412 (71,53%) | 17/26 |
| J1R · 1.689 JPG, Python | 1.489,843 | 506 | 150 | 80 (4,74%) | 953 | 656 (38,84%) | Chưa gán nhãn |

PO là lượt xác minh bản EXE. [PP]([private-table-removed]) chạy Python có gắn bộ đo sau đó mất 486,141 giây, giống PO trên 576 × 21 trường. A1 và PO chênh 52,281 giây nhưng khác cách chạy, luật và lịch worker. Chỉ dùng các cặp ở mục 3 để đánh giá thay đổi tốc độ. Không đối chiếu ảnh theo ID giữa hai album.

## 2. Chính xác ảnh nào đổi trên 576 RAW

Kiểm lại bằng SessionCatalog.load_run_snapshot_readonly trên hai catalog A1 và PO. Khớp 576 ID, fingerprint từng ảnh và trạng thái OK. So 21 trường theo paired_check.py, nhãn khớp [toàn bộ 576 ảnh]([private-table-removed]). [Diff 67 ảnh có thay đổi]([private-table-removed]) ghi từng lý do cũ/mới, các trường đổi, tín hiệu dẫn tới quyết định và mã đại diện. 509 ảnh giữ nguyên cả 21 trường. **62 đổi nhóm, 17 trong 77 mẫu khóa**. Không đổi group, anchor, đại diện burst, delivery, manual hay merge.

| A1 → PO | Số | Bằng chứng |
|---|---:|---|
| Bỏ → Duyệt, mắt | 33 | 16 cười nheo kèm xoay hoặc bất đồng phiếu, 13 nhìn xuống, 2 quay/cúi có điểm hai mắt trái chiều, 2 có tín hiệu cúi chính diện mâu thuẫn. A332/A359 là hai ca cuối, A359 có thêm mặt cười nheo. |
| Bỏ → Duyệt, mờ | 23 | 15 có chủ thể khác nét, 3 nghi vùng mặt chưa đủ tin cậy (A246/A263/A274), 5 có cả vấn đề mắt và mờ (A306/A366/A372/A391/A397). |
| Dự phòng → Đạt | 2 | A084 cảnh quạt và A518 rót ly. A085 và A520 có đại diện Đạt sau đổi suất. |
| Duyệt → Đạt | 1 | A572 chỉ mờ góc, hai mặt giữa nét 0,57 và 0,16. |
| Đạt → Dự phòng | 3 | A140 còn A142, A430 còn A431, A238 còn A239. Vẫn có khác biệt tiền cảnh, tay, ánh nhìn. Cả ba giữ trong RANGE. |
| Giữ nhóm, có thay đổi khác | 5 | A562/A564/A575 vẫn Duyệt nhưng chuyển lý do bàn sang mờ/mờ/mắt. A310/A316 vẫn Dự phòng, chỉ thêm ngữ cảnh mắt. |

Trong CSV, cột evidence_PO ghi kết quả kiểm lại từng nhánh trên mặt bị ảnh hưởng trong snapshot PO. LOOK_DOWN là cúi kèm nhìn xuống, TURNED_CONFLICT là quay/cúi có hai điểm CNN trái chiều, BOWED_CONFLICT là cúi chính diện với phiếu hai bên bất đồng. OTHER_FOCUS và DETECTION_UNCERTAIN phân biệt có chủ thể khác nét với vùng mặt không chắc. Dấu + gộp nhiều tín hiệu trên cùng ảnh. Đây là bằng chứng về luật, chưa xác nhận ý định của người trong ảnh.

Đối chứng A104/A105/A293/A471 chuyển Duyệt, A208/A209/A420 còn Bỏ dù A209 cười. A160/A163 mềm ở mặt chính, A244 có cả rung, đều còn Bỏ. Không hạ ngưỡng chung. Loại phương án bàn 21/26 vì mất A325/A365/A367/A477/A480. PO vẫn có 55/57 liên kết SAME_MOMENT trỏ Dự phòng và 42/212 series máy không có Đạt (A1 có 40). Cần xem lại A289/A472/A479 và các biến thể bị đổi suất.

## 3. Hiệu năng, model và dữ liệu

| Cặp Python 576 cùng cấu hình | Giây toàn lượt | Kết quả kiểm |
|---|---:|---|
| PA → PB · đọc song song trong cặp SFace | 602,296 → 568,609 | FINALIZE 81,370 → 66,486 giây |
| PB → PC · trả 403 cục bộ để tránh chờ kết nối | 568,609 → 546,125 | PC có 131 lần từ chối, 0 lỗi 12029 |
| PC → PE · giảm tín hiệu Qt lặp | 546,125 → 513,813 | FINAL_VERIFY 53,876 → 19,866 giây |
| PE → PG · bỏ tính trước DINO trên chuỗi đơn | 513,813 → 510,547 | Budget giảm 5,084 giây, toàn lượt giảm 0,64% |

Mỗi cặp 0 diff trên 576 × 21 trường. PA → PG giảm quan sát 91,749 giây (15,23%), có nhiễu tải máy. Không dùng median cũ. Thử lane D chậm hơn 6,765 giây, thêm 358 MiB. Đổi rồi trả cờ spin ONNX có chênh 0,076% và 0,913%, không giữ thay đổi. PP đo riêng coverage bàn 0,028673 giây (0,005898% toàn lượt). Không quy cả keep_budget cho bàn.

**Không thêm, thay hay xóa model.** 12 hash model khớp A1. Chỉ kiểm HEAD hai nguồn chính thức. Trong 1.556 quan sát, 1.325 có blendshape, cheek_squint tối đa 0,000021445 so với 0,4. Kiểm index, trọng số và thang đo chưa thấy đọc sai. Chưa rõ vì sao tín hiệu quá nhỏ. Dùng tín hiệu mắt và bối cảnh đã có để tránh loại khi mơ hồ. DINO vẫn chạy khi cần, sáu vector từ ba preview lưu khớp với thumbnail trực tiếp. Chưa có A/B trọng số mới.

## 4. JPG và diễn biến ở 99%

[J1R · 1.689 quyết định]([private-table-removed]) · 24 phút 49,843 giây. J1 gián đoạn ở 247, giữ log, J1R hoàn tất độc lập. 80 Duyệt gồm 62 mắt, 16 mờ, 2 bảo vệ bàn. Dự phòng gồm 73 RANGE, 59 MOMENT, 12 POSE và 6 SIMILAR. 793/953 Bỏ là SAME_MOMENT. 611 liên kết tới Đạt, 178 tới 102 đại diện Dự phòng, 4 tới đại diện Bỏ có ảnh thay thế Đạt.

Hai mẫu progress cách nhau 105 giây (07:37:10 và 07:38:55) cùng hiện 334/334 cảnh, 99%. Trace tăng 5.227 dòng. FINAL_VERIFY 98,536 giây, FINALIZE 241,663 giây gồm chọn theo ngữ cảnh 153,906 và budget 45,486. Có 638 kiểm nguồn SFace, 319 giải mã preview và 149 FULL_JPEG. Chưa tách riêng chi phí SFace. JPG_PLUS_RAW với toàn bộ đầu vào JPG không có RAW sensor decode hay overlap cặp SFace, PO RAW_ONLY có 247 và 23. Không kết luận định dạng gây chậm.

## 5. Đã push, kiểm thử và nghiệm thu

37 commit sau `2ac045e` đến `c1377a2`, trong đó 18 commit chạm src hoặc tests. Các nhóm sửa đã push lên nhánh overnight gồm

| Phạm vi | Commit |
|---|---|
| Mắt, mờ, đổi suất, giới hạn bảo vệ bàn, bổ sung cúi đầu | `266664a` `7f29540` `b2c0cc6` `14d8342` `036014f` |
| Chung khóa ghi JSONL, hạn chế WinINet theo tiến trình và từ chối loopback | `88e8de4` `d5c08f0` `57edfc2` |
| SFace, cập nhật tiến độ, DINO chuỗi đơn và đưa đọc SQLite về luồng sở hữu | `7006f98` `c5ca932` `8815e40` `6286912` |
| Runner kiểm Dự phòng, cảnh báo đổi Gu giả, lịch sử gộp Bỏ, nhãn chuyển cả Dự phòng, hai nút trắng, runner kiểm đúng Gu Thận trọng | `b5eb42c` `51a1367` `b7b34b9` `db8ab69` `901b603` `e71436a` |
| Biên nhận A1, PO, đo bàn, mô phỏng trần, J1R, bàn giao lọc lại | `d99a3b1` `265f4d1` `3acf9b2` `ddf41cb` `83c37df` `c1377a2` |

- **TARGETED_CHECKS** · Các nhóm kiểm riêng đã qua gồm 10 ca range/bàn, 6 SFace, 3 giới hạn mạng, 8 tiến độ, 5 DINO lưu preview, 9 mắt Q8. Có ca trùng giữa các lượt, không cộng thành tổng suite. PK lỗi ở bước 18 do runner so sai Gu, sửa và kiểm lại. PL kiểm tạm dừng/tiếp tục, PM hủy có chủ đích, không tạo phiên. PO chạy đủ 22/22, từng ID bốn tab khớp sau mở lại. Chưa thực hiện chuyển ảnh thật.
- **LOG** · A1 thiếu timing A260 ở dòng 9771. PO có 35.666 dòng hợp lệ, J1R có 106.826, cả hai đủ hai pass và không omitted. Trace PO `[private-id]`, J1R `[private-id]`, generation 1. TCP lấy mẫu không thấy peer ngoài loopback, không chứng nhận chặn tuyệt đối. Xem biên nhận và giới hạn trong Phase 2 và J1R.
- **BUILD_PASS DEV_CANDIDATE** · `dist/dev-candidate-036014ff9895-31388-12160/OTIS_CULLING.exe`. Qua kiểm nội dung, model dùng chung, icon khớp, chưa ký, chưa phát hành. Kiểm lại SHA-256 EXE `a0a1cb004727c89264be46585536b2accfd6c7daf6fda07b8cd9aaf65c68a7e1`. EXE gốc còn `156c4890a9b63fbfb0fb5477d80033dc1d97ca6a1985ab56c34a6a3bb3df9326`.
- **GUI_PENDING_OWNER** · Cần nghiệm thu DPI, logo, nhãn và thao tác thực. Bằng chứng hiệu năng và quyết định trong báo cáo chỉ cho các lượt cách ly.

## 6. Đang tiếp tục

1. QC phạm vi lọc lại và xem trước số lượng. Chủ ghi nhận v9 TEST1 trên 576 mất 15 phút 15 giây, v6 mất 2 phút 10 giây, v8 trên 1.689 mất 9 phút 02 giây. Đây là dữ liệu trước overnight. Muse phụ trách chẩn đoán. Codex kiểm thử tập trung theo phạm vi đã giao. Đo cùng phiên, cache, Gu trên từng bộ khi vào phase đó. Không suy từ fresh ra tốc độ lọc lại.
2. Giữ mở 68 Duyệt RAW (34 mắt, 20 mờ, 5 kép, 7 bàn, 2 mép). [Mô phỏng cũ]([private-table-removed]) ở 10% còn 57, chuyển 11 sang Dự phòng, thêm 5 cảnh thiếu cả Đạt và Duyệt theo thứ tự có nhãn QC. Chủ tính Dự phòng trong tập ảnh đạt. Tạm hoãn thử thêm và chưa áp trần.
3. Chín lượt bàn A558/A560/A561/A562/A564/A565/A569/A571/A575 chỉ có Duyệt. Không tính vào 17/26, không ép nâng để đạt 24. Còn rủi ro mất biến thể và biểu cảm ở 102 đại diện JPG Dự phòng. Giữ riêng dữ liệu ảnh cho QC tại máy.

## 7. Kiểm tra tiếp sau khi push báo cáo lần đầu

### Xem trước số lượng với dữ liệu có sẵn

Đã kiểm đường `PreviewBudget.try_fit` trên hai snapshot cách ly. Khi cung cấp dữ liệu trước bước phân bổ, **0/576 và 0/1.689 ảnh đổi kết quả** so với lần fresh tương ứng. Khi đưa generation 2 thay cho 1, cả hai trả session_changed, không dùng lại dữ liệu sai phiên.

- Tại `e6d3576`, mở snapshot chỉ đọc, dùng detached để tách phần sẽ sửa trong bộ nhớ. Hoàn tác riêng các marker RANGE/OVER (195 trên PO, 73 trên J1R) và bỏ marker CLEAR_GROUP thêm sau fit của A572. Đưa 411 và 656 ứng viên tương ứng vào capture, bind với bản gốc. Chạy cùng Gu và mục tiêu 25–30%, dùng SourceFamilyScope và kiểm metadata thật, không đọc lại điểm ảnh. Cả hai trả fit_only. Khóa session_key của đầu vào không đổi.
- Đối chiếu theo asset_id gồm hành động/lý do suy ra và lưu, marker budget đầy đủ, group, đại diện burst và delivery, override và merge. Dựng lại đầu vào trong bộ nhớ chỉ kiểm được tính tương đương của bước fit. Chưa biết GUI chủ có tạo được dữ liệu đó, cache có hit khi mở lại hay TEST1 đi theo đường nào. Chưa đo thời gian lọc lại từ bấm tới kết quả.
- 11 ca non-Qt qua trong 4,29 giây, gồm dùng lại dữ liệu v8/v9, đổi tập ứng viên, nguồn thay đổi, thiếu preview và đối chiếu lựa chọn fresh với replay. Thêm 5 ca Apply qua trong 1,10 giây trên fixture riêng, gồm thay nội dung dù giữ kích thước/mtime, tệp đi kèm, hết hạn, hủy, khóa tệp Windows và bảo vệ quyết định tay. Xem [biên nhận](EVIDENCE-LOG.md).

### Khoảng chờ 99% của J1R

Trong **105,346 giây giữa hai mẫu progress**, bốn nhóm lệnh có gắn thời gian của SFace phủ khoảng **79,986 giây (75,93%)**. Riêng đọc và giải mã preview phủ khoảng 52,065 giây. Đây là hai mẫu của cùng lượt J1R. Chưa xác định thời điểm bắt đầu và kết thúc toàn bộ trạng thái 99%.

| Sự kiện | Lần toàn FINALIZE | Trung vị mỗi lần, ms | P95, ms | Giây trong cửa sổ đo, xấp xỉ |
|---|---:|---:|---:|---:|
| SHOOT_SFACE_SOURCE_VERIFY | 638 | 9,509 | 11,821 | 4,682 |
| SHOOT_SFACE_PREVIEW_DECODE | 319 | 217,946 | 241,909 | 52,065 |
| SHOOT_SFACE_FULL_JPEG | 149 | 117,931 | 136,815 | 13,964 |
| SFACE_VECTOR | 1.420 | 10,619 | 13,129 | 9,572 |

Đọc lại trace J1R, cùng trace_id và generation, không chạy lại album. Với mỗi sự kiện có elapsed_ms từ timing.measure_call, ước lượng khoảng từ `t − elapsed_ms/1000` tới `t`. Cắt theo hai mẫu lúc 07:37:10,471 và 07:38:55,817 +07 rồi lấy hợp khoảng để tránh cộng chồng. Kiểm chéo theo timestamp hai dòng 93.917 và 99.144 lấy sau khi đọc progress cho 79,751/105,305 giây (75,73%). Trên toàn FINALIZE, hợp bốn nhóm khoảng 103,413/241,663 giây (42,79%), tương đương 6,94% thời gian bấm tới kết quả. Ghi log có độ trễ, các hàm có thể chạy đồng thời và số lần gọi không đồng nghĩa số ảnh khác nhau. Không suy ra có thể giảm từng ấy giây hoặc bỏ kiểm tra nguồn. Đây là dữ liệu fresh JPG để Muse đối chiếu riêng với báo cáo lọc lại.
