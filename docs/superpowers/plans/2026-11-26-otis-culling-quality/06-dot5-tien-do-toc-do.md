# Đợt 5: Tiến độ và tốc độ

> Đọc `00-README.md` trước. Test mới đặt trong `tests/unit/`.

**Mục tiêu:**
- U2: thanh % đúng tiến độ; bước dựng kết quả có tiến độ riêng ("đã so x/y cảnh").
- U3: tìm đúng chỗ khiến app phân tích xong mà không tự sang màn kết quả; tự chuyển ≤ 2 giây sau khi lưu.
- U5: khung "Ảnh đang xem" lớn hơn; các làn dồn xuống đáy.
- U6: "Duyệt ngay" trong lúc quét chỉ mở ảnh Cần duyệt đã có kết luận cuối.
- T1: "Lọc lại" chỉ đổi cài đặt thì phân loại lại từ phép đo đã lưu, không phân tích lại từ đầu.

---

### Task 5.1: U2 tiến độ dựng kết quả

**Files:**
- Modify: `src/otis_culling/desktop/progress_page.py` (`LiveProgressController`)
- Modify: `src/otis_culling/culling/groups.py` (`DuplicateService.__init__` thêm `on_progress`)
- Modify: `src/otis_culling/culling/scenes.py` (`apply_scenes`: báo tiến độ mỗi cảnh)
- Modify: `src/otis_culling/engine.py` (`finalize_groups`, `analyze_folder` thêm `on_group_progress`)
- Modify: `src/otis_culling/workflows/stream_analysis.py` (`analyze_stream` thêm `on_group_progress`)
- Modify: `src/otis_culling/app.py` (`AnalysisWorker`: tín hiệu `grouping`; `start_analysis`: nối tín hiệu; thêm `_grouping_progress`)
- Test: `tests/unit/test_group_progress.py`
- Test cũ được phép sửa (chỉ các con số phần trăm 15/90/95 cũ): `tests/ui/test_otis_progress.py`, `tests/ui/test_analysis_completion_lifecycle.py`, `tests/ui/test_live_preview_workflow.py`, `tests/ui/test_keyboard_and_high_contrast.py` (kỳ vọng `== 89` thành `== 84`)

**Interfaces:**
- Produces:
  - `LiveProgressController.group_advance(done: int, total: int) -> None`
  - Phần trăm mới: quét 0; bắt đầu chấm ảnh 5; chấm ảnh `5 + int(80 * completed / total)`; bắt đầu dựng kết quả 85; dựng kết quả `85 + int(14 * done / total)`; xong 100.
  - Nhãn khi dựng kết quả: `f"Dựng kết quả {done}/{total} cảnh"` khi đã có `total`, ngược lại `"Dựng kết quả"`.
  - `DuplicateService(verify_ambiguous=None, *, should_cancel=None, on_progress=None)`
  - `finalize_groups(results, opts, checkpoint_store=None, should_cancel=None, on_group_progress=None)`
  - `analyze_folder(..., on_group_progress=None)`, `analyze_stream(..., on_group_progress=None)`
  - `AnalysisWorker.grouping = Signal(int, int)`

- [ ] **Step 1: Viết test**

