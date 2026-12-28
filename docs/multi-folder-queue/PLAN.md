# Lọc nhiều thư mục và Xác thực ảnh · Đã tích hợp

> Cập nhật ngày 28/12/2026 sau khi đổi lịch sử Git. QC P9 G5 đã được chấp nhận tại mốc 1894299. Sau đó có 80afc4b, 455c66e, d4bc6e9 và 55a8469. Hai thay đổi giao diện cuối bỏ tiêu đề ở thanh gọn và sửa bảng tiến trình. Chưa nghiệm thu GUI của giao diện này. Không tự chạy lại. Xem [trạng thái mới](../../CURRENT_STATE.md).
>
> Phần dưới giữ nguyên ghi chép theo thời điểm. Các nhãn WAIT, NO_BUILD, mã commit cũ và quyền theo từng giai đoạn không điều khiển lần làm việc mới.

---

# Lọc nhiều thư mục và Xác thực ảnh · 28/12/2026 · 0C · WAIT_MUSE_QC

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · 01/02/03/06/07 · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · **NO_BUILD**
[Kiểm kê 70 mục](00-OUTPUT-INVENTORY.md) · [Phụ lục 0C](02-VERIFICATION-GU-CACHE.md) · [Bản đồ tác động](01-SOURCE-IMPACT-MAP.md) · [QA duy nhất](QA-MANIFEST.md) · [Checkpoint và bằng chứng G0](PROGRESS.md)

## Tóm tắt cho chủ

- Chọn nhiều thư mục một lần, bấm Lọc một lần. Mỗi bộ dùng Gu đã chốt khi thêm, có kết quả, lịch sử và thông báo riêng. Cuối hàng đợi có tổng kết.
- Thẻ góc phải dưới cho xem tiến độ, rút bộ chờ, xác nhận hủy bộ chạy, thu gọn và xem lý do chờ khi nhường việc nặng.
- Vẫn duyệt bộ khác. Bộ đang chờ hoặc chạy chỉ xem. Việc nặng anh yêu cầu được ưu tiên sau khi worker nền nhả tài nguyên.
- Rủi ro lớn nhất là ghi nhầm phiên, bỏ sót khóa tay hoặc chạy lại bộ đã lưu sau sự cố. Mỗi lần ghi phải kiểm đúng bộ, đúng lượt, đúng nguồn.
- Xác thực ảnh dưới Boost mặc định bật như cũ. Tắt giảm đọc đĩa nhưng có thể bỏ sót thay đổi cùng thông tin tệp. Khi đổi Gu chỉ tính lại phần bị ảnh hưởng. Giữ thuật toán, model, ngưỡng, dữ liệu và UI ngoài phạm vi duyệt.
- Ước tính ban đầu 9–14 giờ riêng hàng đợi sau GO, dự trù thêm 5–9 giờ cho xác thực và cache Gu, cần ước lượng lại P2–P5 sau khi QC các đường ghi bổ sung. Chưa gồm gián đoạn quota, build hay nghiệm thu GUI và ảnh thật của anh.
- Đề xuất chia từng mốc có thể dừng an toàn. Chỉ bật trọn tính năng khi đủ bảo vệ, không coi bản đang làm dở là bản nghiệm thu.

## Quyết định sau QC vòng 2 và Phase 0B

Muse đã duyệt Phase 0B tại ddf8847 và cấp GO riêng P1, commit và push nhánh dev private rồi dừng. Giữ quyết định nhường an toàn rồi quét lại, cho phép lùi tiến độ có giải thích, mở lại hỏi Tiếp tục/Hủy, nguồn đổi báo lỗi và thêm lại, NO_BUILD. Bỏ Pause toàn hàng theo điều chỉnh rõ của Muse, giữ nút tạm dừng lượt đơn. Menu và hướng panel đã được chấp nhận về phạm vi. Metadata hủy và tổng kết không được tạo run. Chủ nghiệm thu toàn bộ GUI.

