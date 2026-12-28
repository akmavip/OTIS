# Phase 6 · Kiểm tra nhãn, lỗi đầu vào và vùng mặt nghi vấn

27/12/2026 · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · mốc so sánh `e8ccd77` trên `overnight/2026-12-27-quality-perf`.

[Hợp đồng](../engineering-contract/00-START-HERE.md) · [Kế hoạch](PLAN-V2.md) · [Phạm vi và checkpoint](EVIDENCE-LOG.md) · [Phiên RAW gốc](RAW-576-SETUP.md)

**Kết quả** — 13/13 kiểm thử tập trung đạt. Replay Fit đổi **0/576** quyết định. Sửa cách hiển thị 240 ảnh Dự phòng và lý do của 12 ảnh khác. Giữ nguyên bộ nhận diện, chính sách chọn ảnh, trần Duyệt và tùy chọn nâng ảnh mời bàn. Không build, không cập nhật Drive hay EXE. Bằng chứng cục bộ bên dưới nằm trong `build/overnight-20261227/phase6-qc/`, ngoài Git.

## 1. A263 và ba vùng có tín hiệu tương tự

Đối chiếu ảnh xem trước với vùng từ snapshot chỉ đọc bằng `faces.py` và `facesbefore.log`. Tọa độ theo ảnh đã xoay đúng chiều, chuẩn hóa theo chiều rộng và chiều cao. Cột sáng và nét lần lượt là `luma` và `normalized_face_blur`. Snapshot không có điểm tin cậy dạng số của detector.

| Ảnh | Vùng / số vùng | x, y, rộng, cao | Sáng | Nét | Quan sát | Quyết định hiện tại |
|---|---|---|---:|---:|---|---|
| A246 | face-0 / 3 | 0.0865, 0.2885, 0.1053, 0.0796 | 0.4858 | 0.026451 | Người nữ mờ phía sau, bên trái | Duyệt · BLUR |
| A263 | face-0 / 1 | 0.2052, 0.0056, 0.2802, 0.2044 | 0.1266 | 0.036980 | Nền tối phía trên bó hoa, nhận nhầm mặt | Duyệt · BLUR |
| A274 | face-1 / 3 | 0.5966, 0.5146, 0.0995, 0.1710 | 0.2799 | 0.021282 | Người nữ ngồi nghiêng bên phải, mặt mờ | Duyệt · BLUR |
| A276 | face-2 / 3 | 0.7430, 0.5932, 0.0556, 0.1040 | 0.3787 | 0.118091 | Người nam mặc đồ tối phía dưới bên phải, chỉ đối chiếu thumbnail | Đạt · FACE_REGION_UNCERTAIN |

Cả bốn vùng có tín hiệu UNCERTAIN. `VALID` chỉ xác nhận hình học các mốc. `eye_status` và `match_confidence` đều UNKNOWN. Tỷ lệ `foreign_fraction` ở mắt, mũi và miệng bằng 1.0 cho cả A246, A263, A274. A276 có hai mắt 1.0, mũi 0.767 và miệng 0.878. Điều kiện hình học của `_uncertain_detection` không chứng minh có mặt thật.

A246 và A274 có điểm nét thấp hơn A263 dù có người thật. Một vùng nhận sai duy nhất chưa đủ để lập ngưỡng sáng hoặc loại ảnh chỉ có một vùng. **Hoãn thay đổi detector**. Giữ câu hỏi xác minh vùng mặt từ Phase 5 cho A263. Nếu đánh giá lại, cần thêm mẫu mặt thật trong bóng tối và nền tối không có người, gồm cả chân dung một người. Bốn ảnh trên là ca đối chứng. Không ảnh nào đổi nhóm.

## 2. Lỗi đầu vào và xuất ảnh

Dùng `edges.py batch1` trước sửa và `verify.py batch2` sau sửa, lưu `batch1.log` và `batch2.log`. Mỗi lần có thư mục APPDATA, LOCALAPPDATA, TEMP, TMP và OTIS_CULLING_MODELS riêng. Chạy `SourceScanner.scan`, `to_legacy_assets`, `analyze_asset`, lưu hai phiên bằng `record_run` rồi mở lại bằng `load_run_snapshot_readonly`. Thử dịch vụ sao chép riêng trên tệp giả qua `prepare_copy_plan` và `VerifiedCopyService.commit`, độc lập với điều kiện chọn ảnh trong UI.

