# Đợt 3: Gom ảnh trùng

> Đọc `00-README.md` trước (đặc biệt mục 6, quyết định 1–4). Test mới đặt trong `tests/unit/`.

**Mục tiêu:**
- Thời gian chụp có phần giây lẻ.
- D2: hai tấm cách nhau ≤ 10 giây, màu gần nhau thì luôn được DINOv2 xét có cùng cảnh hay không (kể cả khi zoom hoặc lệch khung làm dấu vân ảnh lệch nhiều).
- D1 + D3: trong cùng cảnh, tấm chụp liền (≤ 2 giây) hoặc cùng khung sau khi bù zoom (≤ 10 giây) là "cùng khoảnh khắc", trừ khi có thay đổi lớn.
- S5: có người hoặc tay lọt mép khung. G1: đo lóa.
- D5: xếp hạng tấm đại diện theo 7 tiêu chí.

---

### Task 3.1: Đọc phần giây lẻ của thời gian chụp

**Files:**
- Modify: `src/otis_culling/sources/exif.py` (`inspect_jpeg`)
- Test: `tests/unit/test_exif_subseconds.py`

- [ ] **Step 1: Viết test**

```python
from pathlib import Path

from PIL import Image

from otis_culling.sources.exif import inspect_jpeg


def _jpeg(path, subsec=None):
    exif = Image.Exif()
    ifd = exif.get_ifd(34665)
    ifd[36867], ifd[36881] = "2026:11:01 10:00:00", "+07:00"
    if subsec is not None:
        ifd[37521] = subsec
    Image.new("RGB", (8, 8)).save(path, exif=exif)
    return Path(path)


def test_subseconds_added(tmp_path):
    whole = inspect_jpeg(_jpeg(tmp_path / "a.jpg"), 0).captured_at_utc.timestamp()
    assert inspect_jpeg(_jpeg(tmp_path / "b.jpg", "45"), 0).captured_at_utc.timestamp() == whole + .45
    assert inspect_jpeg(_jpeg(tmp_path / "c.jpg", "7"), 0).captured_at_utc.timestamp() == whole + .7
    assert inspect_jpeg(_jpeg(tmp_path / "d.jpg", " x "), 0).captured_at_utc.timestamp() == whole
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `inspect_jpeg`**
  - Thêm `timedelta` vào dòng import `datetime`.
  - Trong nhánh `try` (sau khi `parsed` được tạo, trước `return ExifObservation(...)`), thêm:

```python
                subsec = camera.get(37521) or exif.get(37521)
                digits = subsec.strip() if isinstance(subsec, str) else ""
                if digits.isdigit():
                    parsed += timedelta(seconds=int(digits) / 10 ** len(digits))
```

- [ ] **Step 4: Chạy, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/integration/test_source_roots_and_exif.py tests/integration/test_camera_metadata_scan.py`.
- [ ] **Step 5: Commit**

```powershell
git add src/otis_culling/sources/exif.py tests/unit/test_exif_subseconds.py
git commit -m "exif: include SubSecTimeOriginal in capture time"
```

---

### Task 3.2: D2 gom cảnh bằng DINOv2; D1 + D3 luật loạt chụp

**Files:**
- Modify: `src/otis_culling/culling/similarity.py` (`classify_pair`, nhánh có thời gian)
- Create: `src/otis_culling/culling/burst.py`
- Modify: `src/otis_culling/culling/scenes.py` (`refresh_scene_variants`, `resolve_set`)
- Test: `tests/unit/test_burst_rule.py`
- Test cũ được phép sửa:
  - `tests/integration/test_editorial_moments033.py`: CHỈ một chỗ — trong hàm `settings(style="balanced")`, ngay sau dòng `policy["params"]["moment_style"] = style`, thêm `policy["params"]["burst_gap_s"] = 0.0`. Các test này kiểm luật so khoảnh khắc cũ, nên tắt luật loạt cho chúng. (`tests/integration/test_pinned_edge_gesture.py` dùng lại hàm này nên tự xanh.)
  - `tests/unit/test_phash256_temporal_gates.py`, `tests/unit/test_burst_similarity.py`, `tests/integration/test_v3_scene_duplicates.py`, `tests/integration/test_embedding_group_fallback.py`: chỉ kỳ vọng `SEPARATE` cho cặp ≤ 10 giây có màu ≤ 55 (nay là `AMBIGUOUS`).

