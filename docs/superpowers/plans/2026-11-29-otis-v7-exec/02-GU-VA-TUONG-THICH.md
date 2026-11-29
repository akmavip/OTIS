# V7 G1 — Gu, tương thích và đại diện tốt nhất

Đọc cùng Task1/Global Constraints ở00. Test/deadline chỉ ở06. Các interface dưới đây là thiết kế cần triển khai, chưa phải API V7 đã tồn tại.

## 1. Default khởi động: migration một lần

factory_snapshot() mặc định automatic. ProfileStore.__init__ giữ transaction hiện có, tạo/đọc marker otis_v7_default_automatic_v1 trong ui_migrations theo schema đang dùng; standalone ProfileStore phải hoạt động khi SessionCatalog chưa tạo bảng này.

| Trước migration | Sau migration |
|---|---|
| Chưa có default | Tạo automatic; tiếp tục giữ params của cấu hình previous đã chỉnh bằng custom profile như cơ chế cũ |
| Default đúng (otis, less_review), chưa có marker | Chỉ đổi mode của default slot sang automatic |
| Default custom hoặc mode khác | Giữ nguyên |
| Đã có marker; user sau đó lưu less_review/cautious làm default | Giữ lựa chọn ấy, không reset mỗi startup |

Default slot và marker commit cùng transaction; failure rollback cả hai. Không sửa personal_filter_switch, full snapshots lịch sử hoặc payload custom. Không suy đoán được default less_review cũ là chủ động hay mặc định: migration một lần cho đúng factory slot là lựa chọn owner đã chốt. UI bật/tắt gu dùng default đã lưu; chọn mode tạm thời và lưu default vẫn là hai hành động hiện có.

## 2. Version recipe riêng, không lấy profile.version làm schema

- Thêm less_review_policy_version là int 0 hoặc1; bool/giá trị khác không hợp lệ. Thiếu marker khi đọc =0. Version1 chỉ hợp lệ với policy_version=1.
- factory_snapshot(mode="automatic", *, policy_version=1, variant_policy_version=0, less_review_policy_version=None): None tạo recipe1 với policy1, recipe0 với policy0. Truyền0 để dựng template cũ; không âm thầm biến explicit0 thành1.
- less_review_v7(policy)->bool trong otis_profiles.py: policy_schema=1, mode=less_review, recipe=1. Consumer còn phải ở workflow3; helper này không thay guard workflow.
- Factory mới có thể mang marker1 ở automatic/cautious/standard để custom tạo từ những mode đó đổi sang less_review dùng đúng recipe. Marker ngoài less_review không đổi rules, params hoặc quyết định.
- ProfileStore.snapshot custom lấy marker từ payload, mặc định0; save/delta/duplicate dùng template cùng policy_version, variant_policy_version và recipe. Persist marker trong overrides; gu cũ đọc/lưu/đổi mode vẫn0.
- Full decision_policy trong run history độc lập với catalog gu. Không resolve lại history theo factory mới.
- evaluate truyền marker và params.representative thành policy_result.profile.representative_strategy. Consumer phía core không có settings phải có đủ gate; missing metadata = legacy, tuyệt đối không bật fallback.
- Không đổi PARAMS, rule_actions, profile.version concurrency token, variant default0 hoặc schema khác.

U1 bảo vệ migration, round-trip old/new/custom/history và validation. Không cập nhật expected rules của automatic/cautious chỉ để test xanh.

## 3. Factory Ít duyệt recipe1

Tất cả rules đang tồn tại vẫn dùng enabled=True, fallback=keep và tên/range/params cũ. Không bổ sung EVIDENCE_UNKNOWN vào các mode vốn không có rule ấy.

| Rule | Action mới |
|---|---|
| EYES_CLOSED, BLUR, MOTION_BLUR, DARK_IMAGE, EDGE_INTRUDER | reject khi qua evidence guard đang có |
| CONFIRMED_DUPLICATE, SAME_MOMENT | reject ảnh dư của confirmed set |
| FACE_CHECK_UNAVAILABLE | technical |
| Các rule còn lại có trong factory, kể cả SIMILAR_REVIEW/TURNED_AWAY | keep kèm dấu hiệu/cảnh báo hiện có |

Chỉ new-less áp dụng các bổ sung sau:

1. evaluate: nếu BLUR/EYES_CLOSED reject bị guard hạ xuống review chỉ vì thiếu corroboration/context support, cho keep có cảnh báo. Không đổi kết quả đo, không áp dụng vào rule do user chủ động đặt review, không nới ngưỡng.
2. quota_strategy=none: không bổ sung quota review hoặc risk-band reject từ sampling. Bỏ qua band thừa từ mode trước khi evaluate new-less; apply_review_quota vẫn clear derived bands theo đường hiện có.
3. Không ghi review_quota_percent=0. PARAMS vẫn10, range vẫn5..15; giá trị đã lưu dùng được khi chuyển automatic. Editor disable control đúng mode/recipe và giải thích: “Ít duyệt không tự bổ sung ảnh vào Duyệt. Giá trị này chỉ dùng ở chế độ khác.”
4. Rule custom review, guard technical/source và quan hệ chưa chắc chắn vẫn được tôn trọng. Mục tiêu ít thao tác không phải ép toàn bộ ảnh thành Keep hoặc ép số Duyệt luôn bằng0.

