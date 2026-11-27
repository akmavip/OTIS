# Đợt 4: Mờ/rung, ảnh tối, quay lưng, hạn mức Duyệt, nguồn ghép

> Đọc `00-README.md` trước. Test mới đặt trong `tests/unit/`.

**Mục tiêu:**
- B1: bắt rung/nhòe chuyển động. Mờ được xét theo mặt chủ thể **lớn nhất** (bản cũ chỉ xét khi mọi mặt đều mờ). Ghi đúng mục "độ mờ mặt".
- Quyết định 6b: ảnh tối thì vào Lỗi, trừ ảnh tối có chủ đích (mặt chủ thể đủ sáng).
- S2: ảnh nhóm từ 3 người có người quay lưng hoặc quay ngang. Có công tắc gu, mặc định cho phép (vẫn vào Đạt).
- Mục 7.2: hạn mức Duyệt bằng điểm rủi ro.
- Quyết định 3: nguồn ghép vào Duyệt theo cặp, với hai nút "Giữ cả 2" / "Bỏ cả 2".

---

### Task 4.1: B1 mờ và rung

**Files:**
- Create: `src/otis_culling/media/motion_blur.py`
- Modify: `src/otis_culling/engine.py` (`analyze_asset`: đo rung, sửa `face_blur`)
- Modify: `src/otis_culling/models/face_observations.py` (`classify_scene_faces`: mờ theo mặt lớn nhất)
- Modify: `src/otis_culling/culling/decision_policy.py` (`_affected_subjects` nhánh `BLUR`, `_corroborated_for_rejection` nhánh `BLUR`, vòng luật trong `evaluate`)
- Modify: `src/otis_culling/core.py` (`_REVIEW_WARNINGS` thêm `"MOTION_BLUR"`)
- Modify: `src/otis_culling/workflows/reclassify.py` (`IMAGE_ISSUES` thêm `"MOTION_BLUR"`; tính lại `MOTION_BLUR` từ số đo đã lưu)
- Test: `tests/unit/test_motion_blur.py`
- Test cũ được phép sửa (chỉ kỳ vọng ảnh **không** bị bỏ khi mặt lớn nhất mờ nhưng có mặt khác nét; hoặc kỳ vọng `BLUR` cần `BLUR_SUSPECTED_GLOBAL`): `tests/integration/test_named_policy_outcomes.py`, `tests/unit/test_normalized_face_blur_and_thresholds.py`, `tests/unit/test_v3_scene_subjects.py`, `tests/integration/test_real_face_blur_public_fixture.py`

**Interfaces:**
- Produces (`motion_blur.py`):
  - `MOTION_RATIO = 1.18`, `MOTION_MAX_LAPLACIAN = 100.0`
  - `measure_motion_blur(rgb: np.ndarray) -> dict`: các khóa `laplacian` (float), `ratio` (float), `angle` (int, độ)
  - `is_motion_blur(measure: dict | None) -> bool`
- Produces: dấu hiệu `MOTION_BLUR`, `quality_evidence["motion_blur"]`

Giải thuật `measure_motion_blur`, chép đúng (đã thử trên ảnh thật: ảnh rung sample_056/sample_057/sample_058 cho tỉ số 1,22–1,31; ảnh thường ≤ 1,15):

```python
def measure_motion_blur(rgb):
    gray = cv2.cvtColor(np.ascontiguousarray(rgb, dtype=np.uint8), cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    scale = 1024 / max(h, w)
    if scale < 1:
        gray = cv2.resize(gray, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
    laplacian = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    g = gray.astype(np.float32) - float(gray.mean())
    h, w = g.shape
    n = min(h, w)
    y0, x0 = (h - n) // 2, (w - n) // 2
    g = g[y0:y0 + n, x0:x0 + n]
    window = np.outer(np.hanning(n), np.hanning(n))
    power = np.log1p(np.fft.fftshift(np.abs(np.fft.fft2(g * window))))
    yy, xx = np.mgrid[0:n, 0:n] - n // 2
    radius = np.hypot(xx, yy) / n
    angle = np.degrees(np.arctan2(yy, xx)) % 180
    ring = (radius >= .05) & (radius <= .35)
    bins = np.nan_to_num(np.array([power[ring & (angle >= a) & (angle < a + 10)].mean()
                                   if (ring & (angle >= a) & (angle < a + 10)).any() else 0.0
                                   for a in range(0, 180, 10)]))
    top = int(bins.argmax())
    opposite = bins[(top + 9) % 18]
    ratio = float(bins[top] / opposite) if opposite > 0 else 1.0  # flat frames have no direction
    return {"laplacian": round(laplacian, 3), "ratio": round(ratio, 4), "angle": top * 10}


def is_motion_blur(measure):
    return bool(measure) and measure.get("ratio", 0) >= MOTION_RATIO and measure.get("laplacian", 1e9) < MOTION_MAX_LAPLACIAN
```

