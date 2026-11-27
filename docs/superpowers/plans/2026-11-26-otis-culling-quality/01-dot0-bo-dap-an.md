# Đợt 0: Bộ đáp án và công cụ đo

> Đọc `00-README.md` trước (rào chắn, môi trường, bảng mã). Mọi file trong đợt này nằm trong `tools/eval/` và `tests/unit/`, không sửa code app.

**Mục tiêu:** Có công cụ chạy app không giao diện trên một thư mục, ghi kết quả từng ảnh; chọn khoảng 300 ảnh mẫu; chấm nhãn nhanh; chấm điểm theo 6 chỉ tiêu nghiệm thu. Đo bản hiện tại làm mốc.

Hai thư mục thử của người dùng:
- `%USERPROFILE%\Desktop\mcp-workspace\OTIS_Culling_HANDOFF_RC4\[private-album]` (844 ảnh)
- `%USERPROFILE%\Desktop\mcp-workspace\OTIS_Culling_HANDOFF_RC4\[private-album]` (1.291 ảnh)

---

### Task 0.1: Bộ dựng bản ghi dùng chung cho test

**Files:**
- Create: `tests/unit/v3_records.py`
- Test: `tests/unit/test_v3_records_helper.py`

**Interfaces:**
- Cách import trong mọi test ở `tests/unit/`: `from v3_records import face, photo, settings` (pytest tự thêm `tests/unit` vào `sys.path`). Test ở thư mục khác không dùng helper này.
- Produces (các task sau dùng):
  - `photo(root: Path, name: str = "a.jpg", *, issues=(), t: float = 1_800_000_000.0, confidence: str = "EXIF") -> PhotoAnalysis`
  - `face(**overrides) -> dict`: một mặt chủ thể hợp lệ, mắt mở
  - `settings(mode: str = "automatic", **params) -> CullingSettings`: `workflow_version=3`, gu nhà máy, ghi đè `params`

- [ ] **Step 1: Viết test**

```python
from otis_culling.engine import PhotoAnalysis
from v3_records import face, photo, settings


def test_helpers_build_v3_objects(tmp_path):
    record = photo(tmp_path, "x.jpg", issues=["BLUR"], t=10.5)
    assert isinstance(record, PhotoAnalysis)
    assert record.workflow_version == 3 and record.asset.captured_at == 10.5
    assert record.asset.timestamp_confidence == "EXIF" and record.decision.issues == {"BLUR"}
    f = face(smile=.7)
    assert f["validity"] == "VALID" and f["smile"] == .7 and f["face_width_px"] == 120
    s = settings("automatic", burst_gap_s=3.0)
    assert s.workflow_version == 3 and s.decision_policy["params"]["burst_gap_s"] == 3.0
```

- [ ] **Step 2: Chạy test, phải FAIL** (`ModuleNotFoundError: v3_records`)

`PY -m pytest -q -p no:cacheprovider tests/unit/test_v3_records_helper.py`

- [ ] **Step 3: Viết `tests/unit/v3_records.py`**

```python
"""Small builders for workflow-3 records used by the culling-quality tests."""
from pathlib import Path

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.engine import PhotoAnalysis
from otis_culling.otis_profiles import factory_snapshot, snapshot_settings


def photo(root: Path, name: str = "a.jpg", *, issues=(), t: float = 1_800_000_000.0,
          confidence: str = "EXIF") -> PhotoAnalysis:
    path = Path(root) / name
    if not path.exists():
        path.write_bytes(b"fixture")
    asset = PhotoAsset(name, path, Path(root), name, width=1600, height=1067,
                       captured_at=t, timestamp_confidence=confidence)
    return PhotoAnalysis(asset, PhotoDecision(name, issues=set(issues)), workflow_version=3,
                         eye_status="OPEN", status="OK")


def face(**overrides) -> dict:
    data = dict(face_id="face-0", significance="SUBJECT", face_region=[.40, .20, .10, .14],
                face_width_px=120, validity="VALID", left_ear=.28, right_ear=.27,
                left_blink_score=-2.0, right_blink_score=-2.1, blink_score=-2.05,
                normalized_face_blur=.20, head_direction="FRONT", eye_gaze="CAMERA",
                visibility={"left_eye": "CLEAR", "right_eye": "CLEAR", "nose": "CLEAR", "mouth": "CLEAR"},
                smile=.1, squint=.1, pitch=0.0, yaw=0.0, eye_status="OPEN",
                facial_measurement_version=3, eye_rule=2)
    data.update(overrides)
    return data


def settings(mode: str = "automatic", **params) -> CullingSettings:
    policy = factory_snapshot(mode)
    policy["params"].update(params)
    return snapshot_settings(CullingSettings(workflow_version=3), policy)
```

