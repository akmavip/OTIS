# OTIS_CULLING: kế hoạch sửa chất lượng lọc (bản hoàn chỉnh)

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

> **Dành cho người/AI thực hiện:** BẮT BUỘC dùng skill `superpowers:executing-plans`
> (hoặc `superpowers:subagent-driven-development`) để làm theo từng task. Các bước có ô `- [ ]` để đánh dấu.
> Làm **đúng thứ tự** file 01 → 06, mỗi file làm hết các task từ trên xuống.

**Mục tiêu:** Ảnh trong tab Đạt phải không lỗi và không trùng; tab Duyệt không vượt hạn mức; giao diện chỉ hiện điều có số đo thật.

**Kiến trúc:** Giữ nguyên luồng hiện tại: phân tích từng ảnh (`engine.analyze_asset`) → gom cảnh (`culling/scenes.apply_scenes`) → so cặp trong cảnh (`refresh_scene_variants`) → chính sách (`culling/decision_policy.evaluate`) → giao diện. Chỉ thêm module nhỏ và sửa đúng các hàm ghi trong từng task.

**Công nghệ:** Python 3.12, PySide6 6.9, MediaPipe 0.10.35, ONNX Runtime 1.24, OpenCV-contrib 5.1, pytest 9 + pytest-qt.

**Spec (bản đã thống nhất với người dùng):** tài liệu Claude Docs "OTIS_CULLING — Rà soát quy tắc lọc và danh sách lỗi cần sửa", mục 4–7. Mục 7 ("Chốt vòng 2") thay thế mục 1–6 ở chỗ khác nhau. Mọi con số trong plan này đã được chép từ đó, kèm vài quyết định kỹ thuật ghi ở mục "Quyết định kỹ thuật của plan" bên dưới.

---

## 1. Rào chắn: những điều KHÔNG được làm

Đọc kỹ trước khi bắt đầu. Vi phạm bất kỳ điều nào thì dừng lại và báo người dùng.

1. **Chỉ sửa file ghi trong mục "Files" của task đang làm.** Cần sửa file khác thì dừng lại và hỏi.
2. **Không đổi tên hàm, lớp, tham số công khai** ngoài những gì task ghi. Không "dọn dẹp", không đổi định dạng code, không sắp xếp lại import ở chỗ task không nhắc tới.
3. **Không thêm thư viện mới** (không sửa `requirements-windows-build.txt`, `pyproject.toml`). Không thêm hay sửa file trong `models/`.
4. **Không động vào:** `src/otis_culling/transfers/`, `src/otis_culling/storage/` (trừ khi task ghi rõ), `OTIS_CULLING.spec`, `build.cmd`, `tools/package_windows.py`, `OTIS_CULLING.exe`.
5. **Không đổi luồng workflow 2** (mọi nhánh `workflow_version < 3`). Code mới chỉ chạy khi `settings.workflow_version >= 3`.
6. **Không tự đổi ngưỡng.** Mọi con số dùng đúng giá trị trong plan. Thấy số không hợp lý thì ghi vào báo cáo cuối task, không tự sửa.
7. **Test cũ chỉ được sửa khi task liệt kê tên test đó** trong mục "Test cũ được phép sửa". Test cũ khác bị đỏ: dừng lại, báo tên test và lỗi.
8. **Chuỗi tiếng Việt trên giao diện** dùng đúng từng chữ như plan (kể cả dấu `·`, `/`, khoảng trắng).
9. **Đọc dữ liệu phiên cũ phải an toàn:** mọi khóa mới đọc bằng `.get(key, mặc_định)`. Không được để phiên cũ mở lại bị lỗi `KeyError`.
10. Mỗi task commit riêng, theo đúng câu commit ghi trong task. Không gộp task.

## 2. Môi trường và lệnh chạy

Repo: `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING` (Windows). Môi trường Python dùng chung với bản build: `.venv-build` (tạo bằng `build.cmd`).

Trước task đầu tiên:

```powershell
cd %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING
git checkout -b fix/culling-quality
$env:PYTHONPATH = "src"
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv-build\Scripts\python.exe -m pytest -q -p no:cacheprovider 2>&1 | Tee-Object baseline-tests.txt
```

