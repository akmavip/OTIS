# OTIS CULLING V6 — Checkpoint

**Cập nhật:** 29/11/2026, UTC+7. **Plan:** Revision 4. **Trạng thái tổng: BUILD_BLOCKED.** CODE_COMPLETE · DATA_CHECKS_PASS · UI_PENDING_OWNER. Owner đã duyệt và ủy quyền thực thi R4 trong chat.
**Master:** docs/superpowers/plans/2026-11-29-otis-v6-exec/00-README.md. Đây là checkpoint duy nhất, không xóa sau finish.

## Điều chỉnh phạm vi R3 theo owner

Đã rút V6.11 khỏi kế hoạch: không đổi mặc định khoảng cách chụp liên tiếp; không thêm cơ chế tương thích/migration cho thay đổi này. Đã bỏ các nhóm test U4a/U4b, ca biên chuyên biệt và checklist H11. Giữ ID các mục còn lại để không làm lệch tham chiếu; còn11 yêu cầu chức năng và11 mục GUI owner. Gu vẫn cho người dùng chỉnh; kiểm hiệu lực theo V6.10. Chỉ cập nhật tài liệu, chưa triển khai.

## Thống nhất QA ở R4

Nghiệm thu GUI do owner; đúng6 ca Qt dữ liệu headless được phép, gồm cả event mô phỏng trong fixture. Không full suite. Manifest06 là nguồn duy nhất; bổ sung exact non-Qt phải qua gate ghi trước chạy. Deadline cố định theo profile: non-Qt/S30s, Qt đơn60s, Q3 đủ4 params180s, build600s; cleanup tối đa15s thêm. Mọi task/final review dùng chung ngân sách issue: hai TIMEOUT hoặc hai lượt thử lại không giải quyết issue thì BLOCKED. Các yêu cầu chức năng, 7 FAIL, phạm vi bỏ V6.11 và GUI owner giữ nguyên. Lượt này chỉ sửa tài liệu, chưa triển khai.

## Checkpoint hiện tại

- Repo: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING.
- HEAD khảo sát: d54b12126627f329a8e94d2aca94ff2b2d35b5af; branch v5/update.
- Working tree ban đầu sạch. Thay đổi của lượt này chỉ là bộ Markdown plan/spec/checkpoint V6.
- Chưa tạo/chuyển v6/update, chưa sửa production/test/tool, chưa chạy test/build, chưa commit/push.
- Đã đọc requirement đính kèm, source/symbol liên quan, cấu trúc plan V5 và 7 failure trong JUnit handoff -r2.
- Superpowers đã khả dụng; đã dùng writing-plans/executing-plans cùng hướng dẫn TDD/worktree/review/verification để rà R1. Một agent chính, không multi-agent. Chỉ kiểm các symbol/test liên quan Impact Map.
- R4 đủ để executing-plans triển khai theo Global Constraints LEAN sau owner duyệt. Owner kiểm GUI100%; AI không chạy screenshot/native GUI/scaling. Sáu Qt regression dữ liệu B1/B2/B3 và unit B4 vẫn thuộc phạm vi7 FAIL.
- scripts/task-start/task-done chưa truy xuất được qua resource; plan dùng bước Task/checkpoint thủ công, không phụ thuộc helper hoặc tạo ledger thứ hai.
- Việc tiếp theo: owner duyệt R4. Sau duyệt, G0 kiểm Git/môi trường và chuẩn bị launcher QA nhỏ. Không giả định runtime/test/build đã PASS.

## Kết quả review và phạm vi R4

| Finding | Quyết định R4 |
|---|---|
| Skill mặc định full suite/reviewer/task-done có thể tăng QA và chạy lặp | Owner overrides rõ: một agent, một self-review, không worktree/full suite; reuse receipt đúng footprint |
| Tên test tham khảo dễ thành chạy cả file | Chỉ manifest06 là RUN_REQUIRED; các tên khác REFERENCE_ONLY; GUI acceptance do owner; Qt headless đúng6 ca bảo vệ dữ liệu |
| Brief chưa đủ task/interfaces để execute nhất quán | Master7 Task với Files/Interfaces/checkbox/Expected; chốt tag model, merge entries, COPY helper, settings hiệu lực và progress API |
| File lớn/dependency chưa rào chặt | Scope theo requirement/symbol; dependency READ_ONLY mặc định; mở rộng phải có bằng chứng và regression cụ thể |
| Progress còn mơ hồ window/cache/pause/parallel | Active wall clock, window20/dedup/invalidation; origin thật; ETA-- khi thiếu căn cứ; durable-save gate |
| AI done dễ bị hiểu là GUI đã đạt | CODE/DATA/BUILD/UI riêng; H01–H10 và H12 owner; READY_FOR_OWNER_UI_TEST không phải toàn V6 PASS |

