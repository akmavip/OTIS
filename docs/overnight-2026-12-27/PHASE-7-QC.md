# Phase 7 · Lọc lại v9, 68 ảnh Duyệt và mức bão hòa

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · [Brief](BRIEF.md) · [Kế hoạch](PLAN-V2.md) · [Checkpoint](EVIDENCE-LOG.md)

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · 27/12/2026 +07. Git trước Phase 7 sạch, HEAD và upstream cùng `60da014c71ff12e3782e2449c578a4c08dbefde4` trên `overnight/2026-12-27-quality-perf`. Đây cũng là HEAD mã sản phẩm được rà. Trước commit chỉ có hai tài liệu Phase 7 và EVIDENCE-LOG thay đổi. Hash commit tài liệu và trạng thái sau push được báo qua kênh chung.

**Đã xác minh thời gian** — TEST1 v9 mất **5 phút 15 giây**, lâu hơn TEST1 v6 **3 phút 05 giây** theo thông báo đã lưu. Hai lượt dùng phép đo đã lưu nhưng khác build và cách chọn số lượng. Bước chọn theo hạn mức chênh 0,454 giây. Chưa xác định nguyên nhân phần chênh còn lại. Giữ nguyên mã. A562 và A564 đủ điều kiện xét mờ ngoại vi nhưng không còn suất đổi phù hợp. Chỉ hướng thử cờ spin đạt dấu hiệu bão hòa cục bộ.

## 1. Lọc lại phiên thật trước overnight

### Liên kết đúng phiên

Đọc JSONL từ thư mục diagnostics của OTIS ở chế độ chỉ đọc. Ghép RUN_COMMITTED với KEEP_BUDGET_SUMMARY bằng trace_id và generation. Cùng run_id `[private-id]`, 576 RAW, workflow 3, selector 4, budget v8. Cột Bỏ là reject trong log cũ, có thể gồm Dự phòng. Không dùng số này đối chiếu Bỏ thật của Setup.

| Giờ kết thúc +07 | Build / gen | Thao tác, chế độ | Đạt / Duyệt / Bỏ | Tổng | Budget |
|---|---|---|---|---|---|
| 26/12 20:37:50 | fcc89a8 / 4 | Phân tích, content | 362 / 13 / 201 | 464,391 s từ bấm | 21,100 s |
| 26/12 20:42:33 | fcc89a8 / 4 | TEST1 v6 · Ít duyệt · count 250 | 250 / 13 / 313 | 130 s (2:10) | 21,384 s |
| 27/12 02:22:28 | f220b97 / 3 | TEST1 v9 · Ít duyệt · content | 365 / 13 / 198 | 315 s (5:15) | 21,837 s |

- Trace gốc `[private-id]` có 35.289 dòng JSON hợp lệ, policy SHA-256 `[private-digest]`. fresh, force_cold và resume_cached đều false. 278 sự kiện V11_CACHE_PROBE cộng được 0 hit, 576 miss, có 576 FACE_STACK và 576 RAW_OBSERVATION_STORE. Mốc gốc từ ANALYSIS_START đến FINAL_VERIFY_START 382,652 s, xác minh 18,364 s, FINALIZE 58,491 s gồm delivery 33,913 s và budget 21,100 s. Còn khoảng 4,884 s gồm khởi động trước ANALYSIS_START và đoạn sau FINALIZE đến DONE_SHOWN.
- Trace lọc lại lần lượt `[private-id]` và `[private-id]`. SHA-256 JSONL lần lượt `[private-digest]` và `[private-digest]`. Cả hai chỉ có hai sự kiện kết thúc. Không có thời điểm bấm, tổng thời gian, tên hay hash Gu trong JSONL lọc lại. EXE theo receipt lần lượt `9ec7032f8e5c276784535ae22eb777ebfd65bac85045d285e53f4e63b63c026d` và `87135b042e441cbafd408859d1377b2c19245ba547eb895bc06e78e7093c0d3a`.

### Xác minh thông báo sau commit 613de2e

Chủ cho phép ngoại lệ PLAN-V2 để đọc riêng hai thông báo. **Đính chính số 15:15 ở [bàn giao 08:00](CHECKPOINT-0800.md) thành 5:15.** Các trường name, mode và version của cả hai thông báo xác nhận cùng tên TEST1 và cùng chế độ less_review. v6 và v9 là phiên bản Gu, tách biệt với build_commit và budget v8.