Lưu ý: `burst_gap_s` chỉ có trong `PARAMS` sau task 1.1. Trước đó `policy["params"].update` vẫn ghi được khóa mới nên test vẫn xanh.

- [ ] **Step 4: Chạy test, phải PASS**
- [ ] **Step 5: Commit**

```powershell
git add tests/unit/v3_records.py tests/unit/test_v3_records_helper.py
git commit -m "test: add workflow-3 record builders for culling-quality tests"
```

---

### Task 0.2: Chạy app không giao diện trên một thư mục

**Files:**
- Create: `tools/eval/__init__.py` (rỗng), `tools/eval/run_folder.py`
- Test: `tests/unit/test_eval_rows.py`

**Interfaces:**
- Produces:
  - `row_for(record) -> dict` với các khóa: `file` (đường dẫn tương đối), `outcome` (`KEEP`/`REVIEW`/`REJECT`/`TECH`), `reason` (mã lý do chính), `issues` (list đã sắp xếp), `set_id`, `representative` (tên tệp đại diện hoặc `""`), `state` (trạng thái `burst_v3` hoặc `""`), `captured_at`, `faces` (số phần tử `face_evidence["face_observations"]`), `faces_no_eyes` (số mặt có `measurement == "DETECTION_ONLY"`).
  - Dòng lệnh: `PY tools/eval/run_folder.py <thư_mục_ảnh> <file_kết_quả.json>`. File kết quả có dạng `{"folder": str, "seconds": float, "rows": [row...]}`.

- [ ] **Step 1: Viết test cho `row_for`**

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from v3_records import photo
from tools.eval.run_folder import row_for


def test_row_for_maps_disposition(tmp_path):
    record = photo(tmp_path, "DSC1.JPG", issues=["BLUR"])
    record.quality_evidence["policy_result"] = dict(action="reject", winning="BLUR", rules=[],
                                                    positive_signs=[], moment_action="keep",
                                                    duplicate_action="reject")
    row = row_for(record)
    assert row["file"] == "DSC1.JPG" and row["outcome"] == "REJECT"
    assert row["reason"] == "BLUR" and row["issues"] == ["BLUR"] and row["state"] == ""
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `tools/eval/run_folder.py`**

Yêu cầu:
- `row_for(record)`: `outcome` lấy từ `otis_culling.core.disposition(record)` theo bảng `{"keep": "KEEP", "review": "REVIEW", "reject": "REJECT"}`, giá trị khác thì `"TECH"`. `reason` lấy từ `otis_culling.desktop.review_filters.primary_reason(record)`. `set_id`, `state` và `representative_name` lấy từ `record.quality_evidence.get("burst_v3", {})`.
- `main()`: chạy app như script `cmpdiag` cũ:
  - `QApplication([])`.
  - `MainWindow(Path(tmp), workflow_version=3)` với `tmp` là `tempfile.TemporaryDirectory(prefix="otis-eval-")` (thư mục dữ liệu riêng, không đụng dữ liệu thật của người dùng).
  - `window.set_source_folder(folder)`, rồi `window.start_analysis()`.
  - Vòng lặp: `application.processEvents()` và `time.sleep(0.012)` cho tới khi `window.analysis_finished`.
  - Báo lỗi `RuntimeError` khi `window.last_error` có giá trị, hoặc khi chạy quá 2.400 giây.
  - Ghi JSON (`ensure_ascii=False`, `indent=1`). Từ chối nếu file kết quả nằm trong thư mục ảnh.
  - Cuối cùng gọi `window.close()`.
- Đầu file thêm `sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))` để chạy được không cần `PYTHONPATH`.

- [ ] **Step 4: Chạy test, phải PASS**
- [ ] **Step 5: Chạy thật trên thư mục 1 để lấy mốc**

```powershell
PY tools\eval\run_folder.py "%USERPROFILE%\Desktop\mcp-workspace\OTIS_Culling_HANDOFF_RC4\[private-album]
PY tools\eval\run_folder.py "%USERPROFILE%\Desktop\mcp-workspace\OTIS_Culling_HANDOFF_RC4\[private-album]
```

Kết quả mong đợi: hai file JSON có 844 và 1.291 dòng. Thêm `eval/` vào `.gitignore` (một dòng `eval/`). Đây là sửa `.gitignore` duy nhất được phép.

- [ ] **Step 6: Commit**

