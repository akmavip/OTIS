# Đợt 1: Giao diện sửa nhanh

> Đọc `00-README.md` trước. Test mới đặt trong `tests/unit/` và dùng `from v3_records import face, photo, settings`. Test cần cửa sổ Qt thì dùng fixture `qtbot` của pytest-qt.

**Mục tiêu:**
- Gu chỉ còn 2 chế độ, khai báo đủ tham số mới.
- Bảng nhãn gọn: bỏ nhãn không có số đo, gộp nhãn trùng nghĩa.
- Thẻ ảnh Đạt không hiện nhãn; Duyệt/Lỗi chỉ hiện một lý do chính.
- Chi tiết ảnh viết bằng lời dễ hiểu; bảng ý nghĩa nhãn sinh tự động.
- Bộ đếm lúc quét đúng và không bị đặt lại; hiện tốc độ lọc.
- Duyệt xong một ảnh thì tự sang ảnh sau.
- S3, S4.

---

### Task 1.1: Gu chỉ còn "Tự động" và "Ít duyệt", thêm tham số mới

**Files:**
- Modify: `src/otis_culling/otis_profiles.py` (`MODES`, `RULES`, `REJECTABLE`, `PARAMS`, `factory_snapshot`, `ProfileStore.snapshot`, `ProfileStore.save`)
- Modify: `src/otis_culling/desktop/profile_editor.py` (`NUMERIC`, `TOGGLES`, `describe_diff`, `ProfileController.__init__`, `ProfileController.show_history`, `show_snapshot`, ô bật/tắt, `fill`, vòng dựng bảng luật, dòng 596)
- Test: `tests/unit/test_profiles_two_modes.py`
- Test cũ được phép sửa (đúng các thay đổi sau, không hơn):
  - `tests/ui/test_v3_source_confirmation.py`: đổi `findData("cautious")` thành `findData("less_review")`.
  - `tests/ui/test_profile_editor032.py` (vì ô "Góc nghiêng chấp nhận" đã bị ẩn khỏi trình sửa gu): đổi `tilt_enabled=True, intentional_tilt_deg=20` thành `duplicate_sensitivity=20`; đổi mọi chữ `intentional_tilt_deg` còn lại thành `duplicate_sensitivity`; đổi hai kỳ vọng giá trị mặc định `stored.duplicate_sensitivity == 10` và `["duplicate_sensitivity"] == 10` thành `== 50`.

**Interfaces:**
- Produces:
  - `otis_profiles.MODES = {"automatic": "Tự động", "less_review": "Ít duyệt"}`.
  - `otis_profiles.MODE_LABELS = {**MODES, "cautious": "Thận trọng (cũ)"}`: dùng để **hiển thị** chế độ của phiên cũ.
  - `otis_profiles.ALL_MODES = ("automatic", "less_review", "cautious")`.
  - Các khóa `PARAMS` mới, đúng như bảng 4.2 của README (trừ `dark_warning_enabled`, để task 4.2 đổi).
  - `RULES` thêm 3 luật: `"MOTION_BLUR": "Rung / nhòe chuyển động"`, `"TURNED_AWAY": "Quay lưng / quay ngang trong ảnh nhóm"`, `"EDGE_INTRUDER": "Người hoặc tay lọt mép khung"`. **Không xóa** luật nào khỏi `RULES`.
  - `profile_editor.EDITOR_HIDDEN_RULES = {"TILT_WARNING", "FACE_NOT_VISIBLE"}`: hai luật này không hiện trong bảng luật của trình sửa gu.

- [ ] **Step 1: Viết test**

```python
import json
import sqlite3

from otis_culling.core import CullingSettings
from otis_culling.otis_profiles import (ALL_MODES, MODE_LABELS, MODES, PARAMS, RULES, ProfileStore,
                                        factory_snapshot)


def test_two_visible_modes_and_new_params():
    assert list(MODES) == ["automatic", "less_review"]
    assert MODE_LABELS["cautious"] == "Thận trọng (cũ)" and "cautious" in ALL_MODES
    assert PARAMS["review_quota_percent"] == 10 and PARAMS["burst_gap_s"] == 2.0
    assert PARAMS["keep_wide_and_close"] is False and PARAMS["allow_group_turned_away"] is True
    assert PARAMS["allow_posed_closed_eyes"] is True and PARAMS["dark_warning_enabled"] is False
    assert {"MOTION_BLUR", "TURNED_AWAY", "EDGE_INTRUDER", "TILT_WARNING", "FACE_NOT_VISIBLE"} <= set(RULES)


def test_factory_actions():
    auto = factory_snapshot("automatic")["rules"]
    assert {k for k, r in auto.items() if r["action"] == "reject"} == {
        "EYES_CLOSED", "BLUR", "MOTION_BLUR", "DARK_IMAGE", "CONFIRMED_DUPLICATE", "SAME_MOMENT"}
    assert auto["TURNED_AWAY"]["action"] == "review" and auto["SIMILAR_REVIEW"]["action"] == "review"
    assert auto["EDGE_INTRUDER"]["action"] == "keep"
    less = factory_snapshot("less_review")["rules"]
    assert less["MOTION_BLUR"]["action"] == "review" and less["DARK_IMAGE"]["action"] == "review"
    assert factory_snapshot("cautious")["mode"] == "cautious"


def test_legacy_cautious_snapshot_and_unknown_rules_load():
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, CullingSettings())
    payload = json.dumps({"params": {}, "rules": {"OLD_REMOVED_RULE": {"action": "review"}}})
    db.execute("INSERT INTO decision_profiles VALUES('p1','Cũ',1,?)", (payload,))
    snap = store.snapshot("p1", "cautious")
    assert "OLD_REMOVED_RULE" not in snap["rules"] and snap["mode"] == "cautious"
```

- [ ] **Step 2: Chạy, phải FAIL** (`ImportError: cannot import name 'ALL_MODES'`)

`PY -m pytest -q -p no:cacheprovider tests/unit/test_profiles_two_modes.py`

- [ ] **Step 3: Sửa `otis_profiles.py`**

1. Thay `MODES` bằng 3 hằng số:

```python
MODES = {"automatic": "Tự động", "less_review": "Ít duyệt"}
MODE_LABELS = {**MODES, "cautious": "Thận trọng (cũ)"}
ALL_MODES = ("automatic", "less_review", "cautious")
```

2. Thêm vào cuối dict `RULES` (giữ nguyên các dòng cũ):

