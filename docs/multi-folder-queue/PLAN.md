# Lọc nhiều thư mục · 28/12/2026 · Phase 0

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · 01/02/03/06/07 · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · **NO_BUILD**
[Bản đồ tác động](01-SOURCE-IMPACT-MAP.md) · [QA duy nhất](QA-MANIFEST.md) · [Checkpoint và bằng chứng G0](PROGRESS.md)

## Tóm tắt cho chủ

- Chọn nhiều thư mục một lần, bấm Lọc một lần. Mỗi bộ dùng Gu đã chốt khi thêm, có kết quả, lịch sử và thông báo riêng. Cuối hàng đợi có tổng kết.
- Thẻ góc phải dưới cho xem tiến độ, rút bộ chờ, xác nhận hủy bộ chạy, thu gọn và tạm dừng toàn hàng.
- Vẫn duyệt bộ khác. Bộ đang chờ hoặc chạy chỉ xem. Việc nặng anh yêu cầu được ưu tiên sau khi worker nền nhả tài nguyên.
- Rủi ro lớn nhất là ghi nhầm phiên, bỏ sót khóa tay hoặc chạy lại bộ đã lưu sau sự cố. Mỗi lần ghi phải kiểm đúng bộ, đúng lượt, đúng nguồn.
- Không đổi thuật toán, model, ngưỡng, SHA-256 nguồn, UI ngoài phạm vi duyệt, bộ cài hay dữ liệu cũ. Phase 0 chỉ có tài liệu, chờ GO của Muse.
- Dự trù 9–14 giờ làm source và kiểm tra tập trung sau GO, có thể qua sáng. Chưa gồm gián đoạn quota, build hay nghiệm thu GUI và ảnh thật của anh.
- Đề xuất chia từng mốc có thể dừng an toàn. Chỉ bật trọn tính năng khi đủ bảo vệ, không coi bản đang làm dở là bản nghiệm thu.

## Câu hỏi cho chủ trước khi ngủ

1. Khi Lọc lại, Thử/Áp Gu hoặc Tạm dừng, anh có chấp nhận bộ nền nhường ở điểm an toàn rồi quét lại, có thể lùi tiến độ không? Mặc định nếu chưa trả lời là có. OTIS chỉ dùng lại dữ liệu đã xác minh, có thể tốn thêm thời gian để gom nhóm lại.
2. Mở lại app sau khi đóng hoặc mất điện, anh muốn hỏi trước hay tự tiếp tục? Mặc định nếu chưa trả lời là hỏi Tiếp tục hoặc Hủy, nên hàng đợi sẽ chờ anh. Nếu phát hiện nguồn đổi từ lúc bắt đầu bộ đó, đánh lỗi riêng và yêu cầu thêm lại.
3. Đêm nay anh có cần EXE để thử ngay sáng mai không? Mặc định nếu chưa trả lời là làm source và test theo từng giai đoạn sau GO, chưa build. Nếu cần EXE, Muse phải duyệt riêng cách dùng chung model và môi trường build vì worktree thiếu SFace và venv.

Không có câu hỏi chặn để QC kế hoạch. **GO của Muse vẫn bắt buộc** trước G2. Câu 1 và 2 là mặc định đề xuất cần Muse xác nhận trong GO. Câu 3 chỉ ảnh hưởng G4.

## Phạm vi và quyền

Mốc kiểm tra tại hai checkout cùng HEAD `46d01793ac2e039d3466e67e478a25e5b0481ea7`, sạch. Nhánh `feature/2026-12-28-multi-folder-queue` chưa có upstream. [Chi tiết môi trường, lệnh, quota, Muse](PROGRESS.md). D001 ngoại lệ theo chỉ định mới của chủ qua Muse chỉ dùng worktree dev T3 đã tạo, checkout chính chỉ đọc. 04 dùng tên master và đường dẫn chủ yêu cầu, giữ đủ bản đồ, manifest và một checkpoint. Không kế thừa quyền Qt/build từ kế hoạch trước. Một người làm lần lượt. Không thay config Cockpit, cài gói, sửa nguồn ảnh, tự chuyển ảnh, phát hành, ghi Drive, merge, push hoặc chi tiền. Chỉ commit tài liệu được phép trong Phase 0. Sau GO, commit từng mốc khi được duyệt. Push riêng phải đủ điều kiện tại checkpoint.

