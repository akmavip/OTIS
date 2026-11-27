# Đợt 2: Tìm mặt và đo mắt

> Đọc `00-README.md` trước. Test mới đặt trong `tests/unit/`.

**Mục tiêu:**
- P0: dò mặt bằng YuNet trước, rồi chạy Face Landmarker trên từng vùng mặt cắt ra. Nhờ vậy phần lớn mặt nhỏ có điểm mắt (bản thử: 285/300 mặt).
- Lưu thêm chỉ số biểu cảm; tính điểm biểu cảm (mục 7.5).
- E1: luật nhắm mắt 3 phiếu, cộng thêm nhận diện nhắm mắt có chủ đích (mục 7.3). E3: cúi đầu so với tư thế thường của chính người đó; cười khi cúi thì vẫn Đạt (quyết định 6a).
- E4: ghép thân với mặt theo mũi và hai tai.
- S1: chọn chủ thể theo cỡ mặt và độ nét. G2: loại mặt trong ảnh thờ hoặc ảnh treo.

---

### Task 2.1: P0, tìm mặt bằng YuNet rồi đo điểm mặt trên vùng cắt

**Files:**
- Create: `src/otis_culling/models/face_crops.py`
- Modify: `src/otis_culling/models/face_locator.py` (`FaceLocator.__init__` thêm `score_threshold`)
- Modify: `src/otis_culling/face.py` (`LocalFaceAnalyzer`: tách `_measure_one`, thêm `_face_hits`, nhánh workflow 3 trong `analyze`, trường biểu cảm)
- Modify: `src/otis_culling/models/face_detail.py` (`refine_face_detail`: chọn mặt gần tâm thay cho "đúng 1 mặt")
- Modify: `src/otis_culling/storage/analysis_checkpoints.py` (chỉ chuỗi `"schema"`)
- Test: `tests/unit/test_face_crops.py`, `tests/unit/test_p0_cropped_landmarks.py`

**Interfaces:**
- Produces (`face_crops.py`):
  - Hằng số `CROP_SCALE = 2.2`, `CROP_SIZE = 256`, `MIN_FACE_PX = 24`, `LOCATOR_SCORE = 0.75`
  - `square_crop(box: list[float], width: int, height: int, scale: float = CROP_SCALE) -> tuple[int, int, int]`: trả `(left, top, side)` theo pixel; khung vuông được phép tràn ra ngoài ảnh
  - `extract_square(rgb: np.ndarray, left: int, top: int, side: int, size: int = CROP_SIZE) -> np.ndarray`: phần ngoài ảnh tô đen, kết quả là mảng `size×size×3` kiểu `uint8`
  - `to_frame(points_unit: list[tuple[float, float]], left: int, top: int, side: int) -> list[tuple[float, float]]`
  - `pick_center(sets: list[list[tuple[float, float]]]) -> int | None`: chỉ số của bộ điểm có tâm gần `(0.5, 0.5)` nhất, với điều kiện khoảng cách ≤ 0,25
- Produces (`face.py`):
  - `LocalFaceAnalyzer._measure_one(self, i, pts, blend, matrix, rgb, v3, parse=True) -> tuple[dict, tuple | None, float | None]`
  - `LocalFaceAnalyzer._face_hits(self, data) -> tuple[list[tuple[list, dict, np.ndarray | None]], list[list[float]]]`
  - Các trường mới trên mặt (chỉ khi workflow 3): `jaw_open`, `mouth_frown`, `brow_down`, `cheek_squint`, `eye_look_down`, `eye_blink_left`, `eye_blink_right`
- Produces (`face_locator.py`): `FaceLocator(score_threshold: float = .85)`

- [ ] **Step 1: Viết test cho `face_crops`**

```python
import numpy as np

from otis_culling.models.face_crops import extract_square, pick_center, square_crop, to_frame


def test_square_crop_and_mapping_round_trip():
    left, top, side = square_crop([.5, .5, .1, .1], 1000, 800)
    assert side == 220 and left == round(550 - 110) and top == round(440 - 110)
    assert to_frame([(.5, .5), (0, 0)], left, top, side) == [(left + 110.0, top + 110.0), (float(left), float(top))]


def test_extract_square_pads_outside_black():
    rgb = np.full((100, 100, 3), 200, np.uint8)
    out = extract_square(rgb, -50, -50, 100, size=10)
    assert out.shape == (10, 10, 3) and out.dtype == np.uint8
    assert out[0, 0].tolist() == [0, 0, 0] and out[9, 9].tolist() == [200, 200, 200]


def test_pick_center():
    near = [(.45, .5), (.55, .5)]
    far = [(.9, .9), (.95, .95)]
    assert pick_center([far, near]) == 1
    assert pick_center([far]) is None
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `face_crops.py`**

```python
"""Square face crops for running the landmark model on small faces."""
from __future__ import annotations

from math import dist

import cv2
import numpy as np

CROP_SCALE = 2.2
CROP_SIZE = 256
MIN_FACE_PX = 24
LOCATOR_SCORE = 0.75


def square_crop(box, width, height, scale=CROP_SCALE):
    cx = (box[0] + box[2] / 2) * width
    cy = (box[1] + box[3] / 2) * height
    side = max(1, round(scale * max(box[2] * width, box[3] * height)))
    return round(cx - side / 2), round(cy - side / 2), side


