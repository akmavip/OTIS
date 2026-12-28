# Phase 9 · Lọc lại gần TEST1 và kiểm tra hai luồng

`PLAN_CONTRACT_ACK=v1.1` · D001–D016 · NO_BUILD · [PLAN-V2](PLAN-V2.md) · [Nhật ký](EVIDENCE-LOG.md)

**Kết luận.** Hai luồng rút ngắn kiểm nguồn trên bản sao, giữ nguyên 21 trường của từng ảnh. Chưa tái hiện 315 giây. Chưa đưa thử nghiệm vào sản phẩm vì bản đo hai luồng làm mất bộ đếm chẩn đoán khi bật `perf_run`. Gu thử cũng làm lộ rủi ro chất lượng ở A030, độc lập với số luồng.

## 1. Phạm vi và cách ghép cặp

- Trước khi tiếp tục, HEAD và upstream `overnight/2026-12-27-quality-perf` cùng `6c0c1027aa6c00a60bb56ff957b5ae10918b86d2`. Chỉ EVIDENCE-LOG có G0/G1 dở, chưa có báo cáo. Đối chiếu PID và biên nhận. Giữ a2/b1. a1 lỗi thiếu `defaultdict` trong công cụ trước khi lọc, b2 gián đoạn trước khi có biên nhận chạy. Dùng b3/a3 cho cặp đảo sau gián đoạn, không ghép các lượt lỗi. Hai cặp cách nhau nhiều giờ.
- Cục bộ `build/overnight-20261227/phase9-qc/`. Với từng thư mục riêng, `launch9.py` hoặc `resume.py` kiểm manifest 576 RAW, model, DB thử và tải trước chạy, gọi `tools.qa_v5.run_child` (720 s, Qt offscreen, APPDATA/LOCALAPPDATA/TEMP/TMP riêng). Mỗi lần sao chép cùng dữ liệu [phiên Setup](RAW-576-SETUP.md) `[private-id]`, khớp 21 trường PO trước lọc. Chỉ đọc tệp ảnh. Không mở DB của chủ. Dùng lại số lịch sử trong [Phase 7](PHASE-7-QC.md).
- `probe9b.py` chạy mã nguồn Python, mở lịch sử rồi tạo bản sao Gu Ít duyệt tên QC9, selector 4, budget v8, content, pose_cap 1, moment_scope series. Cùng policy trừ ID tạo mới. TEST1 v9 là phiên bản Gu, không có snapshot đầy đủ. Không giả định hai Gu trùng nhau.
- A tuần tự, B dùng `ThreadPoolExecutor(max_workers=2)` trong RAM. Ở `build_reclassification_contexts` khi `source_proof is None`, lấy tối đa hai bản ghi, gọi nguyên `source_matches_saved` cho từng bản, nhận kết quả theo thứ tự rồi mới lấy cặp tiếp. Giữ kiểm họ tệp, stat, fstat, hủy từng khối, SHA-256 toàn bộ và kiểm lại thay đổi. Không chia sẻ DB hay gọi Qt trong hai tác vụ. Cả A và B dùng chung đồng hồ quanh vòng lặp và từng lời gọi I/O, có chi phí đo.

## 2. Hai cặp đo và đối chiếu lịch sử

Giây theo `checkfinal.py` và `breakdown.json`. Từ khi vào `refilter_saved_run` đến khi vào `_notify_committed_result` là mốc gần nhất với thông báo lịch sử lấy phần nguyên giây. Các dòng từ kiểm nguồn đến phần còn lại chia nhỏ mốc này. Không cộng các dòng tổng, phần ngoài budget, mở phiên hoặc vẽ lại vào cùng tổng.

