# OTIS overnight 27/12/2026 — Preflight và sáu đề xuất cho Muse

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · [BRIEF](BRIEF.md) · [Checkpoint duy nhất](EVIDENCE-LOG.md)

`PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD` · Giờ Bangkok (+07)

**G0 sẵn sàng. Phần II là đề xuất để Muse phản biện trước khi chốt v2.** Chưa chạy Phase 1. Cấu hình phiên theo chỉ đạo của chủ là `gpt-6.3-astra / high / full-access`.

## I. Báo cáo đầy đủ Phase 0 lúc 02:36

Đã đọc [AGENTS](../../AGENTS.md), hợp đồng 00, 01, 02, 03, 06, 07, mẫu 04, BRIEF và EVIDENCE-LOG. Hiện brief quy định phạm vi và checkpoint ghi tiến độ. Chưa có bản đồ tác động hay danh mục QA riêng cho đêm nay. Cần chốt các hàm, bên gọi, giới hạn sửa và phép kiểm trước khi sửa mã.

G0 chỉ đọc mã, model, ảnh và lịch sử. Ba tệp cục bộ mới nằm trong `build/overnight-20261227/` được Git bỏ qua. Lượt ghi báo cáo sau G0 chỉ sửa `CODEX-PROPOSAL.md` và nối thêm vào `EVIDENCE-LOG.md` trong thư mục này theo yêu cầu Muse. Giữ nguyên BRIEF, ảnh gốc, AppData thật, settings, catalog, cache, lịch sử, quyết định thủ công, model và EXE gốc.

### 1. Git và quyền hạn

Checkout duy nhất tại `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. Các kết quả sau ghi tại G0, trước commit tài liệu này.

| Phép kiểm | Kết quả |
|---|---|
| `git status -sb -uall` | `overnight/2026-12-27-quality-perf`, cây sạch, theo dõi cùng nhánh trên origin |
| `git rev-parse HEAD '@{upstream}'` | Cả hai là `2ac045e6f2f55fec50732d858dfbabc88b038de8` |
| `git remote -v` và GitHub API `get_repo` | `[private-link]`, private, `permissions.push=true` |
| Reflog nhánh theo dõi trên origin | `2ac045e update by push` |
| `git push --dry-run origin HEAD:refs/heads/overnight/2026-12-27-quality-perf` | Exit 0, `Everything up-to-date` |
| `git var GIT_AUTHOR_IDENT` và `git commit --dry-run` | Identity exit 0. Dry-run exit 1 vì `nothing to commit, working tree clean` |
| `git diff --check` và tìm tệp khóa trong `.git` | Exit 0, không thấy tệp khóa |

Đã ghi tệp thành công trong repo. G0 giữ nguyên HEAD, chưa commit hay push thật. Chỉ push milestone lên nhánh overnight của repo private. Không merge, phát hành hay đụng repo public.

### 2. Dataset và tài nguyên

Đếm bằng `Get-ChildItem -File -Force -Recurse`, nhóm theo phần mở rộng và cộng Length. Đo máy bằng `Get-PSDrive C`, `Get-CimInstance Win32_OperatingSystem`, `Get-CimInstance Win32_Processor` và `Get-Process OTIS*`.

| Hạng mục | Quan sát tại G0 |
|---|---:|
| `..\[dataset] file` | 576 ARW, 20,94 GiB |
| `..\[dataset]` | 1.689 JPG, 3,08 GiB |
| Ổ C còn trống | 52,52 GiB |
| RAM trống / tổng khả dụng cho hệ điều hành | 7,05 / 15,91 GiB |
| CPU | Intel Xeon E5-2680 v4 2,40 GHz, 14 nhân / 28 luồng |

OTIS đang chạy với PID `22040`. Giữ nguyên tiến trình của chủ. Kiểm tra lại RAM và ổ đĩa trước từng lượt, chạy tuần tự và ghi số lane thực tế. Chỉ đếm bộ JPG trong G0.

### 3. Test targeted và lệnh benchmark dự kiến

Ba test non-Qt đã chạy với CPython 3.12.10, timeout 60 giây. Lệnh PowerShell tương đương tại gốc repo:

~~~powershell
$env:PYTHONPATH="$PWD\src"
$env:PYTHONUTF8="1"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
.\.venv-build\Scripts\python.exe -B -m pytest -q -p no:cacheprovider `
  tests/test_keep_fit_logic.py::test_add_never_touches_defects_or_manual `
  tests/test_keep_budget_v2_logic.py::test_phash_duplicate_reserved_with_anchor `
  tests/test_lane_planner_logic.py::test_spikes_bounded_by_k