```python
from otis_culling.culling.groups import DuplicateService
from otis_culling.desktop.progress_page import LiveProgressController
from otis_culling.workflows.events import RunPhase
from v3_records import photo, settings


def test_percent_and_label_by_stage():
    p = LiveProgressController()
    p.phase(RunPhase.ANALYZING, total=10)
    assert p.percent == 5
    p.advance(5, 10)
    assert p.percent == 45
    p.phase(RunPhase.GROUPING)
    assert p.percent == 85 and p.label == "Dựng kết quả"
    p.group_advance(3, 6)
    assert p.percent == 92 and p.label == "Dựng kết quả 3/6 cảnh"


def test_scene_progress_reported(tmp_path):
    seen = []
    rows = [photo(tmp_path, f"{i}.jpg", t=1000.0 + 60 * i) for i in range(3)]
    for r, value in zip(rows, (0x00, 0xFF, 0x0F)):
        r.phash, r.color_signature = bytes([value]) * 32, (100., 100., 100., 20., 20., 20.)
    DuplicateService(on_progress=lambda done, total: seen.append((done, total))).apply_groups(rows, settings())
    assert seen and seen[-1][0] == seen[-1][1]
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `LiveProgressController`**
  - Thêm `self.grouped = 0` và `self.group_total = 0` trong `__init__`.
  - `phase()`: khi `ANALYZING` đặt `self.percent = 5`; khi `GROUPING` đặt `self.percent = 85`, `self.grouped = 0`, `self.group_total = 0`.
  - `advance()`: `self.percent = 5 + int(80 * completed / total) if total else 5`.
  - Thêm `group_advance(done, total)`: lưu `grouped`, `group_total`; `self.percent = 85 + int(14 * done / total) if total else 85`.
  - `label`: nhánh `GROUPING` trả `f"Dựng kết quả {self.grouped}/{self.group_total} cảnh"` khi `self.group_total`, ngược lại `"Dựng kết quả"`.
- [ ] **Step 4: Sửa luồng gom nhóm**
  - `DuplicateService.__init__`: thêm tham số chỉ-từ-khóa `on_progress=None`, lưu vào `self.on_progress`.
  - `apply_scenes`: đổi `for members in scenes.values():` thành `for done, members in enumerate(scenes.values(), 1):`. Ở **cuối** thân vòng (sau `confirmed.extend(...)`), thêm `if service.on_progress: service.on_progress(done, len(scenes))`. Nhánh `if provisional: ... continue` giữ nguyên (không báo tiến độ).
  - `engine.finalize_groups`: thêm tham số `on_group_progress=None` và truyền `on_progress=on_group_progress` vào `DuplicateService(...)`. `analyze_folder` thêm tham số `on_group_progress=None` và truyền vào `finalize_groups`.
  - `analyze_stream`: thêm tham số `on_group_progress=None`, truyền vào `finalize_groups(ordered, settings, checkpoint_store, should_cancel, on_group_progress)`.
- [ ] **Step 5: Sửa `app.py`**
  - `AnalysisWorker`: thêm `grouping = Signal(int, int)`. Trong `run()`, thêm `on_group_progress=self.grouping.emit` vào dict `callbacks`.
  - `start_analysis`: cạnh dòng `self._analysis_worker.progress.connect(...)`, thêm `self._analysis_worker.grouping.connect(self._grouping_progress)`.
  - Thêm slot:

```python
    @Slot(int, int)
    def _grouping_progress(self, done: int, total: int):
        if not self._accept_analysis_event():
            return
        self.live_progress.group_advance(done, total)
        self.progress_bar.setValue(self.live_progress.percent)
        self.phase_label.setText(self.live_progress.label)
```

- [ ] **Step 6: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration tests/ui/test_otis_progress.py tests/ui/test_analysis_completion_lifecycle.py tests/ui/test_live_preview_workflow.py`.
- [ ] **Step 7: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_group_progress.py
git commit -m "progress: measured stage percentages and scene-by-scene grouping progress (U2)"
```

---

### Task 5.2: U3 nhật ký thời gian và tìm nguyên nhân không tự sang kết quả

**Files:**
- Create: `src/otis_culling/diagnostics/timing.py`
- Modify: `src/otis_culling/workflows/stream_analysis.py` (2 mốc quanh `finalize_groups`)
- Modify: `src/otis_culling/app.py` (`AnalysisWorker.run`, `AnalysisWorker._publish_outcome`, `MainWindow._analysis_done`: các mốc)
- Modify: `tools/eval/run_folder.py` (bật nhật ký)
- Test: `tests/unit/test_timing_log.py`

**Interfaces:**
- Produces:
  - `timing.mark(event: str, **values) -> None`. Khi biến môi trường `OTIS_CULLING_TIMING_LOG` có giá trị: ghi thêm một dòng JSON `{"t": time.time(), "event": event, **values}` vào file đó (mở ở chế độ `"a"`, UTF-8). Không có biến: không làm gì. Mọi lỗi `OSError` bị bỏ qua.

Các mốc (tên sự kiện chính xác):

| Vị trí | Sự kiện | Giá trị kèm |
| --- | --- | --- |
| `analyze_stream`, ngay trước `finalize_groups(...)` | `FINALIZE_START` | `photos=len(ordered)` |
| `analyze_stream`, ngay sau `finalize_groups(...)` | `FINALIZE_END` | — |
| `AnalysisWorker.run`, ngay trước `self._completed_results = results` | `WORKER_RESULTS` | `photos=len(results)` |
| `AnalysisWorker._publish_outcome`, ngay sau khi lấy `results, failure` | `PUBLISH` | `interrupted=self.isInterruptionRequested()`, `cancelled=self.cancel_token.is_cancelled()`, `emitted=self._outcome_emitted`, `has_results=results is not None` |
| `MainWindow._analysis_done`, dòng đầu (sau kiểm `_accept_analysis_event`) | `DONE_START` | `photos=len(results)` |
| `_analysis_done`, ngay sau `entry = self.session_catalog.record_run(...)` | `DONE_SAVED` | — |
| `_analysis_done`, dòng cuối hàm | `DONE_SHOWN` | — |
| `_accept_analysis_event`, mỗi khi trả `False` | `EVENT_REJECTED` | `reason=` một trong `"closing"`, `"other_worker"`, `"cancelled"`, `"generation"`, `"interrupted"` |

- [ ] **Step 1: Viết test**

```python
import json

