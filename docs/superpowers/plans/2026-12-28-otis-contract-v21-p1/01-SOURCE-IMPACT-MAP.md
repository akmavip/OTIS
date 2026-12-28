# Biên thay đổi dự kiến

| Nhóm | Vị trí | Bảo vệ |
|---|---|---|
| EDIT quy chuẩn | AGENTS, contract, docs/architecture, CURRENT_STATE, mục lục, CONTRIBUTING, tools/check_quality.py và hồ sơ này | Một nguồn quy tắc, giữ các D-ID cũ, không sửa biên nhận cũ |
| R12 | app.SessionStore.load_settings/save_settings/bind_settings, MainWindow.save_destination_root và _commit_settings | Không lấy mặc định để ghi đè cấu hình lỗi. Giữ mặc định lần đầu và transaction |
| R13 | SPEC 01/03, hướng dẫn và tài liệu riêng tư | storage/maintenance.py READ_ONLY. Không đổi hạn lưu |
| R15 | core, storage/session_catalog, workflows/reclassify, desktop/review_filters và transfer_dialog | Xác minh nguồn sinh bản ghi trộn trước. Chỉ sửa có căn cứ, giữ workflow cũ |
| R01 | storage/folder_queue.FolderQueue.cards và Card, desktop/folder_queue_panel.QueueSession.refresh và QueuePanel.render | Tách phạm vi lô đang hoạt động khỏi lịch sử. Không đổi _finish, DB, outbox hay điều khiển hủy |
| EDIT kèm theo | tests non-Qt liên quan, docs/RISKS.md và tài liệu hành vi | Ghi bằng chứng từng phần, cập nhật map trước khi mở rộng |

## G1 · Biên đã kiểm tra

- D033–D035 dự kiến áp dụng qua AI-DEVELOPMENT, AGENTS, 00/04/06/07/08/09/10, mục lục docs và plans, README, CONTRIBUTING, CURRENT_STATE, CHANGELOG, SPEC 06, tools/check_quality.check_documents. Giữ hồ sơ cũ. Không nâng bản ứng dụng.
- R12 EDIT app.SessionStore._settings_payload, bind_settings, load_settings, save_settings và kiểm tra trước ghi. Lưu đích qua GeneralSettingsDialog, lưu Gu qua profile_editor, lọc lại qua _commit_settings đều gọi save_settings trong transaction. Đọc mặc định để hiển thị không cấp quyền ghi. Phân biệt JSON cũ với hàng SQLite, không đụng Gu hay snapshot. Lỗi phải dừng transaction, không ghi nửa chừng.
- R13 tài liệu SPEC 01/03, SECURITY, guides/troubleshooting. Đối chiếu main → maintain → _compact_history → _expire_history. Dọn tay là đường khác.
- R15 READ_ONLY engine, decision_policy, core, reclassify, workflow_catalog.catalog_for_workflow, SessionCatalog.record_run/update_decisions/load_run_snapshot. Nếu snapshot thật trên nguồn giả có fingerprint qua được ghi/mở và lệch quyết định, EDIT review_filters.select_export_records và TransferPlanDialog._target_changed. So theo ảnh tại _selection trước preview và _decision_matches trước COPY. Chặn khi mâu thuẫn, không diễn giải lại v2, không sửa lượt cũ.
- R01 EDIT FolderQueue.cards và QueueSession.refresh. Chiếu theo batch_id có việc unfinished ngay trong truy vấn, giữ Card và QueuePanel.render nếu không cần sửa. Dùng cùng tập cho hai bộ đếm và lỗi. Giữ ưu tiên phục hồi, giữ cards mặc định, lịch sử, outbox, hủy và tóm tắt. Không dùng tất cả lịch sử làm mẫu số.
- EDIT tests/regression/test_p1_*.py, SPEC 01/02/03/06, guides, reference/settings và RISKS. READ_ONLY phần còn lại, gồm ngưỡng, model, worker, quyết định tay, cache và chuyển tệp vật lý. Không migration. Quay lui theo từng nhóm thay đổi source nếu sai, không khôi phục bằng cách sửa DB.