**Ba quyết định đã duyệt** · Muse xác nhận cả ba đề xuất dưới đây.

1. Trước P1, chuẩn so có phải nút Phân tích trên nguồn mới, workflow 3, một root mỗi J không? Đề xuất có, giữ khóa tay hợp lệ. Phân tích mới, Lọc lại, Thử/Áp/Lưu và cặp hai root chỉ là đường đối chứng trực tiếp. Không tự thay đổi mode của luồng cũ.
2. Trước P2/P3, có chấp nhận lỗi riêng nếu manifest thiếu do I/O cuối hoặc toàn bộ ảnh không đọc được, dù đường đơn có thể đi tới lưu khi nonempty? Đề xuất có theo yêu cầu lỗi, giữ ảnh lỗi lẻ tẻ và bộ hợp lệ có 0 Đạt. Không xác định được nguồn hoặc trạng thái ghi thì chặn thay vì đoán.
3. Trước P2/P5, khi quên hoặc hết hạn có chấp nhận chỉ giữ dấu terminal tối thiểu và bỏ dữ liệu chi tiết hàng đợi không? Đề xuất có. Metadata hủy chỉ đọc nên theo cùng thời hạn 30 ngày, không tự mở rộng quyền xóa. Thông báo đã giao vẫn theo thao tác xóa riêng của chủ.

UNKNOWN về chạy thật, log và bản cũ ghi cuối [kiểm kê](00-OUTPUT-INVENTORY.md). Chỉ GO từng mốc. P1 đã qua QC trên fixture tổng hợp. Hiện dừng ở 0C.

## Hai việc đã chốt · QC 0C trước mọi triển khai tiếp

P1 đã qua QC tại 35a3e0d. GO hiện tại chỉ cho kiểm kê, sửa tài liệu và push private trên nhánh dev. [Phụ lục 0C](02-VERIFICATION-GU-CACHE.md) bổ sung cho D02–D12, F01–F06, A10 và C01–C07 của 0B. Hai điểm cần chốt trước V là đổi loại bằng chứng/thiếu ID và phạm vi so trực tiếp/checksum nội bộ. Không có GO sản phẩm trong lượt này.

Sau QC và GO từng mốc, đề xuất **V → G → P2 → P3 → P4 → P5 → P6 → P7**. Chốt kiểu chứng cứ, tương thích ON và namespace trước khi P2 lưu snapshot bền. Tách G để đo đúng tác động của đổi Gu trên cùng dữ liệu sau V, trước khi chia sẻ scheduler. Không sửa song song worker, cache và đời sống phiên. Kết quả Q1 của P1 là chuẩn tổng hợp, không thay gate thật. V và G kiểm logic có giới hạn, chỉ mở công tắc khi toàn bộ đường OFF đã có bảo vệ. P2–P5 kiểm lại giao điểm, gộp lượt thật ở G5 theo [QA](QA-MANIFEST.md).

Sau khi **mọi gate dev của cả hai việc đạt**, chủ đã chỉ định merge riêng vào v9/update, push private rồi kiểm sau merge. Trước bước đó xác nhận lại HEAD hai nhánh và checkout đích an toàn, cây sạch, không đụng thay đổi của chủ. Không tự mở worktree mới. Chốt môi trường G4 hợp lệ trước build, worktree thiếu venv/SFace, không sao chép model hoặc lách kiểm tra. Muse kiểm GUI cách ly, ảnh chụp và log theo ủy quyền ở mốc sau, chủ nghiệm thu GUI, Codex không tự chạy Qt. Fail sau merge thì sửa có giới hạn và kiểm lại hoặc revert merge bằng commit thường rồi push và xác minh phục hồi. Không merge main, force push, công khai hoặc đè EXE gốc. Báo ngay khi hoàn tất.

## Phạm vi và quyền