from otis_culling.diagnostics import timing


def test_mark_writes_only_when_enabled(tmp_path, monkeypatch):
    log = tmp_path / "t.log"
    monkeypatch.delenv("OTIS_CULLING_TIMING_LOG", raising=False)
    timing.mark("A")
    assert not log.exists()
    monkeypatch.setenv("OTIS_CULLING_TIMING_LOG", str(log))
    timing.mark("B", photos=3)
    row = json.loads(log.read_text(encoding="utf-8").splitlines()[0])
    assert row["event"] == "B" and row["photos"] == 3 and isinstance(row["t"], float)
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Viết `timing.py`** và thêm các mốc theo bảng. Trong `_accept_analysis_event`, trước mỗi `return False` gọi `timing.mark("EVENT_REJECTED", reason=...)` với lý do tương ứng theo thứ tự các câu `if` trong hàm.
- [ ] **Step 4: `run_folder.py`:** trước khi tạo `MainWindow`, đặt `os.environ["OTIS_CULLING_TIMING_LOG"] = str(<file_kết_quả>.with_suffix(".timing.log"))`.
- [ ] **Step 5: Chạy test, phải PASS.** Commit:

```powershell
git add src/otis_culling/diagnostics/timing.py src/otis_culling/workflows/stream_analysis.py src/otis_culling/app.py tools/eval/run_folder.py tests/unit/test_timing_log.py
git commit -m "diagnostics: opt-in timing marks around completion (U3)"
```

- [ ] **Step 6: Chạy thật trên thư mục 1.291 ảnh (Windows)**

```powershell
PY tools\eval\run_folder.py "%USERPROFILE%\Desktop\mcp-workspace\OTIS_Culling_HANDOFF_RC4\[private-album]
```

Đọc `eval\dot5-u3.timing.log` và xử lý **đúng một** trường hợp dưới đây. Ghi kết quả vào `ket-qua-do.md` dưới tiêu đề `## Đợt 5 · U3`.

| Trường hợp | Dấu hiệu trong nhật ký | Làm gì |
| --- | --- | --- |
| A | Đủ cả `WORKER_RESULTS` → `PUBLISH` → `DONE_START` → `DONE_SAVED` → `DONE_SHOWN`, và `DONE_SHOWN − WORKER_RESULTS ≤ 2` giây | Không có lỗi chuyển màn. Trước đây chỉ là bước dựng kết quả lâu mà không có tiến độ (đã sửa ở 5.1). Ghi số giây của `FINALIZE_END − FINALIZE_START`. Xong task. |
| B | Có `PUBLISH` với `interrupted`/`cancelled` là `true`, hoặc có `EVENT_REJECTED` sau `WORKER_RESULTS` | **Dừng.** Báo người dùng các dòng nhật ký đó, không tự sửa. |
| C | Có `DONE_START` nhưng `DONE_SAVED − DONE_START > 2` giây | **Dừng.** Báo người dùng số giây lưu phiên, không tự sửa. |
| D | Có `WORKER_RESULTS` nhưng không có `PUBLISH` | **Dừng.** Báo người dùng, không tự sửa. |

---

### Task 5.3: U5 ảnh đang xem lớn hơn, làn dồn xuống đáy

**Files:**
- Modify: `src/otis_culling/desktop/live_lanes.py` (`LiveLanePanel.__init__`, `_picture`)
- Test: `tests/unit/test_live_preview_size.py`
- Test cũ được phép sửa (chỉ kích thước 100×110 cũ): `tests/ui/test_live_lanes_thumbnail_preview.py`, `tests/ui/test_live_lanes_full_interaction.py`

**Interfaces:**
- Produces: hằng số mô-đun `PREVIEW_SIZE = (480, 360)`