| Pha (giây) | a2 · 1 luồng | b1 · 2 luồng | b3 · 2 luồng | a3 · 1 luồng |
|---|---:|---:|---:|---:|
| Kiểm nguồn | 77,612 | 47,160 | 47,555 | 75,429 |
| Dựng ngữ cảnh còn lại, gồm kiểm model | 1,625 | 1,583 | 1,185 | 1,673 |
| Kiểm bằng chứng và họ tệp | 0,862 | 0,880 | 0,854 | 0,889 |
| Phân loại trừ thumbnail và nhóm | 2,816 | 2,735 | 2,812 | 3,042 |
| Nạp thumbnail | 6,574 | 6,364 | 6,653 | 6,672 |
| Cảnh | 12,840 | 12,870 | 12,670 | 12,935 |
| Chọn theo ngữ cảnh | 14,950 | 15,062 | 14,910 | 15,211 |
| Bàn | 0,021 | 0,020 | 0,020 | 0,023 |
| Hạn mức (budget) | 17,361 | 17,185 | 17,737 | 17,418 |
| Ghi quyết định và cài đặt | 2,527 | 2,444 | 2,488 | 2,451 |
| Thay lưới, lọc, cập nhật số đếm | 0,238 | 0,369 | 0,517 | 0,329 |
| Còn lại, gồm điều phối | 2,636 | 2,587 | 2,139 | 2,424 |
| **Đến thông báo** | **140,060** | **109,258** | **109,542** | **138,495** |
| Ngoài budget | 122,699 | 92,072 | 91,804 | 121,076 |
| Tổng đến khi lọc lại trả về | 141,177 | 110,382 | 110,597 | 139,428 |
| Mở lại phiên trước lọc | 7,357 | 7,390 | 6,384 | 6,847 |
| Vẽ lại sau lọc | 0,094 | 0,127 | 0,074 | 0,106 |

- Cặp a2/b1 giảm 30,802 s đến thông báo, cặp b3/a3 giảm 28,953 s. Trung bình **139,277 → 109,400 s (−21,45%)**. Kiểm nguồn **76,521 → 47,357 s (−38,11%)**. Tải CPU máy lấy mẫu trước từng lượt 6,7 / 4,7 / 9,0 / 7,4%, RSS đỉnh cây tiến trình 911–918 MB. Trong a3 có hai kiểm tra tệp giả chạy đồng thời ở tiến trình riêng, mỗi kiểm tra dưới 2 s. Đây là hai cặp trên một máy, không ước lượng được biến thiên trên ổ khác.
- [Phase 8](PHASE-8-QC.md) với Gu gốc mất 143,635/139,112 s. A gần các số này. TEST1 v9 mất 315 s gồm 21,837 s budget, ngoài budget 293,163 s. TEST1 v6 mất 130 s gồm 21,384 s budget, ngoài budget 108,616 s. **184,546 s** là phần chênh ngoài budget giữa hai phiên lịch sử. So riêng v9 với A, còn thiếu 174,940/176,505 s tổng và 170,464/172,086 s ngoài budget. Thời gian kiểm nguồn ở A không giải thích được chênh lịch sử.
- A/B có 412 ứng viên, 0 bảo vệ, 213 loạt so với 413/7/213 ở v9. Có 19 thumbnail sẵn, 557/557 nạp lại trúng cache, 0 giải mã bù, 0 nhận diện mới. SFace chỉ tra cache (147 hit/448 ứng viên tra cứu), 34/289 khung budget có vector so với 37/290 lịch sử. DINO vẫn mã hóa 210 chủ thể và 25 bố cục (12,676–13,118 s nằm trong budget), lịch sử 211/25. Cache nhóm, cảnh, xếp hạng báo lạnh. Hai lần gọi `rank_editorial` cộng dưới 1 ms mỗi lượt.
- Chưa biết tải máy lúc 02:22, cache hệ điều hành, I/O vật lý và tham số đầy đủ của Gu. Lịch sử chạy EXE khác, chỉ có hai sự kiện kết thúc lọc lại. Không gán chênh lệch cho đĩa, Gu hay mất cache. Cần đo theo pha ngay trên lượt chậm tiếp theo khi chủ chạy.

## 3. Chi phí kiểm nguồn và điều kiện áp dụng

| Giây | a2 | b1 | b3 | a3 |
|---|---:|---:|---:|---:|
| SHA-256, riêng digest.update | 60,292 | 61,646 | 61,911 | 59,552 |
| Đọc khối 1 MiB | 14,157 | 24,614 | 25,033 | 13,194 |
| _safe_stat | 0,721 | 0,841 | 0,857 | 0,720 |
| Mở tệp | 0,053 | 0,067 | 0,070 | 0,051 |
| fstat | 0,032 | 0,040 | 0,041 | 0,032 |
| Toàn bộ source_matches_saved | 77,584 | 89,216 | 89,919 | 75,402 |