Ghi lại số test đỏ trong `baseline-tests.txt`. Trên Windows bản gốc (commit `a4fad4f`) phải xanh hết. Nếu chạy trên Linux thì có sẵn 32 test đỏ chỉ chạy được trên Windows (`test_move_*`, `test_transfer_*`, `test_windows_fonts_*`, `test_otis_actions::test_return_only_*`, `test_live_preview_workflow::test_empty_lane_*`). Những test đó không tính là lỗi do mình gây ra.

Lệnh chạy test trong các task (PowerShell, đã đặt 2 biến môi trường ở trên):

```powershell
.\.venv-build\Scripts\python.exe -m pytest -q -p no:cacheprovider <đường_dẫn_test>
```

Trong plan, `PY` là viết tắt của `.\.venv-build\Scripts\python.exe`.

**Cuối mỗi file đợt** chạy toàn bộ test. Số test đỏ phải bằng hoặc ít hơn `baseline-tests.txt`, và không có tên test đỏ mới.

Hai test đã biết là chập chờn (đôi khi đỏ dù không đổi gì): `tests/ui/test_v3_source_confirmation.py::test_separate_source_confirmation_once_cancel_and_history` và `tests/ui/test_photo_card_hover_actions.py`. Nếu một trong hai đỏ, chạy riêng nó 2 lần; xanh ít nhất 1 lần thì không tính là lỗi.

## 3. Ràng buộc chung (áp dụng cho mọi task)

- Code mới chỉ chạy khi `workflow_version >= 3`.
- Toạ độ khung mặt và thân: chuẩn hoá 0–1 theo ảnh phân tích, dạng `[x, y, w, h]`, giống code hiện có.
- Ảnh phân tích có cạnh dài 1600 px (`analysis.load_rgb`). Thumbnail trong bản ghi là PNG cạnh dài 450 px (`record.thumbnail_png`).
- Không ghi gì vào thư mục ảnh nguồn.
- Quyết định tay của người dùng (`decision.override`) luôn thắng mọi luật mới.
- Không có thời gian EXIF (`timestamp_confidence` khác `EXIF`/`PROVIDED`) thì **không** áp luật loạt chụp.

## 4. Bảng mã dùng chung (tên phải khớp ở mọi task)

### 4.1 Mã dấu hiệu mới (`decision.issues`) và lý do mới (`policy_result["winning"]`)

| Mã | Loại | Nhãn hiển thị | Tạo ở task |
| --- | --- | --- | --- |
| `MOTION_BLUR` | dấu hiệu | `Mờ / rung` | 4.1 |
| `EDGE_INTRUDER` | dấu hiệu | `Có người/tay lọt khung` | 3.3 |
| `TURNED_AWAY` | dấu hiệu | `Có người quay lưng / quay ngang` | 4.3 |
| `SUSPECT_REJECT` | lý do | `App tự bỏ vì nghi lỗi mắt` | 4.4 |
| `SUSPECT_REVIEW` | lý do | `Nghi lỗi · cần xem` | 4.4 |
| `SUSPECT_OUTSIDE_QUOTA` | dấu hiệu dương | `Nghi ngờ ngoài hạn mức` | 4.4 |
| `MERGE_SOURCE` | lý do | `Nguồn ghép` | 4.5 |
| `POSED_CLOSED_EYES` | dấu hiệu dương | `Nhắm mắt tạo dáng` | 2.3 |

Mọi nhãn ở trên được khai báo **một lần** trong `desktop/review_filters.py::LABELS` ở task 1.2, kể cả các mã chưa có code tạo ra. Các task sau chỉ dùng lại, không khai báo lại.

### 4.2 Tham số gu mới (`otis_profiles.PARAMS`), khai báo ở task 1.1