UI template/tooltip phải truyền đúng recipe và variant của snapshot. Không để fill/save gu cũ so với factory1 rồi làm lệch delta.

## 4. Fallback trong confirmed set

Giữ nguyên đường resolve_set đã có: manual keep trước, sau đó đại diện eligible keep hiện tại. Chỉ khi cả hai không có mới thử select_best_available(records)->PhotoAnalysis|None trong module nhỏ culling/less_review.py. Không đưa policy/ranking mới vào ranker chung.

### 4.1 Điều kiện bắt buộc

- Cùng confirmed set MOMENT/CONFIRMED, ít nhất2 ảnh, workflow3/new-less; không tạo set mới từ ảnh tương tự.
- Nguồn deliverable, status OK, không pair conflict/stale/reanalysis/merge-protected/technical; không manual reject.
- Không có rule review được user chủ động yêu cầu trên ứng viên.
- Nguyên nhân reject đủ chứng cứ, ngoài duplicate/same-moment, chỉ là EYES_CLOSED. Có hard BLUR/MOTION_BLUR/DARK_IMAGE/EDGE_INTRUDER hoặc reject khác thì không cứu.
- Primary subjects có phép đo hợp lệ và đủ nét theo guard/SHARP_SUBJECT hiện có; finite measurements, không thiếu body/face cần đo. Không tạo SHARP_SUBJECT hay posed_closed giả.
- So sánh quality chỉ khi đủ cùng chủ thể, identity HIGH, face hợp lệ, visibility rõ; dùng các điều kiện sẵn trong portrait_preference, không thêm model hoặc inference.

Nếu không có ứng viên đủ điều kiện, trả None, giữ policy. Không cứu ảnh lỗi cứng chỉ để bảo đảm một nhóm luôn có đại diện.

### 4.2 Thứ tự chọn và dung sai

Mở rộng portrait_preferences(members, *, allow_closed=False). Giá trị mặc định giữ nguyên đường cũ; chỉ fallback mới gọi True để cho phép CLOSED. Closed fallback dùng độ nét toàn mặt, không đánh giá mắt nhắm bằng eye-crop sharpness.

Dùng lại hệ tiers có sẵn: biểu cảm với dung sai .10/số chủ thể, face detail .04, lighting penalty .03/số chủ thể, framing0; cuối cùng machine_rank rồi asset_id để ổn định. Đây là chọn tốt nhất tương đối trên số đo đã lưu, không kết luận mọi nụ cười lớn hơn đều tốt hơn. Không có đủ preferences/comparability ở nhánh quality thì không force fallback.

params.representative=first phải được tôn trọng: trong các ứng viên đã qua guard, dùng thứ tự machine_rank đã được ranker sắp theo cấu hình ấy; không chạy quality để đổi ý user. Các rule custom khác vẫn giữ hiệu lực.

### 4.3 Marker dẫn xuất và thứ tự guard

Đặt burst_v3.representative_fallback chỉ trên winner, với dữ liệu tối thiểu có version1, set_id và representative_id. Tên field payload có thể theo conventions hiện có, nhưng identity phải đủ để một marker từ set/ảnh cũ không cứu ảnh khác. Không đặt decision.override=True.

fallback_keep_allowed(status, decision, quality)->bool phải kiểm lại gate/identity/guard hiện tại. core.policy_disposition gọi nhánh này sau source/technical/manual/merge guards, trước early return reject. Có thể dùng import nội bộ/TYPE_CHECKING để tránh core↔culling import cycle; không tạo layer/framework mới.

Khi hợp lệ: effective disposition=keep, reason LESS_REVIEW_BEST_AVAILABLE; raw_action/raw_winning, cảnh báo EYES_CLOSED và số đo giữ nguyên. Peers đi theo representative hiện có để thành reject, không tạo manual reject cho từng ảnh.

- resolve_set clear marker dẫn xuất cũ trước tính lại; refresh_scene_variants thêm marker vào danh sách reset; không để marker sống sau đổi mode/set/source.
- evaluate→resolve_set→evaluate→apply_review_quota/_resolve lặp vẫn cùng quyết định; không phải một lần gán action=keep rồi evaluate sau ghi đè.
- Đổi sang automatic/cautious/standard, recipe0, source stale hoặc xuất hiện manual reject phải vô hiệu marker ngay.
- Serialization/reopen giữ đúng effective result. Ưu tiên serializer có sẵn; chỉ mở conditional edit khi witness chứng minh mất marker.
- Nếu user giữ thêm một ảnh, manual keep không bị fallback hay peer rejection ghi đè.

## 5. Chứng cứ quyết định thiết kế

Fixture riêng và fingerprint ở spec. Năm ảnh có cùng primary identity HIGH, CLOSED, mặt đủ nét. Smile khoảng .652–.684, nằm cùng tier; face detail của sample_004≈.629 cao hơn sample_003≈.569 và các ảnh còn lại≈.518–.523.

Expected của replay production new-less: sample_004 keep, bốn ảnh khác reject,0 review, cả năm override=None, cảnh báo còn; control ngoài set nguyên. Điều này chỉ được gọi PASS sau R chạy consumer mới thật. Không sao chép overlay của spike để đạt expected.

Bằng chứng V6 manual5/5 vẫn có giá trị cho baseline. UI/EXE và thay đổi V7 cần các cổng ở06; không chạy lại model để xác nhận số đo đã đóng băng.