| created_utc ngày 26/12/2026 | Sau RUN_COMMITTED | Phiên bản Gu | elapsed_s | Tổng / Đạt / Duyệt / Bỏ |
|---|---:|---|---:|---|
| 13:42:34.052931Z | 0,975 s | TEST1 v6 | 130 | 576 / 250 / 13 / 313 |
| 19:22:29.146799Z | 1,059 s | TEST1 v9 | 315 | 576 / 365 / 13 / 198 |

Thông báo ghi sau sự kiện lưu. Cả hai build dùng int(time.monotonic() - refilter_started) trong refilter_saved_run, bỏ phần lẻ giây. Chênh lệch hai số nguyên có sai số dưới một giây so với hiệu hai khoảng đo thực. Không lấy thời gian giữa hai lần lưu để suy ra thời lượng.
Dùng Python sqlite3 mở sessions-v3.db bằng mode=ro, immutable=1 và PRAGMA query_only=ON. Chỉ SELECT created_utc và các trường kết quả trên từ otis_notifications, cùng run_id, kind=refilter, status=COMMITTED, tổng 576, số Đạt tương ứng, cửa sổ từ 2 giây trước đến 10 giây sau RUN_COMMITTED. Mỗi cửa sổ đúng một dòng, cả ba nhóm khớp log. total_changes=0, kích thước và mtime_ns giữ nguyên, không có WAL, SHM hoặc journal trước và sau. Không truy vấn dữ liệu phiên hoặc cài đặt.

### Phần đo được và tái sử dụng

| KEEP_BUDGET_SUMMARY | 20:42 | 02:22 |
|---|---:|---:|
| Ứng viên / bảo vệ / loạt | 412 / 7 / 212 | 413 / 7 / 213 |
| Thumbnail / preview / đọc nguồn / thiếu ở bước look | 412 / 0 / 0 / 0 | 413 / 0 / 0 / 0 |
| look_ms | 3.336,64 | 3.105,32 |
| series_ms | 17.836,45 | 17.898,45 |
| Trong series, subject_ms | 17.573,01 | 17.389,99 |
| rep_ms | 8,21 | 7,35 |
| fit_ms | không ghi | 0,15 |
| elapsed_ms toàn budget | 21.383,62 | 21.837,16 |

Hai lần đều mã hóa 211 chủ thể và 25 bố cục. Không cộng subject_ms vào series_ms. Cả hai có 37/290 khung tìm thấy ít nhất một vector khuôn mặt, 253 khung không lấy được vector qua `keep_series.collect_faces` trên nhóm có 1–2 mặt trong roster. Đây là số khung, không phải tỷ lệ tái sử dụng mọi phép đo. SFace chạy cached_only, thiếu vector không kích hoạt suy luận lại tại đây. DINO vẫn có chi phí. Không có chứng cứ 253 khung bị mất cache do thay bản. Lượt phân tích gốc cũng có cùng bộ đếm.

**Khác biệt quan trọng** — Lượt v6 dùng count 250 và loại thêm 114 theo SERIES. Lượt v9 dùng content nên trường limit 172 trong summary không áp trần khoảng. Không thể quy chênh lệch cho riêng phiên bản Gu. Trừ budget khỏi tổng giây đã lưu cho ước lượng 108,6 s ở v6 và 293,2 s ở v9. Khoảng **184,5 trong 185 giây chênh lệch nằm ngoài budget**. Trace chưa tách các pha trong phần này.

### Truy mã đúng bản

Đối chiếu `git show f220b97:src/otis_culling/app.py` tại 3313, 3401, 3459 và `git diff fcc89a8 f220b97 -- src/otis_culling`.

