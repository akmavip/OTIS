# Evidence log — overnight 2026-12-27

## 2026-12-27 02:31 +07 — setup (Muse)
- Owner approved the overnight proposal and delegated full approval authority
  within BRIEF.md boundaries; Muse = coordinator + strict QC/QA, Codex =
  implementer; report due 08:00 +07.
- Pre-setup check: branch v9/update, clean tree, HEAD f220b97, ahead 18.

## 2026-12-27 02:41 +07 — Phase 0 và đề xuất v2 (Codex)

- `PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD`. [Báo cáo G0 và sáu đề xuất](CODEX-PROPOSAL.md) ghi các lệnh, kết quả và giới hạn. Milestone chỉ thêm báo cáo và nối checkpoint này. BRIEF và mã nguồn giữ nguyên.
- G0 tại `2ac045e`, nhánh overnight sạch, upstream trùng HEAD, private `project-owner/OTIS`, push dry-run exit 0. Đủ 576 ARW và 1.689 JPG. Ba test non-Qt qua trong 0,87 giây. `build.cmd --check`, kiểm pins/model và hai HEAD HTTP 200 thành công.
- Biên nhận cục bộ trong `build/overnight-20261227/` gồm `g0-preflight.md`, `g0-tests.json` và `a1.json`. Đã validate kịch bản, chưa chạy. Rủi ro cần theo dõi gồm RAM trống 7,05 GiB, OTIS của chủ đang chạy, quota chưa xác minh và cách ly runtime chưa kiểm chứng.
- Đề xuất tách Dự phòng khỏi Bỏ thật, đối chứng Ít duyệt, soi ảnh theo nguyên nhân, đo coverage cùng quota, A/B từng ảnh và điều chỉnh lịch/cổng dừng. 194/391 ảnh Bỏ do RANGE là số cũ ngày 25/12. Chưa có baseline mới.
- `GUI_PENDING_OWNER` · `EFFECTIVENESS_NOT_TESTED` · `PERFORMANCE_NOT_TESTED`. Dừng để Muse phản biện và chốt v2 trước Phase 1. Khi chạy cần ghép trace, run ID và 576 snapshot, kiểm cache, timing và log thư mục cách ly.

## 2026-12-27 02:43 +07 — Muse chốt v2, trước A1