| Ca tái hiện | Trước sửa và kết quả nghiệp vụ | Thay đổi hiển thị / kiểm tra sau sửa |
|---|---|---|
| JPG rỗng và JPG hỏng có đầu FF D8 | Cả hai UNREADABLE, IMAGE_READ_FAILED, có thể thử lại. “Không đọc được tệp nguồn.” đã rõ nhưng trạng thái “Chưa duyệt” gây nhầm. | Hiện “Chưa đo được” khi có kết quả kỹ thuật. Giữ lời giải thích và quyền thử lại. |
| ARW rỗng và ARW hỏng | Cả hai UNSUPPORTED, RAW_PREVIEW_UNAVAILABLE. “RAW không hỗ trợ” quy nguyên nhân cho định dạng dù tệp có thể hỏng. | “Không đọc được RAW” và “Không đọc được ảnh RAW. Kiểm tra tệp gốc và bộ giải mã.” Lưới và xem lớn giữ nhãn cũ nếu thiếu chẩn đoán tương ứng. |
| Thiếu model | Thư mục model trống, đường dẫn task thiếu. Kiểm tra trước khi chạy chặn với 7 mục MISSING gồm face, dino, yunet, blink, pca, pose, hand. Thông báo gốc MODEL_HEALTH_BLOCKED kèm JSON dài 1.950 ký tự. | Hộp lỗi giải thích mô hình bắt buộc chưa sẵn sàng và hướng dẫn kiểm tra bộ cài, thư mục models. Giữ nguyên chẩn đoán trong last_error. Gọi riêng analyzer với provider thiếu trên 3 JPG hợp lệ vẫn giải mã OK, trả UNAVAILABLE, “Chưa kiểm tra được mặt và mắt”, có thể thử lại. |
| Thư mục đích cấm ghi | ACL NTFS tạm từ chối tạo tệp và thư mục con. Preflight trả DESTINATION_NOT_WRITABLE, không ghi. | “Không thể ghi vào thư mục đích. Kiểm tra quyền ghi hoặc chọn thư mục khác.” Giữ mã lỗi. Đã khôi phục và so khớp SDDL. |
| Cùng tên ở hai thư mục | Hai tệp Ảnh đẹp.JPG trong Nhà gái và Nhà trai có ID khác nhau. Sao chép giữ hai thư mục, COMMITTED 2, hash đích khớp. Lần hai bị chặn DESTINATION_EXISTS. | Báo đã có tệp cùng tên, hướng dẫn đổi đích, không ghi đè. CASEFOLD_DESTINATION_COLLISION có diễn giải riêng, chỉ thử bằng ngoại lệ giả. Mã chưa biết giữ nguyên. |
| Đường dẫn tiếng Việt 288 ký tự | Quét, đọc, lưu và mở lại đúng đường dẫn. Sao chép COMMITTED 1, hash đích khớp. | Không cần sửa. Kết quả giới hạn ở cấu hình Windows đã thử. |

Các lời gọi không Qt đều kết thúc. Sau các bước kiểm tra, lỗi và sao chép, **7/7 hash nguồn giả giữ nguyên**, cả hai phiên mở lại đủ 5 JPG và 2 RAW với đúng ID, trạng thái và đường dẫn. Không phát hiện treo hoặc mất phiên ở các bước này. Chưa kiểm vòng đời cửa sổ hay khả năng phản hồi của GUI.

## 3. Mã không dùng và trùng lặp

`scan.py` và `scan.log` đối chiếu 28 tệp Python trong `git diff 2ac045e e8ccd77 -- src`. Không thấy tên hàm mới hoặc sửa chỉ xuất hiện một lần trong các tệp Python do Git theo dõi. Không thấy thân hàm trùng AST hoàn toàn dài từ 6 dòng có ít nhất một hàm trong phạm vi sửa. Kiểm tra này không kết luận được về lời gọi động hay hai đoạn chỉ giống một phần. Không xóa hàm. Bỏ import `needs_review` khi chuyển các nhãn sang dùng chung `_display_disposition`.

## 4. Nhãn trên các màn hình chính