- [ ] **Step 1: Viết test**

```python
import cv2
import numpy as np

from otis_culling.core import disposition
from otis_culling.culling.decision_policy import evaluate
from otis_culling.media.motion_blur import is_motion_blur, measure_motion_blur
from v3_records import face, photo, settings


def _texture():
    rng = np.random.default_rng(1)
    return cv2.resize(rng.integers(0, 255, (120, 180, 3), dtype=np.uint8), (1500, 1000), interpolation=cv2.INTER_LINEAR)


def test_motion_measure_separates_streaks_from_sharp_and_soft():
    sharp = _texture()
    kernel = np.zeros((31, 31), np.float32)
    kernel[15, :] = 1 / 31
    assert not is_motion_blur(measure_motion_blur(sharp))
    assert is_motion_blur(measure_motion_blur(cv2.filter2D(sharp, -1, kernel)))
    assert not is_motion_blur(measure_motion_blur(cv2.GaussianBlur(sharp, (0, 0), 6)))
    flat = measure_motion_blur(np.full((600, 900, 3), 128, np.uint8))
    assert flat["ratio"] == 1.0 and not is_motion_blur(flat)


def test_motion_blur_without_faces(tmp_path):
    record = photo(tmp_path, "a.jpg", issues=["MOTION_BLUR"])
    record.eye_status = "NO_FACE"
    evaluate(record, settings("automatic"))
    assert disposition(record) == "reject"


def test_sharp_main_face_vetoes_motion_and_largest_face_decides_blur(tmp_path):
    record = photo(tmp_path, "a.jpg", issues=["MOTION_BLUR"])
    record.face_evidence["face_observations"] = [face(normalized_face_blur=.30)]
    record.quality_evidence["subject_context"] = {"face_ids": ["face-0"]}
    evaluate(record, settings("automatic"))
    assert disposition(record) == "keep"
    blurry = photo(tmp_path, "b.jpg", issues=["BLUR"])
    blurry.face_evidence["face_observations"] = [
        face(face_id="face-0", face_width_px=200, normalized_face_blur=.01),
        face(face_id="face-1", face_width_px=90, normalized_face_blur=.30)]
    blurry.quality_evidence["subject_context"] = {"face_ids": ["face-0", "face-1"]}
    evaluate(blurry, settings("automatic"))
    assert disposition(blurry) == "reject"
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `motion_blur.py`** (đoạn code trên, cộng 2 hằng số và các import `cv2`, `numpy as np`).
- [ ] **Step 4: `engine.analyze_asset`**
  - Ngay sau dòng gán `glare_fraction` (task 3.3), cùng điều kiện `opts.workflow_version >= 3`, thêm:

```python
                from .media.motion_blur import is_motion_blur, measure_motion_blur
                record.quality_evidence["motion_blur"] = measure_motion_blur(rgb)
                if opts.blur_sensitivity and is_motion_blur(record.quality_evidence["motion_blur"]):
                    record.decision.issues.add("MOTION_BLUR")
```

  - Trong khối `if face_analyzer is not None:`, ngay sau dòng `record.face_evidence = json.loads(json.dumps(details, allow_nan=False))`, thêm (ghi lại mục độ mờ mặt):

```python
                    if opts.workflow_version >= 3:
                        from .media.quality_metrics import FaceBlurObservation, classify_face_blur
                        faces = record.face_evidence.get("face_observations", [])
                        record.quality_evidence["face_blur"] = asdict(classify_face_blur(
                            [FaceBlurObservation(str(f.get("face_id", i)), f.get("normalized_face_blur"))
                             for i, f in enumerate(faces)], opts.blur_sensitivity))
```

- [ ] **Step 5: `classify_scene_faces`:** thay đối số của `classify_face_blur([...], settings.blur_sensitivity)` bằng danh sách chỉ có **mặt lớn nhất** trong `significant`:

```python
    primary = max(significant, key=lambda f: f.get("face_width_px") or 0) if significant else None
    blur = classify_face_blur([FaceBlurObservation(str(primary.get("face_id", 0)), primary.get("normalized_face_blur"))]
                              if primary is not None else [], settings.blur_sensitivity)