Đây là tổng thời gian trong từng luồng. Hai tác vụ của B chồng nhau. Chỉ dùng thời gian vòng lặp ở mục 2 để so tốc độ thực. SHA chiếm khoảng 78–79% vòng lặp tuần tự. Phần dư gồm khởi tạo, đóng tệp, kiểm danh tính, so fingerprint, hoàn tất digest và chi phí đo. Không có truy vấn DB trong vòng kiểm tệp. HISTORY_METADATA trước lọc mất 1,167–1,283 s. Ghi DB và cài đặt ở bước riêng.

Mỗi lượt kiểm đúng 576/576 tệp, 22.482.157.568 byte logic, 21.730 khối băm, 22.306 lần đọc kể cả EOF, 1.152 stat và 1.152 fstat. Bộ đo riêng đếm tại hàm đọc và băm, không suy từ kích thước hay bộ đếm ứng dụng. Trường `source_sha_ms` của ứng dụng bao cả công việc khác trong dựng ngữ cảnh.

- `safety1/check` đạt 6/6 nhóm giả trên cùng hàm thử. Năm bản ghi giữ đúng thứ tự kể cả cặp cuối lẻ. Thay nội dung tệp chính và tệp đi kèm nhưng giữ size/mtime đều bị phát hiện. Thiếu tệp hoặc fingerprint không hợp lệ bị từ chối. Hủy trước khi chạy và trong cặp đầu không cấp cặp sau. Ngoại lệ tác vụ được truyền về. Vì thế không dùng cache chỉ dựa vào size/mtime để bỏ SHA.
- `perfctx/check` tái hiện giới hạn của **bản thử**. Khi bật `diagnostics.timing.perf_run`, A đếm 5 hash / 35 byte, B trả bộ đếm rỗng vì `ContextVar` không theo tác vụ. Thử `pool.submit(copy_context().run, one, ...)` riêng từng tác vụ khôi phục 5/35 trên cùng fixture. Cả ba cách đều xác minh đúng 5/5 tệp.
- **Chỉ đề xuất** song song tối đa hai bản ghi RAW khi không có source_proof. Giữ đường tuần tự cho proof, giữ giới hạn I/O, kiểm hủy và trả đúng thứ tự. Bản có truyền ngữ cảnh mới được kiểm trên fixture. Trước tích hợp cần A/B 576 trên chính bản đó, kiểm hủy khi đang đọc, số đếm, nguồn thay trong lúc băm và hiệu năng trên ổ chậm. Không coi 21,45% là mức tăng của EXE đã phát hành.

## 4. Kết quả từng ảnh

**Đổi số luồng cùng Gu QC9** — `checkfinal.py` đối chiếu 576 ID × 21 trường, gồm nhãn, lý do, vấn đề, policy, đại diện, nhóm, vai trò, bàn, manual và merge. Bản trong bộ nhớ khớp bản mở lại từ DB thử. a2=b1=b3=a3, **0/576 khác, danh sách lật rỗng**. Mỗi lượt 364 Đạt, 48 Dự phòng, 13 Duyệt, 151 Bỏ. Log gộp Bỏ và Dự phòng thành 199, TEST1 v9 là 365/13/198. Chưa biết từng ảnh của TEST1.

**Đổi Gu và cách chọn so với PO** — từ Gu gốc khoảng 25–30% v9 (172/240/68/96) sang Gu sao chép content v8. 254 ảnh đổi nhóm, 206 ảnh chỉ đổi trường khác, 116 ảnh trùng hoàn toàn. Xem danh sách cuối báo cáo. Đây là nhiều thay đổi cài đặt cùng lúc.

