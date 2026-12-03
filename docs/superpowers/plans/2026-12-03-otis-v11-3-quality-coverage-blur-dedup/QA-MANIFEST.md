# V11.3 — QA Manifest

Một agent. CPython 3.12.10 pinned hiện có. Phạm vi thực thi đã duyệt, NO_BUILD. P1a dùng xác nhận của owner. P1b gộp cùng bàn được hoãn. Mọi replay đọc snapshot theo run ID trong [bằng chứng](02-FEASIBILITY-AND-EVIDENCE.md) và ghi receipt mới ở thư mục build. Không chạy source album hoặc GUI bằng automation theo plan này.

| Selector / witness | Trigger và dữ liệu | Ngân sách | Trạng thái |
| --- | --- | --- | --- |
| Đọc SQLite bằng `SessionCatalog.load_run_snapshot_readonly`, join trace theo `RUN_COMMITTED` và join `asset_id`; chạy hai hàm blur cũ trên số đo đã lưu | G0/G1 authoring, RAW 576 đã lưu. So hai ảnh đại diện rung; đối chiếu lý do và các cặp tiên phong | Bounded đọc metadata, không decode, không benchmark | OBSERVED_BASELINE |
| `git -c core.whitespace=cr-at-eol diff --check`, AST changed Python; review theo 07 | G3 sau source patch, một lượt cuối | 30s | VERIFIED, AST 15 tệp |
| Gộp ảnh theo từng bàn | P1b, nhãn bàn và ảnh đại diện | Theo phạm vi khi owner duyệt | DEFERRED_OWNER |
| `tests/unit/test_v11_3_quality.py::test_severe_raw_motion_requires_corroborated_regions`, `tests/unit/test_global_blur_review_warning.py::test_flat_dark_and_linear_gradient_abstain_instead_of_false_blur`, `tests/unit/test_motion_blur.py::test_sharp_main_face_vetoes_motion_and_largest_face_decides_blur` | P2. sample_193/sample_195, ít texture, ảnh sharp với foreground/background chuyển động. Giữ legacy khi thiếu phép đo hoặc version cũ | Chung 90s | 3 PASS |
| `tests/unit/test_v11_3_quality.py::test_direct_replacement_preserves_last_table_photo_and_legacy_dependencies`, `tests/unit/test_v10_lean_culling.py::test_atomic_direct_representative_and_export` | P3. Trùng có đích Đạt tốt hơn, thiếu proof, distinct content, fallback tới đích xác nhận, spares, ảnh cuối bàn, source stale, manual Keep, COPY ID, settings khác | Chung 90s | 2 PASS |
| Replay logic không Qt trên manifest nhỏ do owner xác nhận, chỉ với dữ liệu đã có | G3 sau witness. Tối đa 18 ảnh đoạn mời bàn, 8 ảnh kiểm rung và 10 cặp chân dung. Khi thiếu phép đo mới, ghi NOT_VERIFIED và owner chạy fixture thực tế khi đã có EXE | 90s, chỉ đọc catalog/cache | NOT_RUN |
| Owner GUI và lọc thực tế | Sau build nếu được duyệt. Kiểm độ phủ mỗi bàn, đôi chính, rung sample_193, cặp chân dung có ảnh thay, lý do và bộ đếm/export. Mở lịch sử cũ với hành vi cũ | OWNER | GUI_PENDING_OWNER |
| Log/hiệu năng thật | Owner chạy phiên mới cùng source manifest, Gu và phân tích fresh/cached đã ghi rõ; AI đọc run liên kết. Báo theo từng bàn, false reject, recall của ca rung đã gắn nhãn, ảnh giữ/thay, thời gian stage, số đối sánh và số lần decode | OWNER | EFFECTIVENESS_NOT_TESTED / PERFORMANCE_NOT_TESTED |
| DEV build | Owner đã yêu cầu 04/12. Dùng `build.cmd` qua supervisor, source commit sạch, shared models và EXE hash/layout | Tối đa 1200s | PENDING |

Ghi command, exit, loại dữ liệu, commit/run/build, thời điểm và receipt cho từng lệnh thật. Nếu một nhóm HOLD, chạy các node liên quan phần độc lập được duyệt. Nếu hết ngân sách D014, giữ trạng thái BLOCKED của nhóm đó và không rộng hóa QA.

- G1 execution chỉ đọc thumbnail canonical cho mẫu mời bàn và mẫu đối chứng. P1 HOLD. G3 đã chạy đúng năm node còn áp dụng khi P1 blocked, xem PROGRESS.md.

### QA P1a sau khi owner duyệt

- tests/unit/test_table_toast.py::test_suggests_only_contiguous_candidates (metadata giả). Replay riêng đọc run ngày 03/12, kiểm phạm vi gợi ý và áp logic với nhãn vai thủ công sơ bộ đã lưu.
- tests/unit/test_table_toast.py::test_role_confirmation_and_guarded_disposition, ::test_persists_confirmation_and_counts_without_rewriting_analysis (temp; không chạy Qt hay SFace thật).
- Một lệnh non-Qt gồm ba witness P1, và năm node P2/P3 có sẵn vì policy_disposition đi qua các đường đó. 8 PASS, supervisor 90 s, receipt P1-G3-targeted-final/receipt.json. Replay P1-confirmation-replay-final.json kiểm 10 ca có nhãn tay trong đoạn 26 ảnh. Chưa xác minh GUI hoặc SFace trên EXE.

### QA ngày 04/12 · DEV_CANDIDATE

- 90s cho các node trong hai tệp `test_table_toast.py`, `test_v11_3_quality.py` cùng `test_v10_lean_culling.py::test_atomic_direct_representative_and_export`. Dùng fixture nhỏ. Chỉ đọc snapshot/trace RAW 576 và đọc pixel thu hẹp cho tám witness rung, hai ảnh trong đó đối chiếu cảm biến. AST + diff. Không chạy app hoặc cả album.
- Một lần `build.cmd` qua supervisor tối đa 1200s, từ commit cục bộ đúng scope. Kiểm report, PE/SHA256, resolver trong archive và shared model inventory. GUI, hiệu quả thật và hiệu năng chờ owner.