def extract_square(rgb, left, top, side, size=CROP_SIZE):
    height, width = rgb.shape[:2]
    canvas = np.zeros((side, side, 3), np.uint8)
    x0, y0 = max(0, left), max(0, top)
    x1, y1 = min(width, left + side), min(height, top + side)
    if x1 > x0 and y1 > y0:
        canvas[y0 - top:y1 - top, x0 - left:x1 - left] = rgb[y0:y1, x0:x1]
    interpolation = cv2.INTER_AREA if side > size else cv2.INTER_LINEAR
    return np.ascontiguousarray(cv2.resize(canvas, (size, size), interpolation=interpolation))


def to_frame(points_unit, left, top, side):
    return [(left + x * side, top + y * side) for x, y in points_unit]


def pick_center(sets):
    best, best_distance = None, None
    for index, points in enumerate(sets):
        if not points:
            continue
        center = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
        distance = dist(center, (.5, .5))
        if distance <= .25 and (best is None or distance < best_distance):
            best, best_distance = index, distance
    return best
```

- [ ] **Step 4: Chạy test `face_crops`, phải PASS**
- [ ] **Step 5: `FaceLocator`:** đổi `def __init__(self):` thành `def __init__(self, score_threshold: float = .85):`. Trong lệnh `cv2.FaceDetectorYN.create(...)`, đổi số `.85` thành `score_threshold`.
- [ ] **Step 6: Tách `_measure_one` trong `face.py` (chỉ di chuyển code, chưa đổi hành vi)**

Chuyển nguyên thân vòng `for i, landmarks in enumerate(result.face_landmarks):` (từ dòng `pts = [...]` tới hết khối `if v3:`) sang phương thức mới:

```python
    def _measure_one(self, i, pts, blend, matrix, rgb, v3, parse=True):
        """Measure one located face. Returns (observation, region or None, blur or None)."""
```

Trong phương thức:
- `pts`, `blend` (dict tên → điểm), `matrix` (mảng 4×4 hoặc `None`) là tham số. Không đọc lại `result`.
- `width`, `height` lấy từ `rgb.shape`.
- Thay khối `if result.facial_transformation_matrixes and i < len(...)` bằng `if matrix is not None:`, phần `try` tính `yaw`/`pitch` từ `matrix` giữ nguyên.
- Thay `regions.append(...)` bằng gán biến cục bộ **`face_box`** (mặc định `None`). KHÔNG đặt tên `region`: trong dict có biểu thức `(region := measure_upright_roi(...))` sẽ ghi đè biến đó. Xóa dòng `face_scores.append(blur)` (blur được trả về).
- Thay `observations.append({...})` bằng `item = {...}`. Đoạn `if v3:` dùng `item` trực tiếp.
- Đổi `self._parser.analyze(rgb, item)` thành `if parse: self._parser.analyze(rgb, item)` (hai dòng; tạo `FaceParser` vẫn như cũ).
- Cuối phương thức: `return item, face_box, blur`. Dòng `v3 = getattr(...)` trong thân vòng cũ bị xóa (v3 là tham số).

Vòng cũ trong `analyze` thành:

```python
            for i, landmarks in enumerate(result.face_landmarks):
                pts = [(float(p.x * width), float(p.y * height)) for p in landmarks]
                blend = ({cat.category_name: float(cat.score) for cat in result.face_blendshapes[i]}
                         if result.face_blendshapes and i < len(result.face_blendshapes) else {})
                matrix = (np.asarray(result.facial_transformation_matrixes[i]).reshape(4, 4)
                          if result.facial_transformation_matrixes and i < len(result.facial_transformation_matrixes) else None)
                item, region, blur = self._measure_one(i, pts, blend, matrix, rgb, v3)
                observations.append(item)
                if region is not None:
                    regions.append(region)
                if blur is not None:
                    face_scores.append(blur)
```

`v3 = getattr(self.settings, "workflow_version", 2) >= 3` tính **một lần** trước vòng. Chạy `PY -m pytest -q -p no:cacheprovider tests/test_face.py tests/unit/test_eye_tensor_and_gating.py tests/integration/test_research_face_inference.py`: phải xanh như trước. Commit riêng:

```powershell
git add src/otis_culling/face.py
git commit -m "refactor: move per-face measurement into LocalFaceAnalyzer._measure_one"
```

- [ ] **Step 7: Viết test P0 bằng bộ dò giả**

```python
from types import SimpleNamespace
import math

import numpy as np

from otis_culling.core import CullingSettings
from otis_culling.face import LocalFaceAnalyzer


def _ring():
    return [SimpleNamespace(x=.5 + .15 * math.cos(t), y=.5 + .15 * math.sin(t))
            for t in np.linspace(0, 2 * math.pi, 478, endpoint=False)]


class FakeDetector:
    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = 0

    def detect(self, image):
        found = self.answers[self.calls]
        self.calls += 1
        cats = [SimpleNamespace(category_name="jawOpen", score=.6),
                SimpleNamespace(category_name="eyeBlinkLeft", score=.7),
                SimpleNamespace(category_name="eyeBlinkRight", score=.8)]
        return SimpleNamespace(face_landmarks=[_ring()] if found else [],
                               face_blendshapes=[cats] if found else [],
                               facial_transformation_matrixes=[np.eye(4)] if found else [])