- 194 Dự phòng do RANGE sang Đạt khi không buộc khoảng. A205 nhường cho A210 vì POSE, A534 nhường cho A533 vì SIMILAR. A572 về Duyệt khi không còn bước đổi suất của khoảng, khớp [Phase 5](PHASE-5-QC.md).
- 33 ảnh mắt và 23 ảnh mờ từ Duyệt sang Bỏ, gồm A332/A359 (mắt) và A263 (mờ). `otis_profiles.snapshot_settings` chỉ giữ phiên bản xét chất lượng khi cùng ID, chế độ và selector. Bản sao QC9 không có `context_review_version=2` của Gu gốc. Xem giới hạn áp dụng [Q8](PHASE-2.md). Trong 206 ảnh giữ nhóm, 202 chỉ đổi pose/series, A008 đổi RANGE thành MOMENT với neo A007. A562, A564 và A575 vẫn Duyệt nhưng chuyển sang lý do bảo vệ bàn.
- **A030, rủi ro lọt ảnh rung**. [Đối chứng thủ công]([private-table-removed]) có vệt kéo trên chữ và hoa. PO Bỏ vì MOTION_BLUR, cả bốn lượt QC9 Đạt vì NO_ISSUE. `motion1/check` so bản sao r1 Phase 8 và a2. Cùng bằng chứng `severe_raw_motion` v2, góc 90°, 4 vùng. Giữ nguyên bản ghi và budget content, `has_severe_raw_motion` trả True cho Gu gốc giữ raw_quality_version=4, False khi chuyển sang QC9 không mang cờ này. Kiểm tại `otis_profiles.py:snapshot_settings`, `media/motion_blur.py:has_severe_raw_motion` và `culling/decision_policy.py:evaluate`. Đây là giới hạn phạm vi phiên bản. Chưa biết kết quả A030 của TEST1. Đề xuất khóa ca này cùng ca âm khi xét áp dụng luật rung cho Gu sao chép. Chưa thay hành vi Gu cũ, ngưỡng hay quyết định.

## 5. Bão hòa và rà soát QC

Theo [điều kiện dừng](PLAN-V2.md) và [mốc đối chiếu](PHASE-7-QC.md), **chưa bão hòa toàn bộ**.

| Tiêu chí | Kết luận và bằng chứng |
|---|---|
| Hai vòng liền thay đổi thời gian dưới 1% | Chỉ đạt cục bộ ở spin. PH → PI → PJ 515,719 → 515,328 → 510,625 s, giảm 0,076% và 0,913%, có đảo cờ. PN → PO → Setup −1,526% rồi +6,771% khác điều kiện. Hai cặp kiểm nguồn còn giảm trên 20% tổng. |
| Không đổi chất lượng | Đạt trong cặp spin và hai cặp Phase 9 cùng Gu. PN → PO lật A332, A359 có chủ đích. Không lấy việc đổi Gu để chứng minh tương đương. |
| Không phát hiện lỗi mới | Chưa đạt toàn bộ. Q1–Q11 và Phase 5–6 từng có lỗi. Lần này thấy rủi ro A030 khi đổi Gu và mất bộ đếm trong nguyên mẫu. |
| Hoàn tất QC | Đã có bằng chứng cho các nhóm dưới đây trong phạm vi cách ly. Còn nghiệm thu GUI, hiệu quả thực, trace chậm, quyết định về 68 Duyệt và 9/26 lượt bàn thiếu Đạt của Gu gốc. Không ép nâng bàn hoặc đổi trần. |