- [PLAN-V2](PLAN-V2.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. Mốc d826ec6 sạch. Chỉ sửa tài liệu và ghi QA cách ly. GUI_PENDING_OWNER. Ngoại lệ D004/D005/D011 chỉ cho runner Qt offscreen cách ly đêm nay, giữ nguyên contract. Kiểm PID cũ, CPU/RAM, đường dẫn và tải trước baseline. Không đóng phiên thật hay mở DB chủ.
- Chốt bốn nhóm, replay phải khớp trước diễn giải, khóa mẫu cục bộ, cảnh báo Duyệt >5% không ép loại, tốc độ 0 diff và giải thích từng ảnh đổi vì chất lượng/quota. Hai vòng negligible chỉ dừng hướng đang thử, chuyển QC sớm. Bước tiếp theo là A1 rồi PHASE-1.md để Muse QC.

## 2026-12-27 03:06 +07 — Phase 1, A1 và kiểm toán ảnh

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. [Báo cáo A1](PHASE-1.md) và [phụ lục từng ảnh]([private-table-removed]). HEAD sạch `6b5014f` đã push trước khi chạy. Ngoại lệ D004/D005/D011 chỉ cho runner Qt offscreen cách ly đêm nay. PID 22040 cũ nhàn rỗi, 0% CPU, RSS 43,56 MiB, RAM trống 8,13 GiB trước A1. Không đóng GUI hoặc mở DB chủ.
- 02:44:32–02:53:56 +07, `overnight-576-a1`, generation 1, run `[private-id]`, trace `[private-id]`. Exit 0, đóng sạch, 576 initial INFERENCE OK, RUN_COMMITTED, DONE_SHOWN sau 560,453 giây. Manifest nguồn trước/sau khớp. Dữ liệu riêng giữ cục bộ trong build.
- 172 Đạt, 239 Dự phòng (194 RANGE, 27 MOMENT, 18 POSE), 13 Duyệt, 152 Bỏ thật. Replay cuối khớp 576/576 cả quyết định và lý do. Thận trọng mô phỏng có 124 Duyệt. Mẫu khóa 77 ảnh, quét 576 thumbnail, soi crop 92 ca mắt/mờ/rung. 16/26 lượt bàn có Đạt, 10 chỉ Duyệt. Kiểm lại cười/nhìn xuống, mặt ngoài điểm nét, đại diện sau quota và nhóm trộn cảnh.
- Thiếu timing A260, vẫn đủ quyết định. 105 lỗi gửi Clearcut, chưa rõ nội dung hoặc có gửi được gì. Cần QC trước A/B. CODE_UNCHANGED, BUILD_NOT_RUN, GUI_PENDING_OWNER. Hiệu năng mới đo một lượt. Dừng chờ Muse QC tại Phase 1.

## 2026-12-27 03:07 +07 — Chủ cập nhật lịch qua Muse

- Khung 07:30–08:00 +07 trong [PLAN-V2](PLAN-V2.md) dành cho tổng hợp và báo cáo tiến độ lúc 08:00. Sau báo cáo, tiếp tục tối ưu và QC trong phạm vi đã duyệt. Muse kiểm tra tiến độ mỗi 10 phút.
- Chỉ kết thúc phiên khi chủ yêu cầu dừng, mọi tài khoản đều hết token hoặc có bằng chứng các hướng tối ưu đã bão hòa và không còn lỗi QC cần xử lý trong phạm vi. Hai vòng cải thiện không đáng kể chỉ khép lại hướng đang thử. Ghi số liệu và lỗi còn tồn trước khi kết luận.
- Giữ gpt-6.3-astra / high / full-access. Các cổng QC và phạm vi ngoại lệ D004/D005/D011 giữ nguyên.

## 2026-12-27 03:15 +07 — E1, bảo vệ mắt

- Muse chấp nhận A1. [Phase 2](PHASE-2.md) và [diff E1]([private-table-removed]). PLAN_CONTRACT_ACK=v1.1, D001–D016, NO_BUILD, GUI_PENDING_OWNER. Cờ phiên mới, không đổi đo lường. 4 test non-Qt qua. Replay khớp A1 576/576 trước bật, 29 chuyển Bỏ → Duyệt, 6/77 mẫu. 42 Duyệt vượt cảnh báo. Chưa fresh. Tiếp theo kiểm mờ và luật kép.

## 2026-12-27 03:18 +07 — B1, nét và luật kép

- Sau E1 `266664a`, [B1](PHASE-2.md) và [diff cộng dồn]([private-table-removed]). Đính chính A244 là BLUR + MOTION_BLUR, A273 mới là BLUR + EYES_CLOSED. 4 test qua, replay cả fit khớp 576 trước bật. A263 và năm ca kép Bỏ → Duyệt, A160/163 vẫn Bỏ. 172/239/67/98, cảnh báo 11,63% Duyệt. Chưa fresh. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 03:22 +07 — C1, đổi suất RANGE

- B1 `7f29540`. [Mô phỏng C1]([private-table-removed]) phục hồi A084/518, A140/430 sang Dự phòng, giữ A142/431. 172 Đạt, 41 series trống (+1), 55/57 neo SAME_MOMENT còn Dự phòng. 7 test qua. Bàn 16/26 trước kiểm chi tiết. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 03:27 +07 — T2, giới hạn đổi suất bàn

- Sau C1 `b2c0cc6`. [Kết quả](PHASE-2.md) và [diff]([private-table-removed]). Loại T1 21/26 vì mất năm khung quan trọng. T2 17/26, thiếu 7. Giữ A565/569 Duyệt, A572 lấy suất A238, A239 Đạt. 172/240/66/98, Duyệt 11,46%, 42 series trống. 10 test qua sau sửa lỗi bố trí test. Chưa fresh. Tiếp theo kiểm JSONL và Clearcut. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 03:44 +07 — L1, tiếp tục từ 14d8342 sạch

- [Phase 2](PHASE-2.md) ghi tái hiện JSONL 8.000 dòng và sửa hai writer dùng chung khóa. 4 test qua, replay không đổi 576/576 so T2. Bàn 17/26, Duyệt 66/576 còn mở. NO_BUILD, GUI_PENDING_OWNER. Probe giả đã chặn CONNECT tại loopback, tiếp theo áp dụng cho Task.

## 2026-12-27 03:45 +07 — P1, hạn chế Clearcut

- Sau L1 `88e8de4`. [Phase 2](PHASE-2.md) ghi probe ảnh đen bắt CONNECT ở loopback, phiên bản sản phẩm có 3 lỗi kết nối 12029, không thấy peer TCP. Giới hạn WinINet theo tiến trình Windows, không chứng nhận offline tuyệt đối. 2 test qua, replay khớp T2 từng byte. NO_BUILD, GUI_PENDING_OWNER. A/B mới chỉ khác thay đổi hiệu năng, không dùng A1 để kết luận tốc độ.

## 2026-12-27 03:57 +07 — PA và S1

- [Phase 2](PHASE-2.md) và [diff PA]([private-table-removed]). PA d5c08f0 fresh 602,296 giây, trace sạch 35.607 dòng, 0 peer ngoài loopback quan sát được. Khớp T2 576/576, Duyệt 66/576 và bàn 17/26 còn mở. S1 chỉ chạy song song SFace trên cặp cần so, sửa cache sai luồng. 6 test qua, replay 0 diff. Tiếp theo PB, chưa kết luận tốc độ. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 04:09 +07 — PB 7006f98

- [Phase 2](PHASE-2.md), [diff PB]([private-table-removed]). So PA 0/576 đổi trên 21 trường. FINALIZE 81,370 → 66,486 giây. Toàn lượt 602,296 → 568,609 giây có nhiễu trước SFace. Verify còn 54,705 giây. ABBA ảnh đen cho thấy WinINet chờ khoảng 2 giây/lỗi 12029. Tiếp theo thử từ chối 403 cục bộ. CODE_COMPLETE S1, TARGETED_LOGIC_PASS, NO_BUILD, GUI_PENDING_OWNER, REAL_RUN_OBSERVED offscreen, PERFORMANCE_OBSERVED một cặp.

## 2026-12-27 04:11 +07 — S2

- Sau 116fe9f. [Phase 2](PHASE-2.md) ghi 3 test qua và hai lượt dữ liệu giả có tổng 12 HttpResponse[403], 0 lỗi 12029. Chỉ listen tại loopback độc quyền, từ chối cố định, không chuyển tiếp. Replay 0 diff. NO_BUILD, GUI_PENDING_OWNER. PC đối chiếu PB.

## 2026-12-27 04:21 +07 — PC 57edfc2

- [Phase 2](PHASE-2.md) và [diff PC]([private-table-removed]). So PB 0/576 đổi, 568,609 → 546,125 giây, 131 phản hồi cục bộ 403, không thấy lỗi 12029. Duyệt 66/576, bàn 17/26 còn mở. NO_BUILD, GUI_PENDING_OWNER, REAL_RUN_OBSERVED offscreen, PERFORMANCE_OBSERVED một cặp S2. PD chỉ đo FINAL_VERIFY có overhead.

## 2026-12-27 04:33 +07 — PD và S3

- [Phase 2](PHASE-2.md). PD tại 4f11381, 0 diff, 30,389 giây trong 576 callback tiến độ. Gộp signal streaming theo chu kỳ hiển thị, giữ callback và xác minh từng ảnh, 8 test qua, replay 0 diff. NO_BUILD, GUI_PENDING_OWNER. Đo PE so PC, không dùng PD gắn bộ đo làm đối chứng.

## 2026-12-27 04:43 +07 — PE c5ca932

- [Phase 2](PHASE-2.md), [diff PE]([private-table-removed]). So PC FINAL_VERIFY 53,876 → 19,866 giây, toàn lượt 546,125 → 513,813, 0 diff 576/576. So PA giảm quan sát 14,69%, không quy hết cho code. Duyệt 66/576 và bàn 17/26 còn mở. NO_BUILD, GUI_PENDING_OWNER. S4 thử D chỉ trong tiến trình QA.

## 2026-12-27 04:54 +07 — PF và S5

- [Phase 2](PHASE-2.md), [PF]([private-table-removed]). D chậm hơn PE 6,765 giây, thêm 358 MiB đỉnh, không đổi mặc định. 0 diff. S5 bỏ prefetch DINO trên chuỗi đơn, 160 chuỗi ở PE. Tái hiện trước sửa, 5 test qua sau sửa, fit 0 diff. NO_BUILD, GUI_PENDING_OWNER. PG dùng C như PE.

## 2026-12-27 05:05 +07 — PG và S6

- [Phase 2](PHASE-2.md), [PG]([private-table-removed]) tại 8815e40. Budget −5,084 giây, tổng 510,547 giây, −0,64% so PE, 0 diff. S6 tái hiện mất preview SQLite trong DINO, 5 test qua sau sửa, fit 0 diff. PH kiểm hồi quy fresh, riêng refilter còn cần QC. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 05:15 +07 — PH 6286912

- [Phase 2](PHASE-2.md), [PH]([private-table-removed]). 515,719 giây, 0 diff. S6 kiểm trên 3 preview thật từ PH read-only, 6/6 vector DINO khớp, 0 ghi. Bàn 17/26, Duyệt 66/576 còn mở. NO_BUILD, GUI_PENDING_OWNER. Thử cờ ONNX chờ có sẵn riêng trong runner.

## 2026-12-27 05:26 +07 — PI và Q1

- [Phase 2](PHASE-2.md), [PI]([private-table-removed]). Tắt spin ONNX giảm 0,076% so PH, 0 diff, không đổi mặc định. Q1 sửa runner bỏ sót 240 Dự phòng, thêm nhãn bốn nhóm, 2 test qua, fit 0 diff. PJ kiểm sau mở lại, không thao tác chuyển ảnh. GUI_PENDING_OWNER, NO_BUILD.

## 2026-12-27 05:38 +07 — PJ và Q2

- [Phase 2](PHASE-2.md), [PJ]([private-table-removed]). 17 bước, bốn tab đúng từng ID cả sau reopen, export Đạt khớp sau lọc. 510,625 giây, 0 diff. Hai lỗi thấy trên ảnh chụp. Q2 sửa cảnh báo đổi Gu giả do hai cờ phiên, 2 test qua, fit 0 diff. Còn Q3 thẻ lịch sử gộp 240 Dự phòng vào 98 Bỏ. GUI_PENDING_OWNER, NO_BUILD.

## 2026-12-27 05:40 +07 — Q3

- Sau Q2 51a1367. [Phase 2](PHASE-2.md) tách Dự phòng trên thẻ phiên đang mở, nhãn gộp rõ khi chỉ có metadata, không đổi DB. 4 test qua, replay 0 diff. Q4 sẽ sửa nhãn chuyển REJECT gồm cả Dự phòng. GUI_PENDING_OWNER, NO_BUILD.

## 2026-12-27 05:42 +07 — Q4

- Sau Q3 b7b34b9. [Phase 2](PHASE-2.md) ghi nhãn chuyển Bỏ và Dự phòng, đối chiếu đủ 338 ID và 172 Đạt, không chuyển file. 2 test qua, fit 0 diff. GUI_PENDING_OWNER, NO_BUILD.

## 2026-12-27 05:44 +07 — Q5

- Sau Q4 db8ab69. [Phase 2](PHASE-2.md) ghi hai nút trắng trong shell tối, dùng lại style có sẵn, fit 0 diff. Tiếp theo PK kiểm 4 tab, cờ đổi Gu, lịch sử và chi tiết ảnh. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 05:54 +07 — PK FAIL và Q6

- [Phase 2](PHASE-2.md), [PK]([private-table-removed]). PK 901b603 exit 1, 17/22 bước hoàn thành, catalog đã commit đủ 576, không đổi ID. Đúng số thẻ và không còn báo đổi Gu giả. Runner so sai mode lưu khi chuyển Thận trọng. Q6 dùng mode_key, 3 test qua, fit 0 diff. PL kiểm lại kèm pause/resume. GUI_PENDING_OWNER, NO_BUILD.

## 2026-12-27 06:06 +07 — PL

- Sau gián đoạn HEAD e71436a khớp upstream, chỉ có [CSV PL]([private-table-removed]) do audit vừa tạo. [Phase 2](PHASE-2.md) ghi PL 22/22, pause/resume đúng, đổi Gu và mở lại đúng, 0 diff/576 so PA. Duyệt 66 và bàn 17/26 còn mở. PM tiếp theo kiểm hủy cách ly. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 06:10 +07 — PM và G4

- [Phase 2](PHASE-2.md) ghi PM tại 90abd85 hủy giữa chừng, exit 1 CONTROL_CANCEL, đóng sạch, 0 phiên, 0 snapshot, 3 test lỗi và cách ly qua. PLAN_CONTRACT_ACK=v1.1, D001–D016. Chuyển DEV_CANDIDATE trong dist mới sau G3, chỉ QA nội bộ. Chưa có BUILD_PASS, GUI_PENDING_OWNER. Ngoại lệ D004/D005/D011 chỉ Qt offscreen trong brief, PN kiểm EXE sau cổng artifact. Giữ cảnh báo 66 Duyệt và 17/26 bàn. Báo cáo 08:00 không phải lệnh dừng.

## 2026-12-27 06:24 +07 — G4 và PN

- [Phase 2](PHASE-2.md), [PN]([private-table-removed]). Bản DEV 42e6c9f qua kiểm artifact sau lỗi gọi tên ngắn. PN fresh bằng chính EXE, 516,047 giây, 22/22, 0 diff với PA, 66 Duyệt, bàn 17/26. BUILD_PASS DEV, GUI_PENDING_OWNER. Đã phát hiện hai trường hợp cúi vẫn bị Bỏ ở A332 và A359. Q8 kiểm bảo vệ có phiên bản, sau đó mới kiểm EXE tiếp nếu có sửa. Không thay đổi PN.

## 2026-12-27 06:26 +07 — Q8

- Sau e7b6c8c, [Phase 2](PHASE-2.md), [đối chiếu Q8]([private-table-removed]). 9 test qua, v1 trùng T2, v2 chỉ đưa A332/A359 từ Bỏ sang Duyệt, dự kiến 68 Duyệt, bàn 17/26. PLAN_CONTRACT_ACK=v1.1 D001–D016, DEV_CANDIDATE mới sau commit này, GUI_PENDING_OWNER. Bản 42e6c9f giữ nguyên. Kiểm frozen PO trước báo cáo.

## 2026-12-27 06:41 +07 — PO và checkpoint gửi Muse

- [Phase 2, mục PO](PHASE-2.md) · [576 ảnh]([private-table-removed]). DEV_CANDIDATE 036014f, dist/dev-candidate-036014ff9895-31388-12160, SHA EXE [private-id]…[private-id]. BUILD_PASS DEV, không ký, không handoff. GUI_PENDING_OWNER. EXE gốc, model và nguồn ảnh giữ nguyên.
- EXE 22/22 bước, 508,172 giây tới DONE_SHOWN, 35.666 dòng JSONL hợp lệ. 172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ. So PN chỉ A332/A359 từ Bỏ sang Duyệt. So A1 có 62 ảnh đổi nhóm, 17 trong 77 mẫu. Bàn 17/26, thiếu 7, Duyệt 11,81%. 0/68 có đại diện trực tiếp Đạt, không có pose lặp trong Đạt để đổi thêm suất. Chưa đạt chất lượng toàn bộ.
- PA→PG cùng cấu hình đo, −15,23% quan sát, 0 diff 576 × 21 trường. Thử spin và trả mặc định đều dưới 1%. Không tuyên bố chặn mọi egress. Dừng các hướng đã hết bằng chứng cải thiện an toàn, còn các điểm QC nêu tại PO. 08:00 là checkpoint báo cáo, tiếp nhận ngay evidence mới từ Muse trong phạm vi brief.

## 2026-12-27 06:49 +07 — PP đo thời gian bàn

- [G1](PHASE-2.md) tại 265f4d1, NO_BUILD. PO không ghi elapsed riêng của TABLE_COVERAGE. Dùng instrumentation riêng trong RAM và replay 0 diff trước một lượt fresh PP cách ly. Không thay mã sản phẩm hay EXE.

## 2026-12-27 07:00 +07 — PP kết quả thời gian bàn

- [Phase 2 mục PP](PHASE-2.md) · [số đo]([private-table-removed]). 9a63ec4, fresh 576 ARW, 22/22. Coverage bàn trực tiếp 0,0286731 giây / 486,141 giây = 0,005898% wall. Tính rộng kể cả đổi suất chung 0,0343073 giây = 0,007057%. Riêng phần bàn trong budget 9,5704 ms / 16.909,36 ms = 0,0566%. Replay khớp Q8, fresh 0 diff PO trên 576 × 21 trường. Bàn 17/26, Duyệt 68. Không sửa sản phẩm, NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 07:05 +07 — PRQ mô phỏng trần Duyệt

- [Phase 2 mục PRQ](PHASE-2.md) · [diff 68 ảnh]([private-table-removed]). PO 0 diff khi không cap. 5% / 7,5% / 10% còn 28 / 43 / 57 Duyệt, 280 / 265 / 251 Dự phòng. Đạt 172, Bỏ 96, bàn 17 Đạt + 9 Duyệt, 42/212 series trống đều không đổi. Theo thứ tự có QC, thêm 30 / 18 / 5 cảnh không còn Đạt hoặc Duyệt. Đề nghị cân nhắc 10%, metadata đơn thuần vẫn chuyển A359/A438/A540 sang Dự phòng. Chờ chủ và Muse chốt, không áp mặc định. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 07:06 +07 — J1 theo yêu cầu chủ

- [J1](JPG-1689.md). ddf41cb sạch, mở rộng riêng ngoại lệ D004/D005/D011 cho fresh 1.689 JPG cách ly. Không áp cap. NO_BUILD, GUI_PENDING_OWNER. Đo cả Đạt + Dự phòng và phân rã Duyệt. Có thêm phiên 036014f PID 15344/11712 bên cạnh 22040, cả ba CPU 0% trong 6 giây, I/O tăng tổng 581 byte đọc. Giữ nguyên phiên.

## 2026-12-27 07:40 +07 — J1R hoàn tất 1.689 JPG

- [Báo cáo](JPG-1689.md) · [1.689 quyết định]([private-table-removed]). J1 gián đoạn ở 247 ảnh, giữ log. J1R fresh cách ly e8a2430, Ít duyệt, không cap, 1.489,843 giây bấm tới kết quả. 506 Đạt + 150 Dự phòng = 656 (38,84%). 80 Duyệt (4,74%) gồm 62 mắt, 16 mờ, 2 bảo vệ bàn. 953 Bỏ thật gồm 793 SAME_MOMENT, 178 liên kết tới Dự phòng. Khớp catalog và snapshot, 0 sai khác phân nhóm. PO 11,81% Duyệt trên album khác, không phải A/B định dạng. Chưa chốt trần. CODE_UNCHANGED, NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 07:44 +07 — Bàn giao cho Muse

- HEAD trước bàn giao `83c37df` trùng upstream `overnight/2026-12-27-quality-perf`, cây sạch. [J1R](JPG-1689.md) đủ 1.689 JPG, 506 Đạt, 150 Dự phòng, 80 Duyệt (4,74%), 953 Bỏ. Đạt + Dự phòng 38,84%. Bấm đến kết quả 1.489,843 giây.
- Hoãn mọi mô phỏng cap tiếp theo và thay đổi mặc định đến khi chủ xem J1R. Muse nhận phần đọc và tìm nguyên nhân. Rủi ro còn mở gồm 102 đại diện JPG ở Dự phòng, tiến độ 99% kéo dài, PO 576 RAW còn 68 Duyệt (11,81%) và 17/26 bàn có Đạt. Hai album khác nhau. GUI_PENDING_OWNER.
- Dừng phiên này. Mỗi phase sau dùng thread mới, một Codex duy nhất trên checkout hiện tại nhận plan của Muse, sửa mã, kiểm thử và commit. Giữ gpt-6.3-astra / high / full-access.

### Bổ sung bàn giao — chủ báo lọc lại chậm trước bản overnight

Chủ đọc từ thông báo GUI, chưa đối chiếu trace. Các ô chưa rõ giữ nguyên để Muse xác minh.

| Bộ ảnh | Phiên bản | Thời điểm | Gu | Lọc lại | Đạt | Duyệt |
|---|---|---|---|---:|---:|---:|
| 576 ARW | v9 | 02:22 ngày 27/12/2026 | TEST1 · Ít duyệt | 15 phút 15 giây | 365 | 13 |
| 576 ARW | v6 | 26/12/2026 | Chưa rõ | 2 phút 10 giây | 250 | Chưa rõ |
| 1.689 JPG | v8 | Chưa rõ | Chưa rõ | 9 phút 02 giây | 564 | 3 |

- Nghi hồi quy ở đường lọc lại hoặc xem trước số lượng (refilter/quantity preview) trong v9/update. Chưa xác nhận nguyên nhân hoặc tính tương đương của phiên, cache và Gu giữa các lần đo. Không quy kết cho mã overnight.
- Muse đọc log và chẩn đoán trước. Phase sau đo riêng từng bộ 576 và 1.689 trong môi trường cách ly. Ghi mốc fresh, rồi lọc lại trên chính phiên và cache vừa tạo, giữ nguyên Gu và cấu hình cho từng cặp. Tách thời gian từng khâu, kể cả xem trước số lượng nếu có, ghi tổng từ bấm đến hiện kết quả và đối chiếu quyết định với fresh. Không dùng DB hay cache thật của chủ.
- Codex chỉ nhận lập kế hoạch và sửa mã khi Muse xác định nguyên nhân. Lượt này chỉ cập nhật bàn giao, chưa chạy phép đo mới.

## 2026-12-27 · Checkpoint 08:00 +07

- [Báo cáo](CHECKPOINT-0800.md) · [67 ảnh thay đổi]([private-table-removed]). Trước báo cáo c1377a2 sạch. Đọc lại riêng A1/PO, khớp 576 fingerprint, kiểm 21 trường, 62 đổi nhóm (17 mẫu khóa) và 5 chỉ đổi lý do/ngữ cảnh. Đối chiếu nhánh luật cho từng ca mơ hồ, hash hai EXE và DONE_SHOWN chín lượt. CSV SHA-256 bd8686d043efe7336c078f3fb419887351d1bebf5b0369625894ee3f320562a9. PO 508,172 giây, 172/240/68/96, 17/26 bàn. J1R 1.489,843 giây, 506/150/80/953.
- Theo chỉ đạo checkpoint mới, tiếp tục QC. PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. Tiếp theo kiểm giới hạn non-Qt trên fixture lọc lại và preview số lượng, chú ý cache, kết quả cũ và sai quyết định sau áp dụng. Chỉ đọc mã và test, ghi log cách ly và tài liệu. Muse giữ phần chẩn đoán phiên chủ. Chưa sửa sản phẩm, chưa chạy lại album hoặc mô phỏng thêm trần.

## 2026-12-27 07:52 +07 — QC sau e6d3576

- [Mục 7 báo cáo](CHECKPOINT-0800.md). Python -B -m pytest -q -p no:cacheprovider, node chọn trong test_budget_preview, test_quantity_preview và test_v10_refilter_previews qua 11/11, test_verified_apply qua 5/5. Timeout từng lệnh 90 giây, exit 0. Biên nhận giữ cả lệnh và selector trong build/overnight-20261227/checkpoint-0800-logic/receipt.json và apply/receipt.json. SHA-256 lần lượt 4b48f4a6e5b00ad549af7b93a1b62744fb083220e11197146798fe7cc88e6b49 và [private-digest].
- Cùng thư mục, fit-parity/check.py chỉ dựng lại phần trước fit từ snapshot cách ly, timeout 90 giây, exit 0. fit-parity/receipt.json SHA-256 [private-digest]. Generation đúng cho 0 diff trên PO và J1R, generation sai bị từ chối. Chưa đo lọc lại GUI. Không suy diễn TEST1 từ Gu mặc định.
- Đối chiếu lại trace J1R trong khoảng hai lần đọc 99%. Hợp khoảng SFace 79,986/105,346 giây, đối chứng bằng timestamp dòng trace 79,751/105,305. Chuyển bằng chứng cho Muse, giữ xác minh nguồn. CODE_UNCHANGED · NO_BUILD · GUI_PENDING_OWNER.

## 2026-12-27 08:02 +07 · QC lưu Gu

- [Phase 4](PHASE-4-SETTINGS.md). PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. HEAD 2f6fd7b sạch. Q9 xác nhận hai nhãn lịch sử đọc sai Thận trọng trên SQLite giả, q9-history-before/receipt.json exit 1. Phạm vi sửa và test tại G1/G3 trong báo cáo. Không đụng phiên thật.

- Q9 dùng cùng tên chế độ đã chọn cho tooltip và tiêu đề Chi tiết. q9-history-after/receipt.json exit 0, 3/3 qua. Không thay dữ liệu đã lưu. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 08:04 +07 · Q10

- Sau Q9 c133c19. [Phase 4](PHASE-4-SETTINGS.md) ghi lỗi dựng lại cấu hình V10 có sẵn, gồm KeyError với bản cũ không có budget. Chỉ sửa nhánh phục hồi khi nâng cấp tường minh. NO_BUILD, GUI_PENDING_OWNER.

- Q10 kiểm hai trường hợp có/không budget, nhân bản, lưu, mở lại và nâng cấp lần đầu. q10-alternate-after/receipt.json exit 0, 6/6 qua. Không ghi DB thật. NO_BUILD, GUI_PENDING_OWNER.

## 2026-12-27 08:06 +07 · Q11

- Sau Q10 d48c41e. Kiểm giao dịch lưu Gu trên SQLite giả bằng lỗi ghi cưỡng bức và hai kết nối, phạm vi [Phase 4](PHASE-4-SETTINGS.md). NO_BUILD.

- Q11 q11-rollback/receipt.json exit 0, 2/2 qua. Hai lỗi ghi giả lập đều rollback sạch, ngăn ghi và xóa bằng bản cũ. Tổng Q9–Q11 có 11 ca qua. [Phase 4](PHASE-4-SETTINGS.md) ghi Q9 c133c19 và Q10 d48c41e. Chưa build mới, GUI_PENDING_OWNER. Không chạy album hoặc đọc phiên TEST1. Chờ Muse QC.

## 2026-12-27 08:12 +07 · Đóng bản cho máy khác

- [Bản DEV và bộ portable](FINAL-BUILD.md). PLAN_CONTRACT_ACK=v1.1, D001–D016. G4 DEV 5ab1269, 161,016 giây, kiểm nội dung và model đạt. EXE 163.732.096 byte, SHA-256 a900371bd43e1186877474bd5b894928c40c0646594af2f674ae3e1f856f5cf9. Smoke 11/11, 6 JPG giả, đóng sạch. G6 HANDOFF_PORTABLE tại OTIS_CULLING_20261227_5ab126928703_HANDOFF cạnh repo, 365.957.645 byte, 18/18 checksum và resolver khớp. Chép cả thư mục. Không cần bộ cài. Chưa ký, chưa chạy máy đích. Không thay EXE gốc. GUI_PENDING_OWNER.

## 2026-12-27 08:22 +07 · Setup một file cho Muse

- [Bộ cài và SHA-256](SETUP.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · HANDOFF_PORTABLE từ 100cede. OTIS_CULLING_Setup_v1.0.0_20261227_100cedea3900.exe · 325.443.363 byte · SHA-256 `1986911a1728b745caafeb25e272ca5732e884e6e2e32d1b4b227defbf9f9ca6`. Chạy Setup cách ly exit 0, 14/14 tệp khớp, gồm 12 tệp model và thông tin kèm theo. EXE cùng hash qua 11/11 bước, 6 JPG giả, 0 lỗi. Chưa ký, GUI_PENDING_OWNER. Chưa thử nâng cấp trên máy đích. Bản cũ nguyên vẹn. Drive do Muse xử lý.

## 2026-12-27 08:42 +07 · Xác nhận Setup trên 576 RAW

- [So với 09/12 và biên nhận](RAW-576-SETUP.md). PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. EXE 100cede, 542,578 giây tới kết quả. 172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ. 0/576 sai khác với PO. 33 bước EXE và 92 kiểm thử đạt. Ảnh chụp cục bộ. Còn 11,81% Duyệt, bàn 17/26, A263 nhận nhầm, A572 phụ thuộc chế độ Fit. GUI_PENDING_OWNER.
- Muse vui lòng gửi chủ đường dẫn Drive trực tiếp ngay khi upload Setup mới thành công và xác minh đúng tệp.

## 2026-12-27 09:02 +07 · Menu chuột phải và nhiều bộ lọc trong vùng chọn

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. Bổ sung cho [lượt RAW](RAW-576-SETUP.md) trước đó chỉ kiểm logic và lọc toàn bộ. G0/G1 f10db24, không đổi src từ 100cede. D004/D005/D011 giới hạn Qt offscreen trên bản sao catalog và thumbnail thử 576 RAW, không mở phiên chủ. Biên nhận cục bộ build/overnight-20261227/supervisor-setup-raw-100cede/gallery1, PID 10824, 36,75 giây, exit 0, không còn tiến trình con.
- Shift chọn 12 ảnh Đạt, QTest gửi nút phải và bổ sung QContextMenuEvent kiểu Mouse vì offscreen không tự phát sự kiện menu Windows. Bấm mục Tắt biến thể khác trong menu thực tế của ứng dụng. Ẩn đúng A188, A216, A217, còn 169/172 và đủ 35 biến thể ngoài vùng. Hoàn tác, làm lại, hoàn tác cho 172, 169, 172.
- Chọn lại cùng 12 ảnh, mở bộ lọc, phạm vi mặc định Chỉ 12 ảnh đã chọn. Tắt Biến thể khác rồi Mắt · nhóm. 3 và 5 ảnh trùng A217 nên ẩn đúng 7. Còn 165, bật lại biến thể còn 167, bật lại mắt đủ 172. Hoàn tác và làm lại cho 167 và 172. So từng ID hiển thị và đủ điều kiện COPY, số trên nút xuất, tổng Đạt và lựa chọn tay. Không xuất file. Chưa thử chuột vật lý trên Windows hoặc điều khiển EXE. GUI_PENDING_OWNER.

## 2026-12-27 09:08 +07 · Chuột phải trực tiếp trên EXE Windows

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. G0/G1 8ca731f, chủ yêu cầu thử trực tiếp trên Windows, ngoại lệ D004/D005/D011 chỉ cho cửa sổ EXE 100cede giải nén từ [Setup](SETUP.md). SHA-256 6ab89111d77635c3e11f64e6594a5b56efc7e7d1151732be3c332cf9ff323f0d. Không có tham số automation, không offscreen, không gửi bổ sung QContextMenuEvent. AppData, TEMP, catalog và thumbnail cách ly. Biên nhận và ảnh chụp riêng tại build/overnight-20261227/supervisor-setup-raw-100cede/windows1. PID 6712 exit 0 sau 147,187 giây, không còn tiến trình con.
- Mở lại bản sao phiên [576 RAW](RAW-576-SETUP.md). Chuột phải một ảnh hiện Mở ảnh và Bỏ ảnh. Chọn 6 ảnh không có biến thể, lệnh tắt bị khóa đúng, bấm không tác động. Màu vàng giống tiêu đề dễ gây hiểu nhầm. Shift+Page Down tạo vùng 20 ảnh. Bấm phải giữa vùng tự hiện menu đủ 20. Bấm Tắt biến thể khác ẩn đúng 2 ảnh A128 và A142. Còn 18 ảnh chọn, Mọi ảnh và số trên nút chuyển từ 172 về 170, tổng Đạt 172. Hoàn tác khôi phục hai ảnh và đủ 20 ảnh chọn.
- Thêm bộ lọc mặc định Chỉ 20 ảnh đã chọn. Bỏ tích Biến thể khác và Mắt · nhóm cho 0/2 và 0/5, còn 13 ảnh chọn và 165 ảnh sẵn sàng chuyển. Bật lại cả hai về 20 và 172. Sau đóng, so 576/576 ID và payload snapshot không đổi, tên, kích thước và mtime ảnh nguồn giữ nguyên. Không thực hiện COPY, không sửa EXE hoặc GUI. Chủ nghiệm thu cuối.

## 2026-12-27 10:03 +07 · Phase 5 QC theo yêu cầu Muse 09:59

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. [Kế hoạch](PLAN-V2.md), [QC](PHASE-5-QC.md). G0/G1 nhánh overnight/2026-12-27-quality-perf sạch, HEAD và upstream 2901413. Không đụng Setup, Drive, EXE, mô hình, dữ liệu thật hoặc mặc định Gu. Chỉ commit/push phạm vi này.
- EDIT photo_grid.PhotoGrid._batch_menu (màu mục bị khóa, giữ nguyên PhotoMenu.initStyleOption), desktop/history_dialog.HistoryDialog.__init__ (nhãn, không sửa cơ chế xóa), desktop/detail_decision.detail_summary và desktop/detail_dialog.PhotoDetailDialog._show_decoded_frame → _set_evidence_regions (chỉ khi bằng chứng vùng mặt mơ hồ, giữ crop), tests/test_context_review.py, hai tài liệu này và build/overnight-20261227/phase5-qc cục bộ. READ_ONLY face, context_review, core, keep_budget, range_coverage, storage, catalog thử. Không thay thuật toán, ngưỡng, lịch sử, trần Duyệt hoặc nâng bàn.
- Rủi ro màu lệnh khả dụng, thay lời nhắc sai ảnh, bỏ sót cảnh báo, đổi suất. Kiểm tĩnh UI + AST/diff, pytest non-Qt context_review, range_coverage và storage_maintenance với DB giả, replay Fit snapshot [576 RAW](RAW-576-SETUP.md) chỉ đọc, 120 giây mỗi lệnh. Ưu tiên hợp đồng giới hạn QA thay cho full suite trong kỹ năng TDD. Sai snapshot hoặc diff không giải thích được thì dừng thay đổi liên quan. Chủ nghiệm thu giao diện, đối chiếu log khi có lượt mới. Chưa có blocker.
- G2/G3 [Phase 5 QC](PHASE-5-QC.md). Đổi đúng một màu disabled nên dòng đếm cũng xám. Thêm cảnh báo vào lịch sử, chưa có xác nhận tự xóa khi thoát. A263 chỉ đổi câu hỏi và nhãn, không sửa detector. A572 đổi suất riêng trong chế độ khoảng theo T2. 16/16 pytest, AST 5 tệp, diff sạch. Bộ lọc giả lập vùng chọn 6/20 trên snapshot thử 172→172/170, khôi phục đúng 172 ID. Replay Fit trước/sau, 0/576 diff ở cấu hình gốc, chỉ A263 thay câu hỏi. Biên nhận cục bộ phase5-qc. GUI_PENDING_OWNER, không chạy lại album, không đo hiệu năng, không build/upload.

## 2026-12-27 · Phase 6 QC theo yêu cầu Muse 10:09

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. [Kế hoạch](PLAN-V2.md), [QC](PHASE-6-QC.md). G0/G1 tại e8ccd77, cây sạch, upstream trùng nhánh overnight/2026-12-27-quality-perf, hợp đồng và kế hoạch không đổi. Giữ nguyên Drive, EXE, ảnh, AppData, cache, mặc định Gu và toàn bộ quyết định.
- EDIT hai tài liệu này, thử cục bộ build/overnight-20261227/phase6-qc. CONDITIONAL có repro trước sửa nhãn desktop/issue_presentation.decision_label, comparison_status_text → lưới, danh sách, chi tiết, đối chiếu, desktop/transfer_dialog.preview_plan → thông báo lỗi preflight, tests/unit kiểm nhãn. READ_ONLY scanner, engine, model, policy, storage, transfers, mã đêm nay. Rủi ro nhầm Bỏ với Dự phòng, mất ưu tiên chọn tay hoặc thông tin lỗi, trùng tên khi xuất. Không đổi detector khi chưa phân biệt được mặt thật.
- Kiểm ảnh và snapshot thử chỉ đọc, fixture giả tách thư mục, scan/analyze/save/reopen/copy, pytest tập trung không Qt, AST/diff, replay Fit 576, giới hạn 120 giây/lệnh. Chủ nghiệm thu GUI và log thực sau này. Dừng thay đổi liên quan nếu lệch quyết định hoặc thiếu chứng cứ. Không chạy GUI, benchmark hoặc toàn bộ suite.
- G1 bổ sung sau repro batch1, facesbefore và health. EDIT desktop/issue_presentation.py (decision_label, comparison_status_text, policy_explanation, nhãn RAW và lý do bàn), desktop/review_filters.py (nhãn), desktop/detail_decision.py, photo_grid.py, desktop/large_review.py (lỗi đọc RAW), desktop/error_messages.py → app.MainWindow._worker_error/_make_error_dialog và desktop/transfer_dialog.TransferPlanDialog.preview_plan (diễn giải mã, giữ dữ liệu chẩn đoán). Kiểm tests/unit/test_qc_presentation.py, test_v7_comparison_status.py, test_transfer_plan_preflight.py. Không thay API nghiệp vụ, journal hay mặc định. Sai lệch nhãn 240 Dự phòng, RAW_PREVIEW_UNAVAILABLE, MODEL_HEALTH_BLOCKED và lỗi đích được ghi trong PHASE-6-QC.
- G2 · CODE_COMPLETE. Sửa nhãn 240 Dự phòng và lý do của 12 ảnh, trạng thái kỹ thuật, lỗi RAW, model và đích xuất. Giữ A263 ở Duyệt vì tín hiệu trùng mặt thật. Không đổi detector, chính sách, mặc định hoặc luồng xuất. Không xóa hàm.
- G3 · TARGETED_CHECKS_PASS. 13/13 pytest không Qt, AST 9/9, replay Fit 25–30% đổi 0/576 quyết định, 172 ảnh đủ điều kiện xuất. Hai phiên giả mở lại đủ 5 JPG và 2 ARW, 7/7 hash nguồn giữ nguyên. Bằng chứng và giới hạn trong [Phase 6](PHASE-6-QC.md). NO_BUILD, GUI_PENDING_OWNER, hiệu quả phiên thật và hiệu năng NOT_TESTED. Không có chặn commit nhánh overnight. Giữ nguyên bản Drive.

## 2026-12-27 · Phase 7 QC theo yêu cầu Muse 11:29

- G0/G1 · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · [Kế hoạch](PLAN-V2.md) · [Báo cáo](PHASE-7-QC.md). HEAD và upstream 60da014c71ff12e3782e2449c578a4c08dbefde4, cây sạch trước khảo sát trên overnight/2026-12-27-quality-perf. Giữ nguyên resolver repo/models và quy trình DEV. Không build, đè EXE, upload, merge, sửa ảnh, Gu, trần Duyệt, luật bàn hay ngưỡng.
- EDIT hai tài liệu này. READ_ONLY log diagnostics, snapshot thử Setup, dữ liệu đối chiếu PO, app.refilter_saved_run → _commit_settings → _verified_reclassification → ReclassificationWorker.run → build_reclassification_contexts, CachedReclassifier.reclassify, keep_budget, keep_series.collect_faces, range_coverage.exchanges, notification_snapshot.result_snapshot. Chỉ mở thông báo DB thật nếu có ngoại lệ rõ ràng cho PLAN-V2. CONDITIONAL sửa sản phẩm sau bằng chứng nhân quả, bổ sung impact và test trước, replay 576 nếu sửa. Rủi ro gán nhầm mốc 5/15 phút, cộng thời gian lồng nhau, lẫn preview với lọc lại và Duyệt với Đạt.
- QA 120 giây/lệnh, đọc log theo run_id + trace, đối chiếu mã đúng commit, kiểm tập ID/lý do và dấu vết các vòng tối ưu, kiểm UTF-8, liên kết và diff. Thiếu thời lượng hoặc bằng chứng không suy diễn. Không chạy GUI, album, suite hoặc benchmark. Chủ nghiệm thu GUI và log thực.
- G2/G3 · [Phase 7](PHASE-7-QC.md). Đã đối chiếu RUN_COMMITTED cùng run_id [private-id], trace [private-id] và [private-id]. Budget 21,384 và 21,837 giây, chênh 0,454 giây, khác count/content. Log cuối thiếu tổng và các pha trước. Chưa xác minh xung đột 15:15 trong bàn giao với 5:15 ở yêu cầu mới, không mở DB thật. Chưa đủ căn cứ sửa mã.
- Python -B đọc JSONL, snapshot thử Setup 100cede và PO, khớp 576 nhóm, 68 lý do, 9 lượt bàn. A562/A564 qua điều kiện mờ rìa nhưng chỉ A572 nhận suất đổi. PH→PI→PJ dưới 1%, SHA 21 trường trùng, chỉ kết luận cho hướng thử spin. QC tổng còn mở. Lần đọc lịch sử gặp dòng lỗi ở trace 1.689 khác, đã tách đúng trace 576. Kiểm tài liệu sửa trùng tên biến trong lệnh cục bộ rồi đạt UTF-8, liên kết, ID và hash, exit 0. Không chạy lại suite, Fit, GUI hay album. CODE_UNCHANGED · NO_BUILD · GUI_PENDING_OWNER · PERFORMANCE_OBSERVED một phần.
- G0/G1 bổ sung sau 613de2e9f9a51fe87bd2e105122c87399a604add, cây sạch trùng upstream. Chủ cho ngoại lệ PLAN-V2 chỉ SELECT thông báo kết quả hai lượt lọc lại 576 lúc 20:42 ngày 26/12 và 02:22 ngày 27/12 +07 trong sessions-v3.db. Giới hạn otis_notifications theo run_id, thời điểm và refilter COMMITTED. SQLite mode=ro, immutable, query_only, không đọc bảng khác, không ghi DB, không xuất đường dẫn ảnh. Kiểm giờ UTC, tổng và ba nhóm với trace, đối chiếu thời gian và Gu. Chỉ cập nhật hai tài liệu, giữ NO_BUILD và phạm vi Phase 7.
- G2/G3 · Đính chính bàn giao 08:00 theo đúng hai thông báo đã được chủ cho phép đọc. TEST1 v6 Ít duyệt 130 s (2:10, count 250), TEST1 v9 Ít duyệt 315 s (5:15, content). Mốc 15:15 sai. Mỗi trace khớp một thông báo, đủ 576 ảnh, ba nhóm khớp, sai khác thời điểm ghi <1,1 s. SQLite total_changes=0, kích thước và mtime_ns không đổi, không tạo tệp phụ. Khoảng 184,5/185 giây chênh ngoài budget, chưa đủ bằng chứng quy cho một pha. [Phase 7](PHASE-7-QC.md) ghi chi tiết. CODE_UNCHANGED · NO_BUILD.

## 2026-12-27 · Phase 8 QC theo yêu cầu Muse 11:49

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · [Kế hoạch](PLAN-V2.md) · [Phase 8](PHASE-8-QC.md). G0/G1 HEAD da0f092609f2fbbaa81d6e46ffd3381fe83bde88 sạch, trùng upstream overnight/2026-12-27-quality-perf. EDIT hai tài liệu, cục bộ build/overnight-20261227/phase8-qc. Không mở DB chủ, không sao chép settings thật, không sửa ảnh, model, EXE, Drive, trần, luật bàn hoặc ngưỡng. Không build hoặc merge.
- Theo ngoại lệ offscreen giới hạn trong PLAN-V2 và yêu cầu đo lại của Muse, chạy tuần tự hai lần trên hai bản sao riêng của phiên thử Setup 100cede, mỗi lần qua tools.qa_v5.run_child 720 s, không fallback phân tích mới. READ_ONLY MainWindow.reopen_history_entry/refilter_saved_run → ReclassificationWorker.run → CachedReclassifier.reclassify → DuplicateService.apply_groups, delivery, budget → SessionCatalog.update_decisions → lưới và thông báo. Đo trong RAM, kiểm fingerprint, DB đích, thời gian theo tầng, diff 21 trường. Sai scope thì dừng. Phiên TEST1 thật không được tái dựng từ DB chủ.
- QA còn lại 120 s/lệnh, fixture giả lưu/mở lại Boost, Gu, hạn mức, hủy/tạm dừng/tiếp tục, manifest ứng viên, installer, quét AST phạm vi commit đêm nay, diff. Rủi ro nhầm thời gian lồng nhau, lẫn cache, ghi nhầm phiên, xác nhận sai EXE. CONDITIONAL sửa sản phẩm chỉ sau bằng chứng nhân quả, cập nhật impact, test và đối chiếu 0/576. GUI_PENDING_OWNER, kiểm log khi có lượt thực. Không chạy suite.
- G2/G3 · [Phase 8](PHASE-8-QC.md). Sau lỗi chữ ký hàm ở probe cục bộ trước lọc lại, hai lượt probe2.py trên bản sao thử độc lập hoàn tất, run_child exit 0, không còn PID. R1/R2 trước thông báo 143,635/139,112 s, riêng xác minh nguồn 80,474/77,033 s. Đối chiếu 21 trường 0/576 khác biệt mỗi lượt. 557/557 thumbnail nạp từ cache, không chạy SFace mới. Ba đối chứng thumbnail giả đạt. Không tái hiện TEST1 v9 315 s, chưa quy được chênh 184,5 s cho một pha, không sửa mã.
- Ba tiến trình cài đặt giả lưu và mở lại Boost/Gu/hạn mức đúng. Pytest offscreen và logic 9/9 gồm dừng, tiếp tục, hủy và khôi phục checkpoint. DEV 2/2, bản cài thử 14/14, hash Setup và EXE gốc khớp. Quét AST 31 tệp, không xóa hàm. Chỉ tài liệu, biên nhận cục bộ phase8-qc, GUI_PENDING_OWNER · NO_BUILD. Không truy vấn DB chủ.

## 2026-12-27 · Phase 9 QC theo yêu cầu Muse 12:09

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · [Kế hoạch](PLAN-V2.md) · [Phase 9](PHASE-9-QC.md). G0/G1 tại 6c0c1027aa6c00a60bb56ff957b5ae10918b86d2, sạch và trùng upstream overnight/2026-12-27-quality-perf. EDIT hai tài liệu, phép đo cách ly build/overnight-20261227/phase9-qc. DB thật và Drive ngoài phạm vi. Không build, sửa ảnh, model, EXE, ngưỡng, mặc định hoặc quota thật.
- READ_ONLY ProfileStore.save → snapshot, MainWindow.refilter_saved_run → ReclassificationWorker.run → build_reclassification_contexts → source_matches_saved → capture_source_fingerprints, _safe_stat, _hash_member, CachedReclassifier, budget, lưu và UI. Hai lượt đo Ít duyệt content trên bản sao phiên thử Setup, giữ đủ SHA, kiểm lý do và 21 trường. Khảo sát giới hạn 2 luồng bằng thử nghiệm trong RAM, A/B đảo thứ tự nếu khả thi. Không lưu hash để bỏ xác minh. CONDITIONAL sửa sản phẩm chỉ khi đủ nguyên nhân, impact, test, 0/576 diff và A/B khớp. Rủi ro stale, hủy, chồng thời gian và nhầm Gu với TEST1.
- QA theo ngoại lệ offscreen cách ly PLAN-V2, supervisor 720 s/lượt, không fallback sang phân tích mới. Đối chiếu biên nhận trước, bổ sung kiểm UI/nhãn/logo/lỗi giả 120 s/lệnh. Không lặp suite hoặc build. Chủ nghiệm thu GUI thật, xem trace thực khi có. Dừng phép đo nếu sai phạm vi.
- G2/G3 · [Phase 9](PHASE-9-QC.md). Tiếp tục từ a2/b1, b2 chưa có kết quả. Hoàn tất cặp đảo b3/a3, 4/4 lượt exit 0 không sót PID. Đến thông báo a2/b1 140,060/109,258 s, b3/a3 109,542/138,495 s. Kiểm nguồn trung bình 76,521 → 47,357 s. Mỗi lượt 576 SHA-256 và 22.482.157.568 byte. Cùng Gu QC9 Ít duyệt content v8, 364 Đạt, 48 Dự phòng, 13 Duyệt, 151 Bỏ. 0/576 đổi trên 21 trường. Chưa tái hiện 315 s hoặc giải thích chênh 184,546 s của TEST1.
- Kiểm nguồn giả 6/6. Nguyên mẫu hai luồng mất bộ đếm perf_run, truyền context khôi phục trên fixture 5 hash/35 byte, chưa A/B phiên bản đó. Chỉ đề xuất. Tách 254 ảnh đổi nhóm khi đổi cấu hình, A030 lọt Đạt ở Gu sao chép vì khác phạm vi raw_quality_version. Không sửa luật. Hai lượt UI offscreen 100/150% qua sau khi sửa giả định của công cụ về bảng màu ICO và màu lệnh bật. Đã đối chiếu checklist, chưa bão hòa toàn bộ. CODE_UNCHANGED · NO_BUILD · GUI_PENDING_OWNER. Không mở DB chủ, không thay Drive.

## 2026-12-27 · Phase 10 QC theo yêu cầu Muse 16:49

- PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · [PLAN-V2](PLAN-V2.md) · [Phase 10](PHASE-10-QC.md). G0 tại 95bae42c91eb9f01e3fea537b878c5beee68006b trùng upstream overnight/2026-12-27-quality-perf, cây sạch. Các giấy nhận hợp đồng, resolver models dùng chung, quy trình build, checkpoint và ngoại lệ runner cách ly của Phase 9 giữ nguyên. Chỉ Codex đối chiếu Git. Muse chưa kiểm qua Desktop Commander từ 08:29 (3c35458).
- G1 M1 EDIT src/otis_culling/media/motion_blur.py (has_severe_raw_motion, điều kiện cảnh dùng chung với severe_raw_motion_scope), tests/unit/test_v11_3_quality.py và hai tài liệu. READ_ONLY source, model, engine đo v2, otis_profiles.snapshot_settings, CachedReclassifier → decision_policy.evaluate → disposition/budget. Phiên thử [private-id] gen 1, QC9 refilter A030 mất MOTION_BLUR khi không mang cờ phiên qua ID Gu. Chỉ dùng bằng chứng RAW v2 đã xác nhận cho Gu sao chép Ít duyệt selector 4 khi không có cờ. Bảo toàn đo mới, cache, phiên cũ, Gu gốc, manual, luật tắt, ngưỡng, bàn và trần. Rủi ro dùng nhầm bằng chứng v1, mặt/người, đổi nhóm ngoài ý muốn. Đối chứng pytest tập trung motion/snapshot 120 s, replay cùng 576 kiểm 21 trường, dừng nếu quyết định khác ngoài cơ chế. M2 CONDITIONAL sau khi chốt M1.
- Dữ liệu riêng build/overnight-20261227/phase10-qc, runner tools.qa_v5.run_child offscreen 720 s/lượt theo PLAN-V2, không mở DB chủ, không thay ảnh, EXE hoặc Drive. Chủ nghiệm thu GUI và đối chiếu log thật. Commit/push riêng từng mốc.
- G2/G3 M1 · Ca giả trước sửa 1 lỗi/7 đúng A030, sau sửa 7/7. Lượt quality gián đoạn thiếu receipt, đã kiểm PID trước khi chạy quality2. Trace [private-id], 576/576 xác minh đủ SHA. Chỉ A030 Đạt → Bỏ (MOTION_BLUR), 383 ảnh đánh lại số loạt và tư thế, không đổi thành viên. 363/48/13/152. Chỉ dùng lại bằng chứng v2 khi đủ điều kiện. [Chi tiết M1](PHASE-10-QC.md). NO_BUILD · GUI_PENDING_OWNER.
- G0/G1 M2 · M1 đẩy 849534af44f3f93550020487da6d7cd472a4b234, đối chiếu ls-remote trùng, cây sạch. EDIT src/otis_culling/workflows/reclassification_evidence.py (build_reclassification_contexts, xác minh theo cặp), tests/integration/test_reclassification_evidence.py và hai tài liệu. READ_ONLY ReclassificationWorker.run, _verify_apply, CancelToken, capture_source_fingerprints, perf_run, MainWindow._run_evidence_validation và DB. Chỉ song song tối đa 2 trên dãy toàn RAW, không source_proof. Mỗi tác vụ có context riêng, giữ thứ tự, SHA, kiểm trước/sau, xử lý lỗi và hủy. Rủi ro mất bộ đếm, lẫn proof, hủy giữa khối, báo hoàn tất sai, thay nội dung cùng size/mtime. Test pytest tập trung qua supervisor 120 s với Qt offscreen giả. A/B rồi B/A trên cùng bản sao và probe M1, ngưỡng giữ ≥1%, 0/576 khác biệt 21 trường và đủ hash. Không đạt thì bỏ tích hợp. NO_BUILD · GUI_PENDING_OWNER.
- Bổ sung G1 M2 · red2/green2 chứng minh cơ chế dừng và báo failed khi PermissionError nhưng phản hồi chung “Phép đo đã lưu không còn khớp với ảnh nguồn hoặc mô hình” không cho biết cần kiểm quyền đọc. EDIT thêm src/otis_culling/desktop/reclassification_worker.py tại _check_current_evidence cho source_valid=False. Giữ cờ evidence_unavailable, đường từ chối và thông báo lỗi model cũ. Kiểm phân biệt đầu vào không xác minh được với lỗi mô hình. Lượt b1 bắt đầu lúc máy rảnh, có thêm nhiều tiến trình OTIS từ 21:15:47, loại khỏi cặp tốc độ trước khi có tổng thời gian. Không dừng tiến trình bên ngoài.
- G2/G3 M2 · red2 1 lỗi barrier → green2 9/9. redMessage 1 lỗi nội dung → greenMessage 12/12, có hủy giữa khối, từ chối lỗi đọc, tệp và companion đổi cùng size/mtime, proof và perf_run 5/35. b1 tải ngoài chỉ kiểm tính đúng. a10/b10/b11/a11 cách ly, a10 có tải nền nhẹ, cặp đảo hầu như không có. Kiểm nguồn trung bình 75,275 → 46,667 s (−38,00%), lọc đến thông báo 135,928 → 107,893 s (−20,62%). Cả hai cặp giảm trên 20%. Mỗi lượt 576 SHA-256 / 22.482.157.568 byte, 0/576 đổi trên 21 trường so M1. Giữ tích hợp. [Phase 10](PHASE-10-QC.md) ghi trace, hash, tải ngoài và giới hạn. Chưa tái hiện 315 s. NO_BUILD · GUI_PENDING_OWNER. Dừng chờ QC.