```python
    "MOTION_BLUR": "Rung / nhòe chuyển động",
    "TURNED_AWAY": "Quay lưng / quay ngang trong ảnh nhóm",
    "EDGE_INTRUDER": "Người hoặc tay lọt mép khung",
```

3. Sửa `REJECTABLE`:

```python
REJECTABLE = {"EYES_CLOSED", "BLUR", "POSSIBLE_OUTSIDER", "MOTION_BLUR", "DARK_IMAGE"}
```

4. Trong `PARAMS` (giữ `"dark_warning_enabled": False`; task 4.2 mới bật), thêm vào cuối dict:

```python
    "review_quota_percent": 10, "burst_gap_s": 2.0, "keep_wide_and_close": False,
    "allow_group_turned_away": True, "allow_posed_closed_eyes": True,
```

5. Viết lại phần thân `factory_snapshot` (giữ nguyên chữ ký):

```python
def factory_snapshot(mode="less_review"):
    if mode not in ALL_MODES:
        raise ValueError("Chế độ lọc không hợp lệ.")
    rules = {}
    for key in RULES:
        action = "keep"
        if key in {"CONFIRMED_DUPLICATE", "SAME_MOMENT"}:
            action = "reject"
        elif key == "FACE_CHECK_UNAVAILABLE":
            action = "technical"
        elif key in {"SIMILAR_REVIEW", "TURNED_AWAY"}:
            action = "review"
        elif mode == "cautious":
            action = "review"
        elif mode == "less_review" and key in REJECTABLE | {"FACE_NOT_VISIBLE", "FACE_REGION_UNCERTAIN", "AWAY_FROM_CAMERA"}:
            action = "review"
        elif mode == "automatic" and key in {"EYES_CLOSED", "BLUR", "MOTION_BLUR", "DARK_IMAGE"}:
            action = "reject"
        # An abstention alone does not ask the photographer to change delivery.
        rules[key] = {"enabled": True, "action": action, "fallback": "keep"}
    return {"id": FACTORY, "version": 1, "name": "OTIS mặc định", "mode": mode,
            "params": dict(PARAMS), "rules": rules}
```

6. Trong `ProfileStore.snapshot`, đổi vòng `for rule, values in overrides["rules"].items():` để bỏ qua luật không còn:

```python
        for rule, values in overrides["rules"].items():
            if rule in snapshot["rules"]:
                snapshot["rules"][rule].update(values)
```

7. Trong `ProfileStore.save`, ở vòng đọc `payload` cũ, thêm điều kiện bỏ qua luật không còn trong `draft`:

```python
                for key, values in json.loads(payload)["rules"].items():
                    if key not in draft["rules"]:
                        continue
                    for field, value in values.items():
```

- [ ] **Step 4: Sửa `profile_editor.py`**

1. Import thêm `MODE_LABELS` từ `..otis_profiles`.
2. `NUMERIC`: xóa dòng `"intentional_tilt_deg"`. Thêm 2 dòng vào cuối dict:

```python
    "review_quota_percent": ("Hạn mức Duyệt", 5, 15, 1, "%", "Phần trăm số ảnh tối đa đưa vào Duyệt."),
    "burst_gap_s": ("Khoảng cách trong một loạt", 1., 4., .5, " giây", "Hai tấm cách nhau không quá số giây này được coi là chụp liền."),
```

3. Thay `TOGGLES` bằng:

```python
TOGGLES = {"dark_warning_enabled": "Đo vùng tối",
           "keep_wide_and_close": "Giữ cả ảnh toàn cảnh và ảnh cận",
           "allow_group_turned_away": "Cho phép quay ngang/quay lưng trong ảnh nhóm",
           "allow_posed_closed_eyes": "Cho phép nhắm mắt tạo dáng"}
EDITOR_HIDDEN_RULES = {"TILT_WARNING", "FACE_NOT_VISIBLE"}
```

4. `describe_diff`: trong nhánh `else:` ở vòng tham số, thay `name = TOGGLES[key]` bằng:

```python
            name = TOGGLES.get(key)
            if name is None:
                continue
```

5. `ProfileController.__init__`: ngay sau `self.identifier, self.mode = self.store.default()`, thêm:

```python
        if self.mode not in MODES:
            self.mode = "automatic"
```

6. Ở mọi chỗ **hiển thị** chế độ của phiên đã lưu, đổi `MODES[saved['mode']]` thành `MODE_LABELS.get(saved['mode'], saved['mode'])`. Có 2 chỗ: `show_history` và tiêu đề hộp thoại trong `show_snapshot`. Không đổi dòng `MODES[self.mode]` trong `select`.
7. Ô bật/tắt (vòng `for key, label in TOGGLES.items():`): đổi chữ trên ô thành `"Bật (gốc: " + ("bật" if PARAMS[key] else "tắt") + ")"`.
8. `fill()`:
   - Trong vòng tham số, thay `w = self.inputs[key]` bằng `w = self.inputs.get(key)` và thêm `if w is None: continue`.
   - Trong vòng luật, đổi `check, action, fallback = self.rule_inputs[key]` thành: lấy `self.rule_inputs.get(key)`, nếu là `None` thì `continue`, ngược lại gán `check, action, fallback`.
9. Vòng dựng bảng luật (`for i, (key, label) in enumerate(RULES.items(), 1):`): đổi thành duyệt danh sách đã lọc, `[(k, v) for k, v in RULES.items() if k not in EDITOR_HIDDEN_RULES]`.
10. Dòng có `factory_snapshot("cautious")` (khoảng dòng 596): đổi thành `factory_snapshot("automatic")`.

- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/integration/test_named_policy_outcomes.py tests/test_decision_profiles032.py tests/ui/test_profile_editor032.py tests/ui/test_v3_source_confirmation.py`. Chỉ được sửa test liệt kê ở mục "Test cũ được phép sửa".
- [ ] **Step 6: Commit**

```powershell
git add src/otis_culling/otis_profiles.py src/otis_culling/desktop/profile_editor.py tests/unit/test_profiles_two_modes.py tests/ui/test_v3_source_confirmation.py tests/ui/test_profile_editor032.py
git commit -m "profiles: two modes, new tuning params and rules"
```

---

### Task 1.2: Dọn và gộp nhãn; thẻ ảnh chỉ một lý do chính; gộp bộ đếm Trùng (D6)

**Files:**
- Modify: `src/otis_culling/desktop/issue_presentation.py` (`_COLOR`, `_LABEL`, `_COMPACT_LABEL`, `ISSUE_MEANINGS`)
- Modify: `src/otis_culling/desktop/review_filters.py` (`LABELS`, thêm `HIDDEN_CODES`, `SIGN_ALIASES`, `canonical`; sửa `tags`, `gallery_tags`, `matches`, `breakdown`, `QUICK_FILTERS`, `OVERVIEW_FILTERS`, `ReviewFilterIndex.update`)
- Modify: `src/otis_culling/core.py` (chỉ `_REVIEW_ISSUE_GROUPS["BLUR"]`)
- Modify: `src/otis_culling/desktop/otis_shell.py` (`window._issue_button_labels`, vòng thêm lựa chọn trong `GalleryFilterControls.__init__`)
- Modify: `src/otis_culling/app.py` (`_refresh_counters`: xóa 1 dòng)
- Test: `tests/unit/test_labels_cleanup.py`
- Test cũ được phép sửa (chỉ phần kiểm chữ nhãn, số nút "Cùng khoảnh khắc", nhãn trên thẻ ảnh Đạt; riêng `test_032_issue_guide.py`: đổi `len(ISSUE_MEANINGS) == 17` thành `== 20`; riêng `test_acceptance_filter_controls.py`: chữ nút `Trùng` thành `Trùng / cùng khoảnh khắc`): `tests/ui/test_issue_chip_counts.py`, `tests/ui/test_otis_list_review.py`, `tests/ui/test_032_issue_guide.py`, `tests/ui/test_review_evidence_rc2.py`, `tests/ui/test_compact_issue_badges.py`, `tests/ui/test_review_outcome_filters.py`, `tests/ui/test_effective_review_summary.py`, `tests/ui/test_acceptance_filter_controls.py`

**Interfaces:**
- Produces (trong `review_filters`):
  - `HIDDEN_CODES: frozenset[str]`
  - `SIGN_ALIASES: dict[str, str]`
  - `canonical(code: str) -> str`
  - `gallery_tags(record) -> set[str]`: chỉ tối đa 1 mã
  - `LABELS` đủ mọi mã trong bảng 4.1 của README

- [ ] **Step 1: Viết test**

```python
from otis_culling.desktop.review_filters import (HIDDEN_CODES, LABELS, SIGN_ALIASES, canonical,
                                                gallery_tags, tags)
from v3_records import photo


def _policy(record, action, winning):
    record.quality_evidence["policy_result"] = dict(action=action, winning=winning, rules=[],
                                                    positive_signs=["SHARP_SUBJECT"],
                                                    moment_action="keep", duplicate_action="reject")


def test_new_labels_present_and_merged():
    for code, text in {"MOTION_BLUR": "Mờ / rung", "EDGE_INTRUDER": "Có người/tay lọt khung",
                       "TURNED_AWAY": "Có người quay lưng / quay ngang",
                       "SUSPECT_REJECT": "App tự bỏ vì nghi lỗi mắt", "SUSPECT_REVIEW": "Nghi lỗi · cần xem",
                       "SUSPECT_OUTSIDE_QUOTA": "Nghi ngờ ngoài hạn mức", "MERGE_SOURCE": "Nguồn ghép",
                       "POSED_CLOSED_EYES": "Nhắm mắt tạo dáng", "SIMILAR_REVIEW": "Cần chọn 1 trong nhóm",
                       "SAME_MOMENT": "Trùng", "POSSIBLE_OUTSIDER": "Có người/tay lọt khung"}.items():
        assert LABELS[code] == text
    assert canonical("SAME_MOMENT") == "DUPLICATE" and canonical("MOTION_BLUR") == "BLUR"
    assert {"NO_ISSUE", "EYE_UNCERTAIN", "FACE_NOT_VISIBLE", "SHARP_SUBJECT"} <= HIDDEN_CODES


def test_keep_card_has_no_tag_and_reject_card_one_reason(tmp_path):
    keep = photo(tmp_path, "k.jpg", issues=["EYE_UNCERTAIN", "HEAD_DOWN_EYE"])
    _policy(keep, "keep", "NO_ISSUE")
    assert gallery_tags(keep) == set()
    assert not tags(keep) & HIDDEN_CODES
    bad = photo(tmp_path, "b.jpg", issues=["EYES_CLOSED", "BLUR_SUSPECTED_GLOBAL"])
    _policy(bad, "reject", "EYES_CLOSED")
    assert gallery_tags(bad) == {"EYES_CLOSED"}
    assert "BLUR" in tags(bad) and "BLUR_SUSPECTED_GLOBAL" not in tags(bad)
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `issue_presentation.py`**

Thay toàn bộ dict `_LABEL` và `_COMPACT_LABEL` bằng nội dung sau (thứ tự khóa như dưới):

| Khóa | `_LABEL` | `_COMPACT_LABEL` |
| --- | --- | --- |
| `SAME_MOMENT` | `Trùng` | `Trùng` |
| `DUPLICATE` | `Trùng` | `Trùng` |
| `BLUR` | `Mờ / rung` | `Mờ/rung` |
| `BLUR_SUSPECTED_GLOBAL` | `Mờ / rung` | `Mờ/rung` |
| `MOTION_BLUR` | `Mờ / rung` | `Mờ/rung` |
| `EYES_CLOSED` | `Nhắm mắt` | `Nhắm mắt` |
| `EYE_UNCERTAIN` | `Mắt chưa chắc` | `Mắt chưa chắc` |
| `HEAD_DOWN_EYE` | `Cúi xuống / nhìn xuống` | `Cúi đầu` |
| `TILT_WARNING` | `Ảnh nghiêng` | `Nghiêng` |
| `FACE_CHECK_UNAVAILABLE` | `Chưa kiểm tra được mặt và mắt` | `Chưa đo mặt/mắt` |
| `FACE_NOT_VISIBLE` | `Thấy người, chưa thấy mặt` | `Khuất mặt` |
| `FACE_REGION_UNCERTAIN` | `Vùng mặt bị che` | `Mặt bị che` |
| `AWAY_FROM_CAMERA` | `Hướng đầu hoặc mắt lệch máy` | `Hướng nhìn` |
| `POSSIBLE_OUTSIDER` | `Có người/tay lọt khung` | `Lọt khung` |
| `EDGE_INTRUDER` | `Có người/tay lọt khung` | `Lọt khung` |
| `TURNED_AWAY` | `Có người quay lưng / quay ngang` | `Quay lưng` |
| `DARK_IMAGE` | `Ảnh tối` | `Ảnh tối` |
| `UNREADABLE` | `Không đọc được` | `Lỗi đọc` |
| `RAW_UNSUPPORTED` | `RAW không hỗ trợ` | `Lỗi RAW` |
| `PAIR_CONFLICT` | `Trùng tên nguồn · cần xác nhận từng ảnh` | `Xung đột ghép` |

