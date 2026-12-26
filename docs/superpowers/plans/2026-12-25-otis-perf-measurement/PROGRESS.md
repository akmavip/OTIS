# Điểm tiếp tục • Đo OTIS 576 RAW

[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · `PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD`
[Hướng dẫn](00-README.md) · [QA](QA-MANIFEST.md) · [Phiếu đo](PHIEU-DO.txt)

## G0 và G1

Đã đọc AGENTS.md, hợp đồng 00–07, kế hoạch, phạm vi, QA và tiến độ của `2026-12-25-otis-raw-review`. Repo duy nhất `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. `v9/update` theo `origin/v9/update` tại `e70a7a75c1040c3fe35d68dbee9202e04c73161a`. Mốc này chưa bao gồm thay đổi cục bộ, không dùng riêng HEAD làm định danh bản chạy.

Có sẵn 8 tệp đã sửa trong `src/otis_culling` gồm `app.py`, `desktop/general_settings.py`, `desktop/otis_actions.py`, `desktop/otis_shell.py`, `desktop/review_filters.py`, `performance/analysis_pool.py`, `performance/perf_planner.py` và `photo_grid.py`. Các mục chưa theo dõi trước đợt này gồm thư mục kế hoạch raw-review, `src/otis_culling/diagnostics/readable_log.py` và `tests/unit/test_raw_review.py`. Giữ nguyên. Không chuyển nhánh hoặc tạo worktree theo đề xuất cũ.

| Đường đi đọc để lập kế hoạch | Tác động và kiểm soát |
|---|---|
| `run_source.cmd` → `launch.py`, `.venv-build\Scripts\python.exe`, `models/` | READ_ONLY. Dùng chung mô hình của repo. Xác nhận tệp và thư mục có mặt. Chưa kiểm tra chạy mô hình hay build mới. |
| `GeneralSettingsDialog` → `save_destination`, menu `analyze_fresh` → `start_analysis` | READ_ONLY. Chủ máy lưu lựa chọn giữa các lượt, có thể tạo lịch sử, log và cache mới. Chụp và khôi phục thiết lập ban đầu. |
| `OrderedAnalysisPool`, `LanePlan`, `CpuFeedback`, `ThroughputWindows` | READ_ONLY. Kiểm tra thay đổi tài nguyên trong nhật ký, không suy số lane bận từ trần. |
| `diagnostics/timing.py` → `ui_checkpoint`, `diagnostics/readable_log.py` | READ_ONLY. Khớp ID từng phiên. Giữ nhật ký cũ và tệp lỗi. Không thay chi phí ghi log. |
| Thuật toán, gu, chế độ cũ, ảnh, chuyển ảnh, cơ sở dữ liệu và đóng gói | READ_ONLY hoặc không áp dụng. Không thay ý nghĩa quyết định, không sửa, xóa hoặc chuyển dữ liệu cũ. |

## G2–G6 và trạng thái

- G2 chỉ tạo `00-README.md`, `PHIEU-DO.txt`, `QA-MANIFEST.md` và `PROGRESS.md` trong thư mục kế hoạch này. Hoàn tác tài liệu nếu cần bằng cách bỏ riêng phần tài liệu mới sau khi giữ phiếu đã điền. Không thao tác với mã và dữ liệu của chủ máy.
- G3 `CODE=UNCHANGED_THIS_TASK`. Kiểm tra tĩnh tài liệu theo QA. Không có nhóm mã thay đổi cần AST hoặc test. Không chạy Qt hay album.
- G4 `BUILD=NO_BUILD`. Nếu sau này cần DEV, kiểm tra lại `tools/package_windows.py`, mô hình tham chiếu `repo/models` và không sao chép thư mục mô hình cạnh EXE. Nếu vi phạm thì `BUILD_BLOCKED_CONTRACT`.
- G5 `GUI_PENDING_OWNER` · `EFFECTIVENESS_NOT_TESTED` · `PERFORMANCE_NOT_TESTED`. Chờ A1/B1. Chưa có bằng chứng mới. Khóa lane, phát lại finalize và kiểm JPG cần công cụ được duyệt. G6 chưa có yêu cầu đóng gói bàn giao, commit hoặc push.

**Tiếp tục** — Đọc lại AGENTS.md và hợp đồng 00/01/02/03/06/07, kiểm tra đúng cây nguồn và kế hoạch này. Nhận phiếu hoặc hai tên tệp từ chủ máy. Chỉ đọc các phiên tương ứng theo QA, trả bảng A/B, kết luận có điều kiện và phép đo kế tiếp. Khi thiếu log hãy xác minh lượt hiện có trước khi đề nghị chạy thêm.

## Biên nhận G3 • Chỉ tài liệu

`TARGETED_CHECKS=DOCS_ONLY`. Các lệnh kiểm tra thoát 0. `git diff --check` và đọc riêng bốn tệp mới bằng Python -B xác nhận UTF-8, dòng, liên kết nội bộ, thứ tự mã lượt trong bảng và phiếu, đường dẫn bản nguồn và thư mục thử. Đoạn PowerShell liệt kê nhật ký đã trả về đúng kiểu tên tệp chính. Kiểm tra công thức bằng trace lịch sử `run576-v1120-fix/localappdata/OTIS_CULLING/diagnostics/v9-[private-id].jsonl` cho 576 ảnh, T 519,250 giây, P 403,857 giây, V 17,725 giây, G 0,000 giây, F 94,565 giây và H 3,103 giây. P tính từ lần bấm nên khác nhẹ mốc từ ANALYSIS_START. Không có kết quả đo mới từ chủ máy.