- [ ] **Step 1: Viết test**

```python
from otis_culling.desktop.live_lanes import PREVIEW_SIZE, LiveLanePanel


def test_preview_is_large(qtbot):
    panel = LiveLanePanel()
    qtbot.addWidget(panel)
    assert PREVIEW_SIZE == (480, 360)
    assert (panel.preview_label.width(), panel.preview_label.height()) == PREVIEW_SIZE
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa**
  - Thêm `PREVIEW_SIZE = (480, 360)` ở đầu mô-đun.
  - Đổi `self.preview_label.setFixedSize(100, 110)` thành `self.preview_label.setFixedSize(*PREVIEW_SIZE)`.
  - Trong `_picture`, đổi `pixmap.scaled(100, 110, ...)` thành `pixmap.scaled(*PREVIEW_SIZE, ...)`.
  - Trong `__init__`, ngay sau `right.addLayout(current)` thêm `right.addStretch(1)`, và xóa dòng `right.addStretch()` nằm sau vòng tạo `strips`.
- [ ] **Step 4: Chạy, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui/test_live_lanes_thumbnail_preview.py tests/ui/test_live_lanes_full_interaction.py tests/ui/test_live_lane_interaction.py`.
- [ ] **Step 5: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_live_preview_size.py
git commit -m "ui: larger current-photo preview, issue lanes at the bottom (U5)"
```

---

### Task 5.4: U6 "Duyệt ngay" trong lúc quét

**Files:**
- Modify: `src/otis_culling/desktop/review_order.py` (thêm `first_ready_review`)
- Modify: `src/otis_culling/app.py` (`_review_now`; `_analysis_live_photo`: điều kiện bật nút)
- Test: `tests/unit/test_first_ready_review.py`

**Interfaces:**
- Produces: `first_ready_review(records) -> PhotoAnalysis | None`. Đi theo thứ tự `capture_key`, trả bản ghi đầu tiên mà `needs_review(record)` là `True` và `record.quality_evidence.get("burst_v3", {}).get("state") != "PROVISIONAL"`.

- [ ] **Step 1: Viết test**

```python
from otis_culling.desktop.review_order import first_ready_review
from v3_records import photo


def _policy(record, action):
    record.quality_evidence["policy_result"] = dict(action=action, winning="X", rules=[], positive_signs=[],
                                                    moment_action="keep", duplicate_action="reject")


def test_first_ready_review_skips_provisional_groups(tmp_path):
    early = photo(tmp_path, "a.jpg", t=10.0)
    _policy(early, "review")
    early.quality_evidence["burst_v3"] = {"state": "PROVISIONAL"}
    late = photo(tmp_path, "b.jpg", t=20.0)
    _policy(late, "review")
    keep = photo(tmp_path, "c.jpg", t=5.0)
    _policy(keep, "keep")
    assert first_ready_review([early, late, keep]) is late
    assert first_ready_review([keep]) is None
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa**
  - Thêm `first_ready_review` vào `review_order.py` (import `needs_review` từ `..core`).
  - `app._review_now`: thay thân hàm bằng:

```python
    def _review_now(self):
        from .desktop.review_order import first_ready_review
        first = first_ready_review(self.model.analyses)
        if first is None:
            self.status_label.setText("Chưa có ảnh cần duyệt đã chốt.")
            return
        self.open_photo(first.asset.asset_id)
```

  - `_analysis_live_photo`: đổi `if record.status == "OK": self.review_now_button.setEnabled(True)` thành `if needs_review(record): self.review_now_button.setEnabled(True)`. `needs_review` đã được import ở đầu `app.py`; kiểm lại, nếu chưa có thì thêm vào dòng import từ `.core`.
- [ ] **Step 4: Chạy, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui/test_live_preview_workflow.py tests/ui/test_analysis_retry_and_live_groups.py`. Test cũ đỏ vì nút "Duyệt ngay" không bật khi chỉ có ảnh `keep`: được sửa kỳ vọng (ghi tên test vào commit).
- [ ] **Step 5: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_first_ready_review.py
git commit -m "ui: review-now opens the first settled photo that needs review (U6)"
```

---

### Task 5.5: T1 "Lọc lại" nhanh từ phép đo đã lưu

**Files:**
- Modify: `src/otis_culling/app.py` (thêm `refilter_saved_run`)
- Modify: `src/otis_culling/desktop/otis_actions.py` (`GalleryActions.analyze`)
- Test: `tests/unit/test_fast_refilter.py`