**Interfaces:**
- Produces (`burst.py`):
  - `EDITORIAL_BASES = frozenset({"verified_source_tiles", "burst_time"})`
  - Hằng số: `ZOOM_WINDOW_S = 10.0`, `WRIST = (.6, .9)`, `YAW = (25., 37.5)`, `PITCH = (15., 22.5)`, `SMILE = (.40, .60)`, `HAND = (.34, .50)`, `HAND_MIN_WIDTH = .03`
  - `framing_match(a, b, keep_wide_and_close: bool = False) -> bool`
  - `significant_change(a, b) -> PairFinding | None`
  - `burst_moment(a, b, finding: PairFinding, settings) -> PairFinding`
- Consumes: `variants.PairFinding`, `variants._identity`, `variants._face`, `variants._vector_distance`. Tham số `burst_gap_s`, `keep_wide_and_close` từ `settings.decision_policy["params"]` (task 1.1).

**D2 (`similarity.classify_pair`):** ở dòng cuối nhánh có thời gian, đổi

```python
    if color <= 55 and distance <= min(112, limit + (48 if gap <= 2 else 16)):
        return PairDecision.AMBIGUOUS
```

thành

```python
    if color <= 55:
        # Zoom and reframing move the hash far; DINOv2 verifies the scene instead (D2).
        return PairDecision.AMBIGUOUS
```

**Luật loạt (`burst_moment`):**
1. Trả lại nguyên `finding` khi gặp **bất kỳ** điều kiện nào sau:
   - `finding.state` là `"CONFIRMED"` hoặc `"MOMENT"`;
   - `finding.basis == "source_conflict"`;
   - `a.asset.root != b.asset.root`;
   - với `a` hoặc `b`: `timestamp_confidence` không thuộc `{"EXIF", "PROVIDED"}`, hoặc `captured_at` không phải số hữu hạn > 0, hoặc `status != "OK"`, hoặc `asset.pair_conflict`, hoặc `quality_evidence.get("source_requires_reanalysis")`, hoặc `quality_evidence.get("variant_observation", {}).get("status") != "MEASURED"` (thiếu số đo thân thì không dám gom).
2. `gap = abs(a.asset.captured_at - b.asset.captured_at)`. `params = (settings.decision_policy or {}).get("params", {})`.
3. Nếu `gap > params.get("burst_gap_s", 2.0)`: chỉ đi tiếp khi `gap <= ZOOM_WINDOW_S` **và** `framing_match(a, b, params.get("keep_wide_and_close", False))`; ngược lại trả `finding`.
4. `change = significant_change(a, b)`. Có thay đổi lớn thì trả `change`. Không có thì trả `PairFinding("MOMENT", "Chụp liền trong cùng loạt, không có thay đổi lớn.", basis="burst_time")`.