~~~

**3 passed in 0.87s**, exit 0, stderr rỗng, thời gian cả tiến trình 1,796 giây. Biên nhận cục bộ `build/overnight-20261227/g0-tests.json`. Ba phép kiểm xác nhận các ca nhỏ về bảo vệ ảnh lỗi/thủ công, ảnh trùng và ngân sách RAM. Chưa có kết luận về độ chính xác trên album.

Đã tạo `build/overnight-20261227/a1.json` và đọc lại qua `validate_scenario()` khi Qt chưa nạp. SHA-256 `284eb7f40fef44bfe21dfbabc3525a19bdc78efc7157c030df2d0a538825d243`. Lệnh dự kiến cho Phase 1 trong tiến trình con có giám sát thời hạn:

~~~powershell
$env:PYTHONPATH="$PWD\src"
.\.venv-build\Scripts\python.exe -B launch.py --automation .\build\overnight-20261227\a1.json
~~~

Kịch bản `overnight-576-a1` đặt timeout 1.800 giây, chọn factory `otis/less_review`, Boost bật, nguồn RAW duy nhất `[dataset] file`, `fresh=true`, `expected_count=576`, cuối cùng lấy snapshot. Kiểm tra `ProfileStore` trong SQLite bộ nhớ cho selector 4 cho thấy budget v9 bật, `fit_mode=range`, 25–30%. Phải đối chiếu lại cấu hình hiệu lực khi chạy.

Biên bản cũ `..\run576-v1120-fix\REPORT-576-FIX.md` ngày 25/12 đo 512,6–519,3 giây. **Dự trù 9–15 phút/vòng** tùy RAM và lane. Chưa đo tốc độ trên HEAD này.

### 4. GUI cách ly và dữ liệu thật

Có plugin `qoffscreen.dll`. [Runner](../../src/otis_culling/desktop/offscreen_automation.py) gọi `prepare_run()` để tạo thư mục mới, từ chối đường dẫn chuyển hướng, trùng output hoặc run ID đã tồn tại. `isolate()` đặt `QT_QPA_PLATFORM=offscreen`, chuyển `LOCALAPPDATA`, `APPDATA` và timing trước khi nạp Qt. `MainWindow` nhận data_dir riêng và kiểm tra lại gốc SessionStore. [GeneralSettings](../../src/otis_culling/desktop/general_settings.py) lưu `general-settings.ini` dưới gốc đó.

Đích dự kiến là `build/v11.1-runs/overnight-576-a1/`. [MainWindow.start_analysis](../../src/otis_culling/app.py) tạo token mới, đặt `force_cold=True` và `resume_cached=False` cho fresh streaming. Checkpoint riêng chưa chứng minh mọi cache đều trống. Cần đối chiếu đường dẫn, cache hit, inference, trace, catalog và `report-final.json` khi chạy. G0 chỉ xác minh tĩnh, chưa mở GUI. Chủ nghiệm thu GUI cuối.

### 5. Internet và nguồn model

Chạy `curl.exe -sSI -L --connect-timeout 5 --max-time 12 -o NUL -w "%{http_code} %{size_download}" <URL>` với từng URL dưới đây.

| Nguồn chính thức | HTTP | Body tải |
|---|---:|---:|
| [Google MediaPipe Face Landmarker](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task) | 200 | 0 byte |
| [OpenCV Zoo SFace](https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_[private-id].onnx) | 200 | 0 byte |

