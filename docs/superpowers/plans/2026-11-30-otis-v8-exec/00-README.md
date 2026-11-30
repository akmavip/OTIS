# OTIS CULLING V8 Implementation Plan

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

> Thực thi inline với `superpowers:executing-plans` trong repo hiện tại. Yêu cầu V8 đã được owner duyệt.

**Mục tiêu** · Thu gọn giao diện, dùng Gu đang chọn cho phân tích mới và giao một candidate Windows. Base `94e10d5d7ea0d125e8e15fae870380e3c629fd01` đã khớp local và origin. Nhánh triển khai `v8/update`.

## G1 · Gu và menu lọc

- [x] `desktop/otis_actions.py` và `desktop/profile_editor.py` · Bỏ mục mở form lọc cũ và công tắc Gu. Giữ bộ chọn, hai tab Gu và các thao tác còn lại. `ProfileController.configure_run` dùng snapshot của Gu/mode đang chọn; giữ dữ liệu lịch sử và đường retry.
- [x] `otis_profiles.py` và `ProfileEditor` · Giữ factory/policy, profile đã lưu và chế độ hiện hành. Khi mở V8, bỏ qua lần chuyển Gu mặc định riêng của V7. Đưa công tắc/ngưỡng nghiêng sẵn có vào Gu và giữ tùy chọn học gu ở phạm vi toàn ứng dụng như cấu hình cũ. `SettingsDialog` vẫn phục vụ entry point legacy.

## G2 · Thư mục xuất ảnh

- [x] `desktop/general_settings.py` · Hiện đường dẫn hiện tại, Chọn thư mục, Về mặc định và Lưu. Giữ các khóa INI đang dùng để khôi phục cỡ ô, kiểu xem, nền preview và scale.
- [x] `app.py` · Ghi riêng `destination_root` qua `SessionStore` và giao dịch cấu hình hiện có. Nạp khi chuyển ảnh và khi tạo phiên mới; lọc lại giữ giá trị đích toàn ứng dụng. `TransferPlanDialog` giữ mặc định cùng cấp nguồn với giá trị `None`. Các phiên đã lưu, quy tắc tên Đạt/Bỏ, copy, source protection và recovery giữ nguyên.

## G3 · Xác minh và bàn giao

- [x] Kiểm tra AST, khoảng trắng, một lượt tự review và các kiểm tra dữ liệu non-Qt về Gu/snapshot và đường dẫn trên SQLite/thư mục tạm.
- [x] Commit theo nhóm, normal push, chạy `tools/package_windows.py` trên checkout sạch. Kiểm tra exit code, hash, nội dung package và giao EXE, build-report, README, REPORT, MANUAL_REVIEW trong `dist/v8-candidate-<build_commit12>/`.
- [x] Ghi kết quả vào [checkpoint](../../../V8_EXECUTION_PROGRESS.md). Owner nghiệm thu GUI. Giới hạn QA gồm kiểm tra mục tiêu và gói build, dùng dữ liệu tạm và toolchain hiện có.