G0B bắt đầu tại `14321948b2e60ded067e505e43c0f8aa583b268e` khớp private origin trên `feature/2026-12-28-multi-folder-queue`, chưa đặt upstream. Checkout chính vẫn `46d01793ac2e039d3466e67e478a25e5b0481ea7`. Cả hai sạch trước sửa tài liệu. [Chi tiết môi trường, lệnh, quota, Muse](PROGRESS.md). D001 ngoại lệ theo chỉ định mới của chủ qua Muse chỉ dùng worktree dev T3 đã tạo, checkout chính chỉ đọc. 04 dùng tên master và đường dẫn chủ yêu cầu, giữ đủ bản đồ, manifest và một checkpoint. Không kế thừa quyền Qt/build từ kế hoạch trước. Một người làm lần lượt. Không thay config Cockpit, cài gói, sửa nguồn ảnh, tự chuyển ảnh, phát hành, ghi Drive, merge hoặc chi tiền. Phase 0B được commit và push riêng năm tài liệu trong thư mục này lên đúng nhánh dev private. Các mốc sau cần GO riêng.

Chỉ workflow 3. Mỗi mục là **một** thư mục vật lý. Giữ mode và recursive như lượt đơn. Đính chính Phase 0 theo E02, chưa thấy caller tự đổi mode trong src. Đề xuất chỉ dùng detect_source_kind làm gợi ý trên màn hình mới, cho kiểm tra mode từng mục trước khi thêm. Giữ lựa chọn RAW tường minh. Khi không xác định được, hiện mode cần chọn, không đoán. Không tự ghép hai thư mục JPG và RAW thành một việc. Luồng Hai thư mục cũ giữ nguyên và phải qua điều phối khi dùng trực tiếp. Mặc định so với **Phân tích thường trên nguồn vừa chọn**, gồm khôi phục lựa chọn hợp lệ. Lọc lại cập nhật phiên đang mở và Phân tích mới bỏ lựa chọn cũ là hai lệnh riêng hiện có. Không đổi ngầm sang một trong hai.

## Phản biện A–G và thiết kế cần duyệt

### A · Đồng ý tái dùng từng phiên, bác bỏ gọi vòng lặp trên cửa sổ

`desktop/otis_shell.py:376` nối nút Phân tích trực tiếp tới start_analysis. `desktop/otis_actions.py:206,461` nối Lọc lại tới nhánh có thể cập nhật cùng run. Không dùng hai điểm vào thay thế nhau. `app.py:1606–1747` xóa model, đổi settings, active run, generation, nút và nối tín hiệu live. `_analysis_done:2002` đọc model đang xem và thay gallery. Tái dùng đường tính, tách phần phụ thuộc UI theo bản đồ. Controller nền giữ job, attempt, generation, trace, cancel token, progress và worker riêng. Không gán vào `_analysis_worker`, không đưa worker nền vào điều kiện idle toàn cục, có danh sách riêng khi đóng. Không đẩy photo/group/sample lớn qua Qt nền. Chỉ gộp cập nhật đếm, phase, lỗi và kết thúc, vẫn chuyển đúng tín hiệu cần cho pipeline.

Đóng băng bản sao sâu đã giải quyết đầy đủ roots, mode, Gu ID/tên/version/policy, workflow, studio, learn, recursive, performance và revision đo lúc thêm. Lưu payload có phiên bản, chữ ký và kiểm round-trip trước chấp nhận, không tra lại Gu sống khi chạy. Dùng danh sách trường D02–D05 trong kiểm kê, gồm các giá trị ngoài Gu như Boost, Xác thực ảnh, phiên bản bằng chứng và định danh app/model. Đóng băng **danh sách thư mục** khi thêm. Định danh root lúc nhận, tập ảnh và họ tệp theo lần quét đầy đủ đầu tiên khi bộ đến lượt. Ảnh thêm trước lượt thuộc bộ đó. Thay ổ, root hay mode không tương thích thì báo lỗi. Chưa quét đủ khi gián đoạn thì ghi rõ chưa có manifest hoàn chỉnh, so phần đã ghi, quét lại và yêu cầu xác nhận nếu không đủ căn cứ.