Chỉ workflow 3. Mỗi mục là **một** thư mục vật lý. Dùng cùng cách nhận diện Chỉ RAW hay JPG + RAW và recursive như lượt đơn, cho kiểm tra mode từng mục trước khi thêm. Giữ lựa chọn RAW tường minh. Khi không xác định được, hiện mode cần chọn, không đoán. Không tự ghép hai thư mục JPG và RAW thành một việc. Luồng Hai thư mục cũ giữ nguyên và phải qua điều phối khi dùng trực tiếp. Mặc định so với **Phân tích thường trên nguồn vừa chọn**, gồm khôi phục lựa chọn hợp lệ. Lọc lại cập nhật phiên đang mở và Phân tích mới bỏ lựa chọn cũ là hai lệnh riêng hiện có. Không đổi ngầm sang một trong hai.

## Phản biện A–G và thiết kế cần duyệt

### A · Đồng ý tái dùng từng phiên, bác bỏ gọi vòng lặp trên cửa sổ

`desktop/otis_actions.py:461` có nhánh cập nhật cùng run. `app.py:1606–1747` xóa model, đổi settings, active run, generation, nút và nối tín hiệu live. `_analysis_done:2002` đọc model đang xem và thay gallery. Tái dùng đường tính, tách phần phụ thuộc UI theo bản đồ. Controller nền giữ job, attempt, generation, trace, cancel token, progress và worker riêng. Không gán vào `_analysis_worker`, không đưa worker nền vào điều kiện idle toàn cục, có danh sách riêng khi đóng. Không đẩy photo/group/sample lớn qua Qt nền. Chỉ gộp cập nhật đếm, phase, lỗi và kết thúc, vẫn chuyển đúng tín hiệu cần cho pipeline.

Đóng băng bản sao sâu đã giải quyết đầy đủ roots, mode, Gu ID/tên/version/policy, workflow, studio, learn, recursive, performance và revision đo lúc thêm. Lưu payload có phiên bản, chữ ký và kiểm round-trip trước chấp nhận, không tra lại Gu sống khi chạy. Đóng băng **danh sách thư mục** khi thêm. Định danh root lúc nhận, tập ảnh và họ tệp theo lần quét đầy đủ đầu tiên khi bộ đến lượt. Ảnh thêm trước lượt thuộc bộ đó. Thay ổ, root hay mode không tương thích thì báo lỗi. Chưa quét đủ khi gián đoạn thì ghi rõ chưa có manifest hoàn chỉnh, so phần đã ghi, quét lại và yêu cầu xác nhận nếu không đủ căn cứ.

`AnalysisWorker._run_analysis` → `workflows/stream_analysis.analyze_stream` → `engine.analyze_asset/finalize_groups` → `DuplicateService.apply_groups`. Chỉ đưa records của một bộ vào từng lần gọi. Hậu xử lý chung theo đúng thứ tự hiện tại, khôi phục override theo nguồn đã chứng thực, revision, stage_review_plans, resolve_manual_choices, reconcile_delivery, record_run. Giữ thumbnail và chỉnh tay live riêng ở lượt đơn. Không chia sẻ scene, quota, hard-fit, bàn, grouping, quyết định hay PreviewBudget giữa bộ. Không tự chọn phiên mới khi xong.

### B · Đồng ý ưu tiên, không hứa giảm lane tức thì

`OrderedAnalysisPool` tạo semaphore decode và hash **mỗi pool**. Trên 14 lõi nếu không override, auto balanced tối đa 6 lane, max 8, I/O 4/6, số spike decode 2/4, còn giới hạn RAM và phản hồi CPU. Refilter RAW có thể đọc 4→8 riêng. Model được tạo trong từng lane theo thiết kế. `AnalysisWorker.run` hiệu chuẩn GPU khi auto, ghi production CPU, không có căn cứ hứa DirectML chạy lọc. Không tạo thêm pool hoặc bộ model do hai job cùng hoạt động, không đòi bỏ bản riêng từng lane hiện hữu. Khi khởi động lại có thể nạp lại model.

Một bộ cấp quyền theo app và catalog. Chỉ một việc nặng từ preflight model tới lúc kết thúc native, con, prefetch, proof và ghi. Hàng chờ ưu tiên thao tác trực tiếp theo thứ tự, sau đó job nền FIFO. Mọi đường vào phải đăng ký, kể cả retry, fallback, lọc tay bộ mới, Thử/Áp Gu, kiểm cặp, bàn, COPY/khôi phục và xác minh đích. Một thao tác nhiều bước giữ cùng quyền qua kiểm và commit, không tự chờ chính mình. `start_proof` chạy lúc xem bản Thử cũng phải được tính. Nhả khi proof khép hoặc hết hạn và không còn worker, lấy lại khi áp, kiểm revision và nguồn lại. Giữ nguyên API trả về và dialog cũ, trì hoãn khởi động worker bằng tín hiệu cấp quyền, cho hủy khi đợi, không chặn GUI hoặc thêm vòng lặp Qt.