**`significant_change(a, b)`:**
- Chủ thể của một bản ghi là các phần tử `variant_observation["people"][i]` có `f"body-{i}"` thuộc `subject_context["body_ids"]`, hoặc mặt của nó (`_face(record, p)`) có `face_id` thuộc `subject_context["face_ids"]`.
- Nếu số chủ thể của `a` khác số chủ thể của `b`: trả ngay `PairFinding("VARIANT", "Số chủ thể ở hai tấm khác nhau.", "body", basis="burst_change")` (có người vào/ra khung).
- Ghép người giữa hai tấm theo `_identity(record, p)` (chỉ ghép khi khác `None`). Người không ghép được thì bỏ qua.
- Với từng cặp người ghép được (đánh số `idx` theo thứ tự chủ thể của `a`), ghi chú `label = f"Người {idx + 1} · {mô tả}"`:
  - `eye_status` của hai mặt là đúng một `"OPEN"` và một `"CLOSED"`: trả ngay `PairFinding("VARIANT", label("mắt mở/nhắm khác nhau."), "face", idx, basis="burst_change")`.
  - Tính các độ lệch:
    - cổ tay `"15"` và `"16"`: `_vector_distance` trên `pose`, ngưỡng `WRIST`, vùng `"body"`, mô tả `"tay đổi vị trí rõ."`;
    - `yaw`: ngưỡng `YAW`, `"face"`, `"quay mặt khác hẳn."`;
    - `pitch`: ngưỡng `PITCH`, `"face"`, `"cúi/ngẩng khác hẳn."`;
    - `smile`: ngưỡng `SMILE`, `"face"`, `"nụ cười khác hẳn."`;
    - mỗi bàn tay `left`/`right`: chỉ tính khi cả hai `hands[side]["region"]` có 4 số và bề rộng `region[2] >= HAND_MIN_WIDTH`. Dùng `_vector_distance` trên `shape`, ngưỡng `HAND`, vùng `side + "_hand"`, `"cử chỉ tay khác hẳn."`.
  - Mỗi ngưỡng là cặp `(thường, lớn)`. Một độ lệch `> lớn` thì trả ngay `VARIANT`. Độ lệch `> thường` thì cộng 1 vào bộ đếm dùng chung **cho mọi người trong ảnh**; bộ đếm đạt 2 thì trả `VARIANT`. Mọi `VARIANT` đều có `basis="burst_change"`, `region` và `person=idx` của độ lệch đó.
- Không có gì thì trả `None`.

- [ ] **Step 1: Viết test**