```

- [ ] **Step 6: `decision_policy.py`**
  1. `_affected_subjects`, nhánh `if code == "BLUR":`: thay khối `if threshold is not None and all(...): return subjects` bằng:

```python
        primary = max(subjects, key=lambda f: f.get("face_width_px") or 0) if subjects else None
        if (threshold is not None and primary is not None and _valid_subject(primary)
                and finite(primary.get("normalized_face_blur")) and 0 <= primary["normalized_face_blur"] < threshold):
            return [primary]
        return []
```

  2. `_corroborated_for_rejection`: đổi chữ ký thành `def _corroborated_for_rejection(code, record, affected, settings):`. Ở lời gọi duy nhất trong `evaluate`, thêm đối số `settings` vào cuối. Trong thân hàm, thay `return "BLUR_SUSPECTED_GLOBAL" in record.decision.issues` bằng:

```python
        threshold = blur_threshold(settings.blur_sensitivity)
        return ("BLUR_SUSPECTED_GLOBAL" in record.decision.issues or "MOTION_BLUR" in record.decision.issues
                or (threshold is not None and any(finite(f.get("normalized_face_blur"))
                                                  and f["normalized_face_blur"] < .75 * threshold for f in affected)))
```

  3. Trong vòng `for code in sorted(triggered):` của `evaluate`, ngay sau dòng `sufficient = code not in missing and _context_supports(...)`, thêm:

```python
        if code == "MOTION_BLUR":
            limit = blur_threshold(settings.blur_sensitivity)
            shown = [f for f in record.face_evidence.get("face_observations", ())
                     if f.get("face_id") in quality.get("subject_context", {}).get("face_ids", ())]
            if limit is not None and any(_valid_subject(f) and finite(f.get("normalized_face_blur"))
                                         and f["normalized_face_blur"] >= limit for f in shown):
                sufficient = False  # a sharp main face means the streaks are background motion
```

  4. Trong tập mã được phép `reject` (câu `if action == "reject" and (not sufficient or code not in {...})`), thêm `"MOTION_BLUR"` và `"DARK_IMAGE"`.
- [ ] **Step 7: `core._REVIEW_WARNINGS`:** thêm `"MOTION_BLUR"`.
- [ ] **Step 8: `reclassify.py`**
  - `IMAGE_ISSUES = frozenset({"BLUR_SUSPECTED_GLOBAL", "DARK_IMAGE", "MOTION_BLUR"})`.
  - Trong nhánh `else:` (nguồn không đổi), sau khối `global_blur`, thêm:

```python
                if quality.get("motion_blur") is not None:
                    from ..media.motion_blur import is_motion_blur
                    record.decision.issues.discard("MOTION_BLUR")
                    if settings.blur_sensitivity and is_motion_blur(quality["motion_blur"]):
                        record.decision.issues.add("MOTION_BLUR")
```

  - Dòng `record.decision.issues.difference_update({"BLUR","BLUR_SUSPECTED_GLOBAL"})` (khi `blur_sensitivity==0`) thêm `"MOTION_BLUR"` vào tập.
- [ ] **Step 9: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration tests/test_engine.py`.
- [ ] **Step 10: Commit**

```powershell
git add src/otis_culling/media/motion_blur.py src/otis_culling/engine.py src/otis_culling/models/face_observations.py src/otis_culling/culling/decision_policy.py src/otis_culling/core.py src/otis_culling/workflows/reclassify.py tests/unit/test_motion_blur.py
git add -u tests
git commit -m "blur: motion streak detector, largest-subject face blur, recorded face blur evidence (B1)"
```

---

### Task 4.2: Ảnh tối vào Lỗi, trừ ảnh tối có chủ đích (quyết định 6b)

**Files:**
- Modify: `src/otis_culling/otis_profiles.py` (`PARAMS["dark_warning_enabled"] = True`; thêm `MIGRATION_IGNORED`; `ProfileStore.__init__` bỏ qua các khóa đó)
- Modify: `src/otis_culling/culling/decision_policy.py` (`_image_rules`)
- Test: `tests/unit/test_dark_rule.py`
- Test cũ được phép sửa (chỉ kỳ vọng số dòng trong `policy_result["rules"]` hoặc thứ tự `rules[0]` do có thêm dòng `DARK_IMAGE`): `tests/integration/test_named_policy_outcomes.py`, `tests/unit/test_profiles_two_modes.py` (đổi `PARAMS["dark_warning_enabled"] is False` thành `is True`)