| Nhóm | Đã kiểm | Còn thiếu hoặc giới hạn |
|---|---|---|
| UI, nhãn tiếng Việt | [Phase 5](PHASE-5-QC.md) e8ccd77 và [Phase 6](PHASE-6-QC.md) 60da014 sửa lệnh khóa, cảnh báo lịch sử, 240 Dự phòng và 12 lý do. Phase 9 kiểm menu, lọc Dự phòng, undo/redo và cảnh báo ở 100% và 150%. | Chủ nghiệm thu thao tác, bố cục và độ dễ đọc. “COPY” và “journal” chờ thống nhất. |
| Logo, biểu tượng, tài nguyên | [PO](PHASE-2.md) kiểm đóng gói. Lần này ICO SHA-256 `[private-digest]`, từng pixel của icon cửa sổ khớp cả 10 kích cỡ 16–256 px ở DPR yêu cầu 1. | Logo trên taskbar, Explorer và màn hình thật chưa nghiệm thu. |
| Cài đặt | [Q9–Q11](PHASE-4-SETTINGS.md) 11 ca. [Phase 8](PHASE-8-QC.md) 6c0c102, ba tiến trình xác nhận Boost tắt/bật, Gu mặc định, 157 ảnh → 21–28%, pose_cap 2. | Chỉ dữ liệu thử. |
| Hủy và tiếp tục | Phase 8 dừng 2/6 rồi đủ 6, hủy 1/12, mở lại 1/3 chạy nốt 2. Phase 9 hủy trong cặp giả. | Chưa đo hủy khi đang suy luận model thật trên GUI. |
| Lỗi | Phase 6 kiểm thiếu 7 model, ACL đích cấm ghi và khôi phục. Phase 9 đưa lỗi giả vào hộp model và xem trước xuất, kiểm thông báo tiếng Việt, nút xác nhận khóa, không ghi tệp. | Chưa nghiệm thu với người dùng. |
| Candidate và bộ cài | [Setup](SETUP.md) 100cede, Phase 8 DEV 2/2, cài thử 14/14, 12 hash model và tài nguyên khớp, smoke 11/11 và [RAW 33/33](RAW-576-SETUP.md). | Wizard, nâng cấp, gỡ cài và máy đích chưa kiểm. Bản phát hành giữ nguyên, chưa có sửa Phase 5–6. |
| Mã chết, trùng, tên | Phase 8 quét 31 tệp, không có hàm thay đổi chỉ gặp tên một lần hoặc trùng AST từ 6 dòng theo tiêu chí quét. Không có thay đổi src từ đó. | Không đủ chứng cứ xóa hoặc đổi tên. Quét tĩnh có thể bỏ sót gọi động. |
| Test tập trung và biên | Phase 5 16/16, Phase 6 13/13, Phase 8 9/9 là biên nhận trước. JPG/RAW rỗng, hỏng, đường dẫn dấu 288 ký tự, trùng tên hai thư mục. 7/7 hash giữ nguyên và mở lại 5 JPG + 2 RAW. Lần này bổ sung 6 nhóm kiểm nguồn, bộ đếm, A030 và hai lượt UI. | A263 còn bất định, không sửa detector. Không chạy toàn suite. |

### Chi tiết giao diện giả

`runner.py` giới hạn 120 s mỗi tiến trình. Hai giả định ban đầu của công cụ sai. ICO 16/20/24 px chỉ có hai màu nên thay kiểm “hơn hai màu” bằng đối chiếu từng pixel với Pillow. Chữ lệnh bật theo `desktop/otis_shell.py` là #d6dce5, không phải trắng. Không đổi stylesheet. `ui3.py` qua ở `ui100c/check` và `ui150/check` với Qt Fusion offscreen.

- Trên 8 Đạt có 3 biến thể, chọn 5 ảnh không có biến thể thì lệnh khóa #7f8999. Chọn 4 ảnh có 2 biến thể, kích hoạt đúng một tín hiệu, chỉ loại 2 ảnh trong vùng chọn, biến thể ngoài vùng còn nguyên. Hoàn tác, làm lại và hoàn tác khôi phục tập ID. Bộ lọc Dự phòng trả đúng ảnh thứ 9.
- Nhãn cảnh báo xóa vĩnh viễn sau 30 ngày hiển thị đủ chiều cao, cho phép xuống dòng. Lỗi model có chỉ dẫn thư mục models và giữ chẩn đoán riêng. Đích cấm ghi có hướng dẫn đổi thư mục hoặc kiểm quyền.

## 6. Biên nhận và bàn giao

`checkfinal.py` kiểm bốn receipt exit 0, không còn PID con, cùng hash DB thử đầu vào, 576 nguồn hợp lệ, trace khớp budget và snapshot. Trong mỗi thư mục có `start.json`, `receipt.json`, `gui.jsonl`, `stats.json`, `fields.json`. Tất cả fields.json cùng SHA-256 `[private-digest]`. Diff đổi Gu cục bộ `policy-delta.json` SHA-256 `[private-digest]`.

| Lượt | Giờ bắt đầu +07 | Trace | SHA-256 stats.json |
|---|---|---|---|
| a2 | 12:13:57 | [private-id] | [private-digest] |
| b1 | 12:16:39 | [private-id] | [private-digest] |
| b3 | 16:38:57 | [private-id] | [private-digest] |
| a3 | 16:41:10 | [private-id] | [private-digest] |