Trong `_COLOR` thêm: `"MOTION_BLUR": "#F28A4B"`, `"EDGE_INTRUDER": "#D99758"`, `"TURNED_AWAY": "#D99758"`.

Trong `ISSUE_MEANINGS`:
- Đổi nghĩa của `POSSIBLE_OUTSIDER` thành `"Có người đứng tách khỏi nhóm chính."`.
- Thêm 3 khóa:

```python
    "MOTION_BLUR": "Ảnh bị nhòe theo một hướng do máy hoặc người chuyển động.",
    "EDGE_INTRUDER": "Có người hoặc tay không thuộc nhóm chạm mép khung.",
    "TURNED_AWAY": "Trong ảnh nhóm từ 3 người, có chủ thể quay lưng hoặc quay ngang.",
```

- [ ] **Step 4: Sửa `review_filters.py`**

1. Thay phần thêm vào `LABELS` (sau `**_LABEL,`) bằng:

```python
    "MANUAL_KEEP": "Bạn đã giữ", "MANUAL_REJECT": "Bạn đã bỏ",
    "REPRESENTATIVE": "Đại diện nhóm", "REPRESENTATIVE_MOMENT": "Đại diện nhóm",
    "MERGE_PROTECTED": "Nguồn ghép", "MERGE_SOURCE": "Nguồn ghép",
    "VARIANT": "Biến thể khác", "COORDINATED_POSE": "Động tác đồng loạt",
    "NO_ISSUE": "Ảnh đơn đạt", "NO_CONFIRMED_DEFECT": "Ảnh đơn đạt",
    "SHARP_SUBJECT": "Mặt chủ thể đủ nét", "OPEN_EYES": "Chủ thể mở mắt",
    "REVIEW_PAIR": "Cần chọn 1 trong nhóm", "SIMILAR_REVIEW": "Cần chọn 1 trong nhóm",
    "CONFIRMED_DUPLICATE": "Trùng",
    "PENDING": "Chờ phân tích", "UNSUPPORTED": "Định dạng chưa hỗ trợ",
    "STALE_SOURCE": "Nguồn đã đổi", "STALE_MEASUREMENTS": "Cần cập nhật phép đo",
    "KEPT": "Đạt", "REJECTED": "Lỗi", "UNDECIDED": "Chưa quyết định",
    "SUSPECT_REJECT": "App tự bỏ vì nghi lỗi mắt", "SUSPECT_REVIEW": "Nghi lỗi · cần xem",
    "SUSPECT_OUTSIDE_QUOTA": "Nghi ngờ ngoài hạn mức", "POSED_CLOSED_EYES": "Nhắm mắt tạo dáng",
```

2. Ngay sau `POSITIVE = {...}`, thêm:

```python
HIDDEN_CODES = frozenset({"NO_ISSUE", "NO_CONFIRMED_DEFECT", "SHARP_SUBJECT", "OPEN_EYES", "KEPT",
                          "REJECTED", "UNDECIDED", "FACE_NOT_VISIBLE", "EYE_UNCERTAIN", "TILT_WARNING"})
SIGN_ALIASES = {"BLUR_SUSPECTED_GLOBAL": "BLUR", "MOTION_BLUR": "BLUR", "SAME_MOMENT": "DUPLICATE",
                "CONFIRMED_DUPLICATE": "DUPLICATE", "REVIEW_PAIR": "SIMILAR_REVIEW",
                "EDGE_INTRUDER": "POSSIBLE_OUTSIDER", "REPRESENTATIVE_MOMENT": "REPRESENTATIVE",
                "NO_CONFIRMED_DEFECT": "NO_ISSUE", "MERGE_PROTECTED": "MERGE_SOURCE"}


def canonical(code):
    return SIGN_ALIASES.get(code, code)
```

3. `tags()`: đổi mọi lệnh `return codes` thành `return {canonical(c) for c in codes} - HIDDEN_CODES`. Có 2 chỗ: câu `return` sớm của workflow cũ và câu `return` cuối hàm.
4. Thay `gallery_tags`:

```python
def gallery_tags(record):
    if record.workflow_version != 3 and not record.quality_evidence.get("burst_v3"):
        return tags(record) - HIDDEN_GALLERY_SIGNS
    if disposition(record) == "keep":
        return set()
    reason = canonical(primary_reason(record))
    return set() if reason in HIDDEN_CODES else {reason}
```

5. `matches()`: thay nhánh `why/` thành `return canonical(primary_reason(record)) == key[4:]`.
6. `breakdown()`: đổi `reasons[primary_reason(record)] += 1` thành `reasons[canonical(primary_reason(record))] += 1`.
7. Sửa hai hằng số:

```python
QUICK_FILTERS = {
    "KEEP": ("VARIANT", "MANUAL_KEEP"),
    "REVIEW": ("SUSPECT_REVIEW", "SIMILAR_REVIEW"),
    "REJECT": ("DUPLICATE", "MANUAL_REJECT"),
}
OVERVIEW_FILTERS = ("BLUR", "EYES_CLOSED", "DUPLICATE")
```

8. `ReviewFilterIndex.update`:
   - Ngay sau `reason = primary_reason(record)`, thêm `reason = canonical(reason)`.
   - Thay `keys = {"ANY", "why/" + reason, *record.decision.issues}` bằng `keys = {"ANY", "why/" + reason, *(canonical(c) for c in record.decision.issues)}`.

- [ ] **Step 5: Sửa `core.py`:** `"BLUR": frozenset({"BLUR", "BLUR_SUSPECTED_GLOBAL", "MOTION_BLUR"}),`
- [ ] **Step 6: Sửa `otis_shell.py`**
  - `window._issue_button_labels = {"ANY": "Mọi ảnh", "BLUR": "Mờ / rung", "EYES_CLOSED": "Mắt", "DUPLICATE": "Trùng / cùng khoảnh khắc"}` (xóa khóa `SAME_MOMENT`).
  - `GalleryFilterControls.__init__`:
    - Import thêm `HIDDEN_CODES` và `SIGN_ALIASES`.
    - Trong vòng `for code in sorted(LABELS, key=LABELS.get):`, ngay đầu thân vòng thêm: `if code in SIGN_ALIASES or (kind == "tag" and code in HIDDEN_CODES): continue`.