Giữ/Bỏ đã có dữ liệu đi giao dịch ngắn trên bộ khác, không cắt nền mỗi click. Tải bản đã có, cuộn, hiển thị thumbnail nhẹ đi riêng. Dành ngân sách tối đa một decode xem trước có giới hạn, chỉ giữ yêu cầu mới nhất, gộp 150 ms, ngưng prefetch suy đoán khi thiếu RAM. Trừ dự phòng trước khi cấp nền. Decode đầy đủ/100%, xác minh hoặc hash ngoài ngân sách phải lấy quyền nặng. Không tăng trần hiện tại. COPY ưu tiên sau khi xác định đường đọc/ghi an toàn, không hủy COPY đang ghi để nhường việc khác. Điều phối cả công việc đã tồn tại trước khi bấm Lọc.

`should_cancel` có thể đợi trên nhiều luồng, `_dispatch_loop` cần thu kết quả, deadline lane 120 s, `_pop_lanes` chỉ rút lane rảnh. Pause token đơn thuần có thể giữ RAM, chặn thu kết quả. Mặc định đề xuất nhường bằng dừng hợp tác tại điểm kiểm cancel trong scan, nhận kết quả, xác minh từng họ, grouping khi hàm trả quyền. Ghi nguyên nhân riêng. Ngừng cấp thêm, chờ bất đồng bộ xác nhận đã thu hồi dispatcher/lane, analyzer, probe, prefetch và cache. `pool.close` có join timeout, một tín hiệu finished không chứng minh hết con. Nếu không chứng minh nhả xong thì chặn việc nặng kế, báo lỗi và giữ bằng chứng. Không giết tiến trình ngoài sở hữu. Không ngắt giữa lệnh native, giao dịch hoặc file đang ghi.

Sau khi hết việc trực tiếp và yên 2 giây, thử lại cùng job với attempt mới, quét lại và dùng checkpoint đã xác minh. Gộp yêu cầu lặp chưa chạy theo scope, không bỏ lệnh ghi. Sau hai lần nhường liên tiếp không tiến thêm thì hiện “Đang chờ thao tác chính kết thúc”, giữ vị trí, đợi yên 10 giây rồi tự tiếp. Không bảo đảm tiến độ khi người dùng liên tục làm việc nặng. Nếu tiếp tục từ cache lệch kết quả thì tắt tối ưu đó, chạy lại đúng đường thường. Nếu chủ đòi giữ nguyên tiến độ thì cần thiết kế drain/suspend riêng và dự toán lại trước G2 liên quan.

### C · Đồng ý khóa tập trung, WAL chưa đủ

- Giữ chỗ từ khi thêm đến terminal, gồm paused/yielded/interrupted. So cả hai root, phạm vi đọc/ghi, cha/con theo thành phần, case Windows, đường tuyệt đối cuối và identity volume/file, alias 8.3, UNC/ổ ánh xạ. Bác reparse/symlink/junction không an toàn. Không xác minh được alias thì chặn thao tác xung đột. Cảnh báo và bỏ qua trùng/lồng trong lô, với hàng hiện hữu và công việc đang dùng, kể cả khác Gu. Cho thêm mới sau terminal, tạo run mới.
- Một cổng áp dụng ở lệnh và trước ghi, không chỉ disable nút. Kiểm root được chọn riêng với root phiên đang xem. Khi mở bộ bị giữ chỉ đọc preview hoặc lịch sử đã lưu, không mở kết quả dở. Khóa Giữ/Bỏ, chọn đại diện, ghép, undo/redo, áp Gu, lọc lại, relink/forget, đích COPY nằm trong nguồn, recovery và đường tắt có thể sửa. Giữ chức năng độc lập ở bộ khác. Nếu dialog cũ mở từ trước thì kiểm lại trước commit.
- Một chủ hàng đợi cho mỗi catalog bằng khóa OS theo đường canonical, không cướp quyền theo timeout. Bản có hỗ trợ hàng đợi thứ hai không được ghi chồng. Bản OTIS cũ và ứng dụng ngoài không biết khóa này. Không dùng chung catalog đang mở bởi bản cũ trong QA, kiểm lại bằng chứng nguồn, root và ledger. Không hứa khóa tuyệt đối chương trình khác.
- Bảo toàn `AnalysisCheckpointStore` với khóa roots/settings/provider/model và measurement signature. Đổi key có thể xóa checkpoint cũ cùng root, nên cấm hai lượt chồng. Giữ namespace thường và fresh theo đúng lệnh, không dùng token fresh để giả lập cache thường. `resume_cached` thay đường pool. Chỉ bật nếu chứng minh tương đương, mặc định quét lại đường thường. Không công bố raw observation tạm chưa qua postflight. Không dùng quyết định cũ hoặc suy ra cache đầy đủ sau crash.
- So manifest hai chiều, companion, nguồn và chứng cứ hiện có ở điểm cuối. Không viết lại cơ chế SHA hay lịch hash. Thay đổi phát hiện được hoặc thiếu bằng chứng thì dừng bộ, không ghi. Không coi size/mtime là bằng chứng nội dung. Ghi nhận giới hạn thay đổi ngoài app sau lần kiểm cuối. Nếu cần mở rộng xác thực phải xin QC riêng. Không giữ transaction khi quét, hash, đợi UI hay native.