def _analyzer(boxes, answers):
    analyzer = LocalFaceAnalyzer(None, None, CullingSettings(workflow_version=3))
    analyzer.available = True
    analyzer._detector = FakeDetector(answers)
    analyzer._locator = SimpleNamespace(locate=lambda data: boxes)
    return analyzer


def test_each_located_face_measured_on_its_crop_and_mapped_back():
    boxes = [[.10, .10, .05, .07], [.70, .50, .06, .08]]
    result = _analyzer(boxes, [True, False]).analyze(np.full((1067, 1600, 3), 120, np.uint8))
    first, second = result["face_observations"]
    x, y, w, h = first["face_region"]
    assert abs((x + w / 2) - .125) < .01 and abs((y + h / 2) - .135) < .01
    assert first["jaw_open"] == .6 and first["eye_blink_left"] == .7 and first["eye_blink_right"] == .8
    assert second["measurement"] == "DETECTION_ONLY" and second["face_region"] == boxes[1]
    assert result["face_count"] == 2 and "FACES_LOCATED_WITHOUT_EYE_LANDMARKS" in result["diagnostics"]


def test_tiny_boxes_skipped_and_no_box_falls_back_to_full_frame():
    tiny = [[.1, .1, .01, .01]]  # 16 px wide in a 1600 px frame
    result = _analyzer(tiny, [True]).analyze(np.full((1067, 1600, 3), 120, np.uint8))
    assert len(result["face_observations"]) == 1  # full-frame fallback answered once
    assert result["face_observations"][0].get("measurement") != "DETECTION_ONLY"
```

- [ ] **Step 8: Chạy, phải FAIL**
- [ ] **Step 9: Thêm `_face_hits` và nhánh workflow 3 vào `face.py`**

Ở đầu `face.py` thêm import:

```python
from .models.face_crops import LOCATOR_SCORE, MIN_FACE_PX, extract_square, pick_center, square_crop, to_frame
```

Thêm phương thức:

```python
    def _face_hits(self, data):
        """YuNet boxes first, then landmarks on each square crop (workflow 3)."""
        import mediapipe as mp
        from .models.face_locator import FaceLocator
        height, width = data.shape[:2]
        if self._locator is None:
            self._locator = FaceLocator(score_threshold=LOCATOR_SCORE)
        boxes = [list(b) for b in self._locator.locate(data) if b[2] * width >= MIN_FACE_PX]
        if not boxes:
            result = self._detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=data))
            hits = []
            for i, landmarks in enumerate(result.face_landmarks):
                pts = [(float(p.x * width), float(p.y * height)) for p in landmarks]
                blend = ({c.category_name: float(c.score) for c in result.face_blendshapes[i]}
                         if result.face_blendshapes and i < len(result.face_blendshapes) else {})
                matrix = (np.asarray(result.facial_transformation_matrixes[i]).reshape(4, 4)
                          if result.facial_transformation_matrixes and i < len(result.facial_transformation_matrixes) else None)
                hits.append((pts, blend, matrix))
            return hits, []
        hits, missing = [], []
        for box in boxes:
            left, top, side = square_crop(box, width, height)
            crop = extract_square(data, left, top, side)
            result = self._detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=crop))
            sets = [[(float(p.x), float(p.y)) for p in landmarks] for landmarks in result.face_landmarks]
            k = pick_center(sets)
            if k is None:
                missing.append(box)
                continue
            blend = ({c.category_name: float(c.score) for c in result.face_blendshapes[k]}
                     if result.face_blendshapes and k < len(result.face_blendshapes) else {})
            matrix = (np.asarray(result.facial_transformation_matrixes[k]).reshape(4, 4)
                      if result.facial_transformation_matrixes and k < len(result.facial_transformation_matrixes) else None)
            hits.append((to_frame(sets[k], left, top, side), blend, matrix))
        return hits, missing
```

Trong `analyze`:
- Ngay sau dòng `height, width = data.shape[:2]`, thêm `v3 = getattr(self.settings, "workflow_version", 2) >= 3` (xóa dòng tính `v3` trước vòng ở Step 6, vì đã tính ở đây).
- Ngay sau đó thêm `if v3: return self._analyze_v3(data, rgb, width, height)`.
- Đoạn code workflow 2 bên dưới giữ nguyên.

Thêm phương thức `_analyze_v3`:

```python
    def _analyze_v3(self, data, rgb, width, height):
        from .models.pilot_assets import REFERENCE_FILES
        hits, missing = self._face_hits(data)
        if not hits and not missing:
            return {"eye_status": "NO_FACE", "issues": [], "face_count": 0, "face_regions": [],
                    "schema_version": "face-observations-v1", "face_observations": []}
        observations, regions, face_scores = [], [], []
        # The hair/occlusion parser costs ~70 ms per face: bound it to the 4 largest faces.
        widths = [max(p[0] for p in pts) - min(p[0] for p in pts) for pts, _, _ in hits]
        parsed = set(sorted(range(len(hits)), key=lambda n: -widths[n])[:4])
        for i, (pts, blend, matrix) in enumerate(hits):
            item, region, blur = self._measure_one(i, pts, blend, matrix, rgb, True, i in parsed)
            observations.append(item)
            if region is not None:
                regions.append(region)
            if blur is not None:
                face_scores.append(blur)
        for j, box in enumerate(missing, start=len(hits)):
            observations.append({"face_id": f"face-{j}", "face_region": box, "eye_status": "UNKNOWN",
                                 "validity": "UNKNOWN", "face_width_px": round(box[2] * width),
                                 "face_area_px": round(box[2] * width) * round(box[3] * height),
                                 "measurement": "DETECTION_ONLY"})
            regions.append(tuple(box))
        for item in observations:
            item["significance"] = "SUBJECT"
        from .models.face_observations import classify_face_observations
        classified = classify_face_observations(observations, self.settings)
        result = {**classified, "face_count": len(observations), "face_regions": regions,
                  "normalized_face_blur": face_scores, "schema_version": "face-observations-v1",
                  "face_observations": observations, "model_provider": "CPU",
                  "locator_sha256": REFERENCE_FILES["yunet"][1]}
        if missing:
            result["diagnostics"] = ["FACES_LOCATED_WITHOUT_EYE_LANDMARKS"]
        if self._parser is not None:
            result["parser_status"] = self._parser.status
        return result