1. `refilter_saved_run` bắt đầu đồng hồ trước khi lấy Gu, gọi `_commit_settings` với require_current_evidence. `_verified_reclassification` tạo PreviewBudget trống cho lọc lại. Chỉ thao tác xem trước mới nhận cache xem trước cũ. Thiết kế này bảo vệ tính hợp lệ của kết quả đã lưu.
2. `desktop/reclassification_worker.py::run` dựng context khi thiếu, kiểm phép đo và phạm vi nguồn. `workflows/reclassification_evidence.py` xác minh model và fingerprint đầy đủ của họ tệp. Không qua được sẽ từ chối dùng dữ liệu cũ. RUN_COMMITTED kind=refilter xác nhận nhánh lọc lại đã thành công. Không có bộ đếm từng phép đo tái sử dụng trong trace này.
3. `workflows/reclassify.py::CachedReclassifier.reclassify` phân loại lại quan sát mặt, mờ, phơi sáng đã lưu. Có thể phải nạp lại thumbnail, giải mã có xác minh khi thiếu, dựng nhóm, chạy delivery và budget. Cache identity mở mode=ro. Chỉ số look_source=0 không loại trừ I/O ở các bước trước.
4. `_commit_settings` ghi quyết định với persist_analysis, cập nhật cấu hình và làm mới lưới. `timing.mark_committed` chỉ ghi cuối lượt. Đồng hồ tổng được chuyển riêng qua `_notify_committed_result` tới `notification_snapshot.result_snapshot`. Dữ liệu preview_metrics do worker thu được không tự xuất thành log lọc lại.

**Đối chứng riêng** — `fit-preview-2026-12-26.jsonl`, click `[private-id]`, 576 ảnh, count 300, cold. Xem trước 135,481 s gồm validation 80,183 s (dựng context source_sha_ms 79,262 s, gồm xác minh model), V10 14,163 s, budget 22,480 s. Apply cùng click 3,110 s với full_verification. Không có run_id của TEST1 trong log này. Không gán chi phí trên cho 02:22. [Kiểm thử 08:00](CHECKPOINT-0800.md) xác nhận khả năng dùng lại Fit khi đúng generation trên dữ liệu thử, không đo tốc độ GUI.

**Quyết định** — Chưa sửa sản phẩm. Bằng chứng không cho phép quy phần thời gian thiếu cho SHA, I/O, GUI hay bộ nhớ. Ưu tiên thu một trace chung từ lúc bấm cho lần lọc lại tiếp theo, liên kết run_id, generation, hash Gu, trạng thái mở lại và build. Ghi thời lượng đọc cấu hình, xác minh họ tệp và model, thumbnail hit/giải mã, phân loại, grouping, delivery, budget, ghi catalog và hiện kết quả. Dùng số tổng hợp ẩn danh. So cùng phiên thử, cùng Gu, cùng chế độ, cùng trạng thái cache và máy. Tách lượt chỉ đổi số lượng khỏi lọc lại. Không bỏ xác minh nguồn để lấy tốc độ.

## 2. Phân loại hàng Duyệt

Dùng `SessionCatalog.load_run_snapshot_readonly` trên **catalog thử** [Setup 100cede](RAW-576-SETUP.md), run `[private-id]`, khác phiên TEST1. Kiểm SHA-256 report-final theo biên nhận, sắp theo captured_at rồi tên để lập mã A. Đối chiếu policy_disposition với [PO]([private-table-removed]) và [68 dòng kiểm trần]([private-table-removed]). Đúng 576/576 nhóm và 68/68 lý do Duyệt. 172 Đạt, 240 Dự phòng, **68 Duyệt (11,81%)**, 96 Bỏ.

| Lý do cuối và ngữ cảnh | Số | Mã ảnh |
|---|---:|---|
| EYES_CLOSED | 34 | A041, A066, A080, A087, A088, A100, A104, A105, A125, A129, A132, A135, A189, A218, A293, A297, A311, A332, A359, A363, A371, A378, A392, A411, A417, A448, A449, A452, A471, A475, A497, A540, A550, A575 |
| BLUR đơn | 20 | A236, A240, A241, A246, A251, A253, A263, A274, A368, A385, A395, A399, A400, A401, A438, A489, A521, A527, A562, A564 |
| BLUR kèm EYES_CLOSED | 5 | A306, A366, A372, A391, A397 |
| TABLE_COVERAGE_REVIEW | 7 | A273, A558, A560, A561, A565, A569, A571 |
| GROUP_EDGE_REVIEW | 2 | A369, A511 |