### D · Đồng ý lưu bền, phân biệt dứt khoát các kết thúc

Thêm bảng phụ có phiên bản ngay trong `sessions-v3.db`. Batch giữ thứ tự, pause và tổng kết. Job giữ ID, batch/thứ tự, root identity, snapshot, mốc manifest, trạng thái, attempt, lý do dừng, phase, counts, thời gian, lỗi rút gọn, run_id duy nhất nếu xong và cờ ẩn. Outbox khóa duy nhất theo job + loại hoặc batch + tổng kết. Không lưu thêm ảnh, vector hay kết quả song song. Không sửa bảng, row hay định dạng phiên cũ. Không dùng cascade xóa trạng thái đã xong khi người dùng quên run.

| Sự kiện | Quy tắc bền vững |
|---|---|
| Thêm, bấm Lọc | Lưu danh sách có thứ tự trước khi báo nhận. Chỉ dispatch sau Start. Một claim có điều kiện trên trạng thái, attempt và chủ hợp lệ. |
| X khi chờ | Rút khỏi đợt, nhả khóa, không tạo run hay lịch sử hủy. X khi đang nhường bộ đã chạy vẫn hỏi hủy. |
| X đang chạy | Hỏi tên bộ, ghi yêu cầu hủy nếu còn quyền trước ghi cuối, báo Đang hủy. Thu hồi xong mới ghi Đã hủy một lần, lịch sử metadata có tên, Gu, mốc, số đã xử lý và lý do. Không có snapshot, mở kết quả hay COPY. Sau đó chạy bộ sau nếu không pause. |
| Pause, nhường, đóng | Pause lưu cờ toàn hàng, không tự tiếp khi foreground kết thúc. Nhường tự tiếp, đóng lưu interrupted. Không biến ba trạng thái thành hủy. Cancel khi pause phải đánh thức worker. Không nhận thêm việc khi đóng. |
| Hoàn tất | Kết quả tạm tách khỏi UI. Chuẩn bị snapshot ngoài transaction. Một giao dịch ngắn kiểm job/attempt, cancel, root và phiên bản lựa chọn, ghi catalog + toàn bộ photo + DONE/run_id + outbox. Nếu hủy thắng thì không ghi run. Khi đã chiếm quyền ghi cuối, hiện Đang lưu, khóa hủy. Commit thắng thì X chỉ ẩn. Rollback nếu lỗi, tra lại job trước mọi retry khi mất ack. |
| Lỗi | Rỗng, mất ổ, quét thiếu do I/O, không ảnh nào đọc được thì lỗi riêng, không lưu run thành công, tiếp bộ sau. Ảnh lỗi riêng lẻ trong tập đủ manifest giữ chẩn đoán và quy tắc lượt đơn. Disk full/catalog lỗi chung thì dừng phát việc và báo, không giả lưu hay bỏ bộ. |
| Mở lại | Hỏi tiếp/hủy cho phần chưa xong. Terminal không chạy lại kể cả mất thông báo hoặc run đã bị quên. Running không có commit chuyển interrupted sau khi lấy khóa. Tôn trọng yêu cầu hủy đã lưu. Bất nhất run và job thì cách ly kiểm tra. Replay outbox chưa giao, insert thông báo và đánh dấu cùng transaction, không hồi sinh thông báo đã xóa. |