- [ ] **Step 7: Sửa `app.py`:** trong `_refresh_counters`, xóa dòng `self.issue_buttons["SAME_MOMENT"].setVisible(has_moments)`. Giữ nguyên dòng tính `has_moments`.
- [ ] **Step 8: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui tests/integration/test_named_policy_outcomes.py`. Test đỏ ngoài danh sách được phép sửa thì dừng lại và báo.
- [ ] **Step 9: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_labels_cleanup.py
git commit -m "ui: merged labels, hidden non-measured tags, one main reason per card"
```

---

### Task 1.3: Chi tiết dễ hiểu (U9) và bảng ý nghĩa nhãn tự động (U10)

**Files:**
- Modify: `src/otis_culling/desktop/issue_presentation.py` (thêm `face_phrases`, `record_explanation_parts`; sửa `record_explanation`, `open_glossary`)
- Modify: `src/otis_culling/desktop/review_filters.py` (thêm `DISPLAY_GROUPS`, bổ sung `MEANINGS`)
- Modify: `src/otis_culling/desktop/detail_dialog.py` (vùng hiển thị `issues_label`, khoảng dòng 449–460, và nơi tạo `issues_label`)
- Test: `tests/unit/test_plain_details.py`
- Test cũ được phép sửa: `tests/ui/test_detail_zoom_and_issues.py`, `tests/ui/test_review_evidence_rc2.py`, `tests/ui/test_032_issue_guide.py` (chỉ chỗ kiểm nội dung chữ của chi tiết hoặc bảng nhãn)

**Interfaces:**
- Produces:
  - `face_phrases(face: dict, blur_threshold: float | None) -> list[str]`
  - `record_explanation_parts(record, lookup=None) -> tuple[str, str]` trả về `(phần dễ hiểu, phần kỹ thuật)`
  - `record_explanation(record, lookup=None) -> str` vẫn giữ: nối 2 phần bằng `"\n"`
  - `review_filters.DISPLAY_GROUPS: dict[str, tuple[str, ...]]`

- [ ] **Step 1: Viết test**