| Khóa | Mặc định | Ý nghĩa | Dùng ở task |
| --- | --- | --- | --- |
| `review_quota_percent` | `10` | Hạn mức Duyệt, % số ảnh đọc được (chỉnh 5–15) | 4.4 |
| `burst_gap_s` | `2.0` | Khoảng cách tối đa (giây) giữa hai tấm để tính cùng loạt (chỉnh 1–4) | 3.2 |
| `keep_wide_and_close` | `False` | Giữ cả ảnh toàn cảnh và ảnh cận | 3.2 |
| `allow_group_turned_away` | `True` | Cho phép quay ngang/quay lưng trong ảnh nhóm | 4.3 |
| `allow_posed_closed_eyes` | `True` | Cho phép nhắm mắt tạo dáng | 2.3 |
| `dark_warning_enabled` | đổi thành `True` **ở task 4.2** (task 1.1 giữ `False`) | Bật kiểm tra ảnh tối | 4.2 |

### 4.3 Trường mới trên từng mặt (`face_evidence["face_observations"][i]`), tạo ở task 2.1–2.5

`jaw_open`, `mouth_frown`, `brow_down`, `cheek_squint`, `eye_look_down`, `eye_blink_left`, `eye_blink_right`, `expression`, `closed_votes`, `posed_closed`, `pitch_baseline`, `static_picture`, `track_center_spread`. Mặt nào thiếu số đo thì trường đó là `None`.

### 4.4 Trường mới trên từng thân người (`quality_evidence["variant_observation"]["people"][i]`), tạo ở task 2.4

`back_view` (bool).

### 4.5 Trường mới trong `quality_evidence`

`motion_blur` (task 4.1), `glare_fraction` (task 3.3), `edge_regions` (task 3.3), `review_quota` (task 4.4), `turned_away_note` (task 4.3).

## 5. Thứ tự làm

| File | Đợt | Nội dung |
| --- | --- | --- |
| `01-dot0-bo-dap-an.md` | 0 | Công cụ chạy thử, chọn mẫu, chấm nhãn, chấm điểm |
| `02-dot1-giao-dien.md` | 1 | Gu 2 chế độ, dọn nhãn, một lý do chính, D6 gộp bộ đếm Trùng, chi tiết dễ hiểu, bảng nhãn tự động, bộ đếm lúc quét, tốc độ, tự sang ảnh khi duyệt, S3, S4 |
| `03-dot2-mat-va-mat.md` | 2 | P0 tìm mặt mới, điểm biểu cảm, E1 nhắm mắt + nhắm cố ý, E2, E3, E4, S1, G2 |
| `04-dot3-trung.md` | 3 | Giây lẻ EXIF, D2 gom cảnh bằng DINO, D1+D3 luật loạt (D4 nằm trong đây), S5, G1, D5 xếp hạng |
| `05-dot4-mo-nhom-han-muc.md` | 4 | B1 mờ/rung, ảnh tối, S2 quay lưng, hạn mức Duyệt (7.2), nguồn ghép |
| `06-dot5-tien-do-toc-do.md` | 5 | U2, U3, U5, U6, T1 |

Đợt 0 có một bước người dùng tự làm (chấm khoảng 300 ảnh). Không cần đợi bước đó mới làm Đợt 1–5; các số đo nghiệm thu được chạy khi đã có nhãn.

## 6. Quyết định kỹ thuật của plan (đã chọn, không bàn lại khi làm)

1. **Luật loạt (D1):** hai tấm cùng cảnh được coi là "cùng khoảnh khắc" khi (a) cách nhau ≤ `burst_gap_s` (2,0 giây), **hoặc** (b) cách nhau ≤ 10 giây **và** cùng khung hình sau khi bù zoom (ORB + RANSAC, tỉ lệ 0,5–2,0). Cả hai trường hợp đều phải không có "thay đổi lớn" (D3). Vế (b) là cách làm của D2 ("zoom tới 2 lần vẫn tính là trùng"); nhờ vế này mà các ví dụ sample_002/25 (cách 4 giây), sample_014/76 (4 giây) và sample_015/53 (2 giây) được gom.
2. **Thời gian chụp có phần giây lẻ:** đọc thêm thẻ EXIF `SubSecTimeOriginal` (37521) để khoảng cách giữa hai tấm chính xác hơn mức nguyên giây.
3. **D4 ("Cùng cảnh · cần so" ở Đạt):** được xử lý qua luật loạt. Không thêm nhánh Duyệt riêng, vì theo mục 7.2 ảnh trong nhóm phải được giải trong nhóm trước.
4. **D5 sát nút:** app tự chọn theo thứ tự xếp hạng mới, không đẩy vào Duyệt (mục 7.2 bước 1).
5. **S5 ảnh đơn:** không đưa thẳng vào Duyệt mà cộng 30 điểm rủi ro, để đi qua hạn mức Duyệt (mục 7.2).
6. **Chế độ "Thận trọng":** ẩn khỏi giao diện. Hàm `factory_snapshot("cautious")` vẫn chạy được để mở lại phiên cũ.
7. **B1 ý (3) "kém nét hơn tấm cùng loạt":** làm qua xếp hạng D5 (khóa `sharp_bucket`, task 3.4); tấm kém nét trong loạt thành ảnh dư.
8. **Bộ phân tích tóc/vật che (FaceParser) chỉ chạy cho 4 mặt lớn nhất mỗi ảnh** (task 2.1), vì mỗi mặt tốn khoảng 70 ms; nếu chạy cho mọi mặt, bước tìm mặt chậm gấp 4 lần.
9. **"Lọc lại" nhanh (T1):** dùng lại đường "phân loại lại từ phép đo đã lưu" có sẵn (`_commit_settings(..., reclassify=True)`). Nếu thất bại thì quay về phân tích lại.

