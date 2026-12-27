# Checkpoint duy nhất · 28/12/2026 · giờ Bangkok +07

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD
[Master và câu hỏi](PLAN.md) · [G1](01-SOURCE-IMPACT-MAP.md) · [QA](QA-MANIFEST.md)

**Phase 0 · WAIT_MUSE_GO.** Được ghi và commit cục bộ đúng PLAN.md, 01-SOURCE-IMPACT-MAP.md, QA-MANIFEST.md và PROGRESS.md trong docs/multi-folder-queue. Không code, push, build hoặc chạy GUI. Ngoại lệ D001 theo lệnh chủ qua Muse chỉ áp dụng worktree/nhánh này. G0 đọc AGENTS.md, 00→01→02→03→06→07→04→05 và cả master, impact, QA, PROGRESS của 2026-12-27-otis-refilter-parity đang đi cùng HEAD. Không có kế hoạch queue trước đó tại đường dẫn yêu cầu. Đã kiểm code theo bản đồ. Không kế thừa quyền ở kế hoạch cũ.

## Git và môi trường

- PASS lúc 01:21–01:33. git worktree list, status -sb, rev-parse HEAD, merge-base. Repo chính %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING ở overnight/2026-12-27-quality-perf, không file dirty/untracked, đi trước origin cùng tên 6 commit. Dev feature/2026-12-28-multi-folder-queue sạch ban đầu, không upstream. Hai HEAD và merge-base bằng 46d01793ac2e039d3466e67e478a25e5b0481ea7. Chưa có ref dev từ xa.
- PASS dry-run. Origin GitHub project-owner/OTIS qua HTTPS. git ls-remote có xác thực trả f3f1f1775ace510075e8160fe854e2f06d5ed7ae cho overnight. Truy cập Git ẩn danh đòi đăng nhập, API công khai 404, phù hợp repo riêng. `git push --dry-run --no-verify --porcelain origin HEAD:refs/heads/feature/2026-12-28-multi-folder-queue` exit 0, new branch. Chưa xác minh cờ private qua API có xác thực, hook/LFS, branch rules hoặc push thật. Đề xuất backup bằng push thường đúng ref sau khi QC chấp thuận cả 6 commit tổ tiên chưa có trên overnight từ xa, gồm installer, Gu và refilter. Không tự công bố chúng.
- PASS tài nguyên mẫu 01:22. Xeon E5-2680 v4 14C/28T, tải 3%, Radeon RX 580 2048SP. RAM 15,91 GiB, rảnh 7,26 GiB. C còn 34,66 GiB. OTIS_CULLING PID 22040 Responding, T3 Code Beta 6 process gồm PID 24308, resource monitor 28904, cockpit-tools 20608, codex.exe 15708/2072/11348/20944. Không can thiệp.
- PASS điều kiện AC. Ultimate Performance, sleep AC 0, DC 900 s, hibernate AC/DC 0. Screensaver 60 s, secure 0, chưa thấy InactivityTimeoutSecs. Không đảm bảo tránh lock/reboot, mất điện hay mạng. Desktop Commander NOT_VERIFIED. Không có tool ping trong phiên, chưa thấy process tương ứng, remote-tue.log cuối 24/11 và claude_tool_call.log 27/12 12:13. Không khởi động lại.
- PASS inventory chỉ đọc đường dẫn lấy từ cấu hình A1/J1R cục bộ. 576 ARW 22.482.157.568 byte, 1.689 JPG 3.307.428.416 byte, mỗi thư mục 0 tệp ảnh rỗng và 0 thư mục con. Không đọc nội dung ảnh, chưa chứng minh giải mã hoặc byte-identical.
- PASS cho source test. Dùng .venv-build/Scripts/python.exe từ repo chính, Python 3.12.10 -B, PYTHONPATH tuyệt đối trỏ src dev. Kiểm import thực từ worktree. Thử override OTIS_CULLING_MODELS chỉ trong process kiểm riêng về models gốc, 9/9 hash model khớp pin từ source dev, SFace manifest/preprocess, provenance và license Apache-2.0 khớp, không nạp Qt. Test tổng hợp dùng models rỗng của conftest.
- FAIL G4 môi trường. `.\build.cmd --check` tại dev exit 1, “Missing compatible existing Python 3.12.10 x64 or PyInstaller.” Worktree thiếu .venv-build và face_recognition_sface_[private-id].onnx. Các model tracked do checkout đã có sẵn. Không copy thêm. build.cmd tạo dist mới, tools/package_windows.py verify_runtime_assets kiểm ROOT/models và verify_shared_model_layout xóa override khi kiểm resolver nhúng, cấm sidecar/link. Vì vậy chỉ đặt biến môi trường không đủ build. BLOCKED_ENV, không thấy packager hồi quy. Nếu cần EXE, QC duyệt riêng phương án DEV trỏ kho chung có kiểm pin và layout trước G4, không lách gate.