`AnalysisWorker._run_analysis` → `workflows/stream_analysis.analyze_stream` → `engine.analyze_asset/finalize_groups` → `DuplicateService.apply_groups`. Chỉ đưa records của một bộ vào từng lần gọi. Hậu xử lý chung theo đúng thứ tự hiện tại, khôi phục override theo nguồn đã chứng thực, revision, stage_review_plans, resolve_manual_choices, reconcile_delivery, record_run. Giữ thumbnail và chỉnh tay live riêng ở lượt đơn. Không chia sẻ scene, quota, hard-fit, bàn, grouping, quyết định hay PreviewBudget giữa bộ. Không tự chọn phiên mới khi xong.

### B · Đồng ý ưu tiên, không hứa giảm lane tức thì

`OrderedAnalysisPool` tạo semaphore decode và hash **mỗi pool**. Trên 14 lõi nếu không override, auto balanced tối đa 6 lane, max 8, I/O 4/6, số spike decode 2/4, còn giới hạn RAM và phản hồi CPU. Refilter RAW có thể đọc 4→8 riêng. Model được tạo trong từng lane theo thiết kế. `AnalysisWorker.run` hiệu chuẩn GPU khi auto, ghi production CPU, không có căn cứ hứa DirectML chạy lọc. Không tạo thêm pool hoặc bộ model do hai job cùng hoạt động, không đòi bỏ bản riêng từng lane hiện hữu. Khi khởi động lại có thể nạp lại model.

Một bộ cấp quyền theo app và catalog. Chỉ một việc nặng từ preflight model tới lúc kết thúc native, con, prefetch, proof và ghi. Hàng chờ ưu tiên thao tác trực tiếp theo thứ tự, sau đó job nền FIFO. Mọi đường vào phải đăng ký, kể cả retry, fallback, lọc tay bộ mới, Thử/Áp Gu, kiểm cặp, bàn, COPY/khôi phục và xác minh đích. Một thao tác nhiều bước giữ cùng quyền qua kiểm và commit, không tự chờ chính mình. `start_proof` chạy lúc xem bản Thử cũng phải được tính. Nhả khi proof khép hoặc hết hạn và không còn worker, lấy lại khi áp, kiểm revision và nguồn lại. Giữ nguyên API trả về và dialog cũ, trì hoãn khởi động worker bằng tín hiệu cấp quyền, cho hủy khi đợi, không chặn GUI hoặc thêm vòng lặp Qt.

Giữ/Bỏ đã có dữ liệu đi giao dịch ngắn trên bộ khác, không cắt nền mỗi click. Tải bản đã có, cuộn, hiển thị thumbnail nhẹ đi riêng. Dành ngân sách tối đa một decode xem trước có giới hạn, chỉ giữ yêu cầu mới nhất, gộp 150 ms, ngưng prefetch suy đoán khi thiếu RAM. Trừ dự phòng trước khi cấp nền. Decode đầy đủ/100%, xác minh hoặc hash ngoài ngân sách phải lấy quyền nặng. Không tăng trần hiện tại. COPY ưu tiên sau khi xác định đường đọc/ghi an toàn, không hủy COPY đang ghi để nhường việc khác. Điều phối cả công việc đã tồn tại trước khi bấm Lọc.

`should_cancel` có thể đợi trên nhiều luồng, `_dispatch_loop` cần thu kết quả, deadline lane 120 s, `_pop_lanes` chỉ rút lane rảnh. Pause token đơn thuần có thể giữ RAM, chặn thu kết quả. Mặc định đề xuất nhường bằng dừng hợp tác tại điểm kiểm cancel trong scan, nhận kết quả, xác minh từng họ, grouping khi hàm trả quyền. Ghi nguyên nhân riêng. Ngừng cấp thêm, chờ bất đồng bộ xác nhận đã thu hồi dispatcher/lane, analyzer, probe, prefetch và cache. `pool.close` có join timeout, một tín hiệu finished không chứng minh hết con. Nếu không chứng minh nhả xong thì chặn việc nặng kế, báo lỗi và giữ bằng chứng. Không giết tiến trình ngoài sở hữu. Không ngắt giữa lệnh native, giao dịch hoặc file đang ghi.