**Interfaces:**
- Produces: `otis_profiles.MIGRATION_IGNORED = frozenset({"dark_warning_enabled"})`. Khi tạo hồ sơ lần đầu, `ProfileStore` không coi khác biệt ở các khóa này là "cấu hình đang dùng" của người dùng.

Quy tắc mới trong `_image_rules` (thay khối `if settings.dark_warning_enabled:`):
- Chỉ chạy khi `settings.dark_warning_enabled` **và** `quality.get("exposure")` có giá trị (phiên cũ không có số đo thì bỏ qua, không thêm vào `missing`).
- Tính `fraction` như cũ. Nếu `fraction >= dark_fraction`: tìm các mặt có `face_id` thuộc `quality.get("subject_context", {}).get("face_ids", ())`.
  - Nếu có mặt với `luma` là số và `luma >= 60 / 255`: **không** thêm `DARK_IMAGE`, và ghi `quality["dark_measurement"]["lowkey_face"] = True`.
  - Ngược lại thêm `DARK_IMAGE`.

- [ ] **Step 1: Viết test**

```python
from otis_culling.core import disposition
from otis_culling.culling.decision_policy import evaluate
from v3_records import face, photo, settings


def _dark(record):
    record.quality_evidence["exposure"] = {"low_luma_fraction": .95, "luma_histogram": None}


def test_dark_rejected_unless_subject_face_lit(tmp_path):
    dark = photo(tmp_path, "a.jpg")
    _dark(dark)
    evaluate(dark, settings("automatic"))
    assert disposition(dark) == "reject" and "DARK_IMAGE" in dark.decision.issues
    lowkey = photo(tmp_path, "b.jpg")
    _dark(lowkey)
    lowkey.face_evidence["face_observations"] = [face(luma=.40)]
    lowkey.quality_evidence["subject_context"] = {"face_ids": ["face-0"]}
    evaluate(lowkey, settings("automatic"))
    assert disposition(lowkey) == "keep" and lowkey.quality_evidence["dark_measurement"]["lowkey_face"] is True


def test_old_session_without_exposure_is_not_flagged(tmp_path):
    old = photo(tmp_path, "c.jpg")
    evaluate(old, settings("automatic"))
    assert all(rule["code"] != "DARK_IMAGE" for rule in old.quality_evidence["policy_result"]["rules"])
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `otis_profiles.py`**
  - `PARAMS["dark_warning_enabled"]` thành `True`.
  - Thêm `MIGRATION_IGNORED = frozenset({"dark_warning_enabled"})`.
  - Trong `ProfileStore.__init__`, đổi điều kiện tạo `changed` thành `if hasattr(previous, k) and k not in MIGRATION_IGNORED and getattr(previous, k) != v`.
- [ ] **Step 4: Sửa `_image_rules`** theo quy tắc trên.
- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration tests/test_decision_profiles032.py`.
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/otis_profiles.py src/otis_culling/culling/decision_policy.py tests/unit/test_dark_rule.py
git add -u tests
git commit -m "exposure: reject dark frames unless the subject face is lit (low-key)"
```

---

### Task 4.3: S2 quay lưng / quay ngang trong ảnh nhóm, có công tắc gu

**Files:**
- Modify: `src/otis_culling/models/scene_subjects.py` (`SCENE_CODES` thêm `"TURNED_AWAY"`; `_subject_warnings`)
- Modify: `src/otis_culling/core.py` (`_REVIEW_WARNINGS` thêm `"TURNED_AWAY"`)
- Modify: `src/otis_culling/culling/decision_policy.py` (`evaluate`: tôn trọng `allow_group_turned_away`)
- Modify: `src/otis_culling/desktop/issue_presentation.py` (`record_explanation_parts`: thêm dòng ghi chú)
- Test: `tests/unit/test_turned_away.py`

**Interfaces:**
- Consumes: `back_view` (task 2.4), `subject_context["face_ids"]`, `["body_ids"]`, `["unmeasured_body_ids"]`
- Produces: dấu hiệu `TURNED_AWAY`, `quality_evidence["turned_away_note"]`

Quy tắc trong `_subject_warnings`, đặt ngay sau dòng `record.quality_evidence["unlocated_faces"] = missing`:
1. Đầu tiên `record.quality_evidence.pop("turned_away_note", None)`.
2. Đặt `unmeasured = context.get("unmeasured_body_ids", ())`. Chỉ xét khi `len(selected) + len(unmeasured) >= 3`.
3. Danh sách người quay:
   - mỗi mặt được chọn (`id(f) in selected`) có `yaw` là số và `abs(yaw) >= 70`;
   - mỗi thân `bodies[i]` có `f"body-{i}"` thuộc `context.get("body_ids", ())` và `back_view` là `True`.
4. Danh sách khác rỗng thì:
   - `issues.add("TURNED_AWAY")`;
   - `quality_evidence["turned_away_note"]` bằng `"Nhiều người cùng quay — có thể cố ý"` nếu từ 2 người trở lên, ngược lại `"Một người quay lệch khi cả nhóm nhìn máy"`.

Trong `evaluate`, ngay sau dòng `action = rule.get("action" if sufficient else "fallback", "review")`, thêm:

```python
        if code == "TURNED_AWAY" and params.get("allow_group_turned_away", True):
            action = "keep"