```python
from otis_culling.desktop.issue_presentation import face_phrases, record_explanation_parts
from otis_culling.desktop.review_filters import DISPLAY_GROUPS, LABELS, MEANINGS
from v3_records import face, photo


def test_face_phrases_plain_words():
    assert face_phrases(face(eye_status="CLOSED"), .05) == ["Mắt nhắm"]
    assert face_phrases(face(eye_status="SQUINT_SMILE", smile=.8), .05) == ["Cười tít mắt"]
    narrow = face(open_ear_baseline=.30, left_ear=.15, right_ear=.16)
    assert "Mắt hơi nhỏ" in face_phrases(narrow, .05)
    assert "Mặt hơi mờ" in face_phrases(face(normalized_face_blur=.03), .05)
    talking = face(jaw_open=.5, smile=.1)
    assert "Đang nói" in face_phrases(talking, .05)


def test_explanation_split_and_glossary_complete(tmp_path):
    record = photo(tmp_path, "a.jpg", issues=["EYES_CLOSED"])
    record.face_evidence["face_observations"] = [face(eye_status="CLOSED")]
    record.quality_evidence["subject_context"] = {"face_ids": ["face-0"]}
    record.quality_evidence["policy_result"] = dict(action="reject", winning="EYES_CLOSED", rules=[],
                                                    positive_signs=[], moment_action="keep", duplicate_action="reject")
    plain, technical = record_explanation_parts(record)
    assert plain.splitlines()[0] == "Lỗi: Nhắm mắt"
    assert "Người 1: Mắt nhắm" in plain
    assert "BlinkCNN" not in plain and "BlinkCNN" in technical
    for codes in DISPLAY_GROUPS.values():
        for code in codes:
            assert code in LABELS and code in MEANINGS
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Thêm `face_phrases` vào `issue_presentation.py`**

Hàm duyệt các điều kiện theo đúng thứ tự dưới đây, mỗi điều kiện đúng thêm một cụm từ vào danh sách. Một mặt có thể có nhiều cụm từ.

| Thứ tự | Điều kiện trên `face` | Cụm từ |
| --- | --- | --- |
| 1 | `posed_closed` là `True` | `Nhắm mắt tạo dáng` |
| 2 | ngược lại, nếu `eye_status == "CLOSED"` | `Mắt nhắm` |
| 3 | `eye_status == "SQUINT_SMILE"` | `Cười tít mắt` |
| 4 | `eye_status == "HEAD_DOWN"` | `Đang nhìn xuống` |
| 5 | `eye_status == "OPEN"`, `open_ear_baseline` là số, và `min(left_ear, right_ear) < 0.65 * open_ear_baseline` | `Mắt hơi nhỏ` |
| 6 | `blur_threshold` khác `None`, `normalized_face_blur` là số, và `normalized_face_blur < blur_threshold` | `Mặt hơi mờ` |
| 7 | `manual_obstruction` có giá trị, hoặc trong `visibility` có vùng bằng `"UNCERTAIN"` | `Có vật che mặt` |
| 8 | `jaw_open >= 0.35` và `smile < 0.3` (cả hai là số) | `Đang nói` |
| 9 | `mouth_frown >= 0.3`, hoặc (`brow_down >= 0.5` và `smile < 0.2`) | `Nhăn mặt` |

"Là số" nghĩa là kiểu `int` hoặc `float` và `isfinite`.

- [ ] **Step 4: Thêm `record_explanation_parts` và sửa `record_explanation`**

Mọi import từ `review_filters`, `..core`, `..culling.scenes`, `..analysis` đặt **trong thân hàm** (giống `record_explanation` hiện có), để tránh vòng import giữa `issue_presentation` và `review_filters`.

Phần dễ hiểu (`plain`), mỗi mục một dòng:
1. Dòng đầu: `f"{verdict}: {reason_label}"`.
   - `verdict` lấy từ `disposition(record)` theo bảng `{"keep": "Đạt", "review": "Duyệt", "reject": "Lỗi", "technical": "Chưa đo được", "source": "Vấn đề nguồn"}`.
   - `reason_label` là `LABELS.get(canonical(primary_reason(record)), mã đó)`.
2. Nếu `relation_label(record)` khác rỗng: thêm đúng chữ đó.
3. Với mỗi mặt có `face_id` nằm trong `quality_evidence["subject_context"]["face_ids"]`, đánh số `i` từ 1 theo thứ tự trong `face_observations`: nếu `face_phrases(face, analysis.blur_threshold(67))` khác rỗng, thêm `f"Người {i}: " + ", ".join(cụm từ)`. (Ngưỡng mờ hiển thị cố định theo độ nhạy mặc định 67; bản ghi không lưu độ nhạy của phiên.)
4. Các dấu hiệu khác: lấy `tags(record)`, bỏ lý do chính và bỏ mã thuộc `POSITIVE`. Mỗi mã còn lại thêm một dòng `f"• {LABELS.get(code, code)}"`.

Phần kỹ thuật (`technical`): đúng các dòng mà `record_explanation` cũ đang tạo, tức là:
- mọi dòng của `policy_explanation(record)`;
- dòng `Mã nhóm trùng · …`;
- dòng lý do `rel["reason"]`;
- dòng `So với …`;
- các dòng số đo từng người (`độ mở trái …`, `BlinkCNN thô …`), nhưng in **luôn** chứ không chỉ khi có `EYE_UNCERTAIN`/`EYES_CLOSED`/`HEAD_DOWN_EYE`.

`record_explanation(record, lookup=None)` trả về `plain + "\n" + technical` (bỏ phần rỗng).

- [ ] **Step 5: Bảng nhãn tự động**

Trong `review_filters.py`, thêm `DISPLAY_GROUPS`:

```python
DISPLAY_GROUPS = {
    "Lỗi": ("EYES_CLOSED", "BLUR", "DARK_IMAGE", "DUPLICATE", "SUSPECT_REJECT", "TURNED_AWAY", "UNREADABLE", "RAW_UNSUPPORTED"),
    "Cảnh báo": ("SIMILAR_REVIEW", "SUSPECT_REVIEW", "POSSIBLE_OUTSIDER", "FACE_REGION_UNCERTAIN",
                 "HEAD_DOWN_EYE", "AWAY_FROM_CAMERA", "SUSPECT_OUTSIDE_QUOTA", "FACE_CHECK_UNAVAILABLE", "PAIR_CONFLICT"),
    "Quan hệ nhóm": ("REPRESENTATIVE", "VARIANT", "COORDINATED_POSE", "MERGE_SOURCE", "POSED_CLOSED_EYES"),
    "Lựa chọn của bạn": ("MANUAL_KEEP", "MANUAL_REJECT"),
}
```

Bổ sung `MEANINGS` cho mọi mã trong `DISPLAY_GROUPS` còn thiếu nghĩa (test Step 1 phải xanh). Dùng đúng các câu sau:

| Mã | Nghĩa |
| --- | --- |
| `DUPLICATE` | `Ảnh dư: đã giữ một tấm khác cùng khoảnh khắc.` |
| `SUSPECT_REJECT` | `Nhiều số đo cùng cho thấy lỗi mắt nên app tự bỏ. Bạn vẫn đổi lại được.` |
| `SUSPECT_REVIEW` | `Có dấu hiệu lỗi nhưng chưa chắc; nằm trong hạn mức Duyệt.` |
| `SUSPECT_OUTSIDE_QUOTA` | `Có dấu hiệu lỗi nhẹ nhưng vượt hạn mức Duyệt nên vẫn để ở Đạt.` |
| `SIMILAR_REVIEW` | `Hai tấm gần giống nhau; chọn giữ một tấm.` |
| `MERGE_SOURCE` | `Cặp ảnh dùng để ghép mặt; giữ cả hai hoặc bỏ cả hai.` |
| `POSED_CLOSED_EYES` | `Nhắm mắt có chủ đích (tạo dáng, hôn, cả loạt đều nhắm).` |
| `COORDINATED_POSE` | `Cả nhóm cùng làm một động tác.` |

Các mã còn lại đã có nghĩa trong `ISSUE_MEANINGS` hoặc `MEANINGS` cũ thì giữ nguyên.

Viết lại phần dựng `sections` trong `open_glossary`:
- Với mỗi nhóm trong `DISPLAY_GROUPS`, tạo một mục: tiêu đề là tên nhóm, nội dung là `{LABELS[code]: MEANINGS[code]}`.
- Giữ nguyên mục "Người và vùng đo" như cũ.
- Bỏ hai mục cũ "Dấu hiệu" và "Quan hệ".

- [ ] **Step 6: `detail_dialog.py`**
  - Nơi tạo `self.issues_label`: tạo thêm `self.technical_toggle = QToolButton()`, `setText("Chi tiết kỹ thuật ▸")`, `setCheckable(True)`, `setChecked(False)`. Tạo `self.technical_label = QLabel()` với `setWordWrap(True)`, `setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)` và `setVisible(False)`. Thêm cả hai widget vào ngay dưới `issues_label`, cùng layout.
  - Nối tín hiệu: `toggled` của `technical_toggle` gọi `technical_label.setVisible(checked)` và đổi chữ nút thành `"Chi tiết kỹ thuật ▾"` khi mở, `"Chi tiết kỹ thuật ▸"` khi đóng.
  - Ở đoạn hiển thị (khoảng dòng 456): thay 3 dòng `detail = record_explanation(...)`/`if detail:`/`setText` bằng:
    - `plain, technical = record_explanation_parts(rec, self._lookup)`
    - `self.issues_label.setText(plain)`
    - `self.technical_label.setText(technical)`
    - `self.technical_toggle.setVisible(bool(technical))`
- [ ] **Step 7: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui`.
- [ ] **Step 8: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_plain_details.py
git commit -m "ui: plain-language photo details and generated label glossary"
```

---

### Task 1.4: Bộ đếm lúc quét (U1) và tốc độ lọc (U4)

**Files:**
- Modify: `src/otis_culling/desktop/live_lanes.py` (`LiveLanePanel.__init__`, `start`, `push`, `load_results`, `_refresh`; thêm `set_speed`, `lane_counts`)
- Modify: `src/otis_culling/app.py` (`start_analysis`: lời gọi `self.live_lanes.start(...)`; `_render_live_updates`: gọi `set_speed`)
- Test: `tests/unit/test_live_lane_counts.py`
- Test cũ được phép sửa: `tests/ui/test_otis_progress.py`, `tests/ui/test_live_lanes_full_interaction.py`, `tests/ui/test_live_lane_interaction.py` (chỉ chỗ kiểm số đếm làn hoặc giới hạn 512 ảnh)

**Interfaces:**
- Produces:
  - `LiveLanePanel.start(run_id: str, generation: int, *, keep_counts: bool = False)`
  - `LiveLanePanel.lane_counts() -> dict[str, int]` với khóa `ANY`, `BLUR`, `EYES_CLOSED`, `DUPLICATE`. Riêng `DUPLICATE` là **số nhóm**.
  - `LiveLanePanel.set_speed(rate: float | None, eta_seconds: float | None)`
  - `LiveLanePanel.speed_label: QLabel`

- [ ] **Step 1: Viết test**

```python
from otis_culling.desktop.live_lanes import LiveLanePanel
from v3_records import photo


