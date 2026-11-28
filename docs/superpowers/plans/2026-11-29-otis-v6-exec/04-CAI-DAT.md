# G4 — Hiệu lực cài đặt và fixture B4

**Requirement:** V6.10, B4; regression liên quan B2. Giữ hai mục “Thiết lập gu” và “Quyết định theo gu”. Không biến đợt này thành viết lại engine.

**Revision 4:** manifest06 là danh sách chạy duy nhất: U4c/U4d/U4e; Q2 chỉ chạy lại nếu G4 đổi settings/evidence guard đã được Q2 kiểm. Owner H10 kiểm GUI 100%. Các test khác trong bảng chỉ giúp tìm fixture/consumer, không phải yêu cầu chạy toàn file.

Giữ mặc định/fallback burst_gap_s hiện có. Thông số này vẫn chỉnh được trong gu; dùng coverage hiệu lực cài đặt chung, không thêm bộ test hoặc logic chuyển đổi mặc định.

## G4.1 — Khép đường UI → lưu → giá trị hiệu lực → engine

**Hiện trạng:** app dùng core.CullingSettings; domain/settings.py có dataclass/validator riêng. Tham số chỉ thuộc policy nằm trong decision_policy.params; snapshot_settings chỉ chép các field thật sự có ở core settings. ProfileStore lưu phần khác mặc định. classic_settings lưu cho lần quét sau; preview/apply của ProfileEditor dùng đường evidence riêng.

**Phạm vi:** profile_editor.ProfileController/Editor; app.SettingsDialog.apply và MainWindow._commit_settings/_verified_reclassification; otis_profiles; domain/settings. Các consumer bên dưới chỉ sửa khi fixture chứng minh knob không có hiệu lực hoặc bị ghi đè; không sửa vì chỉ muốn hợp nhất cấu trúc.

### Quy ước bảng mapping

- P(k): giá trị user override trong decision_profiles.payload.params[k], hoặc mặc định hiện có được ProfileStore.snapshot giải theo mode/policy. Giữ cơ chế này; snapshot của phiên chứa giá trị hiệu lực đã chốt.
- E(k): snapshot_settings(settings, snapshot) chép sang field tương ứng nếu có; nếu không, consumer đọc decision_policy.params[k]. Không bỏ field chỉ vì nó không nằm trong core dataclass.
- R(code): decision_policy.rules[code], gồm enabled/action/fallback.
- S(k): SessionStore.save_settings/load_settings → settings hiệu lực của đúng luồng; không tự thay snapshot lịch sử.
- Tên test trong bảng là REFERENCE_ONLY để tái dùng fixture/exact node; chưa xác nhận coverage runtime. Các hàng đang NOT VERIFIED. U4d dùng một witness có ý nghĩa mỗi field/rule ACTIVE, không chạy cả các file trong bảng hoặc tích Descartes của mode × rule × input.

### Mapping toàn bộ 21 tham số của gu hiện tại