```python
from types import SimpleNamespace

from otis_culling.core import disposition
from otis_culling.culling import burst
from otis_culling.culling.similarity import CandidateEvidence, PairDecision, classify_pair
from otis_culling.culling.variants import PairFinding
from v3_records import face, photo, settings

REVIEW = PairFinding("REVIEW", "Cần so.")


def _person_photo(tmp_path, name, t, **face_values):
    record = photo(tmp_path, name, t=t)
    record.face_evidence["face_observations"] = [face(scene_person_id="p1", match_confidence="HIGH", **face_values)]
    record.quality_evidence["subject_context"] = {"face_ids": ["face-0"], "body_ids": ["body-0"]}
    record.quality_evidence["variant_observation"] = {"version": 1, "status": "MEASURED", "people": [
        {"face_index": 0, "region": [.3, .2, .3, .7], "pose": {"15": [-.5, 1.0], "16": [.5, 1.0]}, "hands": {}}]}
    return record


def test_d2_far_hash_close_in_time_is_ambiguous():
    a = CandidateEvidence(bytes(32), 100.0, (100., 100., 100., 20., 20., 20.))
    b = CandidateEvidence((2 ** 100 - 1).to_bytes(32, "little"), 104.0, (104., 100., 100., 20., 20., 20.))
    assert classify_pair(a, b) is PairDecision.AMBIGUOUS


def test_burst_merges_small_change(tmp_path):
    a = _person_photo(tmp_path, "a.jpg", 100.0, smile=.1)
    b = _person_photo(tmp_path, "b.jpg", 101.2, smile=.3)
    found = burst.burst_moment(a, b, REVIEW, settings())
    assert found.state == "MOMENT" and found.basis == "burst_time"


def test_eye_flip_or_two_small_signals_keep_both(tmp_path):
    a = _person_photo(tmp_path, "a.jpg", 100.0, eye_status="OPEN")
    b = _person_photo(tmp_path, "b.jpg", 101.0, eye_status="CLOSED")
    assert burst.burst_moment(a, b, REVIEW, settings()).state == "VARIANT"
    c = _person_photo(tmp_path, "c.jpg", 100.0, smile=.0, yaw=0.0)
    d = _person_photo(tmp_path, "d.jpg", 101.0, smile=.45, yaw=30.0)
    assert burst.burst_moment(c, d, REVIEW, settings()).state == "VARIANT"


def test_burst_requires_trusted_time(tmp_path):
    a = _person_photo(tmp_path, "a.jpg", 100.0)
    b = _person_photo(tmp_path, "b.jpg", 100.0)
    b.asset.timestamp_confidence = "FALLBACK_MTIME"
    assert burst.burst_moment(a, b, REVIEW, settings()) is REVIEW


def test_burst_allows_companions_same_root(tmp_path):
    a = _person_photo(tmp_path, "a.jpg", 100.0)
    b = _person_photo(tmp_path, "b.jpg", 101.0)
    a.asset.companions = (tmp_path / "a.ARW",)
    assert burst.burst_moment(a, b, REVIEW, settings()).state == "MOMENT"
    b.asset.root = tmp_path / "other"
    assert burst.burst_moment(a, b, REVIEW, settings()) is REVIEW


def test_zoom_window_needs_matching_frame(tmp_path, monkeypatch):
    a = _person_photo(tmp_path, "a.jpg", 100.0)
    b = _person_photo(tmp_path, "b.jpg", 104.0)
    monkeypatch.setattr(burst, "framing_match", lambda *args, **kw: True)
    assert burst.burst_moment(a, b, REVIEW, settings()).state == "MOMENT"
    monkeypatch.setattr(burst, "framing_match", lambda *args, **kw: False)
    assert burst.burst_moment(a, b, REVIEW, settings()) is REVIEW


def test_scene_variants_turn_burst_into_one_kept_frame(tmp_path, monkeypatch):
    from otis_culling.culling import scenes
    a = _person_photo(tmp_path, "a.jpg", 100.0)
    b = _person_photo(tmp_path, "b.jpg", 101.0)
    for r in (a, b):
        r.quality_evidence["burst_v3"] = dict(scene_id="S-1", display_name=r.asset.path.name, state="SCENE",
                                              original_auto_keep=True, variant_id=None, set_id=None,
                                              representative_id=None, reason="")
    monkeypatch.setattr(scenes, "compare_variants", lambda x, y: REVIEW)
    monkeypatch.setattr("otis_culling.culling.moments.compare_moment", lambda x, y, style, strict: strict)
    scenes.refresh_scene_variants([a, b], settings())
    outcomes = sorted(disposition(r) for r in (a, b))
    assert outcomes == ["keep", "reject"]
    assert {r.quality_evidence["burst_v3"]["state"] for r in (a, b)} == {"MOMENT"}
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `classify_pair`** (khối D2 ở trên).
- [ ] **Step 4: Viết `burst.py`**

`framing_match` (giải thuật cố định, chép đúng):

```python
def _gray(png):
    if not png:
        return None
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)


def framing_match(a, b, keep_wide_and_close=False):
    """Same framing after zoom/shift: ORB features + RANSAC similarity on the 450 px thumbnails."""
    first, second = _gray(a.thumbnail_png), _gray(b.thumbnail_png)
    if first is None or second is None:
        return False
    orb = cv2.ORB_create(1500)
    keys_a, desc_a = orb.detectAndCompute(first, None)
    keys_b, desc_b = orb.detectAndCompute(second, None)
    if desc_a is None or desc_b is None:
        return False
    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(desc_a, desc_b)
    if len(matches) < 30:
        return False
    pa = np.float32([keys_a[m.queryIdx].pt for m in matches])
    pb = np.float32([keys_b[m.trainIdx].pt for m in matches])
    matrix, inliers = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=4.0)
    if matrix is None or inliers is None:
        return False
    count = int(inliers.sum())
    if count < 40 or count < .25 * len(matches):
        return False
    scale = hypot(matrix[0, 0], matrix[1, 0])
    angle = degrees(atan2(matrix[1, 0], matrix[0, 0]))
    low, high = (.83, 1.2) if keep_wide_and_close else (.5, 2.)
    return low <= scale <= high and abs(angle) <= 5