Đếm mỗi ảnh một lần. 34 + 25 + 7 + 2 = 68. Cảnh báo không khẳng định lỗi thẩm mỹ. A263 có vùng mặt nhận sai [đã kiểm ở Phase 6](PHASE-6-QC.md). A273 được luật bảo vệ ảnh bàn giữ lại vì mờ và mắt, nằm ngoài mẫu 26 lượt bàn độc lập. Trong mẫu, A562/A564/A575 có lý do cuối là mờ hoặc mắt. Do đó 7 ảnh mang nhãn bảo vệ bàn chỉ giao với 9 lượt còn thiếu ở 6 ảnh.

**Đề xuất xử lý** — Ưu tiên 37 ảnh là khung duy nhất còn trong Đạt/Dự phòng/Duyệt của cảnh máy phân nhóm, gồm 12 mắt, 16 mờ, 7 bàn và 2 rìa. Kiểm 9 lượt bàn trong nhóm này trước. So 5 ca lỗi kép với khung liền kề. Mốc 10% tương ứng tối đa 57 ảnh, phải chuyển 11 ảnh. Mô phỏng tự động cũ đưa cả A359, A438, A540 khỏi hàng Duyệt. Giữ trần hiện hành, chờ chủ cân nhắc các ca đó.

### Chín lượt bàn chưa có Đạt

A551–A576 có 17 Đạt (65,38%), 9 Duyệt, cần thêm 7 lượt để đạt ít nhất 90%. Kiểm vùng gắn lỗi trong policy_result.subject_regions và đối chiếu [audit A1]([private-table-removed]), [T2](PHASE-2.md). x là hoành độ tâm mặt theo tỷ lệ chiều rộng. Số sau chữ face là chỉ số vùng trong từng ảnh.

| Ảnh | Dấu hiệu ở snapshot | Đề xuất cho chủ |
|---|---|---|
| A558 | Bảo vệ bàn, face-3 x=0,28 báo khép mắt | Xem biểu cảm lúc nâng ly, kiểm thêm mép ảnh |
| A560 | Bảo vệ bàn, face-1 x=0,72 báo khép mắt | Kiểm mắt phía trên bên phải |
| A561 | Bảo vệ bàn, face-5 x=0,50 báo khép mắt | Kiểm người giữa phía trên |
| A562 | BLUR, face-0/1 bên phải x=0,88/0,77, điểm nét 0,011/0,040 | Ưu tiên xem hai người rìa, 5 mặt giữa đạt điều kiện nét |
| A564 | BLUR, face-0 bên trái x=0,14, điểm nét 0,033 | Ưu tiên xem người rìa, 3 mặt giữa đạt điều kiện nét |
| A565 | Bảo vệ bàn, face-3 x=0,17, audit thấy mắt khép rõ | Giữ Duyệt, không tự nâng |
| A569 | Bảo vệ bàn, face-7 x=0,48, audit thấy mắt khép rõ | Giữ Duyệt, không tự nâng |
| A571 | Bảo vệ bàn, EDGE_INTRUDER, không có vùng lỗi mắt trong subject_regions | Kiểm người ở mép có thuộc nhóm hay không |
| A575 | EYES_CLOSED, face-3 x=0,36, có thêm cảnh báo mép | Kiểm mắt và người ở mép riêng |

`range_coverage._peripheral_blur` trả true cho A562 và A564 với limit 0,0516, yêu cầu ít nhất hai mặt chính giữa có độ nét ≥0,1032 và đủ điều kiện hình học. Trên bản sao RAM gỡ marker CLEAR_GROUP riêng A572 để kiểm trạng thái trước đổi cũng cho true. `exchanges` xếp theo sharpness toàn ảnh giảm dần, A572 1413,072 > A562 883,665 > A564 873,638. Replay Phase 6 ghi một cặp đổi cho bàn A238 → A572, hai cặp khác dùng phục hồi loạt. Không còn suất loại này cho hai ảnh sau. Bảy ảnh khác không qua điều kiện mờ ngoại vi. Mọi đề xuất chỉ để xem, không tự đổi suất hay nới ngưỡng.

## 3. Đã bão hòa chưa?

**Chưa đủ điều kiện kết thúc toàn bộ.** Đối chiếu [brief](BRIEF.md), [quy tắc của kế hoạch](PLAN-V2.md) và [các lượt đo](PHASE-2.md).