| UI control / field | Validation cần có | Persisted → effective | Consumer đã định vị | Fixture/test trọng tâm |
|---|---|---|---|---|
| ProfileEditor.inputs.minimum_eye_openness; SettingsDialog.eye_threshold | Số hữu hạn .04–.35, không bool | P → E.minimum_eye_openness | decision_policy._affected_subjects/_eye_disagreement; face_observations.scene_eye_status | test_eye_votes, test_eye_tensor_and_gating, test_profile_editor032 |
| inputs.eye_sensitivity; SettingsDialog.eye | int 0–100; 0 là tắt theo mô tả | P → E.eye_sensitivity | face_observations; scene_subjects._tau; decision_policy | test_profiles_two_modes, test_otis_eye_review |
| inputs.blur_sensitivity; SettingsDialog.blur | int 0–100; 0 không xét lỗi mờ | P → E.blur_sensitivity | decision_policy; media/global_blur; workflows/reclassify | test_normalized_face_blur_and_thresholds, test_cached_reclassification |
| inputs.duplicate_sensitivity; SettingsDialog.duplicate | int 0–100; xác định rõ 0 | P → E.duplicate_sensitivity | scenes.apply_scenes; groups.DuplicateService; engine | test_burst_similarity, test_profile_editor032 |
| SettingsDialog.tilt | bool | P(tilt_enabled) → E.tilt_enabled | engine/classify_tilt; decision_policy._image_rules; reclassify | test_engine_frame_tilt, test_settings_complete |
| SettingsDialog.tilt_angle / TiltTolerance | số hữu hạn 0–90; disabled khi tilt OFF | P(intentional_tilt_deg) → E.intentional_tilt_deg | engine; decision_policy._image_rules; reclassify | test_engine_frame_tilt, test_otis_filter_settings |
| inputs.dark_warning_enabled; SettingsDialog.dark_warning | bool | P → E.dark_warning_enabled | engine exposure; decision_policy._image_rules; reclassify | test_dark_rule, test_named_policy_outcomes |
| inputs.dark_fraction | số hữu hạn 0–1 | P → decision_policy.params | decision_policy._image_rules | test_dark_rule; histogram có tỷ lệ hai phía ngưỡng |
| inputs.dark_pixel_level | int 0–255 | P → decision_policy.params | decision_policy._image_rules, histogram exposure | test_dark_rule; đổi ngưỡng pixel thật |
| inputs.cluster_min | int 2–12 | P → decision_policy.params | models/spatial_group.spatial_group | test_spatial_group |
| inputs.cluster_gap | số hữu hạn .5–10 | P → decision_policy.params | models/spatial_group.spatial_group | test_spatial_group; khoảng tách hai phía ngưỡng |
| inputs.scene_intent | natural / posed / group_camera | P → decision_policy.params | decision_policy.evaluate; effective_scene_intent → moments/ranker | test_named_policy_outcomes, test_turned_away |
| inputs.moment_style | off / strict / balanced / compact | P → decision_policy.params | scenes.refresh_scene_variants; variant_policy theo version thật | test_g04_variant_policy, test_editorial_moments033 |
| inputs.subject_scope | primary / all | P → decision_policy.params | decision_policy._affected_subjects; face_observations.selected_subjects | test_group_rank_and_manual_quota, test_g03_subject_quality |
| inputs.representative | quality / first | P → decision_policy.params | scenes.clean_portrait_preferences/refresh_scene_variants | test_rank_order, test_v3_representative |
| inputs.review_quota_percent | int 5–15; rõ mode hard/soft/none | P → decision_policy.params | review_quota.apply_review_quota/quota_strategy | test_g05_modes_quota, test_review_quota |
| inputs.burst_gap_s | số hữu hạn 1–4; UI step .5 không làm tròn timestamp | P → decision_policy.params | burst.burst_moment; variant_pair đọc ở v1 | test_burst_rule (REFERENCE_ONLY); hiệu lực giá trị tùy chỉnh trong U4d |
| inputs.keep_wide_and_close | bool | P → decision_policy.params | burst.framing_match; geometric_match/variant_pair theo version | test_burst_rule, test_g04_pair_evidence |
| inputs.allow_group_turned_away | bool; chỉ có ý nghĩa với cảnh liên quan | P → decision_policy.params | decision_policy.evaluate | test_turned_away, test_named_policy_outcomes |
| inputs.allow_posed_closed_eyes | bool; cần dấu hiệu tạo dáng hợp lệ | P → decision_policy.params | decision_policy; review_quota.face_risk | test_named_policy_outcomes, test_review_quota |
| inputs.edge_reject_min_area | số hữu hạn .01–1; cần evidence/role đúng | P → decision_policy.params | models/edge_evidence: reject_area | test_g02_edge_evidence, test_g05_edge_policy |

Không kết luận nút đã có tác dụng chỉ vì tìm thấy tên field trong source. Một consumer có thể bị nhánh mode khác chặn; fixture phải chứng minh đường hiệu lực của đúng mode.