Rà đường gọi của lưới, danh sách, chi tiết, xem lớn, so sánh, bộ lọc, lịch sử và hộp xuất. Dùng dữ liệu giả và đối chiếu chuỗi trả về trên snapshot 576 ảnh, chưa mở Qt.

- **240 ảnh Dự phòng** có kết quả nhị phân giống Bỏ. Trước sửa, danh sách, so sánh và giải thích lần lượt hiện “Bỏ”, “BỎ · Máy loại”, “Bỏ tự động”. Đọc lý do cuối `KEEP_BUDGET_RESERVE` để hiện “Dự phòng” và “DỰ PHÒNG · Tự động”. Kiểm tra cả chọn tay giữ/bỏ, Bỏ do BLUR còn dấu dự phòng cũ và Duyệt vì tư thế. Không thay dữ liệu lọc hoặc xuất.
- **12 ảnh khác** có mã lý do chưa dịch ở phần giải thích hoặc bộ lọc. Sau sửa, các lựa chọn lọc trên phiên này không còn mã thô. `labels.csv` lưu 252 dòng thay đổi trình bày.

| Lý do | Ảnh | Diễn giải |
|---|---|---|
| TABLE_COVERAGE_REVIEW | A273, A558, A560, A561, A565, A569, A571 | Ảnh mời bàn cần kiểm tra |
| GROUP_EDGE_REVIEW | A369, A511 | Kiểm tra người ở mép ảnh nhóm |
| TABLE_COVERAGE_CLEAR_GROUP | A572 | Ảnh mời bàn có chủ thể rõ nét ở giữa |
| SHOOT_CONTEXT_REDUNDANT | A098, A206 | Ảnh dư cùng cụm chụp đã xác minh, bổ sung ở bộ lọc |

Giữ “Giữ lại” cho hành động Đạt và “Cần duyệt” cho Duyệt. Lịch sử thiếu chỉ mục dùng “Bỏ + dự phòng”, hộp xuất gộp “ảnh bỏ và dự phòng” đúng với dữ liệu gộp. “COPY” và “journal” còn khó hiểu nhưng cần thống nhất cách gọi ở luồng xuất và khôi phục trước khi đổi.

## 5. Kiểm thử và đối chiếu

- `red.xml` ghi 6 lỗi trên 7 ca ban đầu, gồm hai sai nhãn và bốn ca thiếu mô-đun thông báo. `green.xml` ghi 12 ca đạt. Lần cuối `final.xml` ghi **13 đạt, 0 lỗi, 0 bỏ qua**. Dùng Python trong .venv-build, PYTHONPATH đặt thành `src;tests/unit`, tắt tự nạp plugin pytest.
- Lệnh tập trung `python -B -m pytest -p no:cacheprovider -q tests/unit/test_qc_presentation.py tests/unit/test_v7_comparison_status.py tests/unit/test_transfer_plan_preflight.py --tb=short --junitxml=build/overnight-20261227/phase6-qc/final.xml`.
- `replay.py checked` và `replaychecked.log` dùng phiên thử `[private-id]` từ Setup `100cede`. Đối chiếu hash báo cáo gốc, dùng bản dữ liệu tách rời, 411 ứng viên, `PreviewBudget.try_fit` ở 25–30%. Lần đầu công cụ cục bộ nạp mô-đun cũ thiếu đăng ký trong sys.modules, đã sửa công cụ và chạy thành công.
- Đối chiếu kết quả và lý do, final_action, final_reason, dấu dự phòng, nhóm, đại diện, ảnh thay thế, lựa chọn tay và bảo vệ ghép. **0/576 khác biệt, danh sách ảnh lật rỗng.** Giữ 172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ. Đủ điều kiện xuất 172. Đây là replay dữ liệu đã đo, không chạy lại suy luận toàn bộ album.

**Trạng thái** — CODE_COMPLETE · TARGETED_CHECKS_PASS · NO_BUILD · GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS NOT_TESTED · PERFORMANCE_EVIDENCE NOT_TESTED.

Chủ nghiệm thu trên bản có thay đổi khi có đợt build được duyệt. Đối chiếu Dự phòng với Bỏ trên cùng ảnh qua các màn hình, kiểm tra A263, lỗi RAW, thiếu model và đích cấm ghi, sau đó mở lại phiên và đối chiếu log. Bản đã phát hành trên Drive giữ nguyên.