```powershell
git add tools/eval/__init__.py tools/eval/run_folder.py tests/unit/test_eval_rows.py .gitignore
git commit -m "tools: headless folder run that records per-photo outcomes"
```

---

### Task 0.3: Chọn mẫu và công cụ chấm nhãn

**Files:**
- Create: `tools/eval/sample_for_labels.py`, `tools/eval/label_tool.py`
- Test: `tests/unit/test_eval_sample.py`

**Interfaces:**
- Produces:
  - `pick_sample(rows: list[dict], *, seed: int = 7) -> list[str]`: trả danh sách `file`, theo thứ tự thời gian chụp.
  - File nhãn CSV (UTF-8 có BOM) với các cột: `folder,file,verdict,reason,group,best`.
    - `verdict`: `KEEP` hoặc `REJECT`.
    - `reason` (chỉ khi `REJECT`): `EYES_CLOSED`, `BLUR`, `DUPLICATE` hoặc `OTHER`.
    - `group`: mã nhóm trùng, để trống nếu ảnh đứng riêng.
    - `best`: `1` cho tấm đẹp nhất của nhóm.

Quy tắc chọn mẫu (`pick_sample`), lấy từ một file kết quả:
1. **Loạt:** sắp xếp `rows` theo `captured_at`. Gom các tấm liền nhau cách nhau ≤ 2,0 giây thành loạt. Lấy nguyên các loạt có từ 2 tấm trở lên, đi theo thứ tự thời gian, cho tới khi đủ 60 tấm (không cắt ngang một loạt).
2. **Phần còn lại:** trong số chưa được chọn, lấy ngẫu nhiên bằng `random.Random(seed)`: 50 tấm `KEEP`, 20 tấm `REVIEW`, 20 tấm `REJECT`. Nhóm nào thiếu thì lấy hết.
3. Trả về danh sách gộp, sắp theo `captured_at`.

Chạy cho mỗi thư mục được khoảng 150 tấm, hai thư mục cộng lại khoảng 300.

- [ ] **Step 1: Viết test**

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.eval.sample_for_labels import pick_sample


def test_pick_sample_takes_whole_bursts_then_strata():
    rows = [dict(file=f"{i:04}.JPG", captured_at=float(i * 10), outcome="KEEP") for i in range(200)]
    rows += [dict(file="b1.JPG", captured_at=5000.0, outcome="KEEP"),
             dict(file="b2.JPG", captured_at=5001.5, outcome="REJECT")]
    picked = pick_sample(rows)
    assert {"b1.JPG", "b2.JPG"} <= set(picked)
    assert len(picked) == 52  # 2 burst + 50 KEEP (no REVIEW/REJECT left)
    assert picked == sorted(picked, key=lambda f: next(r["captured_at"] for r in rows if r["file"] == f))
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `sample_for_labels.py`**

Gồm `pick_sample` theo quy tắc trên, và dòng lệnh:

```powershell
PY tools\eval\sample_for_labels.py <kết_quả.json> <labels.csv>
```

Dòng lệnh ghi thêm vào CSV (nếu file đã có thì giữ các dòng cũ): mỗi file một dòng, cột `folder` lấy từ khóa `folder` của file JSON, các cột nhãn để trống.

- [ ] **Step 4: Viết `label_tool.py`** (PySide6, không cần test tự động)

Dòng lệnh: `PY tools\eval\label_tool.py <labels.csv>`. Cửa sổ 1.200×800, hiện ảnh `folder/file` co vừa khung (giữ tỉ lệ). Dòng trạng thái ghi: tên tệp, vị trí `i/N`, nhãn hiện tại.

| Phím | Tác dụng |
| --- | --- |
| `K` | `verdict=KEEP`, xóa `reason`, sang ảnh sau |
| `1` / `2` / `3` / `4` | `verdict=REJECT`, `reason` lần lượt là `EYES_CLOSED` / `BLUR` / `DUPLICATE` / `OTHER`, sang ảnh sau |
| `G` | gán `group` bằng `group` của ảnh trước; nếu ảnh trước chưa có thì tạo mã mới `g<số>` cho cả hai |
| `B` | đặt `best=1` cho ảnh này, `best=` (rỗng) cho các ảnh khác cùng `group` |
| `←` / `→` | ảnh trước / ảnh sau |
| `Ctrl+S` | lưu (sau mỗi lần sửa cũng tự lưu) |

Ghi CSV bằng `csv.DictWriter`, `encoding="utf-8-sig"`.

- [ ] **Step 5: Chạy test, phải PASS**
- [ ] **Step 6: Commit**