## 7. Hoãn có chủ đích (KHÔNG làm trong plan này)

- Nhận diện cử chỉ "bắn tim" / "like" (mục 7.3): chờ người dùng xác nhận sau Đợt 3.
- Kiểm tra DINOv2 trên vùng thân từng người (một ý trong D3): chỉ làm nếu bộ đáp án cho thấy luật D3 còn tách sai.
- Gu tự tạo mới (quyết định 5): để sau.
- Mô hình cảm xúc riêng (FER+): chỉ cân nhắc nếu điểm biểu cảm 7.5 chưa đủ.

## 8. Review Focus (những đầu vào dễ làm hỏng app mà test từng task chưa bắt)

1. **Ảnh không có giờ EXIF** (giờ lấy từ ngày sửa tệp, các tệp chép cùng lúc có giờ trùng nhau): luật loạt không được gom các ảnh này. Test ở task 3.2 (`test_burst_requires_trusted_time`).
2. **Cặp JPG+RAW cùng tên** (có `asset.companions`): luật loạt vẫn gom theo cả họ tệp, ảnh dư vẫn vào Lỗi, không lỗi khi chuyển tệp. Test ở task 3.2 (`test_burst_allows_companions_same_root`).
3. **Phiên cũ mở lại từ lịch sử** (thiếu mọi trường mới, gu "cautious"): mở được, không `KeyError`. Test ở task 1.1 (`test_legacy_cautious_snapshot_and_unknown_rules_load`) và task 4.4 (`test_quota_ignores_records_without_new_fields`).
4. **Ảnh không có người** (bàn tiệc, phông chữ): luật nhắm mắt và quay lưng không chạy; luật rung vẫn chạy. Test ở task 4.1 (`test_motion_blur_without_faces`).
5. **Thư mục lớn** (khoảng 1.300 ảnh): ORB chỉ chạy cho cặp cùng cảnh cách nhau ≤ 10 giây; thời gian phân tích không chậm hơn 30%. Kiểm bằng công cụ Đợt 0 ở cuối Đợt 3 (bước "Đo nghiệm thu").

## 9. Nghiệm thu chung (đo bằng công cụ Đợt 0 trên bộ ảnh đã chấm)

| Chỉ tiêu | Mục tiêu |
| --- | --- |
| Ảnh trong Đạt đúng là không lỗi, không trùng | ≥ 95% |
| Ảnh trùng/cùng khoảnh khắc bị bắt | ≥ 90% |
| Mắt nhắm của chủ thể lọt vào Đạt | ≤ 5% |
| Tấm đại diện app chọn trùng với người dùng | ≥ 90% |
| Tỉ lệ ảnh vào Duyệt | ≤ 10% |
| Thời gian phân tích so với bản gốc | không chậm hơn 30% |

Không đạt chỉ tiêu thì **không tự chỉnh ngưỡng**. Ghi bảng số vào `docs/superpowers/plans/2026-11-26-otis-culling-quality/ket-qua-do.md` và báo người dùng.