```

Trong `_measure_one`, ở đầu khối `if v3:` (trước `from .models.subject_measurements import measure_face`), thêm 7 trường biểu cảm vào `item`:

```python
                def _max(*names):
                    values = [blend[n] for n in names if n in blend]
                    return max(values) if values else None
                def _min(*names):
                    values = [blend[n] for n in names if n in blend]
                    return min(values) if values else None
                item.update(jaw_open=blend.get("jawOpen"),
                            mouth_frown=_max("mouthFrownLeft", "mouthFrownRight"),
                            brow_down=_max("browDownLeft", "browDownRight"),
                            cheek_squint=_max("cheekSquintLeft", "cheekSquintRight"),
                            eye_look_down=_min("eyeLookDownLeft", "eyeLookDownRight"),
                            eye_blink_left=blend.get("eyeBlinkLeft"),
                            eye_blink_right=blend.get("eyeBlinkRight"))
```

- [ ] **Step 10: `face_detail.refine_face_detail`:** thay đoạn

```python
            found = result.get("face_observations", [])
            if len(found) != 1 or found[0].get("validity") != "VALID" or not found[0].get("face_region"):
                continue
            item = dict(found[0])
            b = _global_box(item["face_region"], box, source.size)
```

bằng

```python
            found = [f for f in result.get("face_observations", [])
                     if f.get("validity") == "VALID" and f.get("face_region")]
            if not found:
                continue
            target = (x + .5 * w, y + .5 * h)
            boxes = [_global_box(f["face_region"], box, source.size) for f in found]
            k = min(range(len(found)), key=lambda n: dist(target, (boxes[n][0] + .5 * boxes[n][2],
                                                                  boxes[n][1] + .5 * boxes[n][3])))
            item, b = dict(found[k]), boxes[k]
```

Các kiểm tra kích thước và khoảng cách phía sau giữ nguyên.

- [ ] **Step 11: `analysis_checkpoints.py`:** đổi `"schema": "otis-v2-face-group-rank-2"` thành `"schema": "otis-v2-face-group-rank-3"`. Phép đo đổi nên kết quả đã lưu của bản cũ không được dùng lại.
- [ ] **Step 12: Chạy test P0 và `face_crops`, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/test_face.py tests/unit tests/integration`.
- [ ] **Step 13: Commit**

```powershell
git add src/otis_culling/models/face_crops.py src/otis_culling/models/face_locator.py src/otis_culling/face.py src/otis_culling/models/face_detail.py src/otis_culling/storage/analysis_checkpoints.py tests/unit/test_face_crops.py tests/unit/test_p0_cropped_landmarks.py
git commit -m "face: locate with YuNet, then landmark each face crop (P0)"
```

- [ ] **Step 14: Đo nhanh trên ảnh thật (Windows)**

```powershell
PY tools\eval\run_folder.py "%USERPROFILE%\Desktop\mcp-workspace\OTIS_Culling_HANDOFF_RC4\[private-album]
```

Tính `sum(faces_no_eyes) / sum(faces)` trong file kết quả. Mục tiêu ≤ 0,15. Bản gốc 72–89% số ảnh chỉ có khung mặt. Ghi số đo vào `ket-qua-do.md` dưới tiêu đề `## Đợt 2 · P0`. Không đạt thì ghi lại và báo người dùng, không tự đổi ngưỡng.

---

### Task 2.2: Điểm biểu cảm (mục 7.5)

**Files:**
- Create: `src/otis_culling/models/expression.py`
- Modify: `src/otis_culling/face.py` (`_measure_one`: thêm `item["expression"]`)
- Test: `tests/unit/test_expression.py`

**Interfaces:**
- Produces:
  - `expression_score(face: dict) -> float | None`
  - `group_expression(faces: list[dict]) -> float | None`
  - Trường mặt `expression`

Công thức (mục 7.5). `smile` thiếu thì trả `None`; các chỉ số khác thiếu thì coi là 0:

```text
E = smile + 0.3·cheek_squint − 0.8·max(0, jaw_open − 0.3)·[smile < 0.3] − 0.7·mouth_frown − 0.5·brow_down
```

Điểm nhóm: lấy các điểm khác `None`, kết quả là `(tổng + nhỏ_nhất) / (số_lượng + 1)`. Không có điểm nào thì trả `None`.