## Provider và hai chiều Muse

- PASS orchestrator_capabilities ghi codex_[private-id], gpt-6.3-astra, reasoningEffort high, full-access. CODEX_HOME trùng homePath riêng của instance. T3 load balancing OFF. Cockpit auto-switch ON, while-running ON, primary/secondary 10%/5%, refresh Codex 2 phút, chung 10 phút, selected_accounts 5. CLI refresh on switch OFF. Không thay cấu hình. Chỉ dùng metadata được lọc, không in credential.
- **FAIL nếu trông cậy tự chuyển thread.** Nhật ký Cockpit ghi tài khoản số 1 (codex_60…) vào home [private-id] lúc 16:42:24 ngày 27. Mẫu quota lúc 01:31:29 ngày 28 còn 9%/81% (5 giờ/tuần), reset ngắn 04:31:20. Khi còn 10% lúc 01:27:24, Cockpit thực sự đổi sang số 3 (codex_27…) lúc 01:27:33, chỉ ghi home của provider mặc định codex. Registry đã bind số 3. Mtime của home [private-id] không đổi. Ba home riêng dưới T3, không phải chỉ ~/.codex. Không có bằng chứng thread nhận tài khoản mới.
- Dự phòng codex có Astra trong catalog, phiên T3 từng ready nhưng chưa chứng minh credit hoặc khả năng chạy sau đổi. codex_[private-id] có cấu hình, orchestrator không báo dùng được cho child. Các provider khác không được xác nhận chạy đúng Astra. Các mẫu số 2/3/4 là 100/100 từ 11:22 ngày 27, số 5 là 0/58 từ 10:21, đã cũ. Không kết luận tài khoản nào hiện hết credit hoặc hỏng từ các số này. Không thử gọi model tính phí. Nếu quota ngắt, không giả định failover hay tự resume. Muse kiểm tra quota mới và MCP tại instance đích, chỉ tiếp tục đúng model/high/full-access khi được phép, hoặc chờ reset. Đảm bảo lượt cũ đã dừng, đọc checkpoint, Git/diff và receipt, tiếp tục mốc dang dở trên chính worktree, không chạy lại gate xanh và không tự đổi provider.
- PASS localhost 127.0.0.1:18610 /healthz HTTP 200 status ok, /readyz HTTP 200 status ready. MCP ask_muse có trong config của CODEX_HOME hiện tại và callable, danh sách MCP cấp environment T3 trống. Không đọc khóa, cookie hay tài khoản bridge.
- PASS một lần ask_muse mode=plan từ 01:24:36 đến 01:27:08, 152 giây. Muse ủng hộ tách builder/finalizer, một quyền nặng và cập nhật có điều kiện job/attempt, **chưa đủ căn cứ GO trọn đêm**. Lo mất tiến độ, đói queue, timeout pause, alias, lẫn ledger, crash sau commit, lịch sử hủy giả và thiếu môi trường. Đã đưa vào A–G, gates Q1–Q6 và ba câu hỏi. Giữ mặc định chia giai đoạn an toàn, hỏi riêng nhu cầu EXE vì có blocker thật. Đây là phản biện, không phải GO.

## Biên nhận và tiếp tục

01:34:36 · PASS kiểm liên kết nội bộ, git diff --check và git diff --cached --check. Chỉ bốn tệp kế hoạch, LF cả index và worktree. Không sửa Python.

G0 targeted theo yêu cầu, HEAD 46d0179, cwd dev, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, TEMP/TMP riêng, subprocess timeout 60 s. Biên nhận trực tiếp tại đây, không có XML riêng cho P0.

```text
python -B -m pytest -q -p no:cacheprovider tests/unit/test_refilter_parity.py::test_snapshot_detects_decision_drift tests/integration/test_refilter_commit_parity.py::test_commit_reopen_and_cancel
2 passed in 1.31s, exit 0, 0 skipped
```

Fixture hai ảnh giả và SQLite tạm. Không kiểm inference/queue. CODE NOT_STARTED, TARGETED_CHECKS BASELINE_PASS, Q1–Q6 NOT_RUN, BUILD NOT_REQUESTED, GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED. Chủ chạy theo G5, AI đối chiếu log có run ID. Rủi ro chính là lẫn phiên, commit kép, chiếm lane và sai diff. Bước kế là Muse QC vòng 2, ghi câu trả lời và GO rõ phạm vi UI/semantics, kiểm lại Git và quota rồi P1. Không có GO thì dừng ở tài liệu.
