# OTIS overnight 27/12/2026 — Kế hoạch v2 đã chốt với Muse

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · [Brief](BRIEF.md) · [G0 và đề xuất](CODEX-PROPOSAL.md) · [Checkpoint duy nhất](EVIDENCE-LOG.md)

`PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD` trong Phase 1. Muse điều phối và QC, Codex thực hiện trên một checkout. Cấu hình gpt-6.3-astra / high / full-access. Mốc trước kế hoạch là d826ec6, cây sạch, HEAD trùng upstream trên overnight/2026-12-27-quality-perf của private project-owner/OTIS. Ghi riêng HEAD thực chạy sau commit này.

## G0 và phạm vi ngoại lệ

Chủ ủy quyền qua brief ngày 27/12, Muse chốt sáu điểm cùng các sửa QC. Ngoại lệ D004/D005/D011 **chỉ trong đêm nay, với runner Qt offscreen cách ly** cho baseline 576 RAW, A/B, lượt cuối và QA có kịch bản giới hạn trong brief. Không điều khiển desktop thật, không chạy toàn bộ suite hay tự mở rộng sang 1.689 JPG. Chủ nghiệm thu GUI cuối. Giữ nguyên hợp đồng chung. Xem ảnh nguồn và crop cục bộ chỉ để audit, không đẩy ảnh, đường dẫn riêng tư, DB hay vector lên Git.

Trước A1 nhận diện OTIS cũ qua PID, giờ tạo, đường dẫn EXE và tiến trình con. Đo CPU, RSS, I/O, RAM trống và dung lượng. Nếu nhàn rỗi, giữ nguyên phiên, ghi điều kiện và chạy tuần tự. Nếu tranh chấp đáng kể, đợi máy ổn định và làm việc độc lập. Không tắt phiên chủ. Ghi cùng chỉ số cho A/B, không ghép hai lượt khác điều kiện. Không mở DB thật. Kiểm thư mục mới, không junction, tách AppData, TEMP, settings, catalog, checkpoint, cache và timing. Không reset DB.

## G1 — Tác động và giới hạn sửa

| Phạm vi và đường gọi | Quyền trong Phase 1 | Rủi ro, đối chứng và cách dừng |
|---|---|---|
| launch.py → desktop/offscreen_automation.main → prepare_run, isolate, run_scenario → MainWindow.start_analysis | READ_ONLY | Xác minh data_dir, model dir, token mới, force_cold, không resume, không ghi vào nguồn. Sai phạm vi thì ngừng lượt đó. |
| tools/qa_v5.run_child, diagnostics/timing.mark_committed, storage/workflow_catalog.catalog_for_workflow | READ_ONLY | Chỉ gọi supervisor, không gọi chiến dịch cũ. Kiểm exit, PID, trace/generation, catalog riêng, đủ 576 snapshot. |
| otis_profiles.ProfileStore.snapshot → culling/decision_policy.evaluate, models/scene_subjects.mark_posed_closed, models/face_observations.scene_eye_status | READ_ONLY | Phân biệt lỗi đo, chọn sai chủ thể và luật. Không đổi gu, threshold, model hay cache. Kiểm ca cười/nhắm chủ động và chớp thật. |
| culling/keep_budget.finish_fit → _hard_range, core.policy_disposition → _policy_disposition_budgeted | READ_ONLY | Bảo vệ manual, merge, stale, technical, gia đình RAW+JPG, đại diện, lịch sử, gallery và transfer. Replay trong bộ nhớ, kiểm từng ảnh trước khi suy luận. |
| docs/overnight-2026-12-27/PLAN-V2.md, EVIDENCE-LOG.md, PHASE-1.md và phụ lục kiểm toán đã lọc cùng thư mục | EDIT | Chỉ tài liệu, mã ảnh và kết quả đã lọc. Duy nhất EVIDENCE-LOG giữ tiến độ. |
| build/overnight-20261227/ và build/v11.1-runs/overnight-576-a1/ | EDIT cục bộ | Script đo/audit, biên nhận, log, ảnh đối chứng và dữ liệu thử. Không ghi đè lượt cũ. Giữ nguyên thất bại. |
| Mọi thay đổi sản phẩm sau audit | CONDITIONAL | Muse QC tại checkpoint. Bổ sung hàm, caller, phiên bản, fallback, cache, tệp được sửa, ca âm và selector trước mỗi nhóm thay đổi. Không xóa model dùng chung. |

## Phase 1 — Manifest QA và bằng chứng