Sau khi hết việc trực tiếp và yên 2 giây, thử lại cùng job với attempt mới, quét lại và dùng checkpoint đã xác minh. Gộp yêu cầu lặp chưa chạy theo scope, không bỏ lệnh ghi. Sau hai lần nhường liên tiếp không tiến thêm thì hiện “Đang chờ thao tác chính kết thúc”, giữ vị trí, đợi yên 10 giây rồi tự tiếp. Không bảo đảm tiến độ khi người dùng liên tục làm việc nặng. Nếu tiếp tục từ cache lệch kết quả thì tắt tối ưu đó, chạy lại đúng đường thường. Nếu chủ đòi giữ nguyên tiến độ thì cần thiết kế drain/suspend riêng và dự toán lại trước G2 liên quan.

### C · Đồng ý khóa tập trung, WAL chưa đủ

- Giữ chỗ từ khi thêm đến terminal, gồm yielded/interrupted/cancel_requested. So cả hai root, phạm vi đọc/ghi, cha/con theo thành phần, case Windows, đường tuyệt đối cuối và identity volume/file, alias 8.3, UNC/ổ ánh xạ. Bác reparse/symlink/junction không an toàn. Không xác minh được alias thì chặn thao tác xung đột. Cảnh báo và bỏ qua trùng/lồng trong lô, với hàng hiện hữu và công việc đang dùng, kể cả khác Gu. Cho thêm mới sau terminal, tạo run mới.
- Một cổng áp dụng ở lệnh và trước ghi, không chỉ disable nút. Kiểm root được chọn riêng với root phiên đang xem. Khi mở bộ bị giữ chỉ đọc preview hoặc lịch sử đã lưu, không mở kết quả dở. Khóa Giữ/Bỏ, chọn đại diện, ghép, undo/redo, áp Gu, lọc lại, relink/forget, đích COPY nằm trong nguồn, recovery và đường tắt có thể sửa. Giữ chức năng độc lập ở bộ khác. Nếu dialog cũ mở từ trước thì kiểm lại trước commit.
- Một chủ hàng đợi cho mỗi catalog bằng khóa OS theo đường canonical, không cướp quyền theo timeout. Bản có hỗ trợ hàng đợi thứ hai không được ghi chồng. Bản OTIS cũ và ứng dụng ngoài không biết khóa này. Không dùng chung catalog đang mở bởi bản cũ trong QA, kiểm lại bằng chứng nguồn, root và ledger. Không hứa khóa tuyệt đối chương trình khác.
- Bảo toàn `AnalysisCheckpointStore` với khóa roots/settings/provider/model và measurement signature. Đổi key có thể xóa checkpoint cũ cùng root, nên cấm hai lượt chồng. Tách cả root_key và analysis_key theo loại bằng chứng trước P2 (V13). Giữ namespace thường và fresh theo đúng lệnh, không dùng token fresh để giả lập cache thường. `resume_cached` thay đường pool. Chỉ bật nếu chứng minh tương đương, mặc định quét lại đường thường. Không công bố raw observation tạm chưa qua postflight. Không dùng quyết định cũ hoặc suy ra cache đầy đủ sau crash.
- So manifest hai chiều, companion, nguồn và chứng cứ hiện có ở điểm cuối. Giữ lịch SHA của ON. OFF theo V04–V10, không dùng khóa nhanh như chứng cứ đồng nhất. Thay đổi phát hiện được hoặc thiếu bằng chứng thì dừng bộ, không ghi. Không coi size/mtime là bằng chứng nội dung. Ghi nhận giới hạn thay đổi ngoài app sau lần kiểm cuối. Nếu cần mở rộng xác thực phải xin QC riêng. Không giữ transaction khi quét, hash, đợi UI hay native.

