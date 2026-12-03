# QA Manifest — V11.2

| Bằng chứng | Trigger | Timeout | Trạng thái ban đầu |
| --- | --- | --- | --- |
| git diff --check, AST các Python đã đổi, một review source theo 07 | G3 | 30s | NOT_RUN |
| tests/unit/test_v11_2_thumbnails.py, tests/unit/test_thumbnail_lru.py | T01–T03/T08; fixture temp, cache hit qua disk, SHA companion/mtime hard negatives, cache key cho pixels phân tích, failure/cancel | 90s | NOT_RUN |
| tests/unit/test_v9_ui_export_hotfix.py::test_unified_filter_choices_and_mask và ::test_tag_exclusion_export_exact_ids_and_revalidation | F01, union mask và ID COPY; thêm đối chứng default ngay trong witness non-Qt | 90s chung cùng lệnh trên | NOT_RUN |
| tools/qa_v5.py::run_child, build.cmd --gpu-runtime; build-report, SHA256/PE và models | G4 với source commit sạch, tiến trình do lệnh sở hữu | 1200s | NOT_RUN |
| Mở History RAW/JPG, cuộn và đổi tab trong lúc đang tải; đối chiếu loading/lỗi/stale; bật Variant, chuyển tab, làm mới cùng phiên và mở phiên khác; so “Mọi ảnh” với số đủ điều kiện “Chuyển ảnh đạt” | G5 owner GUI | OWNER | GUI_PENDING_OWNER |
| Run/log thật, theo EXE SHA/source commit, run_id/settings/source manifest, thời điểm metadata, first thumbnail và HISTORY_READY, RAW/JPG, cache hit/miss nếu log có; hiệu năng chỉ kết luận khi đo được | G5 owner | OWNER | EFFECTIVENESS_NOT_TESTED / PERFORMANCE_NOT_TESTED |

Ghi selector, exit, provenance, receipt và timeout vào PROGRESS. Một lệnh pytest non-Qt, test nhập Qt/album/benchmark không thuộc manifest. D014 một witness RED và tối đa hai giả thuyết có lý do khi có lỗi. Khởi chạy build qua supervisor hiện có hoặc deadline tương đương, không chạy GUI và không tạo HANDOFF.

## Ngoại lệ được owner duyệt sau khi gỡ blocker G4

Một lượt chạy offscreen chỉ để phân tích RAW 576 và tạo cache trong AppData riêng. Scenario có bốn bước: chọn factory OTIS Ít duyệt, bật Auto theo cấu hình đã dùng cho bộ này, đặt RAW_ONLY, phân tích fresh và yêu cầu 576 snapshots. Supervisor 7200 s, verify đúng build và RUN_COMMITTED, kiểm snapshot/cache read-only sau đóng sạch. Không test GUI, không benchmark, không chạy lại album theo mặc định. Báo đường dẫn mở GUI dùng hồ sơ đã làm ấm khi có receipt.