- [ ] **Step 1: Viết test**

```python
from otis_culling.models.expression import expression_score, group_expression


def test_expression_formula():
    assert expression_score({"smile": .8, "cheek_squint": .5}) == .8 + .15
    talking = expression_score({"smile": .1, "jaw_open": .6})
    assert abs(talking - (.1 - .8 * .3)) < 1e-9
    assert abs(expression_score({"smile": .1, "mouth_frown": .4, "brow_down": .6}) - (.1 - .28 - .3)) < 1e-9
    assert expression_score({"jaw_open": .5}) is None


def test_group_counts_worst_twice():
    faces = [{"smile": .8}, {"smile": .2}, {"smile": None}]
    assert abs(group_expression(faces) - (1.0 + .2) / 3) < 1e-9
    assert group_expression([{}]) is None
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `expression.py`** theo công thức trên. Một giá trị được dùng khi kiểu `int`/`float` và `isfinite`.
- [ ] **Step 4:** Trong `_measure_one`, ngay sau lệnh `item.update(jaw_open=...)` của Task 2.1, thêm:

```python
                from .models.expression import expression_score
                item["expression"] = expression_score(item)
```

Lưu ý: `smile` đã có trong `item` vì được gán lúc tạo dict.

- [ ] **Step 5: Chạy, phải PASS.** Sau đó chạy `tests/unit/test_p0_cropped_landmarks.py`.
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/models/expression.py src/otis_culling/face.py tests/unit/test_expression.py
git commit -m "face: expression score from jaw, frown, brow and cheek blendshapes"
```

---

### Task 2.3: E1 nhắm mắt 3 phiếu, nhắm mắt có chủ đích, E3 cúi đầu theo từng người

**Files:**
- Create: `src/otis_culling/models/eye_votes.py`
- Modify: `src/otis_culling/models/face_observations.py` (`scene_eye_status`)
- Modify: `src/otis_culling/models/scene_subjects.py` (`_measure_track`: thêm `pitch_baseline`; thêm `mark_posed_closed`; `analyze_scene_subjects` gọi hàm đó; `_subject_warnings`: bỏ qua mặt nhắm có chủ đích)
- Modify: `src/otis_culling/culling/decision_policy.py` (`_valid_subject`, `_affected_subjects`, `_corroborated_for_rejection`, danh sách `positive` trong `evaluate`)
- Test: `tests/unit/test_eye_votes.py`
- Test cũ được phép sửa (chỉ chỗ kỳ vọng `UNKNOWN`/`keep` nhưng nay đủ 2 phiếu nhắm, hoặc ngược lại): `tests/integration/test_named_policy_outcomes.py` (trong đó `test_ear_slider_reclassifies_saved_subject_observations`: đổi bộ tham số `(.10, "keep")` thành `(.08, "keep")`), `tests/unit/test_v3_scene_subjects.py`, `tests/integration/test_v3_review_disposition.py`

**Interfaces:**
- Produces:
  - `eye_votes.closed_votes(face: dict, minimum_eye_openness: float = 0.13) -> tuple[int, int]` trả `(số_phiếu_nhắm, số_phiếu_có_dữ_liệu)`
  - `eye_votes.CLOSED_EAR = 0.16`, `BASELINE_RATIO = 0.60`, `BLINK_SCORE = 1.0`, `BLEND_BLINK = 0.5`, `MAX_YAW = 45.0`
  - Trường mặt `closed_votes` (int, được gán trong `scene_eye_status`), `posed_closed` (bool), `pitch_baseline` (float hoặc `None`)
  - `scene_subjects.mark_posed_closed(tracks: dict, records: list) -> None`

Ba phiếu (phiếu nào thiếu dữ liệu thì không tính vào mẫu số):

| Phiếu | Có dữ liệu khi | Bỏ phiếu "nhắm" khi |
| --- | --- | --- |
| BlinkCNN | `left_blink_score` và `right_blink_score` đều là số | cả hai ≥ 1,0 |
| Độ mở mắt | `left_ear` và `right_ear` đều là số | `max(ear) < 0,16 × minimum_eye_openness / 0,13` (mặc định đúng 0,16; thanh trượt "Độ mở mắt EAR" của gu vẫn có tác dụng), hoặc (`open_ear_baseline` là số và `max(ear) < 0,60 × open_ear_baseline`) |
| Chỉ số nháy mắt | `eye_blink_left` và `eye_blink_right` đều là số | `min(eye_blink) ≥ 0,5` |

- [ ] **Step 1: Viết test**