def test_counts_cover_all_records_and_survive_resume(qtbot, tmp_path):
    panel = LiveLanePanel(max_recent_records=16)
    qtbot.addWidget(panel)
    panel.start("r", 1)
    for i in range(40):
        record = photo(tmp_path, f"{i}.jpg", issues=["MOTION_BLUR"] if i < 30 else ["EYES_CLOSED"])
        record.decision.group_id = "S-a" if i < 4 else None
        assert panel.push(record, run_id="r", generation=1)
    assert panel.lane_counts() == {"ANY": 40, "BLUR": 30, "EYES_CLOSED": 10, "DUPLICATE": 1}
    panel.start("r2", 2, keep_counts=True)
    assert panel.lane_counts()["ANY"] == 40
    panel.start("r3", 3)
    assert panel.lane_counts()["ANY"] == 0


def test_speed_text(qtbot):
    panel = LiveLanePanel()
    qtbot.addWidget(panel)
    panel.set_speed(2.44, 370)
    assert panel.speed_label.text() == "2,4 ảnh/giây · còn khoảng 6 phút"
    panel.set_speed(3.0, 42)
    assert panel.speed_label.text() == "3,0 ảnh/giây · còn khoảng 42 giây"
    panel.set_speed(None, None)
    assert panel.speed_label.text() == ""
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `live_lanes.py`**
  1. Trong `__init__`, thêm `self._lane_members: dict[str, frozenset[str]] = {}` và `self._group_of: dict[str, str] = {}`. Sau vòng tạo `stage_values`, tạo `self.speed_label = QLabel("")`, `setObjectName("otisProgressNote")`, rồi `left.addWidget(self.speed_label)`.
  2. Thêm hàm tĩnh `_lanes_for(record) -> frozenset[str]`. Trả về tập gồm:
     - `"ANY"` (luôn có);
     - `"BLUR"` nếu `record.decision.issues` giao với `{"BLUR", "BLUR_SUSPECTED_GLOBAL", "MOTION_BLUR"}`;
     - `"EYES_CLOSED"` nếu có mã `EYES_CLOSED`.
  3. Thêm `_remember(record)`: gán `self._lane_members[asset_id] = self._lanes_for(record)`. Nếu `record.decision.group_id` khác `None` thì `self._group_of[asset_id] = group_id`, ngược lại `self._group_of.pop(asset_id, None)`.
  4. `start(...)`: thêm tham số chỉ-từ-khóa `keep_counts=False`. Khi `keep_counts` là `False`, xóa `_lane_members` và `_group_of`. Phần còn lại giữ nguyên.
  5. `push(...)`: gọi `self._remember(record)` ngay trước vòng `while` cắt `_records`.
  6. `load_results(...)`: gọi `self._remember(item)` cho **mọi** `item` trong `records`, trước khi dựng `recent`.
  7. Thêm `lane_counts()`:

```python
    def lane_counts(self) -> dict[str, int]:
        counts = {key: 0 for key in self._LANES}
        for lanes in self._lane_members.values():
            for key in lanes:
                counts[key] += 1
        counts["DUPLICATE"] = len(set(self._group_of.values()))
        return counts
```

  8. `_refresh()`: trong vòng đặt chữ nút làn, lấy số từ `counts = self.lane_counts()`. Làn `DUPLICATE` hiện `f"{counts['DUPLICATE']} nhóm"`, làn khác hiện `str(counts[code])`. Danh sách ảnh hiển thị vẫn lấy từ `_records` như cũ. Riêng điều kiện vào làn `DUPLICATE` của danh sách đổi thành `rec.decision.group_id is not None`.
  9. Thêm `set_speed`:

```python
    def set_speed(self, rate, eta_seconds):
        if rate is None or eta_seconds is None:
            self.speed_label.setText("")
            return
        rest = (f"còn khoảng {round(eta_seconds)} giây" if eta_seconds < 60
                else f"còn khoảng {round(eta_seconds / 60)} phút")
        self.speed_label.setText(f"{rate:.1f}".replace(".", ",") + " ảnh/giây · " + rest)
```

- [ ] **Step 4: Sửa `app.py`**
  - `start_analysis`: đổi `self.live_lanes.start(self._live_run_id,self._live_generation)` thành `self.live_lanes.start(self._live_run_id, self._live_generation, keep_counts=resume_cached)`.
  - `_render_live_updates`: trong khối `if self._analysis_worker is None or not self._analysis_worker.is_paused:`, sau khi tính `rate, eta`, thêm `self.live_lanes.set_speed(rate, eta)`.
- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui/test_otis_progress.py tests/ui/test_live_lanes_full_interaction.py tests/ui/test_live_lane_interaction.py tests/ui/test_main_live_lanes_wiring.py`.
- [ ] **Step 6: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_live_lane_counts.py
git commit -m "ui: whole-run live counters kept on resume, visible filtering speed"
```

---

### Task 1.5: Duyệt xong tự sang ảnh sau (U7)

**Files:**
- Modify: `src/otis_culling/desktop/large_review.py` (`LargeReview._decide`)
- Modify: `src/otis_culling/desktop/detail_dialog.py` (`_choose`)
- Test: `tests/unit/test_review_advance.py`

**Interfaces:** dùng `LargeReview.review.model` (`visible_index(asset_id)`, `rowCount()`, `index(row, 0)`, `get(index)`) và `MainWindow.set_manual_choice(asset_id, keep)`, đều đã có sẵn.

- [ ] **Step 1: Viết test** (dùng model và cửa sổ giả, không dựng `MainWindow`)