```powershell
git add tools/eval/sample_for_labels.py tools/eval/label_tool.py tests/unit/test_eval_sample.py
git commit -m "tools: sample photos and keyboard labeling tool for the answer set"
```

- [ ] **Step 7 (NGƯỜI DÙNG LÀM):** tạo file nhãn rồi chấm:

```powershell
PY tools\eval\sample_for_labels.py eval\baseline-1.json eval\labels.csv
PY tools\eval\sample_for_labels.py eval\baseline-2.json eval\labels.csv
PY tools\eval\label_tool.py eval\labels.csv
```

Báo người dùng câu này và chờ trả lời: "Công cụ chấm đã sẵn sàng. Bạn chấm khoảng 300 ảnh trong eval\labels.csv. Trong lúc bạn chấm, tôi làm tiếp Đợt 1." Không chờ người dùng chấm xong mới làm Đợt 1.

---

### Task 0.4: Chấm điểm theo chỉ tiêu nghiệm thu

**Files:**
- Create: `tools/eval/score.py`
- Test: `tests/unit/test_eval_score.py`

**Interfaces:**
- Produces: `score(rows: list[dict], labels: list[dict], *, seconds: float, baseline_seconds: float | None) -> dict[str, float | None]`. Các khóa: `keep_correct`, `dup_caught`, `closed_leak`, `rep_agree`, `review_rate`, `time_ratio`.
- Dòng lệnh: `PY tools\eval\score.py <kết_quả.json> <labels.csv> [<mốc.json>]`. In bảng Markdown gồm tên chỉ tiêu, giá trị, mục tiêu, `ĐẠT`/`CHƯA ĐẠT`.

Định nghĩa (chỉ tính ảnh có trong cả `rows` và `labels` với cùng `file`; `labels` lọc theo `folder` trùng `rows` file JSON):

| Khóa | Cách tính | Mục tiêu |
| --- | --- | --- |
| `keep_correct` | Trong các ảnh app `KEEP`: tỉ lệ ảnh nhãn `KEEP` **và** (không thuộc nhóm hoặc là `best`) | ≥ 0,95 |
| `dup_caught` | Trong các nhóm nhãn có từ 2 ảnh trở lên: tỉ lệ ảnh không phải `best` mà app không `KEEP` | ≥ 0,90 |
| `closed_leak` | Trong các ảnh nhãn `REJECT` lý do `EYES_CLOSED`: tỉ lệ ảnh app `KEEP` | ≤ 0,05 |
| `rep_agree` | Trong các nhóm nhãn có `best` và có ít nhất một ảnh app `KEEP`: tỉ lệ nhóm mà app giữ đúng một ảnh và đó là `best` | ≥ 0,90 |
| `review_rate` | Số dòng `REVIEW` chia cho tổng số dòng của **cả** file kết quả | ≤ 0,10 |
| `time_ratio` | `seconds / baseline_seconds`, hoặc `None` khi không có mốc | ≤ 1,30 |

Mẫu số bằng 0 thì giá trị là `None` và cột cuối in `—`.

- [ ] **Step 1: Viết test**

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.eval.score import score


def test_score_metrics():
    rows = [dict(file="a", outcome="KEEP"), dict(file="b", outcome="REJECT"),
            dict(file="c", outcome="KEEP"), dict(file="d", outcome="REVIEW")]
    labels = [dict(file="a", verdict="KEEP", reason="", group="g1", best="1"),
              dict(file="b", verdict="REJECT", reason="DUPLICATE", group="g1", best=""),
              dict(file="c", verdict="REJECT", reason="EYES_CLOSED", group="", best=""),
              dict(file="d", verdict="KEEP", reason="", group="", best="")]
    result = score(rows, labels, seconds=130.0, baseline_seconds=100.0)
    assert result["keep_correct"] == .5 and result["dup_caught"] == 1.0
    assert result["closed_leak"] == 1.0 and result["rep_agree"] == 1.0
    assert result["review_rate"] == .25 and abs(result["time_ratio"] - 1.3) < 1e-9
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `score.py`** theo bảng định nghĩa.
- [ ] **Step 4: Chạy, phải PASS**
- [ ] **Step 5: Commit**

```powershell
git add tools/eval/score.py tests/unit/test_eval_score.py
git commit -m "tools: score a run against the labeled answer set"
```

**Đo mốc** (khi người dùng đã chấm xong): chạy `score.py` cho `baseline-1.json` và `baseline-2.json`, rồi chép hai bảng vào `ket-qua-do.md` dưới tiêu đề `## Mốc (a4fad4f)`.