| Tiêu chí | Bằng chứng | Kết luận |
|---|---|---|
| Hai vòng liên tiếp thay đổi thời gian dưới 1% | Đọc lại DONE_SHOWN.since_click_ms của PH 515,719 s → PI 515,328 s (−0,076%) → PJ 510,625 s (−0,913%). Cùng Boost C, tắt spin rồi trả lại, PJ thêm kiểm giao diện sau DONE_SHOWN. | Đạt cục bộ cho hướng thử spin, có nhiễu và không phải hai phép lặp độc lập. |
| Không lật quyết định | So byte ba tệp ph/pi/pj-field.json, cùng 576 ID × 21 trường, SHA-256 `[private-digest]`. | 0 ảnh đổi trong ba lượt trên. |
| Không phát hiện lỗi mới | Không ghi nhận lỗi suy luận mới trong cặp thử spin. Q1 phát hiện bỏ sót Dự phòng ở runner, PJ lộ lỗi giao diện. Phase 5 và 6 còn sửa nhãn và thông báo. | Không thể áp kết luận không lỗi mới cho toàn sản phẩm. |
| Kiểm tra hai mốc cuối | PN 516,047 s → PO 508,172 s (−1,526%, đổi A332 và A359) → Setup 542,578 s (+6,771%, 0 đổi so PO). Khác điều kiện, không phải A/B thuần tốc độ. | Không có hai vòng cuối tương đương thỏa đồng thời các điều kiện. Phase 5 và 6 có replay 0/576 nhưng không đo wall time. |
| Sweep QC mục 4 | Chi tiết dưới đây. | Đã kiểm nhiều luồng, còn nghiệm thu và chứng cứ hiệu năng. |

- **UI, tiếng Việt, logo** — PJ đối chiếu 8 lần chọn tab, PO 22/22 bước. ICO 10 cỡ, icon đóng gói khớp. [Phase 5](PHASE-5-QC.md) và [Phase 6](PHASE-6-QC.md) sửa lệnh bị khóa, cảnh báo lịch sử, Dự phòng và lỗi. Chưa nghiệm thu DPI, menu, nhãn mới trên GUI thực.
- **Gu, hủy và tiếp tục** — [Q9–Q11](PHASE-4-SETTINGS.md) 11 ca lưu, khôi phục và rollback. PL thử tạm dừng/tiếp tục, PM hủy không tạo phiên trên bản trước PO. Không gán các thử nghiệm cũ cho EXE mới.
- **Lỗi và mã nguồn** — Phase 6 có 13/13 ca, 7 hash nguồn giả không đổi, mở lại 5 JPG + 2 ARW. Quét 28 tệp không có hàm đủ căn cứ xóa. Chưa xác nhận giao diện khi lỗi, A263 còn nhận sai vùng mặt.
- **Đóng gói** — [Setup](SETUP.md) cài thử đủ 14/14 tệp, smoke 11/11, [RAW](RAW-576-SETUP.md) 33/33. Chưa nghiệm thu wizard, nâng cấp, gỡ cài và máy đích. Bản Drive không có các sửa sau phát hành.
- **Còn thiếu** — Trace lọc lại đủ pha và cặp đo cùng Gu/cache, quyết định chủ về 9 lượt bàn và trần Duyệt, xác nhận GUI. Không dùng tỷ lệ tự động thay cho kiểm chất lượng ảnh.

## 4. Biên nhận Phase 7

Đọc bằng Python .venv-build `-B`, chỉ thư viện chuẩn và hàm đọc snapshot, hàm quyết định hiện có. Tệp đo PH/PI/PJ/PN/PO ở `build/v11.1-runs/overnight-576-*/`, đối chiếu 21 trường ở `build/overnight-20261227/*-field.json`. Kiểm tập ID, số lượng, lý do, log và tính chênh lệch. Không lưu ảnh, đường dẫn nguồn, DB hoặc dữ liệu khuôn mặt lên Git.

CODE_UNCHANGED · TARGETED_LOGIC_NOT_TESTED (chỉ tài liệu) · NO_BUILD · GUI_PENDING_OWNER · REAL_RUN_OBSERVED (log lịch sử) · PERFORMANCE_OBSERVED một phần · nguyên nhân tổng thời gian NOT_VERIFIED. Không chạy lại album hoặc replay Fit mới. Đối chiếu chỉ đọc 576/576 nhóm trùng PO, danh sách ảnh lật rỗng. Không thay đổi hành vi sản phẩm.