Cả hai exit 0. Chỉ kiểm tra HEAD, chưa tải trọng số mới.

### 6. Khả năng build và LF

- `build.cmd --check` exit 0 với Python 3.12.10, PyInstaller 6.22.3. Môi trường hiện có PySide6 6.9.3, rawpy 0.28.0, pytest 9.2.0.
- [Packager](../../tools/package_windows.py) chạy riêng `verify_build_inputs()` thành công cho 37 dependency pins và 5 assets, `verify_runtime_assets()` cho 12 tệp runtime. `verify_runtime_backend()` thấy ONNX Runtime 1.24.4 với AzureExecutionProvider và CPUExecutionProvider. Provider inference thực tế cần log lượt chạy.
- [model_directory()](../../src/otis_culling/models/installed.py) trả về `repo/models`. Packager kiểm resolver nhúng và cấm thư mục models cạnh EXE. DEV_CANDIDATE khả thi khi qua các cổng sau, chỉ dùng thư mục mới `dist/dev-candidate-*`. Chưa build hay kiểm EXE mới.
- `git ls-files --eol '*.py'` ghi 497 LF, 106 CRLF, 20 mixed và 1 none. `core.autocrlf=false`. Dùng LF cho tệp Python sửa trong phạm vi, tránh đổi hàng loạt tệp cũ.

### 7. Rủi ro tắc qua đêm và cách xử lý

| Rủi ro | Xử lý |
|---|---|
| Quota | Codex chưa tự xác minh được quota. Theo brief, Muse kiểm tra chuyển tài khoản, Git, checkpoint, log, PID và giờ tạo trước khi tiếp tục. Không chạy lại việc đã xong. |
| Approval | G0 không gặp yêu cầu duyệt. Muse quyết định trong phạm vi đã giao. Không tự chi tiền, xóa dữ liệu, merge hay phát hành công khai. |
| RAM, khóa tệp, tiến trình đang chạy | Mỗi lượt có thư mục mới, không reset DB thật. Theo dõi RAM và PID, chỉ dừng cây tiến trình do lượt đó tạo. Giữ lại biên nhận lỗi. |
| Model, phiên bản, cache | Kiểm nguồn, license, dung lượng, hash, provider và phiên bản cache. Giữ baseline, A/B cùng tập trước khi thay đường chạy mặc định. |
| Timeout | Giám sát thời hạn, ghi bước cuối, stderr và exit. D014 cho phép tái hiện ban đầu và tối đa hai lần sửa có giả thuyết. Hai timeout hoặc hết hai lần sửa thì chặn riêng vấn đề đó. |

### 8. Câu hỏi trước khi chủ ngủ

**Không có câu hỏi chặn.** Đề xuất mặc định Ít duyệt, Boost bật, fit 25–30%, runtime CPU hiện hữu và benchmark cách ly. Không reset DB thật, không handoff, không merge. G0 sẵn sàng nhận lệnh Phase 1 sau khi Muse chốt v2.

Biên nhận cục bộ ban đầu là `build/overnight-20261227/g0-preflight.md`. Tại G0, HEAD `2ac045e`, cây sạch, `CODE_UNCHANGED`, `TARGETED_CHECKS 3/3 PASS`, `BUILD_NOT_RUN`, `GUI_PENDING_OWNER`, `EFFECTIVENESS_NOT_TESTED`, `PERFORMANCE_NOT_TESTED`.

## II. Sáu đề xuất sửa BRIEF để Muse phản biện

### 1. Tách lỗi chất lượng khỏi việc cắt số lượng

Đây là ưu tiên cao nhất. Biên bản 576 RAW ngày 25/12 tại `..\run576-v1120-fix\REPORT-576-FIX.md` ghi các số sau trên bản cũ `c4192b0`.

| Chỉ số lịch sử | Kết quả |
|---|---:|
| Đạt / Bỏ / Duyệt | 172 / 391 / 13 |
| Ảnh chuyển từ Đạt sang Dự phòng vì RANGE | 194 |
| Series mất toàn bộ ảnh Đạt | 40 |
| Ảnh bàn được giữ theo báo cáo cũ | 17/17 |