Đây là review tài liệu/source, không phải test mới. B2/B3/B4 vẫn phải tái hiện có timeout khi execute; không kết luận trước chỉ do fixture. Environment/runtime/build được kiểm ởG0/G6. Toàn bộ V6.01–V6.10 và V6.12 và B1–B4 giữ nguyên.

## Requirement → nhóm → bằng chứng

| ID | Nhóm | Trạng thái triển khai | Commit | Test / kết quả |
|---|---|---|---|---|
| V6.01 | G1 | CODE_COMPLETE | 1249b43 | S PASS, H01 UI_PENDING_OWNER |
| V6.02 | G1 | CODE_COMPLETE | 1249b43 | S PASS, H02 UI_PENDING_OWNER |
| V6.03 / B1 | G2 | CODE_COMPLETE | ec253c5 | Q1 PASS, H03 UI_PENDING_OWNER |
| V6.04 | G5 | CODE_COMPLETE | 4473eb1 | U5 PASS 22/22, H04 UI_PENDING_OWNER |
| V6.05 / B2 | G3 | CODE_COMPLETE | 0622dde | Q2/U3 PASS, H05 UI_PENDING_OWNER |
| V6.06 | G2 | CODE_COMPLETE | ec253c5 | U2 PASS, H06 UI_PENDING_OWNER |
| V6.07 | G1 | CODE_COMPLETE | 1249b43 | S PASS, H07 UI_PENDING_OWNER |
| V6.08 / B3 | G2 | CODE_COMPLETE | ec253c5 | Q3 4/4 PASS, H08 UI_PENDING_OWNER |
| V6.09 | G1 + owner H09 | CODE_COMPLETE | 1249b43 | S PASS, H09 UI_PENDING_OWNER |
| V6.10 / B4 | G4 | CODE_COMPLETE | f203534 | U4c/U4d/U4e PASS, H10 UI_PENDING_OWNER |
| V6.12 | G3 | CODE_COMPLETE | 0622dde | U3 PASS, H12 UI_PENDING_OWNER |
| G0 runner | G0 | CODE_COMPLETE | ca9a1d7 | U0 PASS, actual exit 0, remaining_owned_pids=[] |
| G6 candidate/handoff | G6 | BUILD_BLOCKED | 6c8656c (build_commit) | EXE/PE/model/hash đã kiểm; packager Authenticode exit 1 |

## Cách cập nhật sau mỗi nhóm

Task1=G0; Task2=G1; Task3=G2; Task4=G3; Task5=G4; Task6=G5; Task7=G6. Tất cả hiện PLANNED, test/build NOT_RUN; H01–H10 và H12 UI_PENDING_OWNER. GUI pending không chặn AI chuyển task hoặc bàn giao candidate; data FAIL/BLOCKED không được chuyển thành PASS vì owner nhận GUI test.

Chỉ bổ sung một đoạn gồm: nhóm + base/HEAD → file và hành vi đổi → lệnh/receipt và summary → blocker/rủi ro còn lại → commit + normal push → nhóm kế tiếp. Không tạo thêm báo cáo ngày, review receipt và checklist trùng nhau.

Theo mục5 của06, cùng issue có hai TIMEOUT hoặc hai lượt thử lại không giải quyết issue thì BLOCKED, điều kiện nào đến trước áp dụng trước. Ghi signature, các run, giả thuyết/patch, số timeout/lượt thử lại đã dùng, remaining_owned_pids và dependency; không reset khi đổi task hoặc tiếp tục phiên. Cleanup quá15s còn PID thì CLEANUP_BLOCKED; không chạy lại phần phụ thuộc. Tiếp tục việc độc lập, giữ nguyên status thật.