### D · Đồng ý lưu bền, phân biệt dứt khoát các kết thúc

Thêm bảng phụ có phiên bản ngay trong `sessions-v3.db`. Batch giữ thứ tự, cờ đã bấm Lọc và tổng kết. Job giữ ID, batch/thứ tự, root identity, snapshot, mốc manifest, trạng thái, attempt, lý do dừng, phase, counts, thời gian, lỗi rút gọn, run_id duy nhất nếu xong và cờ ẩn. Outbox khóa duy nhất theo (job, terminal) hoặc (batch, tổng kết), không theo attempt. Không lưu thêm ảnh, vector hay kết quả song song. Không sửa bảng, row hay định dạng phiên cũ. Không dùng cascade xóa trạng thái đã xong khi người dùng quên run.

| Sự kiện | Quy tắc bền vững |
|---|---|
| Thêm, bấm Lọc | Lưu danh sách có thứ tự trước khi báo nhận. Chỉ dispatch sau Start. Một claim có điều kiện trên trạng thái, attempt và chủ hợp lệ. |
| X khi chờ | Rút khỏi đợt, nhả khóa, không tạo run hay lịch sử hủy. X khi đang nhường bộ đã chạy vẫn hỏi hủy. |
| X đang chạy | Hỏi tên bộ, ghi yêu cầu hủy nếu còn quyền trước ghi cuối, báo Đang hủy. Thu hồi xong mới ghi Đã hủy một lần, lịch sử metadata có tên, Gu, mốc, số đã xử lý và lý do. Không có snapshot, mở kết quả hay COPY. Sau đó chạy bộ sau khi đã nhả quyền. |
| Nhường, đóng | Nhường hiển thị lý do, tự tiếp khi an toàn. Đóng lưu interrupted và ngừng nhận việc. Cả hai giữ J, không tạo hủy. |
| Hoàn tất | Kết quả tạm tách khỏi UI. Chuẩn bị snapshot ngoài transaction. Một giao dịch ngắn kiểm job/attempt, cancel, root và phiên bản lựa chọn, ghi catalog + toàn bộ photo + DONE/run_id + outbox. Nếu hủy thắng thì không ghi run. Khi đã chiếm quyền ghi cuối, hiện Đang lưu, khóa hủy. Commit thắng thì X chỉ ẩn. Rollback nếu lỗi, tra lại job trước mọi retry khi mất ack. |
| Lỗi | Rỗng, mất ổ, quét thiếu do I/O, không ảnh nào đọc được thì lỗi riêng, không lưu run thành công, tiếp bộ sau. Ảnh lỗi riêng lẻ trong tập đủ manifest giữ chẩn đoán và quy tắc lượt đơn. Disk full/catalog lỗi chung thì dừng phát việc và báo, không giả lưu hay bỏ bộ. |
| Mở lại | Hỏi tiếp/hủy cho phần chưa xong. Terminal không chạy lại kể cả mất thông báo hoặc run đã bị quên. Running không có commit chuyển interrupted sau khi lấy khóa. Tôn trọng yêu cầu hủy đã lưu. Bất nhất run và job thì cách ly kiểm tra. Replay outbox chưa giao, insert thông báo và đánh dấu cùng transaction, không hồi sinh thông báo đã xóa. |

**Ràng buộc bổ sung từ kiểm kê** · Áp dụng bảng điểm ngắt và E01–C07. Đề xuất chuyển WAITING → RUNNING → SAVING → DONE, nhánh YIELDED → RUNNING có attempt mới, INTERRUPTED chờ quyết định, CANCEL_REQUESTED → CANCELLED, FAILED riêng, WITHDRAWN chỉ khi chưa chạy. SAVING hiển thị không tự quyết thắng thua, kiểm điều kiện cuối trong DB. Tách ý định hủy bền khỏi việc worker đã dừng. Chỉ một chủ catalog ghi. Không ghép lệnh tạo session với thao tác học, log, cache, COPY hay alert thành lời hứa giao dịch chung.

