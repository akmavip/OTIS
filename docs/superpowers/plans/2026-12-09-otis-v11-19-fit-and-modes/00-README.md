# OTIS v11.19 — Fit cứng số ảnh Đạt, căn lại 3 chế độ, Gu studio, đồng bộ nhánh RAW Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (một agent chính, D011). Bước dùng checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 04, 06, 07 (đã đọc trong phiên 2026-12-09). `PLAN_CONTRACT_ACK=v1.1`.
**D IDs áp dụng:** D001–D006, D009–D016. **D007 áp dụng trực tiếp:** plan này đổi ngữ nghĩa quyết định (số ảnh Đạt, chế độ, phạm vi nhánh RAW). Mỗi thay đổi có version mới; snapshot/Gu cũ chạy lại cho kết quả cũ. D008 không áp dụng.
**Trạng thái:** APPROVED 2026-12-09 ("Làm v11.19"), với OD-1..OD-4 theo cột "Chủ chọn".

**Quyết định kỹ thuật thêm khi thực thi (ghi để chủ tra):**
- PD-F1: Fit **mặc định tắt** (`fit_mode = "content"`, mục tiêu soạn sẵn 25%). Bật ở Thiết lập gu. Lý do: bật mặc định sẽ đổi số Đạt của mọi album ngay lần Lọc lại tới (D007). Nếu sai: chủ chỉ cần bật một lần, Gu gốc nhớ.
- PD-F2: v8 giữ khoá `target_min_percent` / `target_max_percent` trong dữ liệu (validator dùng chung) nhưng ẩn khỏi Gu; summary v8 dùng mục tiêu Fit làm `limit`.
- PD-F3: T3 chỉ ẩn mục menu. Không có hộp thoại thì không đặt được tên buổi chụp, nên phiếu học và nhãn mắt không bao giờ đủ điều kiện (cả hai cần `studio_shoots`). Ô "Học gu cục bộ" giữ nguyên.
**Baseline:** `v9/update`, HEAD sau v11.18 (`b83cfcf` hoặc mới hơn). Kiểm lại Git ở G0.
**Build mode:** `DEV_CANDIDATE`.
**GUI / real-run:** chủ nghiệm thu GUI và Lọc lại trên [dataset], [dataset], [dataset], `576 file`; AI đọc `KEEP_BUDGET_SUMMARY` + catalog bản sao.

**Goal:** (1) Thay "trần/mốc 25–30% chỉ để cảnh báo" bằng nút **Fit cứng** số ảnh Đạt: app tự lấy thêm từ Dự phòng hoặc đẩy bớt ảnh Đạt vào Dự phòng cho đúng mục tiêu. (2) Tự động / Thận trọng chạy cùng pipeline với Ít duyệt, chỉ khác bước xếp cuối. (3) Gu studio không gây xung đột giữa các Gu. (4) Thư mục JPG và RAW được lọc cùng một bộ quy tắc chất lượng.

## Số liệu thật làm căn cứ (log `KEEP_BUDGET_SUMMARY` v7, 2026-12-09)

| Album | Tổng | Ứng viên Đạt | Đạt sau budget | Dự phòng POSE | Dự phòng MOMENT | Dự phòng khác | 25% / 30% |
|---|---|---|---|---|---|---|---|
| [dataset] | 1689 | 649 | 310 (18,4%) | 114 | 195 | 30 (bàn 6, đại diện 24) | 422 / 506 |
| [dataset] | 474 | 177 | 54 (11,4%) | 44 | 78 | 1 | 118 / 142 |
| 576 file (lượt mới nhất) | 576 | 417 | 274 (47,6%) | 83 | 57 | 3 | 144 / 172 |

- [dataset] và [dataset] **thiếu** so với 25%: cần lấy thêm 112 và 64 tấm. Đủ Dự phòng để lấp.
- 576 file **thừa** so với 30%: phải bỏ bớt 102 tấm. 274 Đạt nằm trong 220 series, nên bỏ 1 tấm thừa ở mỗi series có ≥2 Đạt chỉ được khoảng 54 tấm. 48 tấm còn lại buộc phải là **khoảnh khắc duy nhất** (series chỉ có 1 Đạt) → OD-3.

## Đề xuất 1: Fit cứng số ảnh Đạt (keep budget v8)

**Gu:** khối "Ngân sách giữ ảnh" bỏ hai ô "Trần đầu ra (cảnh báo)" / "Mốc dưới (cảnh báo)", thay bằng:
- `Số ảnh Đạt`: **Theo nội dung** (như v7, không cắt/thêm) · **Fit cứng** (mục tiêu `N%` của tổng ảnh, hoặc `N ảnh`, theo OD-1).
- Thay đổi mục tiêu chỉ cần **Lọc lại** (dùng phép đo đã lưu, vài chục giây), không phân tích lại.