Khi đổi thứ tự, ghi lý do và requirement được chuyển; không thay/xóa scope.

## Giải trình thứ tự ban đầu

G1 gom shell/style; G2 gom quyết định và dữ liệu hiển thị; G3 gom history/nguồn/COPY; G4 chốt đường settings chung sau khi có luồng Mở mới để kiểm B2; G5 thêm telemetry sau khi cấu hình ổn định. Thứ tự này giảm sửa chồng app.py và không yêu cầu chạy lại V5.

## Thực thi R4

### Task 1 · G0

- BASE d54b121 → ca9a1d7, normal push origin/v6/update thành công. Tạo nhánh trong repo hiện có, Python 3.12.10 / PySide6 6.9.3.
- Adapter tools/qa_v6.py và U0 mới. Ruling: dùng chung watchdog V5 và bỏ cleanup lần hai sau TIMEOUT qua Impact Map để giữ ngân sách 15s. R4 plan/spec được đưa lên nhánh cùng launcher để lưu đúng nguồn chuẩn.
- Supervisor V5 chạy exact node `tests/v6/test_qa_runner.py::test_deadline_stops_owned_tree_only --tb=short`, 30s. Receipts `OTIS_QA_V6/r4-20261129/runs/u0/receipt.json` và `u0-watchdog/receipt.json` (mới nhất sau đổi watchdog): PASS, exit 0, không còn PID. Probe TIMEOUT đúng, tiến trình đối chứng sống.
- Tiếp theo Task 2 · G1.

### Task 2 · G1

- BASE ca9a1d7 → 1249b43, normal push thành công. This PC và chọn nguồn rõ ràng, gỡ UI ghim, switch dùng chung và cờ Large/Detail, chuông vector với dữ liệu thông báo hiện có, tăng độ rõ chữ.
- S, 30s. `s-g1` và `s-g1-eol` báo whitespace do newline; lần đầu phục hồi EOL đã track, lần hai cấu hình Git `cr-at-eol` cho các file CRLF vốn có. `s-g1-cr-at-eol/receipt.json`: AST/diff PASS, exit 0, không còn PID.
- H01/H02/H07/H09 UI_PENDING_OWNER. Tiếp theo Task 3 · G2.

### Task 3 · G2

- BASE 1249b43 → ec253c5, normal push thành công. Tag giữ source/proxy identity, bộ lọc chọn theo key, thống nhất list/count nhóm ghép và giao dịch phím tắt hướng vào một mã ảnh.
- Q1 60s: `q1-baseline` FAIL tại persistent index mất dữ liệu, `q1-green` FAIL do biến loop trong witness che key, `q1-key-witness/receipt.json` PASS 1/1, exit 0. Giữ key đã chọn khi chuyển tab và count về 0.
- Q3 180s: `q3-baseline` FAIL 4/4 ảnh A technical, `q3-green/receipt.json` PASS 4/4 với face evidence hợp lệ, xác nhận runtime và snapshot. Không đổi logic chọn đại diện cho B3.
- U2 30s: `u2-witness` thiếu projection, `u2-green/receipt.json` PASS 4/4 theo manifest; `s-g2/receipt.json` PASS. Tất cả run không còn owned PID.
- H03/H06/H08 UI_PENDING_OWNER. Tiếp theo Task 4 · G3.

### Task 4 · G3

- BASE ec253c5 → 0622dde, normal push thành công. Lịch sử Mở/Xóa dùng overlay chống click xuyên, copy đường dẫn theo double-click và tái kiểm nguồn khi Mở. Luồng transfer/settings tạo COPY, giữ recovery lịch sử.
- Q2 60s: `q2-baseline` FAIL tại root original; `q2-green/receipt.json` PASS, chứng minh relink commit trước khi thả stale writer. Guard transaction hiện có chặn lần lưu, giữ run/asset ID, quyết định, revision và hash nguồn.
- U3 30s: `u3-copy-witness` thiếu biên plan COPY chung; `u3-green/receipt.json` PASS 5/5, gồm relink mismatch, COPY và journal MOVE cũ. `s-g3/receipt.json` PASS, tất cả exit xanh 0 và không còn PID.
- H05/H12 UI_PENDING_OWNER. Tiếp theo Task 5 · G4.

