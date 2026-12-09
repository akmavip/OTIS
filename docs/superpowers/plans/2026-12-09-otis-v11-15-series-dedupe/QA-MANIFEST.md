# v11.15 QA manifest (LEAN)

| Check | Khi nào | Giới hạn | Trạng thái | Phủ |
|---|---|---|---|---|
| `py_compile` các file đã đổi | Mỗi batch | ≤ 60 s | PASS (11 file) | Cú pháp |
| `git diff --check` + đếm CR | Mỗi batch | ≤ 30 s | PASS (CR=0) | Whitespace/CRLF |
| `pytest tests/test_keep_series_logic.py -q` | Sau Task 1–4 | ≤ 120 s | PASS (20) | B1, B2, N1–N6, chữ UI |
| Fence `tests/test_keep_session_logic.py tests/test_keep_budget_logic.py tests/test_keep_budget_v2_logic.py tests/integration/test_editorial_disposition.py tests/unit/test_v10_lean_culling.py tests/test_v9_phase2_contracts.py` | Sau Task 4 | ≤ 180 s | PASS (109 cùng test mới, 4 subtests) | Ngân sách v1–v4, gu, V10, disposition |
| **EX-01** replay chỉ đọc: script trong scratchpad gọi `apply_keep_budget` với gu v5 trên record nạp bằng `SessionCatalog.load_run_snapshot_readonly` từ **bản sao** `sessions-v3.db`, với `IdentityRun(cached_only=True)` trên **bản sao** checkpoint DB (preview V10). Run `[private-id]`, `[private-id]`, `[private-id]` | Sau Task 3 | ≤ 10 phút tổng | OBSERVED (B3 đạt; xem PROGRESS) | B3; số Đạt từng album; `look_*` phủ |
| DEV build `build.cmd` + build-report | Sau commit | ≤ 15 phút | PASS (`b945b57`, ~2,5 phút) | D002/D003 |
| Owner GUI: ô series, nhãn trần, chữ chi tiết, Lọc lại 3 album | Sau build | Owner | GUI_PENDING_OWNER | B4 |
| Owner real-run logs: `KEEP_BUDGET_SUMMARY` v5 của run mới | Sau khi chủ chạy | Owner + AI đọc | EFFECTIVENESS_NOT_TESTED | Số series, MOMENT/SERIES, `look_missing`, thời gian |
| Owner performance: `look_ms`, `series_ms`, `elapsed_ms` | Sau khi chủ chạy | Owner + AI đọc | PERFORMANCE_NOT_TESTED | Chi phí pass mới so với `session_ms` v3 |

EX-01 không ghi vào AppData, chỉ dùng bản sao trong scratchpad. Code mới không đọc ảnh gốc; bộ xếp hạng có sẵn (`portrait_rank` → `moments._read_preview`) có mở ảnh nguồn ở chế độ chỉ đọc, như ở v3. Không chạy Qt, không chạy full suite, không chạy lại album.