```python
from otis_culling.culling.decision_policy import evaluate
from otis_culling.core import disposition
from otis_culling.models.eye_votes import closed_votes
from otis_culling.models.face_observations import scene_eye_status
from v3_records import face, photo, settings

CLOSED = dict(left_ear=.08, right_ear=.09, left_blink_score=2.0, right_blink_score=1.8,
              eye_blink_left=.8, eye_blink_right=.7)


def test_votes():
    assert closed_votes(face(**CLOSED)) == (3, 3)
    assert closed_votes(face(left_ear=.28, right_ear=.27, eye_blink_left=None, eye_blink_right=None)) == (0, 2)


def test_e1_closed_even_when_turned_27_degrees():
    f = face(**CLOSED, yaw=27.0, head_direction="SIDE")
    assert scene_eye_status(f, 67, .13) == "CLOSED" and f["closed_votes"] == 3


def test_smile_and_lookdown_exemptions():
    assert scene_eye_status(face(**CLOSED, smile=.7, cheek_squint=.5), 67, .13) == "SQUINT_SMILE"
    bowed = face(**CLOSED, smile=.6, pitch=25.0, pitch_baseline=2.0)
    assert scene_eye_status(bowed, 67, .13) == "SQUINT_SMILE"
    ring = face(left_ear=.07, right_ear=.08, left_blink_score=1.5, right_blink_score=1.4,
                eye_look_down=.7, pitch=18.0)
    assert scene_eye_status(ring, 67, .13) == "HEAD_DOWN"


def test_two_votes_reject_small_face(tmp_path):
    record = photo(tmp_path, "a.jpg", issues=["EYES_CLOSED"])
    record.face_evidence["face_observations"] = [face(**CLOSED, face_width_px=60)]
    record.face_evidence["review_only"] = True
    record.quality_evidence["subject_context"] = {"face_ids": ["face-0"]}
    evaluate(record, settings("automatic"))
    assert disposition(record) == "reject"
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `eye_votes.py`** theo bảng ba phiếu, với 5 hằng số trong Interfaces. Hàm kiểm "là số" giống `_finite` trong `face_observations.py`.
- [ ] **Step 4: Sửa `scene_eye_status`**

Ngay sau khối kiểm lệch hai mắt `if max(eyes) > 2.3 * max(.01, min(eyes)): return "UNKNOWN"` (tức là SAU các kiểm tra độ nét `.035` và lệch hai mắt), chèn:

```python
    from .eye_votes import MAX_YAW, closed_votes
    votes, available = closed_votes(item, minimum_eye_openness)
    item["closed_votes"] = votes
    pitch, baseline_pitch = item.get("pitch"), item.get("pitch_baseline")
    relative_pitch = (pitch - baseline_pitch if _finite(pitch) and _finite(baseline_pitch)
                      else pitch if _finite(pitch) else None)
    yaw = item.get("yaw")
    sharp = _finite(item.get("normalized_face_blur")) and item["normalized_face_blur"] >= .035
    if sharp and available >= 2 and votes >= 2 and (not _finite(yaw) or abs(yaw) <= MAX_YAW):
        smile, cheek, look_down = item.get("smile"), item.get("cheek_squint"), item.get("eye_look_down")
        smiling = _finite(smile) and smile >= .5
        if smiling and _finite(cheek) and cheek >= .4:
            return "SQUINT_SMILE"
        if smiling and (item.get("head_direction") == "DOWN"
                        or (relative_pitch is not None and relative_pitch >= 20)):
            return "SQUINT_SMILE"
        if (_finite(look_down) and look_down >= .5 and relative_pitch is not None and relative_pitch >= 15
                and max(eyes) > .05):
            return "HEAD_DOWN"
        if not (smiling and not _finite(cheek)):
            # A smile measured without cheek data (older sessions) keeps the legacy path below.
            return "CLOSED"
```

Sau đó, đổi dòng `down = item.get("head_direction") == "DOWN"` thành:

```python
    down = item.get("head_direction") == "DOWN"
    if _finite(item.get("pitch")) and _finite(item.get("pitch_baseline")):
        down = item.get("head_direction") != "SIDE" and item["pitch"] - item["pitch_baseline"] >= 20
```

Hai dòng `if studio_pitch_deg ...` ngay sau giữ nguyên. Phần còn lại của hàm giữ nguyên.

- [ ] **Step 5: Sửa `scene_subjects.py`**
  1. `_measure_track`: trước vòng `for row, face in track:` cuối hàm, tính:

```python
    pitches = [face["pitch"] for _, face in track if type(face.get("pitch")) in (int, float) and isfinite(face["pitch"])]
    pitch_baseline = round(float(median(pitches)), 2) if len(pitches) >= 3 else None
```

     Trong vòng đó, thêm `face["pitch_baseline"] = pitch_baseline`.
  2. Thêm hàm `mark_posed_closed(tracks, records)`:
     - Mọi mặt trong mọi `track`: đặt `face["posed_closed"] = False`.
     - Với mỗi `track` có `len(track) >= 3`: nếu **mọi** mặt có `closed_votes(face)[0] >= 2` thì đặt `posed_closed = True` cho cả track (người đó nhắm ở mọi tấm; cần ít nhất 3 tấm để không nhầm hai lần chớp mắt).
     - Với mỗi `record` trong `records`: lấy các mặt có `closed_votes(face)[0] >= 2` và có `face_region`. Mỗi cặp mặt mà khoảng cách hai tâm < 1,2 × trung bình bề rộng hai khung (cùng đơn vị chuẩn hoá) thì đặt `posed_closed = True` cho cả hai (hôn, chạm trán).
  3. `analyze_scene_subjects`: ngay sau vòng `for track in tracks.values(): _measure_track(track, len(scene_members))`, thêm `mark_posed_closed(tracks, scene_members)`.
  4. `_subject_warnings`: thay câu điều kiện

```python
        if "EYES_CLOSED" in classified["issues"] and closed and all(key in aligned for key in closed):