```

Trong `record_explanation_parts` (task 1.3), sau dòng lý do chính: nếu có `quality_evidence["turned_away_note"]` thì thêm đúng chuỗi đó làm một dòng.

- [ ] **Step 1: Viết test**

```python
from otis_culling.core import disposition
from otis_culling.culling.decision_policy import evaluate
from otis_culling.models.scene_subjects import analyze_scene_subjects
from v3_records import face, photo, settings


def _group(tmp_path, yaw_first, allow):
    record = photo(tmp_path, "g.jpg")
    record.face_evidence["face_observations"] = [
        face(face_id=f"face-{i}", face_region=[.1 + .25 * i, .2, .1, .14], yaw=yaw_first if i == 0 else 0.0)
        for i in range(3)]
    record.quality_evidence["variant_observation"] = {"version": 1, "status": "MEASURED", "people": []}
    opts = settings("automatic", subject_scope="all", allow_group_turned_away=allow)
    analyze_scene_subjects([record], opts)
    evaluate(record, opts)
    return record


def test_turned_person_in_group(tmp_path):
    allowed = _group(tmp_path, 80.0, True)
    assert "TURNED_AWAY" in allowed.decision.issues and disposition(allowed) == "keep"
    assert allowed.quality_evidence["turned_away_note"] == "Một người quay lệch khi cả nhóm nhìn máy"
    strict = _group(tmp_path, 80.0, False)
    assert disposition(strict) == "review"
    straight = _group(tmp_path, 10.0, False)
    assert "TURNED_AWAY" not in straight.decision.issues
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa theo quy tắc** (`scene_subjects`, `core`, `decision_policy`, `issue_presentation`).
- [ ] **Step 4: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration`.
- [ ] **Step 5: Commit**

```powershell
git add src/otis_culling/models/scene_subjects.py src/otis_culling/core.py src/otis_culling/culling/decision_policy.py src/otis_culling/desktop/issue_presentation.py tests/unit/test_turned_away.py
git commit -m "group shots: turned-away subjects with a profile switch (S2)"
```

---

### Task 4.4: Hạn mức Duyệt bằng điểm rủi ro (mục 7.2, quyết định 1 và 9)

**Files:**
- Create: `src/otis_culling/culling/review_quota.py`
- Modify: `src/otis_culling/culling/decision_policy.py` (`evaluate`: áp `review_quota.band`)
- Modify: `src/otis_culling/culling/groups.py` (`DuplicateService.apply_groups`, nhánh workflow 3)
- Test: `tests/unit/test_review_quota.py`

**Interfaces:**
- Produces:
  - `RISK_REJECT = 80`
  - `face_risk(face: dict, settings) -> int`
  - `photo_risk(record, settings) -> int`
  - `apply_review_quota(records: list, settings) -> None`
  - `quality_evidence["review_quota"] = {"risk": int, "band": "REJECT" | "REVIEW" | "OUTSIDE" | None}`

Điểm rủi ro một mặt (`face_risk`). Cộng dồn, tối đa 100. `tau = face._tau(settings.eye_sensitivity)`, `limit = analysis.blur_threshold(settings.blur_sensitivity)`.

| Thành phần | Điều kiện | Điểm |
| --- | --- | --- |
| BlinkCNN | `tau` khác `None`, `left_blink_score` và `right_blink_score` là số: cả hai ≥ `tau` → 40; đúng một cái ≥ `tau` → 20 | 40 / 20 |
| Chỉ số nháy mắt | `eye_blink_left`, `eye_blink_right` là số và `min(...) >= 0.5` | 15 |
| Mắt nhỏ so với bình thường (E2) | `open_ear_baseline` là số > 0, `left_ear`, `right_ear` là số, `min(ear) < 0.65 * open_ear_baseline` | 25 |
| Mặt không thẳng máy (quyết định 9) | `head_direction` thuộc `{"SIDE", "DOWN"}` hoặc `eye_gaze` thuộc `{"SIDE", "DOWN"}` | 15 |
| Mặt nhỏ hoặc hơi mờ | `face_width_px < 80`, hoặc (`limit` khác `None` và `normalized_face_blur` là số và `< 1.2 * limit`) | 10 |
| Che vùng mắt | `visibility["left_eye"]` hoặc `["right_eye"]` là `"UNCERTAIN"` | 10 |

Ngoại lệ:
- `posed_closed` là `True` và `params.get("allow_posed_closed_eyes", True)`: điểm mặt là 0.
- `eye_status == "SQUINT_SMILE"`: trừ 40, không dưới 0.

`photo_risk(record, settings)`:
- Lấy các mặt có `face_id` thuộc `subject_context.face_ids` và `significance` thuộc `{"SUBJECT", "PINNED"}`.
- Điểm ảnh = điểm mặt lớn nhất (không có mặt nào thì 0), cộng 30 nếu `{"EDGE_INTRUDER", "POSSIBLE_OUTSIDER"} & issues`.
- Tối đa 100.

`apply_review_quota(records, settings)` (chép đúng thứ tự):

```python
def apply_review_quota(records, settings):
    from ..core import disposition
    from .decision_policy import evaluate
    from .scenes import KEY, resolve_set
    if settings.workflow_version != 3 or not settings.decision_policy:
        return
    percent = settings.decision_policy.get("params", {}).get("review_quota_percent", 10)
    for record in records:
        record.quality_evidence.pop("review_quota", None)
    ok = [r for r in records if r.status == "OK" and r.quality_evidence.get("policy_result")]
    for record in ok:
        evaluate(record, settings)
    eligible = [r for r in ok if r.decision.override is None and not r.quality_evidence.get("merge_protected")
                and disposition(r) == "keep" and r.quality_evidence["policy_result"]["action"] == "keep"]
    scored = [(photo_risk(r, settings), r) for r in eligible]
    scored = [(risk, r) for risk, r in scored if risk > 0]
    already = sum(disposition(r) == "review" for r in ok)
    capacity = max(0, int(len(ok) * percent / 100) - already)
    rest = sorted(((risk, r) for risk, r in scored if risk < RISK_REJECT), key=lambda item: (-item[0], item[1].asset.asset_id))
    for risk, record in scored:
        record.quality_evidence["review_quota"] = {"risk": risk, "band": "REJECT" if risk >= RISK_REJECT else None}
    for position, (risk, record) in enumerate(rest):
        record.quality_evidence["review_quota"]["band"] = "REVIEW" if position < capacity else "OUTSIDE"
    touched = [record for _, record in scored]
    for record in touched:
        evaluate(record, settings)
    sets = {r.quality_evidence.get(KEY, {}).get("set_id") for r in touched} - {None}
    for set_id in sorted(sets):
        members = [r for r in records if r.quality_evidence.get(KEY, {}).get("set_id") == set_id]
        for member in members:
            member.quality_evidence[KEY]["representative_eligible"] = member.quality_evidence["policy_result"]["action"] == "keep"
        resolve_set(members)
        for member in members:
            evaluate(member, settings)
