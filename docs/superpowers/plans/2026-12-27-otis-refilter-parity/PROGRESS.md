# Tiến độ Lọc lại

[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE
[Kế hoạch](00-README.md) · [Tác động](01-SOURCE-IMPACT-MAP.md) · [Manifest](QA-MANIFEST.md)

## G0–G1 · 27/12/2026

Đã đọc AGENTS.md, hợp đồng 00–04, 06–07, kế hoạch kế thừa Gu, bản đồ tác động, QA, checkpoint và số đo Phase 10. Đối chiếu đường chạy từ GalleryActions, hai worker, cache, chữ ký, lưu SQLite, log, build.cmd và resolver models. Một người thực hiện. Theo hợp đồng repo, ưu tiên kế hoạch bốn tệp, không tự commit, không dùng nhóm agent hay tạo worktree.

- Repo chuẩn `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. Nhánh `overnight/2026-12-27-quality-perf`, HEAD `8da04bf56659853e625759d42949e50ac8467070`, sạch trước khi soạn.
- `git ls-remote --heads origin` exit 0. Nhánh cùng tên và upstream ở `f3f1f1775ace510075e8160fe854e2f06d5ed7ae`, main ở `f27fc7f147dc7ff3ba190ba026ebeebc58516cdd`. `git rev-list --left-right --count f3f1f17...HEAD` trả 0 và 2.
- `git merge-base --is-ancestor` trả 0 trên nhánh overnight cho 4820250, f220b97, 51a1367, c133c19, d48c41e, 5ab1269 và 849534a. Các commit này trả 1 trên main. Bản kế thừa Gu 8da04bf trả 1 trên cả hai. `git log f3f1f17..HEAD` gồm 400d1a8 bộ cài và 8da04bf kế thừa Gu. Không push.
- [Phase 10](../../../overnight-2026-12-27/PHASE-10-QC.md) ghi trên bản sao QC9 trung bình 46,667 giây kiểm nguồn và 107,893 giây đến thông báo. Đây là phép so giữa hai cách xác minh RAW trên cùng lượt lọc lại. Chưa chứng minh tương đương phân tích mới hoặc tốc độ của kế hoạch này.
- Rủi ro đã nhận diện gồm thiếu bằng chứng SFace/preview, bỏ sót ảnh độc lập thêm mới, khác bước xử lý sau gom nhóm, dùng sai Gu hoặc mốc cũ sau thay đổi thủ công, mất chuẩn khi cập nhật cùng run ID. Giữ cơ chế kiểm theo cặp RAW. Không sửa ngưỡng hay dữ liệu cũ.

**Mốc lập kế hoạch** — Chỉ tạo 00-README.md, 01-SOURCE-IMPACT-MAP.md, QA-MANIFEST.md và PROGRESS.md trong thư mục này. Không có trở ngại lập kế hoạch. G2 chưa triển khai. G3 chỉ kiểm tài liệu, T1–T6 NOT_RUN. G4 NO_BUILD. G5 chờ bản chung, GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED. G6 không yêu cầu.

**Tiếp tục** — Khi triển khai, đọc lại G0 và kiểm Git. Bắt đầu T1, chốt chuẩn độc lập và so theo từng ảnh trước khi bật tối ưu. Cuối đợt dùng một chiến dịch 576 RAW theo manifest, ghi từng trace và kết quả tại đây. Không kế thừa phê duyệt commit, build hoặc chạy thật từ đợt cũ.

## Triển khai theo yêu cầu mới của chủ máy

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE. Đọc lại AGENTS, hợp đồng 00–04, 06–07 và bốn tệp kế hoạch. Đúng nhánh, HEAD và upstream như G0, chỉ bốn tài liệu chưa theo dõi. Chủ yêu cầu triển khai và build, commit cục bộ đúng phạm vi là điều kiện của packager. Không push. Dùng một checkpoint, một tự rà và T1–T6 theo repo thay các mặc định worktree, reviewer và full suite của executing-plans. Giữ nguyên dữ liệu, ngưỡng, model và SHA nguồn. GUI và 576 RAW chờ chủ chạy. Chưa có blocker G0.
Phạm vi EDIT theo bản đồ. Kích hoạt CONDITIONAL cho LeanPairEvidence và IdentityRun vì worker không phân biệt thiếu preview V10 hay vector SFace được yêu cầu với kết quả âm. CandidateVerifier chỉ kiểm tại nơi gọi nếu cần. Không sửa thuật toán chọn hoặc thêm cache trên đĩa.

## G2–G3 · Biên nhận triển khai 27/12

- CODE · 11 tệp sản phẩm, 2 kiểm thử và 4 tài liệu trong kế hoạch. Lọc lại xác minh SHA-256 theo cặp, quét khớp cả tập, kiểm lại nguồn và dấu model/DB. Áp dụng xác minh cả bản Thử lần đầu, tận dụng SourceProof khi hợp lệ. Chỉ gắn mốc sau giao dịch. Giữ kiểm tập con cho ghép tay.
- Nhánh full tính từ số đo, quantity khôi phục trước hạn mức và fit dùng trước Fit. Đổi Gu, chế độ, luật hoặc thiếu mốc thì quay về tính đầy đủ. Nếu cùng Gu mà nhánh nóng khác mốc thì tính đầy đủ một lần, vẫn lệch thì không ghi. Không chia sẻ quyết định giữa Gu. Không tăng trần RAM, đổi schema hay ghi model. Không sửa models/embeddings.py. Kiểm vector theo thứ tự CandidateVerifier ở nơi gọi. Thiếu dữ liệu V10 bắt buộc thì dừng và hướng dẫn Phân tích mới.
- Tự rà đường hậu xử lý. Giữ nguyên cơ chế chọn tay và ghép. Áp dụng kiểm liên kết V10 bằng reconcile_shoot_v10 và chặn liên kết bị treo. Không tự tạo lại kế hoạch ghép. So nhãn, lý do, thành viên nhóm, đại diện, override và bảo vệ. Chỉ tạo refilter-parity-<trace>.json sau khi lưu cho RAW_ONLY 576 hoặc OTIS_REFILTER_QA=1. Ghi REFILTER_STAGES và REFILTER_NOTIFIED để đối chiếu B1/B2.
- TARGETED_CHECKS · HEAD trước commit 8da04bf. Biên nhận tại build/refilter-parity/ gồm inputs.json, output.log và results.xml. Ban đầu red thiếu hàm, gates1 đạt 4, pipeline đạt 3. gate3 theo manifest đạt 23/23 trong 4,66 giây, exit 0. Sau đó mở rộng T2 và T4 với tệp .ARW giả, khoảng và phần trăm. range-raw đạt 3/3 trong 1,46 giây, exit 0. Ba ca này nằm trong 23 ca. Mã sản phẩm cùng hash giữa hai lần. T4 dùng 3 ảnh mẫu với hai chế độ nguồn, 11 cấu hình mỗi chế độ, giả lập DINO và làm sai mốc thử đường quay lại. T6 dùng SQLite tạm, kiểm rollback và mở lại. Chưa chạy giao diện hay suy luận trên RAW thật. AST 13/13, git diff --check exit 0.
- BUILD · G4 dùng .\build.cmd --check rồi .\build.cmd với giới hạn 900 giây, bằng chứng quyết định tại dist/dev-candidate-<commit>-*/build-report.json và build/refilter-parity/gate3/dev-build.log. Giữ nguyên bản cũ. Không push, không merge, không bàn giao.
- G5 · GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED. Chờ chủ chạy A → B1 → B2 → C theo manifest trên phiên thử riêng. Không kết luận 0/576 hay tăng tốc từ fixture. Rủi ro còn lại là độ đầy đủ của bằng chứng khuôn mặt, nhóm và preview V10, khả năng trúng cache thực tế và khác biệt các lựa chọn thủ công sau khi lưu.