**Interfaces:**
- Produces: `MainWindow.refilter_saved_run() -> bool`. Trả `True` khi đã phân loại lại xong từ phép đo đã lưu, `False` khi cần phân tích lại.
- Consumes: `MainWindow._commit_settings(draft, reclassify=True)`, `self.profiles.configure_run`, `self.session_catalog.preferences.studio.for_new_analysis` (đều đã có).

- [ ] **Step 1: Viết test** (cửa sổ giả, chỉ kiểm điều kiện rẽ nhánh)

```python
from types import SimpleNamespace

from otis_culling.desktop.otis_actions import GalleryActions


def _actions(**window):
    calls = []
    base = dict(analysis_finished=True, _active_catalog_run_id="run", launch_workflow_version=3,
                _selected_source_matches_run=lambda: True, _preview_assets=[1, 2], model=SimpleNamespace(analyses=[1, 2]),
                refilter_saved_run=lambda: calls.append("fast") or True,
                start_analysis=lambda **kw: calls.append("full"))
    base.update(window)
    actions = GalleryActions.__new__(GalleryActions)
    actions.window = SimpleNamespace(**base)
    actions.can_analyze = lambda: True
    actions._refresh_gates = lambda: None
    return actions, calls


def test_refilter_uses_saved_measurements_when_nothing_changed():
    actions, calls = _actions()
    actions.analyze()
    assert calls == ["fast"]


def test_new_photos_or_failed_fast_path_reanalyze():
    actions, calls = _actions(_preview_assets=[1, 2, 3])
    actions.analyze()
    assert calls == ["full"]
    actions, calls = _actions(refilter_saved_run=lambda: False)
    actions.analyze()
    assert calls == ["full"]
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `GalleryActions.analyze`**

```python
    def analyze(self):
        w = self.window
        if self.can_analyze():
            fast = (w.analysis_finished and w._active_catalog_run_id is not None and w.launch_workflow_version >= 3
                    and w._selected_source_matches_run() and len(w._preview_assets) == len(w.model.analyses))
            if not (fast and w.refilter_saved_run()):
                w.start_analysis()
        self._refresh_gates()
```

- [ ] **Step 4: Thêm `MainWindow.refilter_saved_run`**

```python
    def refilter_saved_run(self) -> bool:
        draft = replace(self.settings, learn_preferences=self.session_store.load_settings().learn_preferences)
        draft = self.profiles.configure_run(draft)
        draft = self.session_catalog.preferences.studio.for_new_analysis(draft)
        try:
            self._commit_settings(draft, reclassify=True)
        except (ValueError, OSError, sqlite3.Error) as exc:
            self.status_label.setText(f"Không lọc lại nhanh được ({exc}). Đang phân tích lại.")
            return False
        self._refresh_counters(summary_note="Lọc lại từ phép đo đã lưu")
        return True
```

- [ ] **Step 5: Chạy, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui/test_otis_actions.py tests/ui/test_acceptance_source_controls.py tests/ui/test_settings_save_cancel.py`.
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/app.py src/otis_culling/desktop/otis_actions.py tests/unit/test_fast_refilter.py
git commit -m "refilter: reclassify from saved measurements when only settings changed (T1)"
```

- [ ] **Step 7: Đo (Windows):** mở app từ source, chạy thư mục 1, đổi gu từ "Tự động" sang "Ít duyệt", bấm "Lọc lại". Ghi số giây vào `ket-qua-do.md` dưới tiêu đề `## Đợt 5 · T1`. Mục tiêu: dưới 60 giây với 844 ảnh.

---

### Cuối Đợt 5: Nghiệm thu toàn bộ

- [ ] Chạy toàn bộ test (README mục 2). Số test đỏ không được tăng so với `baseline-tests.txt`.
- [ ] Chạy `run_folder.py` cho hai thư mục, ra `eval\final-1.json` và `eval\final-2.json`. Chạy `score.py` với mốc `baseline-*.json`. Chép hai bảng vào `ket-qua-do.md` dưới tiêu đề `## Kết quả cuối`.
- [ ] Build: `build.cmd`. Mở `OTIS_CULLING.exe` ở gốc repo, chạy thư mục 1 một lần để kiểm bản đóng gói.
- [ ] Báo người dùng: bảng chỉ tiêu (README mục 9), các trường hợp "Dừng" đã gặp, và danh sách test cũ đã sửa.