CODE_UNCHANGED · TARGETED_CHECKS thực hiện trên dữ liệu thử · NO_BUILD · GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS NOT_TESTED · PERFORMANCE_EVIDENCE chỉ trên bản sao. Chỉ ghi hai tài liệu vào Git, giữ nguyên EXE gốc và Drive. Không đưa ảnh, DB hoặc dữ liệu nhận diện lên Git.

## Phụ lục · 254 ảnh đổi nhóm giữa PO và QC9

Các mã dưới đây chỉ đối chiếu hai cấu hình. Không có ảnh đổi khi tăng số luồng.

| Trước (PO) | Sau (QC9) | Số ảnh | Mã ảnh |
|---|---|---:|---|
| Dự phòng · RANGE | Đạt · NO_ISSUE | 66 | A001, A002, A004, A009, A011, A012, A013, A014, A016, A020, A021, A024, A025, A040, A044, A048, A054, A055, A057, A065, A077, A081, A083, A086, A091, A092, A093, A099, A103, A106, A110, A112, A113, A119, A121, A126, A131, A134, A137, A139, A140, A146, A148, A149, A156, A161, A181, A184, A186, A230, A232, A235, A255, A256, A320, A324, A344, A408, A409, A441, A447, A458, A463, A464, A483, A543 |
| Dự phòng · RANGE | Đạt · NO_CONFIRMED_DEFECT | 56 | A007, A033, A035, A053, A063, A064, A076, A102, A109, A114, A130, A169, A170, A171, A175, A178, A179, A180, A238, A259, A261, A262, A264, A269, A290, A298, A300, A323, A331, A336, A350, A354, A357, A383, A388, A390, A393, A423, A425, A430, A432, A451, A455, A456, A461, A462, A481, A484, A505, A507, A514, A533, A536, A539, A547, A549 |
| Dự phòng · RANGE | Đạt · REPRESENTATIVE_MOMENT | 51 | A006, A045, A051, A058, A061, A068, A070, A079, A089, A094, A096, A122, A144, A151, A159, A167, A174, A210, A214, A242, A248, A288, A302, A342, A361, A375, A379, A382, A396, A410, A414, A416, A418, A419, A422, A437, A443, A454, A460, A465, A469, A474, A491, A496, A500, A510, A516, A522, A525, A531, A538 |
| Duyệt · EYES_CLOSED | Bỏ · EYES_CLOSED | 33 | A041, A066, A080, A087, A088, A100, A104, A105, A125, A129, A132, A135, A189, A218, A293, A297, A311, A332, A359, A363, A371, A378, A392, A411, A417, A448, A449, A452, A471, A475, A497, A540, A550 |
| Duyệt · BLUR | Bỏ · BLUR | 23 | A236, A240, A241, A246, A251, A253, A263, A274, A306, A366, A368, A372, A385, A391, A395, A397, A399, A400, A401, A438, A489, A521, A527 |
| Dự phòng · RANGE | Đạt · BLUR | 12 | A194, A234, A245, A272, A292, A294, A314, A345, A358, A394, A434, A528 |
| Dự phòng · RANGE | Đạt · LESS_REVIEW_BEST_AVAILABLE | 3 | A067, A310, A316 |
| Dự phòng · RANGE | Đạt · FACE_REGION_UNCERTAIN | 2 | A296, A535 |
| Dự phòng · RANGE | Đạt · HEAD_DOWN_EYE | 2 | A313, A406 |
| Bỏ · MOTION_BLUR | Đạt · NO_ISSUE | 1 | A030 |
| Đạt · NO_CONFIRMED_DEFECT | Dự phòng · POSE | 1 | A205 |
| Dự phòng · RANGE | Đạt · COORDINATED_POSE | 1 | A329 |
| Dự phòng · RANGE | Đạt · EYES_CLOSED | 1 | A349 |
| Đạt · NO_CONFIRMED_DEFECT | Dự phòng · SIMILAR | 1 | A534 |
| Đạt · TABLE_COVERAGE_CLEAR_GROUP | Duyệt · TABLE_COVERAGE_REVIEW | 1 | A572 |