1. Dùng .venv-build Python 3.12.10 với PYTHONPATH trỏ src, chạy `python -B launch.py --automation build/overnight-20261227/a1.json` qua run_child. Kịch bản đã validate ở G0, 1.800 giây, supervisor 1.920 giây cho phép đóng sạch. Ghi trạng thái, exit, stderr, thời điểm, PID và hậu duệ. Chỉ quản lý cây do mình tạo. D014 áp dụng chung cho từng vấn đề, tối đa hai giả thuyết sửa sau tái hiện, hai timeout thì dừng vấn đề.
2. RAW_ONLY, 576 ARW, otis/less_review, workflow 3, selector 4, range 25–30%, Boost bật, fresh. Ghi fingerprint danh sách, phiên bản model và provider thực tế, gu và hash, cache, worker/lane, CPU/RAM, thời gian bấm đến DONE_SHOWN và từng pha. Đối chiếu ANALYSIS_END, RUN_COMMITTED, trace ID, generation, run ID, 576 ảnh thành công, snapshot, report và đóng sạch. Thiếu gì ghi thiếu, không suy đoán hoặc gán 0.
3. Đối chiếu tổng catalog và bốn nhóm không trùng Đạt / Dự phòng / Duyệt / Bỏ thật. Dự phòng tách RANGE, trùng, tư thế, khác. Bỏ thật phân theo nguyên nhân. Tách trước/sau quota nếu có bằng chứng. Kiểm Ít duyệt trước model mới. Replay chỉ được diễn giải sau khi tái tạo đúng baseline từng ảnh, nêu rõ tầng replay. Chỉ thử model khi xác nhận thiếu ở tầng đo lường.
4. Khóa mẫu và mã ảnh trước tinh chỉnh. Quét toàn bộ Đạt, soi cặp nghi trùng và lỗi, mọi ca loại vì mắt, BLUR, MOTION_BLUR, series mất Đạt, lượt bàn, tối thiểu 12 mẫu mỗi lý do khác hoặc hết nhóm nhỏ. Xem ảnh và crop cạnh khung lân cận, đối chiếu chớp thật/rung thật/trùng thật. Ghi lý do, nhãn mong muốn, mức chắc chắn, mất người hoặc khoảnh khắc và phần chưa kiểm. Không suy diễn danh tính hay ý định từ một ảnh.
5. Giữ manual/merge và an toàn dữ liệu, không cứu lỗi nặng để đủ sàn. Khi bật range, mục tiêu cứng 144–172/576. Coverage bàn ≥90% đo theo lượt bàn xác minh độc lập, kể cả lượt thuật toán bỏ sót. Ưu tiên đại diện tốt cho người, phông và khoảnh khắc chưa có, cắt dư thừa trước. Bất định chuyển Duyệt/Dự phòng. Ghi xung đột và fit_short/fit_over nếu bất khả thi. Duyệt từ 29 ảnh (>5%) là cảnh báo QC, tuyệt đối không ép sang Bỏ.
6. Ghi PHASE-1.md và checkpoint, kiểm link, UTF-8, diff, commit và push đúng nhánh. Muse phản biện hồ sơ trước thay đổi sản phẩm.

## G2–G6 và lịch +07

- Dự kiến baseline đến 03:05, audit đến 03:50, chất lượng đến 05:05, hiệu năng đến 06:15. Lấy tín hiệu đo mới để chọn việc. Sau mỗi thay đổi chạy AST, diff, node non-Qt cần thiết 30–120 giây. Không kiểm lại việc không đổi. Tách commit thay đổi chất lượng, tốc độ và bật/tắt model. Model mới phải có nguồn chính thức, giấy phép, kích thước, SHA, provider, tương thích cache, đường lùi và A/B.
- A/B ghép đúng nguồn, cấu hình và môi trường. Tối ưu tốc độ đòi 0 diff từng ảnh, cả lý do, nhóm, đại diện, Dự phòng, manual. Chất lượng phải giải thích từng ảnh lật, kể cả ảnh bị đẩy khỏi Đạt vì quota. Chênh nhỏ hơn nhiễu hoặc cặp trái dấu thì chưa kết luận. Không cộng thời gian các worker song song thành wall time.
- Hai vòng liên tiếp có |Δ thời gian| <1%, 0 ảnh đổi và 0 lỗi mới chỉ kết thúc hướng tối ưu đó. Còn lỗi thì chuyển sang xử lý. Muse dẫn QC ngay khi chất lượng/hiệu năng bão hòa, không đợi 06:15. Kiểm UI, tiếng Việt, logo/icon, persistence, hủy/tiếp tục, lỗi, nội dung installer/candidate và clean code. Không sửa lan man.
- 06:50–07:30 đóng băng, lượt cuối, so từng ảnh, push. Chỉ chuyển G4 sang DEV_CANDIDATE khi qua cổng và ghi checkpoint, dùng dist mới, shared models, xác minh EXE, hash và provenance. Không thay EXE gốc, không handoff. 07:30–08:00 tổng hợp riêng CODE, TARGETED_CHECKS, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE.
- Khi gián đoạn quota, Muse kiểm tra chuyển tài khoản, Git, log và PID trước khi tiếp tục. Không phát lại lượt đang chạy hoặc đã xong. Không chi tiền, xóa dữ liệu, merge hay phát hành công khai.
