# V7 — Source Impact Map, R1

Repo %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; baseline f5b608d95887620841801a97ecfb948c00c7fe1e.
Paths source tương đối với src/otis_culling/. Mỗi hàng chỉ cấp phạm vi cho symbol/hành vi nêu, không cho refactor toàn file. QA chỉ theo06.

| Yêu cầu / nhóm | Hiện trạng đã đọc | Symbol được sửa | Dependency giữ nguyên / điều kiện |
|---|---|---|---|
| 01/02/03 G1 | Factory mặc định less_review; default DB lưu cùng mode; custom chỉ lưu delta | otis_profiles.py: factory_snapshot, ProfileStore.__init__/snapshot/save; NEW less_review_v7 | set_default API/transaction giữ; PARAMS và rule_actions không nới. Tự động/Thận trọng/standard rules/params bất biến. |
| 02 G1 | Validator hiểu policy_version/variant nhưng chưa hiểu recipe; quota range5..15 | domain/settings.py: validate_decision_policy | Chỉ validate marker mới type int0/1; thiếu=0 khi đọc. Không sửa range/enum/ngưỡng khác, không migration catalog hàng loạt. |
| 03 G1 | BLUR/EYES reject thiếu corroboration thành review; profile result chỉ copy5 metadata keys | culling/decision_policy.py: evaluate | _affected_subjects/_corroborated/_context_supports/raw measurements chỉ đọc. Branch mới có gate; preserve explicit review; truyền recipe/representative strategy; ignore stale quota bands ở new-less. |
| 03 G1 | quota_strategy suy từ mode, không đọc stored strategy; _resolve evaluate lại | culling/review_quota.py: quota_strategy | apply_review_quota/_resolve chỉ conditional nếu sequence test chứng minh cần; preserve hard standard, soft automatic/legacy-less, none cautious. Không đổi RISK_REJECT hay risk scoring. |
| 03 G1 | resolve_set chỉ chọn eligible keep, tất cả nhắm mắt không có rep | culling/scenes.py: resolve_set; reset keys trong refresh_scene_variants | stage_related_choices API, set_id/discovery/compare_variants/burst/static_pair/complete-link giữ nguyên. Chỉ clear derived marker ở reset; không đổi pair matching/ranker toàn cục. |
| 03 G1 | policy_disposition trả reject trước khi xử lý representative | core.py: policy_disposition | Chèn fallback đúng gate sau source/technical/manual/merge guards và trước reject. Các nhánh legacy/auto/cautious/standard không đổi. Không sửa review_outcome/identity/PhotoDecision API nếu không có witness. |
| 03 G1 | portrait_preferences chỉ nhận mắt OPEN/SQUINT_SMILE | culling/portrait_preference.py: _subjects, portrait_preferences; NEW culling/less_review.py | Signature mở rộng kw allow_closed=False; path mặc định unchanged. _tiers/.10 per subject/.04 face/.03 lighting/framing0 giữ. Closed fallback dùng whole-face, không eye crop. ranker.py chỉ đọc. |
| 01/03 G1 | Profile editor range quota5..15 và tooltip factory chưa giữ recipe version | desktop/profile_editor.py: ProfileController.update_status; ProfileEditor.fill/_mark_inactive_controls và factory-template calls liên quan | Preserve select/save/apply transaction. Không đổi thiết kế màn hình, không tự upgrade gu cũ. Quota mới disabled với giải thích đúng, không set0/clamp5. |
| 06 G2 | peer_caption chỉ tên, update trước _peer_key return | desktop/issue_presentation.py: NEW comparison_status_text; policy_explanation names; desktop/detail_dialog.py: _update_peer/_update_labels, _record_updated/_model_reset chỉ nếu peer stale | Source verification/decode/prefetch/keyboard và ảnh trái giữ. Lấy peer từ model hiện tại; status update không phụ thuộc việc decode có thay đổi. |
| 06 G2 | Scene compare names chỉ prefix/tên. _edit → _refresh → _show hiện luôn dựng lại preview. Tick _new_members nhận row cập nhật tại chỗ nhưng chỉ refresh nút Chọn. | desktop/scene_review.py: _show, _new_members và trạng thái preview/caption dùng trong hai đường đó. | Cập nhật caption qua cùng helper trên model hiện hành. Giữ preview nếu identity/crop không đổi. Giữ crop/source guards, partner selection và callbacks thao tác thật. U3 + S + owner H06. |
| 03/06 G2 | New reason có thể hiện raw code trong tag/explanation | desktop/review_filters.py: LABELS/MEANINGS/SIGN_ALIASES/POSITIVE chỉ nếu cần | Không thay category/count/index thuật toán; mapping reason mới về representative cảnh báo, warning gốc còn nguyên. |
| 04/05 G2 CONDITIONAL | Replay baseline đúng 5/5, chưa chứng minh bug production | app.py: set_manual_choice/_record_review/_record_changes/_commit_review/_refilter_preserving_selection/open_photo; photo_grid.py: refilter; desktop/review_order.py: next_unresolved_id | READ_ONLY mặc định. Chỉ sửa nếu có witness/call path rõ làm sai group/queue/count. Không thay return/revision/ledger semantics hoặc forced manual rejects cho peers. |
| 02/04/05 CONDITIONAL | Catalog đã lưu burst_v3 và policy_result trong manual review | storage/session_catalog.py: update_decisions/load_run_snapshot_readonly; desktop/review_controller.py | READ_ONLY; chỉ nếu marker thật bị rơi qua serializer, sửa whitelist tối thiểu với test persistence. Không đổi DB schema/history/lock priority. |
| 06 owner follow-up | Phiên Tự động V7 845 ảnh có 69 lựa chọn Giữ, 0 sự kiện Giữ của phiên, 69 lock có lịch sử phiên khác. Khôi phục theo asset tạo override giống thao tác hiện tại. | core.py: PhotoDecision; storage/review_locks.py, session_catalog.py: đọc provenance ledger; app.py: nguồn override ở scan/preview/live/done/group/Undo; desktop/issue_presentation.py, scene_review.py, review_filters.py; culling/scenes.py: nhãn nhiều đại diện. | Thêm nguồn provenance chỉ để hiển thị, không đổi DB schema, quyết định, lock, transaction, history hoặc filter keys. Witness U3 existing node đọc archive/ledger và Undo. R.manual kiểm reuse backend sau đổi loader. |
| 06 owner follow-up | AnalysisCheckpointStore._encode dùng asdict(record) và v6 giải mã bằng PhotoDecision(**decision). Field provenance chỉ dùng lúc hiển thị. | storage/analysis_checkpoints.py: _encode bỏ đúng field transient mới. | Giữ format checkpoint và cache key. U3 existing node kiểm decode payload không chứa provenance UI. |
| QA | Có watchdog/runner V6 dùng được và portable Python | tools/qa_v5.py, qa_v6.py READ_ONLY; NEW tools/replay_v7_review.py | Bootstrap chỉ là file trong QA campaign ngoài repo, không tạo qa_v7 framework hoặc test lại watchdog không đổi. |
| Build | Packager có verify Python3.12.10/pins/hash/provenance | tools/package_windows.py / OTIS_CULLING.spec READ_ONLY | Dùng lại bootstrap PowerShell đã PASS; không sửa packager/model loader để vượt gate. |

## Test files được chạm

- Reuse/extend đúng nodes: tests/test_decision_profiles032.py; tests/unit/test_profiles_two_modes.py.
- NEW tests/unit/test_v7_less_review.py; NEW tests/unit/test_v7_comparison_status.py.
- Reuse exact automatic quota node tests/unit/test_review_quota.py.
- Chỉ đọc fixture tests/unit/v3_records.py; không tạo fork fixture/engine giả.
- Tên trong bảng không cấp quyền chạy toàn file. Manifest06 liệt kê selectors chính xác.

## Gate mở rộng và điều kiện dừng

Trước conditional edit ghi một hàng requirement → symbol → evidence/call path → thay đổi nhỏ nhất → exact regression. Đó là quyết định triển khai trong scope, không phải xin phép lại. Thay grouping/threshold/model/cache/DB migration khác yêu cầu đã chốt thì dừng phần phụ thuộc và báo owner; tiếp tục việc độc lập.

Đạt requirement + receipt đúng footprint + diff đúng map thì commit/push/checkpoint và đi tiếp. Không cleanup/refactor ngoài scope. Không sửa tài liệu lịch sử V6 để hợp thức hóa V7; mọi ruling V7 nằm ở checkpoint V7.