### Cài đặt legacy, nguồn và chuyển ảnh có thể tác động kết quả

| UI / field | Validation | Persisted → effective | Consumer / giới hạn | Kiểm chứng |
|---|---|---|---|---|
| SettingsDialog.keep_policy | COUNT/PERCENT | S → core settings | core.keep_quota; MainWindow cập nhật group quota | test_acceptance_group_quota_actions; xác định mode có dùng |
| keep_count | int 1–10 | S → core settings | Theo COUNT; không giả ảnh hưởng workflow3 nếu bị scenes thay thế | test_group_quota_live |
| keep_percent | int 10–100, bước 10 | S → core settings | Theo PERCENT; inactive phải giải thích/disable | test_settings_complete, test_group_quota_live |
| recursive_scan | bool; chặn thay scope khi worker không cho phép | S → ScanOptions.recursive | SourceScanner/analyze_stream; thay scope có thể cần phân tích mới | test_source_roots_and_exif, test_settings_evidence_freshness |
| sourcebar.mode / nguồn JPG, RAW, hai root | SourceMode hợp lệ và root thật | S/run source snapshot | source_roots/scanner/pairing | test_source_options_and_advanced_hooks |
| learn_preferences | bool | S → settings | ranker/decision_policy sử dụng pitch khi bật; review learning | test_local_preferences, test_v3_studio_preferences |
| transfer_mode | COPY cho tạo giao dịch đang bị khóa MOVE | S cũ → normalized draft COPY | TransferPlanDialog/job; G3 chủ trì | test_transfer_output_settings, test_g10_copy_ui |
| transfer_target | KEEP/REJECT | S → transfer selection | TransferPlanDialog, không đổi disposition ảnh | test_otis_transfer_target |
| destination_root | đường tuyệt đối hợp lệ hoặc None | S → transfer draft | output/preflight | test_transfer_plan_preflight |
| output_keep_template | token tên gốc, tên hợp lệ | S → transfer draft | resolve output name | test_transfer_output_settings |
| output_reject_template | tương tự; token ngày theo hợp đồng hiện có | S → transfer draft | resolve output name | test_transfer_output_settings |
| Lọc theo gu/personal_enabled | bool | ProfileStore personal_filter_switch | ProfileController.configure_run → snapshot được chọn | test_profiles_two_modes, test_profile_editor032 |
| Gu đang chọn, mode, default cho lần sau | ID/version thật, mode thuộc ALL_MODES | decision_profile_default + profile snapshot | ProfileController.select/configure_run | tạo/lưu/mở lại/đổi mode/custom/history |

Góc cúi hiển thị suy ra, studio_pitch đã học và BlinkCNN tau là giá trị đọc/được tính, không giả thành knob user có thể chỉnh. Các field chỉ có trong domain schema nhưng không có control hoạt động (use_gpu, worker_count, show_face_boxes, source_file_type_preference, allow_pair_keep_both…) phải được ghi đúng tình trạng; không bật thành tính năng V6. Cài đặt tài khoản/API/appearance không phải cài đặt lọc và nằm ngoài G4.

### Mapping quyết định theo gu

Mỗi control tương ứng ProfileEditor.rule_inputs[code]: checkbox enabled, action khi đủ, fallback khi thiếu. Cả ba field phải đi qua validation → R(code) → decision_policy.evaluate; action phải thuộc tập được phép của rule/mode, không làm mất guard nguồn/technical/confirmed evidence.