- Phân biệt cặp root có vai trò dùng cho P với tập đường dẫn vật lý dùng giữ chỗ. Kiểm cả nguồn và đích dialog đã mở, kể cả sửa vai trò cảnh qua subject_controls, dọn cache thủ công, báo cáo và xuất retouch. Đối chiếu revision và family sau khi chờ cấp quyền, ngay trước ghi. Không thêm cache quyết định.
- Lưu run_id dạng liên kết logic, không FK tới session_catalog. storage/maintenance._expire_history kiểm danh sách FK, chuyển chứng cứ học sang LEARNING_ONLY khi đủ điều kiện. Giữ tương thích mở DB cũ và dọn sau đóng, không sửa chính sách xóa cũ. DONE mất R do quên hoặc hết hạn vẫn không dispatch. Bất nhất khác chưa có bằng chứng thì cách ly. Không thêm bản sao dữ liệu ảnh để phục dựng.
- Chụp D10 trong outbox ngay lúc lưu, không đọc lại R khi giao. Một R thật có 362 → 250 → 365 Đạt trên 576 ảnh. Click mở phiên hiện tại, notice giữ số của từng lần. Giữ kind analysis COMMITTED cho bộ xong, error/cancel và summary không có kết quả giả. Không gọi đồng thời notify và insert_notification. Thời lượng đề xuất cộng các đoạn xử lý của J, loại thời gian chờ, thiếu mốc thì bỏ trường. Refresh latest tường minh, không kích hoạt lại phiên, không giành focus. Giữ cảnh báo scan theo J vì mở history xóa _scan_diagnostics.
- Lỗi SQLite chung giữ hàng, kiểm lại sau giải phóng writer. Lỗi model riêng đi tiếp nếu teardown và preflight bộ sau an toàn. Nếu thiếu model chung thì chặn dispatch cho tới khi có bằng chứng an toàn, không tự đổi model. Dọn cache và đọc log khi queue hoạt động cần kiểm quyền tách khỏi điều kiện idle của gallery.

### E · Đồng ý hướng UI, các thay đổi cũ chờ QC riêng

1. Thêm “Lọc nhiều thư mục…” vào nhóm phân tích trong menu hiện hữu. Hộp chọn nhiều bằng cây thư mục, Ctrl/Shift, thêm từ vị trí khác, xem danh sách và mode, một nút Lọc. Không đổi nút Lọc lại hoặc luồng một thư mục.
2. Panel trong layout góc dưới phải, có phần trống dành riêng khi mở, giới hạn chiều cao, cuộn, thu gọn và trở về layout cũ khi trống. Tên, Gu, trạng thái, phase, đã xử lý/tổng, %, ETA chỉ khi đủ dữ kiện, chưa biết tổng thì không bịa. Chưa hiện 100% trước COMMIT. Giải thích khi quét lại. Tab, Enter, nhãn truy cập và tooltip X “Rút khỏi hàng đợi”, “Hủy lọc…” hoặc “Đóng thẻ”. Không giành focus. Toast hiện cũng ở dưới phải, cần tránh panel khi mở.
3. Thêm chỉ báo chỉ xem và lý do chờ quyền nặng. Lịch sử thêm hàng hủy chỉ đọc riêng, không lọt vào latest, số đếm, relink hay thao tác của run. Thẻ xong và thông báo mở theo run_id, kể cả khi trùng tên. Nếu bận giữ yêu cầu mở rõ ràng, không tự đổi phiên sau khi chủ đã chuyển ý. Báo lỗi riêng, tổng kết đếm xong/lỗi/hủy/rút kể cả thẻ ẩn, không có run tổng.
4. Đã chốt hỏi khi mở lại và ưu tiên việc trực tiếp. Chi tiết thay đổi flow cũ và các điểm khóa bổ sung cần Muse duyệt trước code. Không sửa wording/layout khác. Chưa thấy bản mô phỏng trong checkout mới, dùng mô tả đã duyệt, không cam kết pixel.