```

Viết `significant_change` và `burst_moment` theo đặc tả ở trên. Import: `from math import atan2, degrees, hypot, isfinite`, `import cv2`, `import numpy as np`, `from .variants import PairFinding, _face, _identity, _vector_distance`.

- [ ] **Step 5: Sửa `scenes.py`**
  1. `refresh_scene_variants`: trong khối

```python
                finding = compare_variants(a, b)
                if style in STYLES:
                    finding = compare_moment(a, b, style, finding)
```

     thêm hai dòng **trong** `if style in STYLES:`, ngay sau `compare_moment`:

```python
                    from .burst import burst_moment
                    finding = burst_moment(a, b, finding, settings)
```

  2. Thay dòng `mixed_moment = any('verified_source_tiles' in others.values() for others in links.values())` bằng:

```python
        from .burst import EDITORIAL_BASES
        mixed_moment = any(v in EDITORIAL_BASES for others in links.values() for v in others.values())
```

  3. `resolve_set`: đổi `editorial = r is rep or rep is None or basis == 'verified_source_tiles'` thành `editorial = r is rep or rep is None or basis in EDITORIAL_BASES`. Thêm `from .burst import EDITORIAL_BASES` ở đầu thân hàm `resolve_set`.
- [ ] **Step 6: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration`.
- [ ] **Step 7: Commit**

```powershell
git add src/otis_culling/culling/similarity.py src/otis_culling/culling/burst.py src/otis_culling/culling/scenes.py tests/unit/test_burst_rule.py
git add -u tests
git commit -m "duplicates: DINO scene gate for reframed shots, burst rule with big-change guard (D1-D3)"
```

---

### Task 3.3: S5 người/tay lọt mép khung; G1 đo lóa

**Files:**
- Modify: `src/otis_culling/engine.py` (`analyze_asset`: ghi `quality_evidence["glare_fraction"]`)
- Modify: `src/otis_culling/models/scene_subjects.py` (`_subject_warnings`: thêm `EDGE_INTRUDER`)
- Modify: `src/otis_culling/core.py` (`_REVIEW_WARNINGS` thêm `"EDGE_INTRUDER"`)
- Test: `tests/unit/test_edge_and_glare.py`

**Interfaces:**
- Produces:
  - `engine.glare_fraction(rgb: np.ndarray) -> float`: tỉ lệ điểm ảnh có HSV `V >= 250` và `S <= 30`, làm tròn 5 chữ số
  - Dấu hiệu `EDGE_INTRUDER`
  - `quality_evidence["glare_fraction"]`

Quy tắc `EDGE_INTRUDER` (đặt trong `_subject_warnings`, ngay sau khối gán `unlocated_faces`):
- Dải mép `EDGE = 0.08` (8% mỗi cạnh).
- Một khung chạm mép khi `x < EDGE` hoặc `y < EDGE` hoặc `x + w > 1 - EDGE` hoặc `y + h > 1 - EDGE`.
- Bật `EDGE_INTRUDER` khi có **một** trong hai:
  1. Một thân `variant_observation.people[i]` có `region`, `f"body-{i}"` **không** thuộc `subject_context["body_ids"]`, mặt của thân (nếu có) không có `significance` là `SUBJECT`/`PINNED`, khung chạm mép, và diện tích `w*h >= 0.01`.
  2. Một bàn tay `people[i]["hands"][side]` có `region` chạm mép, với `f"body-{i}"` không thuộc `body_ids`.
- Khi bật, thêm `{"code": "EDGE_INTRUDER", "region": "body", "box": <khung>}` vào `record.quality_evidence.setdefault("edge_regions", [])`. Đầu hàm `_subject_warnings`, thêm `"EDGE_INTRUDER"` vào tập bị xóa cùng `SCENE_CODES`: đổi `SCENE_CODES` thành `{..., "EDGE_INTRUDER"}` và đặt `record.quality_evidence["edge_regions"] = []`.

- [ ] **Step 1: Viết test**