**194/391 ảnh Bỏ, tương đương 49,6%, từng bị chuyển vì giới hạn số lượng.** Chưa thể coi 197 ảnh còn lại đều lỗi. [policy_disposition](../../src/otis_culling/core.py) có thể trả về `reject` với lý do `KEEP_BUDGET_RESERVE` cho nhiều nguyên nhân.

Đề nghị giữ nguyên ba số gốc của catalog để đối chiếu, sau đó tách thành bốn nhóm không đếm trùng gồm Đạt, Dự phòng, Duyệt, Bỏ thực sự. Phân rã Dự phòng theo RANGE, trùng, tư thế và nguyên nhân khác. Tách Bỏ thực sự theo lỗi kỹ thuật, lỗi hình ảnh và dư thừa. Ghi lý do trước và sau bước fit khi có bằng chứng. Đối chiếu đủ 576 ảnh, ghi rõ trường thiếu.

### 2. Chẩn đoán Ít duyệt trước khi thay model

Đã chạy `ProfileStore.snapshot()` với SQLite `:memory:`, factory OTIS bật selector 4, so từng khóa giữa `less_review` và `cautious`. Khác biệt duy nhất là `cautious_review_version` từ không có sang 1. Các hành động cấu hình của Ít duyệt là `EYE_UNCERTAIN=keep`, `EYES_CLOSED=reject`, `BLUR=reject`, `MOTION_BLUR=reject`. Quyết định cuối còn phụ thuộc độ đủ bằng chứng và các bước sau.

[ProfileStore](../../src/otis_culling/otis_profiles.py) dùng chung pipeline cho hai chế độ factory này. [core.policy_disposition](../../src/otis_culling/core.py) chuyển một số lỗi bị Bỏ và Dự phòng do POSE sang Duyệt ở bước cuối trong chế độ Thận trọng. Mã hiện tại đã có các cơ chế sau.

- [scene_subjects.mark_posed_closed](../../src/otis_culling/models/scene_subjects.py) đánh dấu nhắm mắt tạo dáng.
- [face_observations](../../src/otis_culling/models/face_observations.py) xét cười, nheo mắt và chuyển động má.
- [decision_policy.evaluate](../../src/otis_culling/culling/decision_policy.py) kiểm tra mặt chủ thể còn nét khi phát hiện chuyển động và xét bằng chứng bổ trợ trước khi loại.

Giả thuyết cần kiểm tra gồm tín hiệu đo thiếu, xác định sai chủ thể, điều kiện bảo vệ không kích hoạt hoặc quyết định đổi ở bước sau. Chạy đối chứng hai chế độ trên cùng evidence nếu snapshot đủ trường. Xác minh replay tái tạo đúng baseline trước khi diễn giải. Chỉ thử model mới khi bằng chứng cho thấy thiếu hụt ở tầng đo lường.

### 3. Soi ảnh có đối chứng

| Nhóm | Mức kiểm tra đề xuất |
|---|---|
| Đạt | Quét toàn bộ tập Đạt, dự kiến 144–172 ảnh. Soi trực tiếp mọi cặp nghi trùng và ảnh nghi lỗi. |
| Nhắm mắt | Soi toàn bộ trường hợp bị loại vì mắt, kèm ảnh liền trước và sau trong cùng loạt khi có. |
| BLUR / MOTION_BLUR | Soi toàn bộ trường hợp liên quan bị loại. Đối chiếu crop mặt chính với vùng còn nét, hậu cảnh và khung lân cận. |
| Coverage | Kiểm tra mọi series mất ảnh Đạt và các lượt mời bàn. Tìm người, khoảnh khắc hoặc bối cảnh không còn đại diện. |
| Dự phòng / Bỏ khác | Lấy ít nhất 12 mẫu cho mỗi nguyên nhân nếu đủ ảnh, lấy hết nhóm nhỏ hơn. |
| Ca đối chứng | Giữ các ví dụ chớp mắt thật, rung thật và trùng thật để kiểm tra cứu nhầm. |