| Rule code | Evidence/consumer cần chứng minh | Ca quyết định |
|---|---|---|
| EYE_UNCERTAIN | eye disagreement / evaluate | keep, review; thiếu evidence đúng fallback |
| HEAD_DOWN_EYE | scene eye/pose | keep, review theo rule |
| EYES_CLOSED | EAR + BlinkCNN và corroboration | keep/review/reject hợp lệ |
| BLUR | độ nét mặt/chủ thể hợp lệ | ngưỡng đổi có thể đổi kết luận |
| BLUR_SUSPECTED_GLOBAL | global blur warning | warning không tự thành confirmed face defect |
| DARK_IMAGE | histogram + pixel/fraction thresholds | enabled/action/fallback |
| TILT_WARNING | frame tilt + bật/tắt + threshold | hiện đang hidden trong rule editor; không tạo knob giả |
| AWAY_FROM_CAMERA | hướng nhìn + scene intent | enabled/action/fallback |
| FACE_REGION_UNCERTAIN | vùng mặt/occlusion evidence | bảo toàn giới hạn reject |
| FACE_NOT_VISIBLE | subject context, bằng chứng mặt | hiện hidden; giữ rule trong snapshot |
| POSSIBLE_OUTSIDER | spatial_group min/gap + role | không chỉ dựa bbox nhỏ |
| SIMILAR_REVIEW | finding chưa xác nhận | không tự nâng thành trùng chắc chắn |
| CONFIRMED_DUPLICATE | grouping/representative | đổi action không phá khóa Giữ thủ công |
| SAME_MOMENT | burst/variant finding, version thực | không đồng nhất với duplicate |
| FACE_CHECK_UNAVAILABLE | lỗi đo thật | technical guard và UI mô tả nhất quán |
| MOTION_BLUR | motion evidence | enabled/action/fallback |
| TURNED_AWAY | scene/group + exception | allow_group_turned_away có hiệu lực |
| EVIDENCE_UNKNOWN | thiếu evidence theo schema/mode | cautious có rule; mode không áp dụng giải thích |
| EDGE_INTRUDER | confirmed edge + role + area | không reject chỉ vì đổi UI threshold |

Tái dùng fixture của test_named_policy_outcomes/test_g05_modes_quota/test_g05_edge_policy cho U4d; không chạy cả ba file. Rule hidden/inactive giữ snapshot/guard và ghi lý do, không bật control mới để thỏa bảng.

### Các bước sửa có giới hạn

1. Kiểm một lần wiring và validation của bảng trên; phân loại ACTIVE / LEGACY_MODE_ONLY / DERIVED_READ_ONLY / INACTIVE_WITH_REASON.
2. Bổ sung validation ở trước persisted write và trước apply, không chỉ dựa range widget. Kiểm enum, finite number, bool và schema/version; bảo toàn unknown/legacy payload theo migration hiện có.
3. Tìm điểm chép/ghi đè không đúng trong phạm vi map; sửa đúng điểm đó. Không hợp nhất hai dataclass bằng refactor rộng.
4. UI hiển thị giá trị engine sẽ dùng cho mode đang chọn. Control không có hiệu lực thì disable hoặc giải thích đúng phạm vi; không để user chỉnh một giá trị rồi im lặng dùng hardcode khác.
5. Lưu gu chỉ lưu profile/default; Áp dụng cho phiên hiện tại dùng evidence verification + transaction + revision. Không thay snapshot trước khi commit thành công.
6. Save/reopen/change profile/new scan/refilter phải giữ quyết định tay, manual merge IDs và snapshot cũ. Hủy/lỗi/thiếu evidence giữ nguyên dữ liệu; thông báo thiếu nguồn, model signature, scope hoặc raw evidence đúng nguyên nhân.
7. Các path preview, classic settings và apply thống nhất điều kiện bằng chứng cần thiết. Tái sử dụng build_reclassification_contexts, không tạo bypass “UI đã xác nhận”.

**Test hành vi U4d:** fixture raw evidence hợp lệ nằm giữa hai giá trị setting; cố định rule khác; đi qua validation/persistence/snapshot thật rồi gọi consumer thật. Kiểm đúng persisted/effective value và hiệu ứng phù hợp. Không tự điền expected disposition, dùng fake engine, tải model hoặc phân tích ảnh thật. Không tạo QApplication; wiring widget được review diff và owner H10 kiểm. Nếu exact node có sẵn đã chứng minh cùng hợp đồng, thay ca NEW bằng node đó trong manifest, không chạy cả hai.