### Task 5 · G4

- BASE 0622dde → f203534, normal push thành công. Validator chung trước save/apply; giữ override dormant khi đổi mode, gu factory đã chỉnh được lưu bằng tên riêng, màn hình ghi lý do inactive. Preview/apply hiện tại yêu cầu evidence hợp lệ, lưu gu riêng không ghi lại snapshot.
- U4c `u4c-transactions/receipt.json` PASS 2/2. U4d `u4d-validation-witness` tái hiện thiếu validation, `u4d-consumers` xanh 46/48; 2 fixture dùng sai điều kiện mode (hard quota 10% cố định và vai trò edge subject trong cảnh nhóm). `u4d-mode-witnesses/receipt.json` PASS 2/2 đã sửa điều kiện; `u4d-legacy-controls/receipt.json` PASS 6/6. Receipt được dùng theo đúng footprint, tổng 54 witness U4d đạt.
- U4e `u4e-baseline` tái hiện thiếu lời đáp full frame, `u4e-crop-witness` nhận ra hai crop được normalize cùng kích thước, `u4e-crop-size/receipt.json` PASS 1/1; cả shape, điểm trung tâm, tọa độ và detection-only đúng. Production face giữ nguyên.
- `s-g4/receipt.json` PASS. Không còn owned PID. Q2 giữ receipt G3 vì guard `_commit_settings` và evidence/relink tương ứng không đổi. H10 UI_PENDING_OWNER. Tiếp theo Task 6 · G5.

### Task 6 · G5

- BASE f203534 → 4473eb1, normal push thành công. Sample từ biên phân tích, thống kê theo ID canonical, origin thực tế và thời gian active chung khi pipeline pause. Tổng chốt theo manifest, một chữ số thập phân, 100% sau lưu.
- `u5-witness` thiếu API cadence/progress. `u5-progress/receipt.json` PASS 22/22 trong 30s, gồm node legacy percent/label. `s-g5/receipt.json` PASS. Actual exit 0, không còn PID.
- ETA có giá trị khi xác định được loại workload còn lại phù hợp cửa sổ. Scan có khả năng tái dùng cache thì hiển thị ETA --; tốc độ vẫn ghi loại mẫu đã đo. H04 UI_PENDING_OWNER.
- Tiếp theo Task 7 · G6.

### Task 7 · G6

- Gate U4d trước chạy: V6.10, `validate_decision_policy`/save có thể từ chối cấu hình EDGE_INTRUDER=reject của policy 0 từng được UI cũ lưu. Bổ sung exact non-Qt `tests/unit/test_v6_settings_effect.py::test_legacy_edge_action_survives_save_with_existing_safety_guard` trong Manifest06, deadline 30s. Assert lưu/đọc giữ payload và consumer không nâng kết luận khi thiếu bằng chứng.
- Self-review G0: watchdog phải kiểm deadline trước khi chấp nhận mã thoát quan sát sau deadline. Thay đổi tại cùng shared helper trong Impact Map, hồi quy U0 dưới supervisor.
- Self-review một lượt theo Review Focus, giữ diff trong Impact Map. Fix pass `u4d-legacy-edge/receipt.json` PASS 1/1, `u0-final-deadline/receipt.json` PASS 1/1, `s-final-patch/receipt.json` PASS. Tất cả actual exit 0, không còn PID.
- Build dùng `tools/package_windows.py` trực tiếp trong .venv-build với supervisor 600s. Cách này dùng đúng packager hiện có và giới hạn output vào dist candidate có địa chỉ commit.
- Build commit `6c8656ced96b6d6691a1b73e72085926dc7644bb`, đã push origin/v6/update. `build-6c8656ced96b/receipt.json`: FAIL, actual exit 1, 144.44s, không còn owned PID. PyInstaller và đối chiếu archive hoàn thành; packager dừng ở `Get-AuthenticodeSignature`.
- Ngân sách lỗi Authenticode: tái hiện ở build đầu; lượt 1 chẩn đoán cô lập cho thấy Windows PowerShell không nạp được Microsoft.PowerShell.Security với đường module kế thừa, và trả NotSigned cho đúng EXE đầu khi Windows PowerShell tự tìm module. Lượt 2 `build-6c8656ced96b-native-ps/receipt.json` vẫn FAIL ở cùng lệnh, actual exit 1, 127.16s, không còn owned PID. TIMEOUT 0, dùng hết 2 lượt bổ sung. BUILD_BLOCKED theo §5 Manifest06.
- Handoff `OTIS_CULLING_V6_HANDOFF_20261129-6c8656c` cạnh repo chứa một EXE từ lượt đầu. Đã đối chiếu PE32+ AMD64 Windows GUI, hash SHA-256 `9fa51b3874c3867fea32578ae31eb339d84e1855ae5f7c43cfc50d1755cb456f`, tám model sidecar với pin và archive model theo packager. Hai report raw giữ FAILED. `native_gui_smoke=NOT_RUN`, H01–H10 và H12 UI_PENDING_OWNER. File chỉ phục vụ kiểm tra, chưa đạt cổng READY_FOR_OWNER_UI_TEST.
- Commit tài liệu sau build ghi riêng với build_commit. Đối chiếu product tree giữa commit build và commit bàn giao, cùng checksum trong MANIFEST.json/SHA256SUMS.txt.