```

Trong `evaluate`, ngay **trước** dòng `if "STALE_MEASUREMENTS" in missing:`, thêm:

```python
    band = quality.get("review_quota", {}).get("band")
    if action == "keep" and band == "REJECT":
        action, winning = "reject", "SUSPECT_REJECT"
    elif action == "keep" and band == "REVIEW":
        action, winning = "review", "SUSPECT_REVIEW"
```

Và ngay sau khối thêm `"SHARP_SUBJECT"` vào `positive`: `if band == "OUTSIDE": positive.append("SUSPECT_OUTSIDE_QUOTA")`.

Trong `DuplicateService.apply_groups`, nhánh workflow 3, sau vòng `for record in records: if provisional or ...: evaluate(record, settings)`, thêm:

```python
            if settings.decision_policy and not provisional:
                from .review_quota import apply_review_quota
                apply_review_quota(records, settings)
```

- [ ] **Step 1: Viết test**

```python
from otis_culling.core import disposition
from otis_culling.culling.decision_policy import evaluate
from otis_culling.culling.review_quota import apply_review_quota, photo_risk
from v3_records import face, photo, settings

HIGH = dict(left_blink_score=.8, right_blink_score=.9, eye_blink_left=.6, eye_blink_right=.7,
            open_ear_baseline=.30, left_ear=.15, right_ear=.16)