**Regression:** U4c giữ stale revision/atomic rollback; U4d kiểm giá trị tùy chỉnh được lưu và tới consumer đúng, bảo toàn manual/history khi apply. Test dispatch/freshness/save-cancel khác chỉ là REFERENCE_ONLY; mở rộng exact non-Qt node khi diff chứng minh gap theo gate01. B2/Q2 chỉ chạy lại nếu guard settings/evidence liên quan thật sự đổi.

**Nghiệm thu G4.1:** mỗi control editable có consumer/giới hạn được mô tả và bằng chứng phù hợp; không có đường lưu/apply khác giá trị engine; custom/manual/history còn nguyên.

## G4.2 — B4: fake detector theo hợp đồng crop thật

**File:** tests/unit/test_p0_cropped_landmarks.py: FakeDetector và exact node each_located_face_measured_on_its_crop_and_mapped_back; face.LocalFaceAnalyzer đọc/conditional sửa.

Chạy node gốc có timeout 30s, thu diagnostics. Fake phải phản hồi đúng các lượt crop và lượt full-frame đang có, ghi input/shape để kiểm đã đo crop. Match observations theo tọa độ tương ứng vì source sort diện tích; giữ assertion landmarks/jaw/blink và ánh xạ về ảnh gốc. Không làm fake trả thành công vô điều kiện cho mọi call. Nếu vẫn FAIL, xác định lỗi production trước khi sửa.

**Nghiệm thu:** đúng hai face/crop và mapping; fallback có nghĩa; diagnostics đúng; node B4 đạt hoặc ghi blocker thật. Không chạy model/download hay cả album để kiểm fixture này.

## Phân loại khi triển khai R4

| Trạng thái | Phạm vi hiệu lực |
|---|---|
| ACTIVE | EAR, eye/blur/duplicate sensitivity, tilt enable/angle, cảnh báo tối và hai ngưỡng histogram, cluster min/gap, scene intent, subject scope, representative, moment style, burst gap tùy chỉnh, cặp rộng/cận, hai ngoại lệ biểu cảm/tư thế và diện tích lọt khung dùng các consumer đã ghi ở trên. EAR cần độ nhạy mắt dương, ngưỡng tối cần bật đo tối, các thiết lập khoảnh khắc cần bật nhóm tương tự và tính khoảnh khắc. |
| ACTIVE có giới hạn mode | Hạn mức tùy chỉnh chỉ dùng ở chiến lược soft. Tiêu chuẩn dùng hard 10%, Thận trọng không cap. EVIDENCE_UNKNOWN chỉ có ở policy hiện hành của Thận trọng. EDGE_INTRUDER chỉ được phép Bỏ tự động với policy hiện hành và bằng chứng xác nhận. TURNED_AWAY ưu tiên tùy chọn cho phép quay lưng. |
| ACTIVE lưu riêng | Phạm vi quét, chế độ và đường dẫn nguồn, học gu khi bật gu cá nhân, gu/mode/default cho lần sau. Transfer target/đích/template phục vụ giao dịch COPY qua G3. |
| LEGACY_MODE_ONLY | COUNT/PERCENT cùng keep_count/keep_percent giữ hiệu lực trong workflow cũ. Workflow 3 chọn đại diện theo bộ và hiển thị lý do control bị khóa. |
| DERIVED_READ_ONLY | Góc cúi suy ra, ngưỡng BlinkCNN, studio_pitch đã học. |
| INACTIVE_WITH_REASON | TILT_WARNING và FACE_NOT_VISIBLE giữ rule ẩn trong snapshot. Các cờ domain không có control hoạt động giữ nguyên. Lọc tiêu chuẩn hiển thị ngưỡng đang dùng và khóa chỉnh gu cá nhân trong form cài đặt nhanh. Lỗi model bắt buộc vẫn là Chưa đo được. |