### Bổ sung sau bàn giao · Model dùng chung trong dist

- Owner yêu cầu EXE trong dist dùng `OTIS_CULLING/models` và giữ model cạnh EXE trong handoff. Gate exact non-Qt `tests/unit/test_installed_models.py::test_frozen_build_uses_repository_models_only_for_checkout_dist`, 30s, đã ghi trong Manifest06 trước chạy. Witness xác nhận đường dist/portable/override; model và EXE dùng hash sẵn có.
- `OTIS_QA_V6/r4-dist-models/runs/resolver-red/receipt.json` tái hiện chọn model cạnh EXE trong dist. `resolver-green/receipt.json` PASS 1/1 và `s-dist-models/receipt.json` PASS, actual exit 0, không còn PID.
- Ruling: hai EXE dist đã có dùng junction `models` trỏ về repo/models để dùng chung ngay. Bản sao tạm trong dist đã đưa vào Recycle Bin. Kiểm junction và tám file đích qua định danh file và SHA-256. Model handoff vẫn là các tệp riêng bên cạnh EXE và khớp manifest.
- Resolver source mới tự tìm repo/models khi chạy từ dist của checkout. EXE và handoff đã bàn giao vẫn cùng build commit `6c8656c`; không rebuild trong bổ sung này. GUI và trạng thái cổng Authenticode giữ theo bàn giao.

### Build lại dist theo yêu cầu tiếp theo của owner

- Commit build `caa3177e331e88d536eff49177a63cac5f48139a`. `OTIS_QA_V6/r4-dist-models/runs/build-caa3177e331e/receipt.json` PASS, actual exit 0 sau 173,30s/600s, không còn owned PID. Lượt build này chọn Windows PowerShell và bỏ PSModulePath kế thừa ngay trong tiến trình packager. Packager báo `PACKAGE_CONTENTS_VERIFIED`, Authenticode `NotSigned`.
- Trích resolver từ archive của EXE đã đóng gói. Tại vị trí staging không có sidecar và tại vị trí đích, resolver chọn `OTIS_CULLING/models`. Sau khi thay `dist/v6-candidate-6c8656ced96b-native-ps/OTIS_CULLING.exe`, đã xóa đúng junction `models` tại đó và xác minh lại resolver cùng cả 8 SHA-256 model.
- EXE dist mới có SHA-256 `4cc3f34d696fae76e16f6375159d6ff9f0107ab08b6722c649581407351d448d`. `dist-verification.json` ghi vị trí đã chuyển và kết quả. `native_gui_smoke=NOT_RUN`. EXE, launcher và 8 model của handoff cũ vẫn khớp manifest bàn giao.

### Sửa chuông thông báo theo H07