def _row(tmp_path, name, **values):
    record = photo(tmp_path, name)
    record.face_evidence["face_observations"] = [face(**values)]
    record.quality_evidence["subject_context"] = {"face_ids": ["face-0"]}
    return record


def test_bands_follow_risk_and_capacity(tmp_path):
    opts = settings("automatic", review_quota_percent=10)
    high = _row(tmp_path, "high.jpg", **HIGH)
    mid = _row(tmp_path, "mid.jpg", left_blink_score=.8, right_blink_score=.9)
    low1 = _row(tmp_path, "low1.jpg", head_direction="SIDE")
    low2 = _row(tmp_path, "low2.jpg", face_width_px=60)
    clean = [_row(tmp_path, f"c{i}.jpg") for i in range(16)]
    rows = [high, mid, low1, low2, *clean]
    assert [photo_risk(r, opts) for r in (high, mid, low1, low2)] == [80, 40, 15, 10]
    for r in rows:
        evaluate(r, opts)
    apply_review_quota(rows, opts)
    assert disposition(high) == "reject" and high.quality_evidence["policy_result"]["winning"] == "SUSPECT_REJECT"
    assert disposition(mid) == "review" and disposition(low1) == "review"
    assert disposition(low2) == "keep"
    assert "SUSPECT_OUTSIDE_QUOTA" in low2.quality_evidence["policy_result"]["positive_signs"]
    assert all(disposition(r) == "keep" for r in clean)


def test_manual_choice_and_posed_eyes_are_never_banded(tmp_path):
    opts = settings("automatic")
    manual = _row(tmp_path, "m.jpg", **HIGH)
    manual.decision.set_manual(True)
    posed = _row(tmp_path, "p.jpg", posed_closed=True, **HIGH)
    for r in (manual, posed):
        evaluate(r, opts)
    apply_review_quota([manual, posed], opts)
    assert disposition(manual) == "keep" and "review_quota" not in manual.quality_evidence
    assert disposition(posed) == "keep" and "review_quota" not in posed.quality_evidence


def test_quota_ignores_records_without_new_fields(tmp_path):
    opts = settings("automatic")
    old = photo(tmp_path, "old.jpg")
    old.face_evidence["face_observations"] = [{"face_id": "face-0", "face_region": [.1, .1, .1, .1]}]
    evaluate(old, opts)
    apply_review_quota([old], opts)
    assert disposition(old) == "keep"
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `review_quota.py`** (`RISK_REJECT`, `face_risk`, `photo_risk`, `apply_review_quota` như trên).
- [ ] **Step 4: Sửa `evaluate` và `apply_groups`** như trên.
- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration`. Test cũ đỏ vì một ảnh `keep` nay thành `review`/`reject` do điểm rủi ro: dừng lại và báo tên test, **không** sửa. Ngoại lệ: được thêm `review_quota_percent=0` vào thiết lập gu của chính test đó, khi test kiểm một luật khác và không liên quan hạn mức.
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/culling/review_quota.py src/otis_culling/culling/decision_policy.py src/otis_culling/culling/groups.py tests/unit/test_review_quota.py
git add -u tests
git commit -m "policy: risk-scored review quota replaces keep-on-uncertain (7.2)"
```

---

### Task 4.5: Nguồn ghép vào Duyệt theo cặp, "Giữ cả 2 / Bỏ cả 2" (quyết định 3)

**Files:**
- Modify: `src/otis_culling/core.py` (`policy_disposition`: nhánh `merge_protected`)
- Modify: `src/otis_culling/culling/merge_review.py` (thêm `merge_partners`)
- Modify: `src/otis_culling/app.py` (`set_manual_choice`)
- Modify: `src/otis_culling/desktop/photo_actions.py` (`label_choices` thêm `pair`)
- Modify: `src/otis_culling/desktop/detail_decision.py` (`comparison_record`: đối tác ghép trước tiên)
- Modify: `src/otis_culling/desktop/detail_dialog.py` (`_update_labels`: bật so sánh và nhãn nút cho cặp ghép)
- Modify: `src/otis_culling/desktop/large_review.py` (lời gọi `label_choices`)
- Modify: `src/otis_culling/desktop/review_filters.py` (`tags`: thêm `MERGE_SOURCE` khi `merge_protected`)
- Test: `tests/unit/test_merge_pair_review.py`
- Test cũ được phép sửa (chỉ kỳ vọng `merge_protected` → `keep`/`MERGE_PROTECTED`, đổi thành `review`/`MERGE_SOURCE`): `tests/integration/test_named_policy_outcomes.py`, `tests/integration/test_v3_merge_review.py`, `tests/ui/test_detail_compare033.py`