**Không bao giờ đụng tới:** ảnh chủ đã Giữ/Bỏ tay; nguồn ghép mặt; ảnh Bỏ vì lỗi thật (mờ, nhắm mắt, tối, lọt người mép…), chỉ Dự phòng mới được lấy thêm. Ảnh Giữ tay **có tính** vào N.

**Thứ tự LẤY THÊM khi thiếu (Dự phòng → Đạt):**
1. **POSE** (cùng nhóm tư thế nhưng khác khoảnh khắc, bị cắt vì `pose_cap = 1`): khác biệt nhất, lấy trước.
2. **Đại diện / bàn tiệc** (REPRESENTATIVE, TABLE): tấm suýt được chọn làm đại diện.
3. **MOMENT** (gần như trùng với tấm đã giữ, cùng khoảnh khắc): lấy sau cùng.
- Trong mỗi bậc: **xoay vòng theo series**, series đang có ít Đạt nhất được lấy trước (rải đều cả buổi, không dồn vào một đoạn). Cùng điều kiện thì tấm xếp hạng chất lượng cao hơn (cùng bộ xếp hạng chọn đại diện) và ít cảnh báo hơn được lấy trước.
- Hết Dự phòng mà vẫn thiếu thì dừng, báo "Thiếu x tấm so với mục tiêu"; không kéo ảnh lỗi lên.

**Thứ tự BỎ BỚT khi thừa (Đạt → Dự phòng):**
1. **Series có nhiều Đạt nhất trước**: bỏ tấm hạng thấp nhất của series đó, lặp lại (series 5 Đạt mất trước series 2 Đạt). Không bỏ tấm cuối cùng của một series ở bậc này.
2. Trong series: tấm **có cảnh báo** (nghi lỗi nhẹ, mặt nghi che, nghiêng…) bỏ trước tấm sạch; sau đó hạng chất lượng thấp bỏ trước.
3. **Khoảnh khắc duy nhất** (series chỉ còn 1 Đạt): chỉ bỏ nếu OD-3 cho phép. Bỏ theo hạng chất lượng thấp nhất, có cảnh báo trước, xoay vòng theo thời gian (không bỏ dồn một đoạn).
4. Ảnh bàn tiệc đã giữ (TABLE kept) bỏ sau cùng trong mỗi bậc.
- Ảnh bị đẩy xuống mang marker `reserve` cause `FIT` (hiện "Dự phòng · vượt mục tiêu số ảnh"), nên bấm Giữ là đưa về Đạt như Dự phòng hiện nay.

**Summary/log:** `fit_mode`, `fit_target`, `fit_added` (theo bậc), `fit_removed` (theo bậc), `fit_short`, `fit_unique_removed`.

## Đề xuất 2: căn lại 3 chế độ theo Ít duyệt (4d)

Hiện tại: mọi cải tiến v9–v11.17 (ngân sách giữ ảnh, thu gọn lượt chụp, bàn tiệc, cứu ảnh bàn, nhánh RAW) chỉ bật khi Gu gốc + `mode == less_review` (`otis_profiles.py`, `core.py` 197/332/356, `table_toast.py`, `scenes.py`, `review_quota.py`, `less_review.py`, `domain/settings.py`). Tự động / Thận trọng vẫn chạy luật V7.

Đề xuất: cả 3 chế độ dùng **cùng pipeline Ít duyệt** (cùng phép đo, cùng nhóm, cùng keep budget, cùng Fit). Chỉ khác **bước xếp cuối** (`policy_disposition`):

| Chế độ | Ảnh nghi lỗi (SUSPECT_REVIEW, mắt chưa chắc…) | Dự phòng / ảnh trùng | Ảnh Duyệt |
|---|---|---|---|
| Ít duyệt (chuẩn) | như hiện nay | Dự phòng | gần như 0 |
| Thận trọng | → **Duyệt** thay vì tự bỏ | MOMENT vẫn Dự phòng; POSE → **Duyệt** | nhiều hơn, chủ tự chọn |
| ~~Tự động~~ | gộp vào Ít duyệt (OD-2a): bỏ khỏi danh sách; Gu/snapshot cũ mode `automatic` vẫn mở và chạy lại đúng luật cũ | — | — |

Version: `mode_alignment_version = 1` trong snapshot; Gu/snapshot cũ không có khoá này giữ luật V7.

## Đề xuất 3: Gu studio (4c)