- Owner thấy popup có badge và hàng viền nhưng thiếu chữ. `QMenu` dùng size hint của `QPushButton` rỗng thay cho chiều cao các nhãn con; `addSection` có thể chỉ hiện separator. Sửa riêng lớp trình bày và nội dung thông báo.
- Gate trước lượt chạy `tests/unit/test_v6_notification_text.py::test_notification_text_is_readable_for_popup_toast_and_failed_action`, 30s, theo Manifest06. Witness kiểm các message chung; popup/GUI thuộc H07.
- `OTIS_QA_V6/r4-notifications/runs/text-red/receipt.json` tái hiện câu COPY cũ. `text-green/receipt.json` PASS 1/1 cho 8 nội dung; `s-notifications/receipt.json` PASS. Actual exit 0 và không còn owned PID. Giữ schema, badge, read state và điều hướng hiện có. H07 UI_PENDING_OWNER.
- Build `0f4243a1cfad79be8759dcce20c76984562249c1` PASS, exit 0 trong 135,22s/600s; `OTIS_QA_V6/r4-notifications/runs/build-0f4243a1cfad/receipt.json` và `dist-verification.json`. Đã kiểm mã popup và message trong archive, cập nhật EXE tại đường dẫn dist đang dùng. SHA-256 `97a6aba4048c5946092e537b102f02942f5f4d5616ab4af881b86f364597c013`. `native_gui_smoke=NOT_RUN`; giữ nguyên handoff.

### Bổ sung nút xóa thông báo theo H07

- Hợp đồng owner: Xóa trên trái, Xóa tất cả trên phải, click đơn chọn dòng, double-click mở và đánh dấu đã đọc theo luồng cũ. Xóa chỉ ghi vào bảng thông báo. Gate exact SQLite non-Qt đã ghi trong Manifest06 trước chạy.
- `OTIS_QA_V6/r4-notification-delete/runs/delete-red/receipt.json` FAIL đúng do chưa có API xóa. `delete-green/receipt.json` PASS 1/1 trong 1,49s và `s-delete/receipt.json` PASS trong 0,66s, exit 0, không còn owned PID. H07 UI_PENDING_OWNER.
- Build `36d9e15b265240912f2617bf7d582221b2b88133` PASS, exit 0 trong 130,19s/600s. `OTIS_QA_V6/r4-notification-delete/runs/build-36d9e15b2652/receipt.json` và `dist-verification.json`. `dist/v6-candidate-36d9e15b2652/OTIS_CULLING.exe` SHA-256 `706de115701b36f539464531f6c2a9d25b89426cc55ce52907b787fc5f625b7f`. Đã xác minh mã chuông trong archive và resolver dùng repo/models. Windows đang giữ EXE ở đường dẫn dist cũ nên candidate nằm tại thư mục dist riêng. `native_gui_smoke=NOT_RUN`. Giữ nguyên handoff.

### Bổ sung H04 cho thời gian phân tích còn lại

- Tổng canonical hiện đến sau khi consumer xử lý hết các batch và worker đánh dấu UNKNOWN khi cấu hình cho phép dùng cache. Gate exact non-Qt cho đường truyền tổng sớm hơn, deadline 30s, đã ghi trong Manifest06 trước chạy.
- Theo phản hồi owner, khi bấm Phân tích mới hiển thị ước tính có nhãn khoảng dựa trên thời gian đo của chính lượt, kể cả nếu tự tái dùng cache. Lọc lại và retry không bật fallback. Exact forecast node đã ghi trong Manifest06 trước chạy.
- `OTIS_QA_V6/r4-eta/runs/eta-manifest-red-recovered` và `eta-forecast-red` tái hiện thiếu callback/tính ETA. `eta-manifest-final` PASS 1/1 trong 1,94s, `eta-forecast-green` PASS 1/1 trong 1,39s, `eta-s-final` PASS trong 0,58s. Exit 0 và không còn owned PID ở các lượt PASS. H04 UI_PENDING_OWNER.
- Build `7c1a110a2c74d2cbeb6e631cb083ccc3cb92b436` PASS exit 0 trong 146,70s/600s. `OTIS_QA_V6/r4-eta/runs/build-7c1a110a2c74/receipt.json` và `dist-verification.json`. Candidate `dist/v6-candidate-7c1a110a2c74/OTIS_CULLING.exe`, SHA-256 `e0aa14ebd4a255d4d563d33fe891a8a81c5a6bae5b763a1256ff8ec9fce8ddcf`. Đã kiểm mã ETA và resolver trong archive, dùng model tại repo. `native_gui_smoke=NOT_RUN`. Candidate trước và handoff được xác minh qua hash.