Mỗi ca có `asset_id`, nguyên nhân, ảnh gốc và crop đối chứng, nhận xét, quyết định mong muốn, kết quả sau sửa. Khóa danh sách trước khi tinh chỉnh. Đánh dấu bất định khi không xác định được ý định hoặc nguyên nhân mờ. Ảnh và crop riêng tư chỉ lưu cục bộ. Muse nhận đường dẫn evidence và mã ảnh, Git chỉ nhận báo cáo đã lược dữ liệu riêng tư.

### 4. Làm rõ xung đột giữa coverage và quota

Với 576 ảnh, [hàm _hard_range](../../src/otis_culling/culling/keep_budget.py) tính sàn `ceil(576 × 25%) = 144` và trần `floor(576 × 30%) = 172`. Nếu cần hơn 172 ảnh riêng biệt mới đại diện đủ mọi khoảnh khắc thì hai mục tiêu xung đột. Đề nghị thứ tự ưu tiên sau.

1. Bảo vệ thao tác tay, merge và an toàn dữ liệu.
2. Không đưa ảnh lỗi nghiêm trọng vào Đạt chỉ để đủ tỷ lệ.
3. Giữ coverage bàn ≥90%. Tính số lượt bàn có ít nhất một ảnh Đạt phù hợp trên tổng lượt bàn xác minh độc lập, kể cả lượt thuật toán bỏ sót. Số 17/17 ảnh bàn cũ chưa chứng minh tỷ lệ này.
4. Ưu tiên khoảnh khắc, người và phông cảnh chưa có đại diện. Chọn ảnh tốt nhất đủ điều kiện trong từng nhóm.
5. Cắt ảnh tương đương trước khi cắt đại diện duy nhất.
6. Đưa ca chưa chắc chắn sang Duyệt hoặc Dự phòng. Báo rõ phần coverage chưa đạt, `fit_short` hoặc `fit_over` và nguyên nhân nếu ràng buộc không thể thỏa đồng thời.

Đề xuất cảnh báo QC khi Duyệt vượt 5% album, tức từ 29 ảnh trên 576. Không tự ép ảnh sang Bỏ để tránh cảnh báo.

### 5. Tối ưu theo thời gian thực đo

Mốc cũ 512,6 giây/lượt cho thấy các khâu đáng đo lại sau đây.

| Khâu | Thời gian cũ | Tỷ trọng xấp xỉ |
|---|---:|---:|
| Delivery selection | 66,9 s | 13,1% |
| Keep budget | 24,8 s | 4,8% |
| Final verify | 17,7 s | 3,5% |
| Toàn bộ đuôi xử lý, gồm các khâu trên | 112,3 s | 21,9% |

Báo cáo cũ có 805 lần thử ORB geometry và 21,0 giây subject encoding nằm trong keep budget. Đo lại hai khâu đó cùng decode và inference trước khi chọn việc. Giảm một nửa đuôi sẽ tiết kiệm khoảng 56 giây/lượt, tương đương 11% theo số cũ. Đây là phép tính giả định.

**Vòng lặp evidence đề xuất**