### E · Đồng ý hướng UI, các thay đổi cũ chờ QC riêng

1. Thêm “Lọc nhiều thư mục…” vào nhóm phân tích trong menu hiện hữu. Hộp chọn nhiều bằng cây thư mục, Ctrl/Shift, thêm từ vị trí khác, xem danh sách và mode, một nút Lọc. Không đổi nút Lọc lại hoặc luồng một thư mục.
2. Panel trong layout góc dưới phải, có phần trống dành riêng khi mở, giới hạn chiều cao, cuộn, thu gọn và trở về layout cũ khi trống. Tên, Gu, trạng thái, phase, đã xử lý/tổng, %, ETA chỉ khi đủ dữ kiện, chưa biết tổng thì không bịa. Chưa hiện 100% trước COMMIT. Giải thích khi quét lại. Tab, Enter, nhãn truy cập và tooltip X “Rút khỏi hàng đợi”, “Hủy lọc…” hoặc “Đóng thẻ”. Không giành focus. Toast hiện cũng ở dưới phải, cần tránh panel khi mở.
3. Thêm chỉ báo chỉ xem và lý do chờ quyền nặng. Lịch sử thêm hàng hủy chỉ đọc riêng, không lọt vào latest, số đếm, relink hay thao tác của run. Thẻ xong và thông báo mở theo run_id, kể cả khi trùng tên. Nếu bận giữ yêu cầu mở rõ ràng, không tự đổi phiên sau khi chủ đã chuyển ý. Báo lỗi riêng, tổng kết đếm xong/lỗi/hủy/rút kể cả thẻ ẩn, không có run tổng.
4. Chốt đóng/mở lại và hành vi ưu tiên ở B–D là thay đổi flow cũ cần Muse duyệt. Không sửa wording/layout khác. Chưa thấy bản mô phỏng trong checkout mới, dùng mô tả đã duyệt, không cam kết pixel.

### F · Đồng ý diff 0 và tách bằng chứng

[Manifest](QA-MANIFEST.md) chốt so từng ảnh lạnh/ấm, thao tác tay, lịch sử, COPY Đạt và số đo chờ. Không suy chất lượng từ tổng nhãn hoặc độ mượt từ thời gian worker. Chủ chạy GUI và album, AI chỉ đọc đúng log. Thiếu dữ liệu thì NOT_VERIFIED.

### G · Không chốt giao đủ trong một đêm

| Mốc bắt buộc, commit đề xuất sau GO | Thời gian | Phạm vi theo bản đồ và điều kiện ra |
|---|---:|---|
| P1 Chuẩn và tách lượt đơn | 1,5–2 h | M1–M2, Q1 trước/sau. Không đổi hành vi lượt đơn. |
| P2 Trạng thái, giao dịch, khóa | 2–3 h | M3–M4, Q2–Q3. Không có half-run, guard và phục hồi hoạt động trên DB tạm. |
| P3 Worker tuần tự độc lập | 1,5–2 h | M1–M5, Q4. Chạy nối tiếp, lỗi/hủy không tác động foreground, chưa bật UI. |
| P4 Ưu tiên, pause, đóng/mở | 2–3,5 h | M5–M7, Q5. Chỉ trao quyền sau teardown, thử crash tại các biên. |
| P5 Panel, lịch sử, thông báo | 1,5–2,5 h | M6–M8, Q6 và wiring tĩnh. Bật entry cuối khi đủ bảo vệ. |
| P6 Tự rà có giới hạn | 0,5–1 h | G3 theo manifest, checkpoint, ghi lỗ hổng và điều kiện G4/G5. |

Nếu hết giờ, chốt mốc xanh gần nhất, tắt entry chưa đủ bảo vệ, bàn tiếp đúng checkpoint. Không cắt priority, proof, recovery hay diff 0 khỏi tiêu chí hoàn tất. Hoãn điều tiết động từng lane, phục hồi đúng từng ảnh giữa phase, ghép nhiều cặp root, kéo thả/sắp xếp, ETA nâng cao, build và handoff. Nếu chỉ phát hiện lỗi ở một mốc, dừng mốc đó theo D014. Rollback bằng dừng nhận job, chờ đóng an toàn, giữ nguyên DB mới, dùng bản cũ hoặc revert commit đã duyệt theo thứ tự P5 → P1 trên dev. Không reset, xóa bảng, xóa cache, đụng EXE cũ hay cố hoàn tất job bằng bản cũ. G6 không yêu cầu.