**Interfaces:**
- Produces:
  - `merge_partners(records: list, record) -> list`: các bản ghi khác (không phải chính nó) có `quality_evidence["merge_protected"]` và cùng `quality_evidence["burst_v3"]["scene_id"]`
  - `label_choices(keep_button, reject_button, name, *, comparing=False, pair=False)`: khi `pair=True`, chữ trên hai nút là `"Giữ cả 2"` và `"Bỏ cả 2"`; tên trợ năng là `f"{chữ nút} · {name}"`
  - `policy_disposition` trả `("review", "MERGE_SOURCE")` cho nguồn ghép chưa được chọn tay

- [ ] **Step 1: Viết test**

```python
from otis_culling.core import disposition, policy_disposition
from otis_culling.culling.decision_policy import evaluate
from otis_culling.culling.merge_review import merge_partners
from otis_culling.desktop.review_filters import tags
from v3_records import photo, settings


def test_merge_sources_go_to_review_as_a_pair(tmp_path):
    base, donor, other = (photo(tmp_path, n) for n in ("base.jpg", "donor.jpg", "x.jpg"))
    for r in (base, donor, other):
        r.quality_evidence["burst_v3"] = {"scene_id": "S-1", "state": "PROTECTED"}
        evaluate(r, settings())
    base.quality_evidence["merge_protected"] = donor.quality_evidence["merge_protected"] = True
    assert policy_disposition(base.status, base.decision, base.quality_evidence) == ("review", "MERGE_SOURCE")
    assert merge_partners([base, donor, other], base) == [donor]
    base.decision.set_manual(True)
    assert disposition(base) == "keep" and "MERGE_SOURCE" in tags(base)
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa**
  1. `core.policy_disposition`: đổi `return "keep", "MERGE_PROTECTED"` thành `return "review", "MERGE_SOURCE"`.
  2. `merge_review.merge_partners` theo Interfaces.
  3. `review_filters.tags`: ngay trước câu `return` cuối, thêm `if record.quality_evidence.get("merge_protected"): codes.add("MERGE_SOURCE")`.
  4. `app.set_manual_choice`: thay `return self._record_review([record], keep)` bằng:

```python
        from .culling.merge_review import merge_partners
        partners = [r for r in merge_partners(self.model.analyses, record) if r.status == "OK"]
        return self._record_review([record, *partners], keep)
```

  5. `photo_actions.label_choices`: thêm tham số `pair=False`. Khi `pair` là `True`: đặt `keep_button.setText("Giữ cả 2")`, `reject_button.setText("Bỏ cả 2")`, tên trợ năng và tooltip là `f"{chữ nút} · {name}"`, rồi `return`.
  6. `detail_decision.comparison_record`: ngay đầu hàm (trước kiểm `PROVISIONAL`), thêm:

```python
    if record.quality_evidence.get("merge_protected"):
        from ..culling.merge_review import merge_partners
        partners = merge_partners(list(records), record)
        if partners:
            return lookup(partners[0].asset.asset_id) or partners[0]
```

  7. `detail_dialog._update_labels`: ngay trước dòng `peer = comparison_record(...)`, thêm `if rec.quality_evidence.get("merge_protected"): self.compare_button.setChecked(True)`. Ở lời gọi `label_choices(...)` (khoảng dòng 434), thêm `pair=bool(rec.quality_evidence.get("merge_protected"))`.
  8. `large_review.py`, trong `_show_record(self, record)`: đổi `label_choices(self.keep_button, self.reject_button, asset.path.name)` thành `label_choices(self.keep_button, self.reject_button, asset.path.name, pair=bool(record.quality_evidence.get("merge_protected")))`.
- [ ] **Step 4: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration tests/ui`.
- [ ] **Step 5: Commit**

```powershell
git add -u src tests
git add tests/unit/test_merge_pair_review.py
git commit -m "merge sources: review as a pair with keep-both / reject-both"
```

---

### Cuối Đợt 4

- [ ] Chạy toàn bộ test (README mục 2).
- [ ] Chạy `run_folder.py` cho hai thư mục, ra `eval\dot4-1.json` và `eval\dot4-2.json`. `review_rate` phải ≤ 0,10. Nếu đã có nhãn: chạy `score.py`, rồi chép bảng vào `ket-qua-do.md` dưới tiêu đề `## Đợt 4`.