```python
from types import SimpleNamespace

from otis_culling.desktop import large_review


class FakeModel:
    def __init__(self, ids):
        self.ids = list(ids)
        self.hidden = set()

    def _visible(self):
        return [i for i in self.ids if i not in self.hidden]

    def visible_index(self, asset_id):
        rows = self._visible()
        return SimpleNamespace(isValid=lambda: asset_id in rows, row=lambda: rows.index(asset_id))

    def rowCount(self):
        return len(self._visible())

    def index(self, row, _col):
        return row

    def get(self, index):
        key = self._visible()[index] if isinstance(index, int) else None
        return None if key is None else SimpleNamespace(asset=SimpleNamespace(asset_id=key),
                                                        decision=SimpleNamespace(override=None),
                                                        status="OK")


def test_decide_moves_to_next_even_when_current_leaves_filter(monkeypatch):
    model = FakeModel(["a", "b", "c"])
    window = SimpleNamespace(model=model)
    window.set_manual_choice = lambda key, keep: model.hidden.add(key)
    page = SimpleNamespace(review=window, active_asset_id="a", refresh=lambda: None)
    monkeypatch.setattr(large_review, "displayed_outcome", lambda record: None)
    large_review.LargeReview._decide(page, True)
    assert page.active_asset_id == "b"
```

- [ ] **Step 2: Chạy, phải FAIL** (`active_asset_id` vẫn là `"a"`)
- [ ] **Step 3: Sửa `LargeReview._decide`**

```python
    def _decide(self, keep):
        model = self.review.model
        index = model.visible_index(self.active_asset_id)
        record = model.get(model.index(index.row(), 0)) if index.isValid() else None
        next_id = None
        if index.isValid() and model.rowCount() > 1:
            following = model.get(model.index((index.row() + 1) % model.rowCount(), 0))
            next_id = following.asset.asset_id if following is not None else None
        if record is not None and (displayed_outcome(record) is not keep or record.decision.override is not keep):
            self.review.set_manual_choice(record.asset.asset_id, keep)
        if next_id is not None and model.visible_index(next_id).isValid():
            self.active_asset_id = next_id
            self.refresh()
```

- [ ] **Step 4: Sửa `detail_dialog._choose`:** thêm vào cuối hàm:

```python
        if self.index + 1 < len(self.records):
            self.next_photo()
```

- [ ] **Step 5: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/ui/test_otis_large_review.py tests/ui/test_acceptance_review_controls.py tests/ui/test_detail_live_decision.py`. Test cũ đỏ vì chờ ảnh **không** đổi sau khi bấm Giữ/Bỏ: được sửa kỳ vọng sang "đã sang ảnh tiếp theo". Ghi tên các test đã sửa vào câu commit.
- [ ] **Step 6: Commit**

```powershell
git add -u src tests/ui
git add tests/unit/test_review_advance.py
git commit -m "ui: advance to the next photo after keep/reject in review"
```

---

### Task 1.6: S3 (hướng nhìn chỉ xét nhóm từ 3 người) và S4 (bỏ "Thấy người, chưa thấy mặt")

**Files:**
- Modify: `src/otis_culling/models/scene_subjects.py` (`_subject_warnings`)
- Test: `tests/unit/test_s3_s4.py`
- Test cũ được phép sửa (chỉ các kỳ vọng nói `FACE_NOT_VISIBLE` có mặt, hoặc `AWAY_FROM_CAMERA` ở ảnh dưới 3 chủ thể): `tests/unit/test_v3_scene_subjects.py`, `tests/integration/test_v3_review_disposition.py`, `tests/integration/test_named_policy_outcomes.py`, `tests/ui/test_detail_compare033.py`

- [ ] **Step 1: Viết test**

```python
from otis_culling.models.scene_subjects import analyze_scene_subjects
from v3_records import face, photo, settings


def _scene(tmp_path, faces, bodies=()):
    record = photo(tmp_path, "a.jpg")
    record.face_evidence["face_observations"] = faces
    record.quality_evidence["variant_observation"] = {"version": 1, "status": "MEASURED", "people": list(bodies)}
    analyze_scene_subjects([record], settings("automatic", subject_scope="all"))
    return record


def test_away_only_for_three_or_more_subjects(tmp_path):
    one = _scene(tmp_path, [face(head_direction="SIDE")])
    assert "AWAY_FROM_CAMERA" not in one.decision.issues
    three = [face(face_id=f"face-{i}", face_region=[.1 + .25 * i, .2, .1, .14],
                  head_direction="SIDE" if i == 0 else "FRONT") for i in range(3)]
    group = _scene(tmp_path, three)
    assert "AWAY_FROM_CAMERA" in group.decision.issues


def test_body_without_face_no_longer_flags(tmp_path):
    body = {"region": [.6, .3, .2, .6], "face_index": None, "pose": {}, "hands": {}}
    record = _scene(tmp_path, [face()], [body])
    assert "FACE_NOT_VISIBLE" not in record.decision.issues
    assert record.quality_evidence["unlocated_faces"]
```

- [ ] **Step 2: Chạy, phải FAIL**
- [ ] **Step 3: Sửa `_subject_warnings`**
  - Ngay sau dòng `selected = {id(face) for face in selected_subjects(faces, scope, ids)}`, thêm `group_size = len(selected)`.
  - Đổi điều kiện `if (snapshot or intent == "GROUP") and (f.get("head_direction") in ("DOWN", "SIDE")` thành `if group_size >= 3 and (f.get("head_direction") in ("DOWN", "SIDE")`. Phần còn lại của điều kiện giữ nguyên.
  - Trong vòng `for i, body in enumerate(bodies):`, xóa 2 dòng `if role != "BACKGROUND":` / `issues.add("FACE_NOT_VISIBLE")`. Giữ nguyên `missing.append(...)` và `record.quality_evidence["unlocated_faces"] = missing`.
- [ ] **Step 4: Chạy test mới, phải PASS.** Sau đó chạy `PY -m pytest -q -p no:cacheprovider tests/unit tests/integration`.
- [ ] **Step 5: Commit**

```powershell
git add -u src tests
git add tests/unit/test_s3_s4.py
git commit -m "subjects: gaze warning only for groups of 3+, drop unreliable body-without-face tag"
```

---

### Cuối Đợt 1

- [ ] Chạy toàn bộ test (README mục 2). Số test đỏ không được tăng.
- [ ] Mở app từ source (`run_source.cmd`), chạy thư mục 1, xem tab Đạt không có nhãn trên thẻ; tab Lỗi mỗi thẻ đúng 1 nhãn. Chụp 2 ảnh màn hình lưu vào `eval/dot1-dat.png` và `eval/dot1-loi.png`.