```python
import numpy as np

from otis_culling.engine import glare_fraction
from otis_culling.models.scene_subjects import analyze_scene_subjects
from v3_records import face, photo, settings


def test_glare_fraction():
    rgb = np.zeros((10, 10, 3), np.uint8)
    rgb[:2] = 255
    assert glare_fraction(rgb) == .2


def test_guest_at_edge_flagged(tmp_path):
    record = photo(tmp_path, "a.jpg")
    record.face_evidence["face_observations"] = [face()]
    record.quality_evidence["variant_observation"] = {"version": 1, "status": "MEASURED", "people": [
        {"face_index": 0, "region": [.35, .15, .3, .8], "pose": {}, "hands": {}},
        {"face_index": None, "region": [.0, .3, .12, .6], "pose": {}, "hands": {}}]}
    analyze_scene_subjects([record], settings("automatic"))
    assert "EDGE_INTRUDER" in record.decision.issues
    record.quality_evidence["variant_observation"]["people"].pop()
    analyze_scene_subjects([record], settings("automatic"))
    assert "EDGE_INTRUDER" not in record.decision.issues
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `glare_fraction`** (dùng `cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)`). Trong `analyze_asset`, ngay sau `record.color_signature = _signature(rgb)`, thêm `if opts.workflow_version >= 3: record.quality_evidence["glare_fraction"] = glare_fraction(rgb)`. Lưu ý dòng `record.quality_evidence = json.loads(...)` ở dưới **ghi đè** dict, nên phải đặt lệnh gán `glare_fraction` **sau** dòng đó. Đặt ngay sau `record.quality_evidence = json.loads(json.dumps(asdict(metrics), allow_nan=False))`.
- [ ] **Step 4: Thêm quy tắc `EDGE_INTRUDER`** vào `_subject_warnings`. Sửa `core._REVIEW_WARNINGS`.
- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration tests/test_engine.py`.
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/engine.py src/otis_culling/models/scene_subjects.py src/otis_culling/core.py tests/unit/test_edge_and_glare.py
git commit -m "subjects: flag people or hands entering at the frame edge; measure glare"
```

---

### Task 3.4: D5 xếp hạng tấm đại diện

**Files:**
- Modify: `src/otis_culling/culling/ranker.py` (`rank_group`: khóa sắp xếp)
- Test: `tests/unit/test_rank_order.py`
- Test cũ được phép sửa (chỉ thứ tự đại diện khi các tấm khác nhau về tiêu chí mới): `tests/integration/test_group_rank_and_manual_quota.py`, `tests/ui/test_v3_representative.py`, `tests/ui/test_033_representative_source.py`

**Interfaces:**
- Consumes: `issues` gồm `BLUR`, `MOTION_BLUR`, `FACE_REGION_UNCERTAIN`, `EDGE_INTRUDER`, `POSSIBLE_OUTSIDER`; trường mặt `expression`, `left_ear`, `right_ear`, `open_ear_baseline`; `quality_evidence["glare_fraction"]`.
- Produces: `ranker.rank_signals(rec, faces) -> dict` với các khóa `blurred`, `covered`, `edge`, `expression`, `eye_ratio`, `glare`.

Thứ tự sắp (tấm đầu tiên là đại diện). Các khóa mới chèn vào khóa cũ như sau:

```text
(already_rejected, closed, blurred, covered or edge, sharp_bucket, portrait_penalties, metric != "FACE",
 visibility, -pose_score, preferences, -expression, -eye_ratio, glare, -sharpness, -frame_sharpness, asset_id)