```

     bằng

```python
        posed = ({f["face_id"] for f in faces if f.get("posed_closed")}
                 if params.get("allow_posed_closed_eyes", True) else set())
        if "EYES_CLOSED" in classified["issues"] and closed and all(key in aligned or key in posed for key in closed):
```

- [ ] **Step 6: Sửa `decision_policy.py`**
  1. `def _valid_subject(face):` → `def _valid_subject(face, min_width=80):`. Trong thân hàm, đổi `face["face_width_px"] >= 80` thành `face["face_width_px"] >= min_width`.
  2. `_affected_subjects`, câu `return` cuối (nhánh nhắm mắt):
     - Đổi `_valid_subject(f)` thành `_valid_subject(f, 40)`.
     - Thay `all(finite(f.get(k)) for k in ("left_blink_score", "right_blink_score"))` bằng `(all(finite(f.get(k)) for k in ("left_blink_score", "right_blink_score")) or f.get("closed_votes", 0) >= 2)`.
     - Thêm điều kiện `and not (f.get("posed_closed") and params.get("allow_posed_closed_eyes", True))`.
  3. `_corroborated_for_rejection`: ngay trước câu `return any(face.get("facial_measurement_version") == 3 ...`, thêm:

```python
    if code == "EYES_CLOSED" and any(face.get("closed_votes", 0) >= 2 for face in affected):
        return True
```

  4. `evaluate`: ngay sau khối thêm `"SHARP_SUBJECT"` vào `positive`, thêm:

```python
    if params.get("allow_posed_closed_eyes", True) and any(f.get("posed_closed") for f in subjects):
        positive.append("POSED_CLOSED_EYES")
```

- [ ] **Step 7: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration`.
- [ ] **Step 8: Commit**

```powershell
git add src/otis_culling/models/eye_votes.py src/otis_culling/models/face_observations.py src/otis_culling/models/scene_subjects.py src/otis_culling/culling/decision_policy.py tests/unit/test_eye_votes.py
git add -u tests
git commit -m "eyes: three-vote closed rule, posed closed eyes, per-person head-down baseline"
```

---

### Task 2.4: E4 ghép thân với mặt theo mũi và tai; ghi `back_view`

**Files:**
- Modify: `src/otis_culling/models/variant_landmarks.py` (`VariantAnalyzer._person`)
- Test: `tests/unit/test_body_face_match.py`

**Interfaces:**
- Produces: thân người có thêm khóa `back_view: bool` (`True` khi không thấy cả mũi lẫn hai mắt, tức các điểm Pose 0, 2, 5).

- [ ] **Step 1: Viết test** (gọi `_person` với điểm Pose giả, không cần mô hình)

```python
from types import SimpleNamespace

from otis_culling.models.variant_landmarks import VariantAnalyzer


def _landmarks(points, hidden=()):
    out = []
    for i in range(33):
        x, y = points.get(i, (.5, .9))
        seen = 0.0 if i in hidden or i not in points else 0.9
        out.append(SimpleNamespace(x=x, y=y, visibility=seen, presence=seen))
    return out


def test_ears_and_nose_inside_enlarged_box_match_face():
    analyzer = VariantAnalyzer.__new__(VariantAnalyzer)
    pts = {0: (.52, .30), 7: (.47, .29), 8: (.57, .29), 11: (.40, .45), 12: (.62, .45)}
    faces = [{"face_region": [.48, .25, .08, .08], "validity": "VALID"},
             {"face_region": [.80, .25, .06, .08], "validity": "VALID"}]
    person = analyzer._person(_landmarks(pts), 1600, 1067, faces)
    assert person["face_index"] == 0 and person["back_view"] is False


def test_back_view_when_nose_and_eyes_hidden():
    analyzer = VariantAnalyzer.__new__(VariantAnalyzer)
    pts = {11: (.40, .45), 12: (.62, .45)}
    person = analyzer._person(_landmarks(pts), 1600, 1067, [])
    assert person["back_view"] is True and person["face_index"] is None
```

Ở test 1, mũi nằm trong khung gốc nhưng hai tai thì không; chỉ khi nới khung 1,5 lần thì cả ba điểm mới nằm trong.

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `_person`:** thay đoạn từ `matched = []` tới hết vòng `for i,face in enumerate(faces):` bằng:

```python
        anchors = [xy[i] for i in (0, 7, 8) if i in visible]
        best, best_distance = None, None
        if anchors:
            ax = sum(p[0] for p in anchors) / len(anchors)
            ay = sum(p[1] for p in anchors) / len(anchors)
            for i, face in enumerate(faces):
                box = face.get('face_region')
                if not box or face.get('validity') != 'VALID':
                    continue
                x, y, w, h = box
                cx, cy = x + w / 2, y + h / 2
                if all(abs(px - cx) <= .75 * w and abs(py - cy) <= .75 * h for px, py in anchors):
                    distance = ((ax - cx) ** 2 + (ay - cy) ** 2) ** .5
                    if best is None or distance < best_distance:
                        best, best_distance = i, distance
```

Trong dict trả về:
- đổi `face_index=matched[0] if len(matched)==1 else None` thành `face_index=best`;
- thêm khóa `back_view=not any(i in visible for i in (0, 2, 5))`.

- [ ] **Step 4: Chạy, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration/test_v3_scene_duplicates.py`.
- [ ] **Step 5: Commit**

```powershell
git add src/otis_culling/models/variant_landmarks.py tests/unit/test_body_face_match.py
git commit -m "pose: match bodies to faces by nose and ears, record back view"
```

---

### Task 2.5: S1 chọn chủ thể theo cỡ mặt và độ nét; G2 loại mặt trong ảnh thờ

**Files:**
- Modify: `src/otis_culling/models/scene_subjects.py` (`_measure_track`: thêm `track_center_spread`; thêm `assign_auto_roles`; `analyze_scene_subjects` gọi hàm đó)
- Test: `tests/unit/test_auto_roles.py`
- Test cũ được phép sửa (chỉ chỗ kỳ vọng mặt nhỏ hoặc mờ vẫn là `SUBJECT`): `tests/unit/test_v3_scene_subjects.py`, `tests/integration/test_v3_scene_duplicates.py`, `tests/integration/test_v3_review_disposition.py`

**Interfaces:**
- Produces:
  - `assign_auto_roles(record) -> None`
  - Trường mặt `track_center_spread` (float hoặc `None`), `static_picture` (bool)

Quy tắc trong `assign_auto_roles(record)`. Chỉ áp cho mặt có `face_region` và không có vai trò tay (`subject_policy.roles` khác `PINNED`/`SUBJECT`/`BACKGROUND`); gọi tập đó là `auto`.
- `max_w` = lớn nhất của `face_region[2]` trong `auto`. `best` = lớn nhất của `normalized_face_blur` (chỉ giá trị là số) trong `auto`, hoặc `None` khi không có.
- Với từng mặt `f` trong `auto` (vị trí `idx` trong `face_observations`):
  - `has_body`: có thân trong `variant_observation.people` mà `face_index == idx`, hoặc `region` của thân chứa tâm mặt.
  - `f["static_picture"] = (not has_body) and attendance[0] >= 3 and track_center_spread is not None and track_center_spread < 0.005`.
  - Nếu `static_picture`, hoặc `f["face_region"][2] < 0.5 * max_w`, hoặc (`best` là số và `normalized_face_blur` là số và `normalized_face_blur < 0.6 * best`): đặt `f["significance"] = "BACKGROUND"`.
  - Ngược lại giữ `"SUBJECT"`.

- [ ] **Step 1: Viết test**

```python
from otis_culling.models.scene_subjects import assign_auto_roles
from v3_records import face, photo


def test_small_or_soft_faces_become_background(tmp_path):
    record = photo(tmp_path, "a.jpg")
    record.face_evidence["face_observations"] = [
        face(face_id="face-0", face_region=[.40, .20, .10, .14], normalized_face_blur=.20),
        face(face_id="face-1", face_region=[.10, .20, .04, .06], normalized_face_blur=.20),
        face(face_id="face-2", face_region=[.70, .20, .09, .13], normalized_face_blur=.08)]
    assign_auto_roles(record)
    roles = [f["significance"] for f in record.face_evidence["face_observations"]]
    assert roles == ["SUBJECT", "BACKGROUND", "BACKGROUND"]


def test_static_portrait_frame_is_background(tmp_path):
    record = photo(tmp_path, "a.jpg")
    record.face_evidence["face_observations"] = [
        face(face_id="face-0"), face(face_id="face-1", face_region=[.42, .05, .10, .14],
                                     attendance=[5, 5], track_center_spread=.001)]
    record.quality_evidence["variant_observation"] = {"people": [{"face_index": 0, "region": [.35, .15, .25, .8]}]}
    assign_auto_roles(record)
    second = record.face_evidence["face_observations"][1]
    assert second["static_picture"] is True and second["significance"] == "BACKGROUND"
```

Lưu ý test 2: thân của người 0 có `region` `[.35, .15, .25, .8]`. Tâm mặt 1 là `(.47, .12)`, có `y` nhỏ hơn `.15` nên nằm ngoài vùng thân đó, tức là không có thân.

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `_measure_track`:** trước vòng cuối, tính

```python
    centers = [((f["face_region"][0] + f["face_region"][2] / 2), (f["face_region"][1] + f["face_region"][3] / 2))
               for _, f in track if f.get("face_region")]
    spread = (round(float(max(np.std([c[0] for c in centers]), np.std([c[1] for c in centers]))), 5)
              if len(centers) >= 3 else None)
```

Trong vòng đó, thêm `face["track_center_spread"] = spread`.

- [ ] **Step 4: Viết `assign_auto_roles`** theo quy tắc trên. Nếu không có `attendance` thì coi `attendance[0]` là 0. Trong `analyze_scene_subjects`, ngay sau dòng `mark_posed_closed(tracks, scene_members)` (Task 2.3), thêm vòng `for row in scene_members: assign_auto_roles(row)`.
- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration`.
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/models/scene_subjects.py tests/unit/test_auto_roles.py
git add -u tests
git commit -m "subjects: background for small/soft faces and static portrait frames (S1, G2)"
```

---

### Cuối Đợt 2

- [ ] Chạy toàn bộ test (README mục 2).
- [ ] Chạy `run_folder.py` cho cả hai thư mục, ra `eval\dot2-1.json` và `eval\dot2-2.json`. Nếu đã có nhãn thì chạy `score.py` (dùng mốc `baseline-*.json`) và chép bảng vào `ket-qua-do.md` dưới tiêu đề `## Đợt 2`.