Hiện tại: thực tế chưa hoạt động (0 buổi chụp đặt tên, cổng học tắt). Mọi Gu dùng chung một kho học ("Học gu cục bộ (mọi gu)") → nếu dùng 2 Gu khác khẩu vị thì lẫn. Phương án theo OD-4.

## Đề xuất 4: đồng bộ nhánh chất lượng RAW (ý 5)

`raw_quality_version` (v11.3) chỉ bật khi `source_mode == RAW_ONLY`. Các nhánh nó gồm:
- `media/motion_blur.severe_raw_motion_scope`: nhận rung/nhòe cảnh không người. Hiện còn điều kiện `media_type == "RAW"`.
- `lean_pair_v10`: `nearby_people` khi so hình học nền; kiểm mặt bàn tiệc (`TABLE_SURFACE_UNVERIFIED`).
- `lean_selector_v10`: `_prioritize_nearby_groups` / `_portrait_replacements`.
- `table_toast.suggest_table_toast`: gợi ý ảnh mời bàn (cũng gắn RAW_ONLY).

Đề xuất: bỏ điều kiện RAW_ONLY, bật cho cả JPG + RAW và Hai thư mục. Ở JPG + RAW, ảnh chính là JPG, nên `motion_blur` mở cho `media_type in {RAW, JPG}` với cùng ngưỡng. Phiên bản `raw_quality_version = 3` cho snapshot mới; snapshot cũ giữ hành vi cũ. **Rủi ro:** ngưỡng đã hiệu chỉnh trên khung từ JPEG nhúng trong RAW; JPG xuất từ máy có độ nén/độ nét khác. Cần replay chỉ đọc [dataset] (EX-01) so v7 trước và sau, chủ duyệt các ảnh đổi kết quả.

## Quyết định chờ chủ

| ID | Câu hỏi | AI đề xuất | Chủ chọn (2026-12-09) |
|---|---|---|---|
| OD-1 | Mục tiêu Fit tính theo **%** hay **số ảnh**? | Có cả hai, mặc định % (25%). | Cả hai, mặc định 25% |
| OD-2 | Tự động nghĩa là gì? (a) gộp vào Ít duyệt và bỏ khỏi danh sách; (b) "không bao giờ có ảnh Duyệt": mọi ảnh nghi lỗi tự quyết Đạt/Bỏ | (a). Ít duyệt hiện đã gần 0 Duyệt, nên hai chế độ gần như trùng. | (a) Gộp vào Ít duyệt |
| OD-3 | Khi phải bỏ bớt, có được bỏ **khoảnh khắc duy nhất** để fit đúng N không? | Có, nhưng chỉ khi bật ô "Fit tuyệt đối"; mặc định dừng ở mức "mỗi khoảnh khắc 1 tấm" và báo thừa x tấm. | Chỉ khi bật "Fit tuyệt đối" |
| OD-4 | Gu studio: (a) ẩn hẳn khỏi menu, giữ dữ liệu; (b) học riêng theo từng Gu | (a). Chưa có dữ liệu học, và việc chủ đặt tên buổi chụp để học là thao tác thêm không có trong quy trình hiện tại. | (a) Ẩn khỏi menu, giữ dữ liệu |

## Tasks (sau khi chủ chọn OD-1..OD-4)

1. **T1 Fit (keep budget v8):** `domain/settings.py` (khoá `fit_mode`, `fit_percent`/`fit_count`, `fit_unique`), `otis_profiles.py` (factory v8 seed từ v7), `culling/keep_budget.py` (`_apply_v6` + bước `_fit` sau representative check), `core.py` (`is_reserve` nhận cause FIT), `desktop/profile_editor.py` (UI), `review_filters.py` (nhãn). Test non-Qt: thêm/bỏ đúng thứ tự trên dữ liệu giả; N cũ (v7 snapshot) không đổi; tay Giữ/Bỏ không bị đụng; hết Dự phòng thì `fit_short`.
2. **T2 Chế độ:** gỡ điều kiện `mode == less_review` sau cờ `mode_alignment_version`; bảng xếp cuối theo chế độ. Test: cùng bản ghi, 3 chế độ ra đúng bảng trên; snapshot cũ ra V7.
3. **T3 Gu studio:** theo OD-4.
4. **T4 Nhánh RAW:** `raw_quality_version = 3`, mở cho JPG. EX-01 replay chỉ đọc 3 album, so v7.
5. **T5 Build DEV + G5:** chủ Lọc lại 4 album; AI đọc `KEEP_BUDGET_SUMMARY` + catalog bản sao, báo số Đạt từng album so mục tiêu.

Ngoài phạm vi: model mới, ngưỡng phát hiện lỗi, nhóm series/pose (giữ v7), engine phân tích.