### F · Đồng ý diff 0 và tách bằng chứng

[Manifest](QA-MANIFEST.md) chốt so từng ảnh lạnh/ấm, thao tác tay, lịch sử, COPY Đạt và số đo chờ. Không suy chất lượng từ tổng nhãn hoặc độ mượt từ thời gian worker. Chủ nghiệm thu, Muse QC cách ly theo phạm vi mới, Codex chỉ đọc đúng log của lượt thật. Thiếu dữ liệu thì NOT_VERIFIED.

### G · Không chốt giao đủ trong một đêm

| Mốc bắt buộc, commit đề xuất sau GO | Thời gian | Phạm vi theo bản đồ và điều kiện ra |
|---|---:|---|
| P1 Chuẩn và tách lượt đơn | 1,5–2 h | M1–M2, Q1 trước/sau. Không đổi hành vi lượt đơn. |
| V Xác thực ảnh | 3–5 h | V01–V33, tách commit nguồn/cache rồi COPY/UI, V1–V5 và phần V6 có thật. Giữ đường ON và giao dịch mạnh. |
| G Cache đổi Gu | 2–4 h | G01–G07, G1c–G3c. Không dùng revision lưu Gu làm lý do duy nhất xóa cache. |
| P2 Trạng thái, giao dịch, khóa | 2–3 h | M3–M4, Q2–Q3 và V6 round-trip toggle/Gu. Không có half-run, guard và phục hồi hoạt động trên DB tạm. |
| P3 Worker tuần tự độc lập | 1,5–2 h | M1–M5, Q4 và V6 cách ly hai chế độ. Chạy nối tiếp, lỗi/hủy không tác động foreground, chưa bật UI. |
| P4 Ưu tiên, nhường, đóng/mở | 2–3,5 h | M5–M7, Q5 và V6 nhường/resume. Chỉ trao quyền sau teardown, thử crash tại các biên. |
| P5 Panel, lịch sử, thông báo | 1,5–2,5 h | M6–M8, Q6, V6 và wiring tĩnh. Bật entry cuối khi đủ bảo vệ. |
| P6 Tự rà có giới hạn | 0,5–1 h | G3, dọn code chết/trùng mới phát sinh, kiểm diff, checkpoint và điều kiện G4/G5. |
| P7 Nghiệm thu và tích hợp | Theo bằng chứng | G4 theo mode được duyệt, G5 cả hai việc. Khi dev đạt mới merge/push v9/update, kiểm tập trung + 0/576 RAW + GUI cách ly sau merge. |

Nếu hết giờ, chốt mốc xanh gần nhất, tắt entry chưa đủ bảo vệ, bàn tiếp đúng checkpoint. Không cắt priority, proof, recovery hay diff 0 khỏi tiêu chí hoàn tất. Hoãn điều tiết động từng lane, phục hồi đúng từng ảnh giữa phase, ghép nhiều cặp root, kéo thả/sắp xếp, ETA nâng cao và handoff. NO_BUILD trong 0C. Nếu chỉ phát hiện lỗi ở một mốc, dừng mốc đó theo D014. Rollback bằng dừng nhận job, chờ đóng an toàn, giữ nguyên DB mới, dùng bản cũ với dữ liệu tương thích hoặc revert commit đã duyệt theo thứ tự ngược P6 → P2 → G → V → P1 trên dev. Khi lùi V chỉ đọc R tương thích, giữ dữ liệu nhanh riêng, không mở bản cũ ghi vào schema chưa chứng minh tương thích. Không reset, xóa bảng, xóa cache, đụng EXE cũ hay cố hoàn tất job bằng bản cũ. G6 không yêu cầu.