```

Định nghĩa từng khóa (`faces` là các mặt hợp lệ mà `rank_group` đã lọc):

| Khóa | Cách tính |
| --- | --- |
| `blurred` | `1` nếu `{"BLUR", "MOTION_BLUR"} & rec.decision.issues`, ngược lại `0` |
| `covered` | `1` nếu có `"FACE_REGION_UNCERTAIN"` trong `issues` |
| `edge` | `1` nếu `{"EDGE_INTRUDER", "POSSIBLE_OUTSIDER"} & issues` |
| `covered or edge` | `max(covered, edge)` |
| `sharp_bucket` | `0` nếu `x.sharpness >= 0.85 * max_sharpness_cùng_metric` trong nhóm, ngược lại `1` |
| `expression` | `group_expression(faces)` (task 2.2), `None` thì coi là `0`. Chỉ tính khi mọi mặt trong `faces` có `visibility` của `left_eye`, `right_eye`, `mouth` đều `"CLEAR"`; ngược lại là `0`. Sau khi tính cho cả nhóm: nếu các tấm có tập `scene_person_id` (của mặt hợp lệ, không phải `BACKGROUND`) khác nhau thì đặt `expression = 0` cho **mọi** tấm (không so nụ cười giữa hai người khác nhau) |
| `eye_ratio` | trung bình các mặt có `open_ear_baseline` là số: `min(left_ear, right_ear) / open_ear_baseline`, chặn trên ở 1,2; không có mặt nào thì `1` |
| `glare` | `rec.quality_evidence.get("glare_fraction", 0)`, làm tròn 3 chữ số |

Tính `max_sharpness_cùng_metric` sau khi đã có danh sách `candidates`: mỗi `metric` (`"FACE"`/`"FRAME"`) lấy `max(sharpness)` riêng.

Chỉ chèn khóa mới vào **khóa sắp xếp** `candidates.sort(key=...)`. Phần tính `close_alternative` giữ nguyên.

- [ ] **Step 1: Viết test**

```python
from otis_culling.culling.ranker import rank_group
from v3_records import face, photo, settings


def _member(tmp_path, name, **values):
    issues = values.pop("issues", ())
    record = photo(tmp_path, name, issues=issues)
    record.face_evidence["face_observations"] = [face(**values)]
    record.quality_evidence["glare_fraction"] = values.get("glare", 0)
    return record


def test_clean_frame_beats_sharper_frame_with_intruder(tmp_path):
    sharp_intruder = _member(tmp_path, "a.jpg", normalized_face_blur=.30, issues=["EDGE_INTRUDER"])
    clean = _member(tmp_path, "b.jpg", normalized_face_blur=.20)
    order = [row.asset_id for row in rank_group([sharp_intruder, clean], settings())]
    assert order[0] == "b.jpg"


def test_expression_breaks_tie_inside_sharp_bucket(tmp_path):
    neutral = _member(tmp_path, "a.jpg", normalized_face_blur=.20, smile=.1)
    smiling = _member(tmp_path, "b.jpg", normalized_face_blur=.19, smile=.8)
    assert rank_group([neutral, smiling], settings())[0].asset_id == "b.jpg"
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Thêm `rank_signals` và đổi khóa sắp** theo bảng.
- [ ] **Step 4: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration tests/ui/test_v3_representative.py tests/ui/test_033_representative_source.py`.
- [ ] **Step 5: Commit**

```powershell
git add src/otis_culling/culling/ranker.py tests/unit/test_rank_order.py
git add -u tests
git commit -m "ranking: prefer clean, unobstructed, expressive frames inside a group (D5)"
```

---

### Cuối Đợt 3: Đo nghiệm thu

- [ ] Chạy toàn bộ test (README mục 2).
- [ ] Chạy `run_folder.py` cho hai thư mục, ra `eval\dot3-1.json` và `eval\dot3-2.json`. Ghi `seconds` của từng file. `time_ratio` so với `baseline-*.json` phải ≤ 1,30 (README mục 8, ý 5).
- [ ] Kiểm tay các cặp người dùng đã nêu, trong `eval\dot3-1.json`:
  - Mỗi cặp sau phải có đúng một tấm `KEEP` và tấm kia `REJECT` với `reason` là `SAME_MOMENT`: sample_002/sample_001, sample_015/sample_050, sample_014/sample_051, sample_009/sample_052.
  - Nhóm sample_053/sample_054/sample_055 chỉ giữ 1 tấm.
  - Ghi kết quả vào `ket-qua-do.md` dưới tiêu đề `## Đợt 3`.
- [ ] Nếu đã có nhãn: chạy `score.py` và chép bảng vào `ket-qua-do.md`.