1. Ghi lệnh, HEAD và diff, manifest nguồn, model SHA/provider, gu hiệu lực, policy hash, cache, run ID, trace ID, generation và đường dẫn log. Xác minh fresh, `ANALYSIS_END.success`, `RUN_COMMITTED`, `DONE_SHOWN`, 576 ảnh thành công và 576 snapshot trước khi ghép cặp.
2. Đo wall time từ `DONE_SHOWN.since_click_ms`, ảnh/giây, phase, lane/worker, CPU, RAM, số lần inference và cache. Tách thời gian worker chạy song song khỏi thời gian thực. Đối chiếu [quy trình đo 25/12](../superpowers/plans/2026-12-25-otis-perf-measurement/QA-MANIFEST.md) khi cần.
3. Mỗi vòng chọn một giả thuyết và ca đối chứng. Ghi tác động tới hàm, bên gọi, dữ liệu cũ, cache và đường lùi trước khi sửa. Chạy AST, diff check và test non-Qt liên quan. So A/B cùng máy và tập ảnh, ghép theo khóa ảnh ổn định hai chiều.
4. Thay đổi thuần tốc độ cần **0 khác biệt** về quyết định, lý do, Dự phòng, đại diện, quan hệ nhóm và lựa chọn thủ công. Thay đổi chất lượng phải giải thích từng ảnh đổi, kể cả ảnh bị đẩy khỏi Đạt vì quota. Không nhận kết quả khi còn chênh lệch chưa giải thích.
5. Đổi model cần nguồn chính thức, giấy phép, dung lượng, SHA, phiên bản cache, thời gian và đối chứng chất lượng. Vô hiệu hóa đường gọi mặc định trong commit riêng có thể hoàn tác trước. Không xóa vật lý model dùng chung.
6. Nếu mức lợi nhỏ hơn dao động giữa các lượt hoặc cặp đo trái dấu, ghi chưa đủ bằng chứng. Lưu cả lượt lỗi và nguyên nhân loại. Nối checkpoint, commit nhỏ, push nhánh overnight rồi gửi Muse đường dẫn và hash.

### 6. Điều chỉnh lịch và cổng dừng

Lúc đề xuất 02:38 còn 292 phút đến 07:30. Các mốc dưới đây là lịch dự kiến để Muse chốt, chưa phải biên nhận đã chạy.

| Giờ +07 | Công việc |
|---|---|
| 02:38–03:05 | Chốt plan, baseline fresh 576, thu telemetry |
| 03:05–03:50 | Soi ảnh, phân loại nguyên nhân, khóa mẫu đối chứng |
| 03:50–05:05 | Sửa chất lượng, test targeted, A/B |
| 05:05–06:15 | Tối ưu hiệu năng theo profile, A/B |
| 06:15–06:50 | Muse QC, UI và tiếng Việt, logo/icon, lưu settings, hủy/tiếp tục, lỗi, nội dung gói cài và candidate, clean code |
| 06:50–07:30 | Đóng băng mã, fresh cuối, diff, DEV candidate nếu qua cổng, push |
| 07:30–08:00 | Tổng hợp bằng chứng, rủi ro còn lại và báo cáo chủ |

Dự trù 6–9 lượt fresh nếu cần, mỗi lượt 9–15 phút. Dùng replay cho thay đổi thuần chính sách sau khi xác minh tương đương. Không mở rộng tự động sang toàn bộ 1.689 JPG. Khi build phải dùng nguồn đã commit, không sửa mã trong lúc build, ghi riêng commit nguồn và hash EXE.

**Đề nghị sửa điều kiện dừng** để hai vòng liên tiếp có thay đổi thời gian tuyệt đối dưới 1%, không đổi quyết định chất lượng và không phát hiện lỗi mới chỉ kết thúc hướng tối ưu đang thử. Nếu còn lỗi đã xác nhận hay QC chưa xong thì chuyển sang xử lý phần đó. Tôn trọng giới hạn D014 cho từng lỗi, mốc báo cáo và điều kiện hết quota mọi tài khoản. Đề nghị này chờ Muse thống nhất với BRIEF hiện hành.

## Các điểm đề nghị Muse chốt cho v2

- Ưu tiên chất lượng, coverage, tốc độ rồi QC cuối. Giữ bốn nhóm quyết định, cách lấy mẫu và đối chứng ở trên.
- Ghi rõ ngoại lệ D004/D005/D011 cho runner Qt offscreen cách ly trong các lượt 576 và QA được giao, kèm phạm vi và thời hạn. GUI cuối vẫn do chủ nghiệm thu.
- Dùng EVIDENCE-LOG làm checkpoint duy nhất. Mỗi milestone có log và diff đủ kiểm tra, commit và push đúng nhánh private. Báo cáo dài lưu trong thư mục này, trao đổi trong thread bằng tóm tắt, tên tệp và hash.
- Dừng sau khi gửi đề xuất để Muse phản biện và chốt v2 trước khi triển khai.
