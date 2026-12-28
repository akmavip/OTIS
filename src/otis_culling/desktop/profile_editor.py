"""Explicit profile editing, preview, and application to a saved run."""
from collections import Counter
from copy import deepcopy
from dataclasses import replace
import sqlite3

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout, QGridLayout,
    QHBoxLayout, QInputDialog, QLabel, QMessageBox, QPlainTextEdit, QPushButton,
    QScrollArea, QSlider, QSpinBox, QTabWidget, QVBoxLayout, QWidget,
)

from .theme import dialog_layout
from ..otis_profiles import (
    ACTIONS, FACTORY, MODE_LABELS, MODES, PARAMS, RULES, ProfileStore,
    compact_cap, factory_snapshot, less_review_v7, mode_key, policy_schema, rule_actions, snapshot_settings,
    factory_delivery_only, delivery_options, can_add_delivery, same_profile_selection, saved_profile_title,
)
from ..storage.transactions import atomic_write
from ..domain.settings import (DELIVERY_DEFAULTS, KEEP_BUDGET_DEFAULTS, KEEP_BUDGET_DEFAULTS_V2, KEEP_BUDGET_DEFAULTS_V3,
                               KEEP_BUDGET_DEFAULTS_V4, KEEP_BUDGET_DEFAULTS_V5, KEEP_BUDGET_DEFAULTS_V6,
                               KEEP_BUDGET_DEFAULTS_V7, KEEP_BUDGET_DEFAULTS_V8, KEEP_BUDGET_DEFAULTS_V9,
                               SHOOT_DEFAULTS,
                               validate_decision_policy)

DELIVERY_FIELDS = {
    "solo_cap": ("Tối đa ảnh đơn / cụm", 2, 10, " ảnh"),
    "duo_cap": ("Tối đa ảnh đôi / cụm", 1, 10, " ảnh"),
    "group_scene_cap": ("Tối đa ảnh nhóm hoặc cảnh / cụm", 1, 10, " ảnh"),
    "context_gap_s": ("Khoảng gián đoạn cụm", 5, 90, " giây"),
    "context_max_span_s": ("Thời lượng tối đa cụm", 30, 600, " giây"),
    "target_min_percent": ("Mục tiêu đầu ra tối thiểu", 1, 100, "%"),
    "target_max_percent": ("Mục tiêu đầu ra tối đa", 1, 100, "%"),
}


SHOOT_FIELDS = {
    "solo_cap": ("Tối đa ảnh đơn / cụm", 1, 10, " ảnh"),
    "duo_cap": ("Tối đa ảnh đôi / cụm", 1, 10, " ảnh"),
    "group_cap": ("Tối đa ảnh nhóm / cụm", 1, 10, " ảnh"),
    "static_cap": ("Tối đa ảnh tĩnh / cụm", 1, 10, " ảnh"),
    "context_gap_s": ("Khoảng gián đoạn cụm", 5, 90, " giây"),
    "context_max_span_s": ("Thời lượng tối đa cụm", 30, 600, " giây"),
}


# v11.8 keep budget (plan 2026-12-08-otis-v11-8-keep-budget, PD-09). v11.11 PD-05: v2 options keep
# only the ceiling and the lower mark; the per-series rows show only for v1 snapshots.
KEEP_BUDGET_FIELDS = {
    "per_series_cap": ("Số ảnh giữ mỗi loạt", 1, 10, " ảnh"),
    "target_max_percent": ("Trần đầu ra", 5, 100, "%"),
    "target_min_percent": ("Mốc dưới (cảnh báo)", 1, 100, "%"),
    "series_gap_s": ("Ngắt loạt khi cách", 10, 180, " giây"),
    "series_max_span_s": ("Loạt dài tối đa", 30, 900, " giây"),
    # v11.14 PD-01: posed-session cap (budget v4 only).
    "session_cap": ("Tối đa Đạt mỗi phiên tạo dáng", 1, 20, " ảnh"),
    # v11.15 PD-09: series cap (budget v5 only).
    "series_cap": ("Số ảnh Đạt tối đa mỗi loạt", 1, 5, " ảnh"),
    # v11.16 PD-10: pose cap (budget v6 only).
    "pose_cap": ("Số ảnh giữ mỗi tư thế", 1, 3, " ảnh"),
}
BUDGET_FIELD_DEFAULTS = {**KEEP_BUDGET_DEFAULTS, **KEEP_BUDGET_DEFAULTS_V4, **KEEP_BUDGET_DEFAULTS_V5,
                         **KEEP_BUDGET_DEFAULTS_V6}
# v11.16 PD-10: the two non-numeric v6 options.
MOMENT_SCOPE_LABEL = "Phạm vi cùng khoảnh khắc"
MOMENT_SCOPE_CHOICES = (("Cả loạt ảnh", "series"), ("Trong cùng tư thế", "pose"))
ORIENTATION_LABEL = "Giữ cả ảnh ngang và dọc"
# v11.17 PD-06: decor photos (no people) split by layout (budget v7).
DECOR_LABEL = "Tách ảnh không có người theo bố cục"
BUDGET_TOOLTIP_V6 = ("OTIS nhóm các ảnh cùng người, cùng cảnh thành từng loạt. "
                     "Mỗi tư thế giữ tối đa số ảnh bạn đặt. Ảnh dư vào Dự phòng. "
                     "Ảnh bạn đã chọn giữ không bị loại. Các mốc tỷ lệ chỉ dùng để cảnh báo.")
BUDGET_TOOLTIP_V7 = BUDGET_TOOLTIP_V6 + " Bạn có thể tách ảnh không có người theo bố cục."
# v11.19 T1 (budget v8): hard fit of the Đạt count replaces the two warning marks.
FIT_LABEL = "Số ảnh Đạt"
FIT_CHOICES = (("Theo nội dung (không thêm/bớt)", "content"), ("Giữ theo khoảng tỷ lệ", "range"),
               ("Theo tỷ lệ tổng số ảnh", "percent"),
               ("Theo số ảnh cụ thể", "count"))
FIT_PERCENT_LABEL = "Mục tiêu Đạt (% tổng ảnh)"
FIT_COUNT_LABEL = "Mục tiêu Đạt (số ảnh)"
FIT_ABSOLUTE_LABEL = "Cho phép cả loạt vào Dự phòng"
BUDGET_TOOLTIP_V8 = ("OTIS chọn ảnh theo tư thế và khoảnh khắc. Khi bạn đặt mục tiêu, "
                     "OTIS có thể lấy thêm ảnh từ Dự phòng hoặc chuyển bớt ảnh vào đó. "
                     "Ảnh bạn đã chọn giữ không bị loại.")
# v11.15 PD-06/PD-09: in budget v5 the ceiling only warns.
WARNING_CEILING_LABEL = "Trần đầu ra (cảnh báo)"
BUDGET_TOOLTIP_V5 = ("OTIS giữ một ảnh cho mỗi khoảnh khắc và giới hạn số ảnh theo độ dài loạt chụp. "
                     "Ảnh dư vào Dự phòng. Ảnh bạn đã chọn giữ không bị loại. "
                     "Các mốc tỷ lệ chỉ dùng để cảnh báo.")
# v11.14 PD-05: V10 has no hard time boundary; these legacy rows stay in the snapshot, hidden.
TIME_FIELDS = frozenset({"context_gap_s", "context_max_span_s"})


def _focus_wheel(cls):
    """v11.14 PD-04: the wheel changes a value only after the control was clicked; otherwise the
    event goes to the parent and the page scrolls."""
    class Guarded(cls):
        def __init__(self, *args):
            super().__init__(*args)
            self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        def wheelEvent(self, event):
            if self.hasFocus():
                super().wheelEvent(event)
            else:
                event.ignore()
    Guarded.__name__ = Guarded.__qualname__ = "Guarded" + cls.__name__
    return Guarded


GuardedSpinBox = _focus_wheel(QSpinBox)
GuardedDoubleSpinBox = _focus_wheel(QDoubleSpinBox)
GuardedComboBox = _focus_wheel(QComboBox)
GuardedSlider = _focus_wheel(QSlider)


def keep_budget_lines(options):
    if not options:
        return []
    warn = options.get("version") in (5, 6, 7)
    fit = "fit_mode" in options   # v11.19 PD-F2: the old marks are hidden in v8
    lines = ["Ngân sách giữ ảnh: " + ("Bật" if options["enabled"] else "Tắt")] + [
        f"{WARNING_CEILING_LABEL if warn and key == 'target_max_percent' else label}: {options[key]}{unit}"
        for key, (label, _, __, unit) in KEEP_BUDGET_FIELDS.items() if key in options
        and not (fit and key in ("target_max_percent", "target_min_percent"))]
    if "moment_scope" in options:
        lines.append(f"{MOMENT_SCOPE_LABEL}: " + dict((v, k) for k, v in MOMENT_SCOPE_CHOICES).get(
            options["moment_scope"], options["moment_scope"]))
    if "keep_orientations" in options:
        lines.append(f"{ORIENTATION_LABEL}: " + ("Bật" if options["keep_orientations"] else "Tắt"))
    if "decor_layout" in options:
        lines.append(f"{DECOR_LABEL}: " + ("Bật" if options["decor_layout"] else "Tắt"))
    if fit:
        lines.append(f"{FIT_LABEL}: " + {v: k for k, v in FIT_CHOICES}.get(options["fit_mode"], options["fit_mode"]))
        if options["fit_mode"] == "range":
            lines.append(f"Tỷ lệ Đạt: {options['target_min_percent']}–{options['target_max_percent']}%")
        if options["fit_mode"] == "percent":
            lines.append(f"{FIT_PERCENT_LABEL}: {options['fit_percent']}%")
        if options["fit_mode"] == "count":
            lines.append(f"{FIT_COUNT_LABEL}: {options['fit_count']} ảnh")
        if options["fit_mode"] in ("percent", "count"):
            lines.append(f"{FIT_ABSOLUTE_LABEL}: " + ("Bật" if options["fit_absolute"] else "Tắt"))
    return lines


def delivery_lines(options, shoot=None, *, budget=None, v10=False):
    if shoot is not None:
        # v11.14 PD-06: same name as the editor row; the keep budget lines carry the real target.
        return ["Thu gọn theo cụm nội dung: " + ("Bật" if shoot["enabled"] else "Tắt")] + [
            f"{label}: {shoot[key]}{unit}" for key,(label,_,__,unit) in SHOOT_FIELDS.items()
            if not (v10 and key in TIME_FIELDS and not shoot.get("limit_context_time"))] + (
            [] if budget else ["Mục tiêu cứng 25–30% khi bật Ngân sách giữ ảnh (thừa vào Dự phòng, thiếu lấy thêm)."])
    if options is None:
        return []
    return ["Thu gọn theo cụm nội dung: " + ("Bật" if options["enabled"] else "Tắt")] + [
        f"{label}: {options[key]}{unit}" for key,(label,_,__,unit) in DELIVERY_FIELDS.items()]


# label, limits, step, unit, interpretation
NUMERIC = {
    "minimum_eye_openness": ("Độ mở mắt tối thiểu", .04, .35, .01, "", "Tăng giá trị này để yêu cầu mắt mở rõ hơn."),
    "eye_sensitivity": ("Độ nhạy nhắm mắt", 0, 100, 1, "/100", "Tăng để nhạy hơn với mắt nhắm."),
    "intentional_tilt_deg": ("Góc nghiêng cho phép", 0., 90., .5, " °", "Vượt góc này sẽ cảnh báo nếu đo được góc nghiêng tin cậy."),
    "blur_sensitivity": ("Độ nhạy mờ mặt", 0, 100, 1, "/100", "Tăng để phát hiện mờ nhẹ hơn."),
    "duplicate_sensitivity": ("Độ nhạy ảnh tương tự", 0, 100, 1, "/100", "Tăng để xét nhiều cặp hơn."),
    "dark_fraction": ("Diện tích tối · đề xuất", 0., 1., .01, "", "Tỷ lệ 0–1. Tăng để đòi hỏi nhiều điểm ảnh tối hơn."),
    "dark_pixel_level": ("Ngưỡng sáng điểm ảnh · đề xuất", 0, 255, 1, "/255", "Tăng để tính nhiều điểm ảnh vào diện tích tối hơn."),
    "cluster_min": ("Cụm chính tối thiểu · đề xuất", 2, 12, 1, " người", "Luôn cần thêm ít nhất một người ngoài cụm."),
    "cluster_gap": ("Tách khỏi cụm · đề xuất", .5, 10., .1, " bề ngang", "Tăng để đòi hỏi khoảng cách lớn hơn, tính theo bề ngang người điển hình."),
    "review_quota_percent": ("Hạn mức Duyệt", 5, 15, 1, "%", "Phần trăm số ảnh tối đa đưa vào Duyệt."),
    "edge_reject_min_area": ("Diện tích thân lọt khung", .01, 1., .01, "", "Chỉ xét loại khi có đủ bằng chứng người ngoài nhóm và cản khung."),
    "burst_gap_s": ("Khoảng cách trong một loạt", 1., 4., .5, " giây", "Hai tấm cách nhau không quá số giây này được coi là chụp liền."),
}
TOGGLES = {"dark_warning_enabled": "Đo vùng tối",
           "tilt_enabled": "Phát hiện ảnh nghiêng",
           "keep_wide_and_close": "Giữ cả ảnh toàn cảnh và ảnh cận",
           "allow_group_turned_away": "Cho phép quay ngang/quay lưng trong ảnh nhóm",
           "allow_posed_closed_eyes": "Cho phép nhắm mắt tạo dáng"}
EDITOR_HIDDEN_RULES = {"TILT_WARNING", "FACE_NOT_VISIBLE"}
CHOICES = {
    "moment_style": ("Chọn đại diện mỗi khoảnh khắc", {"off": "Tắt", "strict": "Giữ nhiều biến thể",
                      "balanced": "Cân bằng", "compact": "Rút gọn hơn"}),
    "scene_intent": ("Ý đồ cảnh", {"natural": "Tự nhiên / phóng sự", "posed": "Tạo dáng", "group_camera": "Ảnh nhóm nhìn máy"}),
    "subject_scope": ("Vai trò được xét", {"primary": "Chủ thể chính", "all": "Mọi chủ thể"}),
    "representative": ("Đại diện bộ trùng xác nhận", {"quality": "Chất lượng cao nhất", "first": "Tấm đầu tiên"}),
}
CONDITIONS = {
    "EYES_CLOSED": "Các dấu hiệu đều cho thấy cả hai mắt nhắm", "BLUR": "Độ nét cục bộ vùng mặt hợp lệ",
    "POSSIBLE_OUTSIDER": "Số người và khoảng tách cụm", "DARK_IMAGE": "Diện tích và mức sáng điểm ảnh",
    "TILT_WARNING": "Góc đo tin cậy vượt giới hạn", "SIMILAR_REVIEW": "Độ nhạy ảnh tương tự",
    "AWAY_FROM_CAMERA": "Ý đồ cảnh và vai trò người",
    "SAME_MOMENT": "Đã có tấm đại diện cho cùng biểu cảm và hành động",
}
LABELS = {"keep":"Đạt", "review":"Cần duyệt", "reject":"Bỏ", "technical":"Chưa đo được", "source":"Vấn đề nguồn"}


def combo(choices, cls=QComboBox):
    widget = cls()
    for value, label in choices.items():
        widget.addItem(label, value)
    return widget


def choose(widget, value):
    widget.setCurrentIndex(widget.findData(value))


def button(text, slot):
    widget = QPushButton(text)
    widget.setAutoDefault(False)
    widget.clicked.connect(slot)
    return widget


def describe_diff(old, new):
    lines = []
    if (old.get("delivery_options") != new.get("delivery_options")
            or old.get("shoot_options") != new.get("shoot_options")):
        lines.extend(delivery_lines(new.get("delivery_options"),new.get("shoot_options"),
                                    budget=new.get("keep_budget"),v10=new.get("delivery_selector_version")==4)
                     or ["Không dùng thu gọn theo cụm nội dung."])
    if old.get("keep_budget") != new.get("keep_budget"):
        lines.extend(keep_budget_lines(new.get("keep_budget")))
    if old.get("v9_recipe_version", 0) != new.get("v9_recipe_version", 0):
        lines.append("Thu gọn cùng lượt chụp: " +
                     ("Bật" if new.get("v9_recipe_version") else "Tắt"))
    if compact_cap(old) != compact_cap(new):
        lines.append(f"Số ảnh tối đa mỗi lượt: {compact_cap(old)} → {compact_cap(new)}")
    for key, val in new["params"].items():
        before = old["params"].get(key)
        if before is None and key == "moment_style":
            before = "off"
        if before == val:
            continue
        if key in CHOICES:
            name, choices = CHOICES[key]
            before, val = choices[before], choices[val]
        elif key in NUMERIC:
            name, _, _, _, unit, _ = NUMERIC[key]
            before, val = f"{before}{unit}", f"{val}{unit}"
        else:
            name = TOGGLES.get(key)
            if name is None:
                continue
            before, val = ("Bật" if before else "Tắt"), ("Bật" if val else "Tắt")
        lines.append(f"{name} · {before} → {val}")
    for key, row in new["rules"].items():
        for field, val in row.items():
            if key not in old["rules"]:
                if field == "action":
                    lines.append(f"{RULES[key]} · Quy tắc mới · {ACTIONS[val]}")
                continue
            before = old["rules"][key][field]
            if before != val:
                labels = {**ACTIONS, True: "Bật", False: "Tắt"}
                title = {"enabled":"Trạng thái", "action":"Đủ", "fallback":"Thiếu"}[field]
                lines.append(f"{RULES[key]} ({title}) · {labels[before]} → {labels[val]}")
    return lines


class ProfileController:
    def __init__(self, window, layout):
        self.window = window
        self.store = ProfileStore(window.session_catalog.connection, window.settings, migrate_v7_default=False,
                                  ui_less_review_default=True, enable_shoot_v2=True, enable_shoot_v3=True, enable_shoot_v4=True)
        self.identifier, self.mode = self.store.default()
        # Standard was not selectable in V7. Retain it only for a saved selection.
        self.modes = {**MODES, "standard": "Tiêu chuẩn"} if self.mode == "standard" else MODES
        if self.mode not in self.modes:
            self.mode = "less_review"   # v11.19 T2: a saved "Tự động" selection opens as Ít duyệt
        self.profile_box = QComboBox()
        self.profile_box.setAccessibleName("Gu lọc cho lần phân tích")
        self.mode_box = combo(self.modes)
        self.mode_box.setAccessibleName("Chế độ quyết định tự động")
        choose(self.mode_box, self.mode)
        self.refresh()
        self.profile_box.currentIndexChanged.connect(self.select)
        self.mode_box.currentIndexChanged.connect(self.select)
        self.selectors = QWidget()
        selector_layout = QHBoxLayout(self.selectors)
        selector_layout.addWidget(self.profile_box)
        selector_layout.addWidget(self.mode_box)
        self.status = QLabel()
        layout.addWidget(self.status)
        self.pending_status = QLabel()
        layout.addWidget(self.pending_status)
        # The active/pending labels already show the Gu and mode.
        self.history = button("Chi tiết", self.show_snapshot)
        self.history.setAccessibleName("Xem cấu hình của kết quả đang hiện")
        self.archived = None
        self._has_active_policy = False
        self._running_policy = None
        self._run_pending = False
        self.history.hide()
        layout.addWidget(self.history)
        self.update_status()

    @staticmethod
    def _policy_label(policy):
        if not policy:
            return "Phiên cũ · Không xác định Gu"
        mode = mode_key(policy)
        return f"{policy.get('name', 'Không xác định Gu')} · {MODE_LABELS.get(mode, mode or 'Không xác định')}"

    def update_status(self):
        selected = self.snapshot()
        if self._has_active_policy:
            active = self.archived
            prefix = "Đang hiện"
        elif self._running_policy is not None:
            active = self._running_policy
            prefix = "Đang phân tích" if self._run_pending else "Kết quả tạm"
        else:
            self.status.setText("Gu chuẩn bị · " + self._policy_label(selected))
            self.pending_status.hide()
            return
        self.status.setText(prefix + " · " + self._policy_label(active))
        different = not same_profile_selection(selected, active)
        pending = "Chờ lọc lại · " + self._policy_label(selected)
        if different and self._policy_label(selected) == self._policy_label(active):
            pending += " · Thông số khác"
        self.pending_status.setText(pending)
        self.pending_status.setVisible(different)

    def clear_active_policy(self):
        self.archived = None
        self._has_active_policy = False
        self._running_policy = None
        self._run_pending = False
        self.history.hide()
        self.update_status()

    def set_running_policy(self, settings):
        self.archived = None
        self._has_active_policy = False
        self.history.hide()
        self._running_policy = deepcopy(getattr(settings, "decision_policy", None))
        self._run_pending = True
        self.update_status()

    def finish_running_policy(self):
        self._run_pending = False
        self.update_status()

    def set_active_policy(self, settings):
        self.show_history(settings)

    def configure_run(self, settings, *, refilter=False):
        return snapshot_settings(settings, self.snapshot(), refilter=refilter)

    def selection_snapshot(self, identifier, mode):
        if mode == "standard":
            automatic = self.store.snapshot(identifier, "automatic")
            if not policy_schema(automatic):
                return automatic
        return self.store.snapshot(identifier, mode)

    def refresh(self):
        self.profile_box.blockSignals(True)
        self.profile_box.clear()
        for key, name in self.store.choices():
            self.profile_box.addItem(name, key)
        choose(self.profile_box, self.identifier)
        self.profile_box.blockSignals(False)
        self.mode_box.blockSignals(True)
        choose(self.mode_box, self.mode)
        self.mode_box.blockSignals(False)
        if hasattr(self, "status"):
            self.update_status()

    def snapshot(self):
        return self.store.snapshot(self.identifier, self.mode)

    def select(self):
        old = self.snapshot()
        new = self.selection_snapshot(self.profile_box.currentData(), self.mode_box.currentData())
        self.identifier, self.mode = new["id"], mode_key(new)
        if self.mode != self.mode_box.currentData():
            self.mode_box.blockSignals(True)
            choose(self.mode_box, self.mode)
            self.mode_box.blockSignals(False)
        self.update_status()
        summary = describe_diff(old, new)
        self.window.status_label.setText(f"{new['name']} · {self.modes[self.mode]} · " +
                                        (" | ".join(summary[:3]) or "Cùng thông số"))
        self.profile_box.setToolTip("\n".join(summary) or new["name"])

    def show_history(self, settings):
        saved = getattr(settings, "decision_policy", None)
        self.archived = deepcopy(saved)
        self._has_active_policy = True
        self._running_policy = None
        self._run_pending = False
        if saved:
            detail = saved_profile_title(saved)
            if "moment_style" not in saved.get("params", {}):
                detail += " · Chưa lọc theo khoảnh khắc"
            template = factory_snapshot(saved["mode"], policy_version=policy_schema(saved),
                                        variant_policy_version=saved.get("variant_policy_version", 0),
                                        less_review_policy_version=saved.get("less_review_policy_version", 0),
                                        include_delivery="delivery_context_version" in saved)
            self.history.setToolTip(detail + "\n" + ("\n".join(describe_diff(template, saved)) or "Thông số gốc OTIS"))
        else:
            self.history.setToolTip("Phiên cũ · Chưa lọc theo khoảnh khắc")
        self.history.show()
        self.update_status()

    def show_snapshot(self):
        if not self.archived:
            QMessageBox.information(self.window, "Cấu hình của phiên", "Phiên này được tạo trước khi OTIS lưu gu có tên.")
            return
        saved = self.archived
        lines = [] if saved.get("delivery_selector_version") in (2, 3, 4) else [
            "Thu gọn cùng lượt chụp: " + ("Bật" if saved.get("v9_recipe_version") else "Tắt"),
            f"Số ảnh tối đa mỗi lượt: {compact_cap(saved)}"]
        lines.extend(delivery_lines(saved.get("delivery_options"),saved.get("shoot_options"),
                                    budget=saved.get("keep_budget"),v10=saved.get("delivery_selector_version")==4))
        lines.extend(keep_budget_lines(saved.get("keep_budget")))
        for key, value in saved["params"].items():
            if key in NUMERIC:
                label, _, _, _, unit, _ = NUMERIC[key]
                lines.append(f"{label} · {value}{unit}")
            elif key in CHOICES:
                label, options = CHOICES[key]
                lines.append(f"{label} · {options.get(value, value)}")
            elif key in TOGGLES:
                lines.append(f"{TOGGLES[key]} · " + ("Bật" if value else "Tắt"))
        for key, rule in saved["rules"].items():
            state = "Bật" if rule["enabled"] else "Tắt"
            lines.append(f"{RULES.get(key,key)} · {state} · Đủ: {ACTIONS[rule['action']]} · Thiếu: {ACTIONS[rule['fallback']]}")
        dialog = QDialog(self.window)
        dialog.setWindowTitle("Cấu hình của phiên")
        layout, footer = dialog_layout(dialog, 650, 530, filter_controls=True)
        dialog.setWindowTitle(saved_profile_title(saved))
        text = QPlainTextEdit(saved_profile_title(saved) + "\n\n" + "\n".join(lines))
        text.setAccessibleName("Thông số và quy tắc đã lưu")
        text.setReadOnly(True)
        layout.addWidget(text)
        footer.addStretch()
        footer.addWidget(button("Đóng", dialog.accept))
        text.setFocus()
        dialog.exec()

    def edit(self, tab=0):
        dialog = ProfileEditor(self, tab)
        dialog.exec()
        dialog.deleteLater()


class ProfileEditor(QDialog):
    def __init__(self, controller, tab):
        super().__init__(controller.window)
        self.c = controller
        self.store = controller.store
        self.win = controller.window
        self.setWindowTitle("Cài đặt lọc · Gu lọc và quyết định tự động")
        outer, footer = dialog_layout(self, 900, 730, filter_controls=True)
        self.setMinimumSize(min(self.width(), 720), min(self.height(), 500))
        selectors = QHBoxLayout()
        selectors.setSpacing(8)
        outer.addLayout(selectors)
        self.styles = QComboBox()
        self.styles.setAccessibleName("Gu lọc")
        self.styles.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.styles.setMinimumContentsLength(8)
        self.styles.currentTextChanged.connect(self.styles.setToolTip)
        self.modes = combo(controller.modes)
        self.modes.setAccessibleName("Chế độ quyết định tự động")
        selectors.addWidget(QLabel("Gu lọc"))
        selectors.addWidget(self.styles, 1)
        selectors.addWidget(self.modes)
        for label, slot in (("Tạo từ mặc định", self.create), ("Nhân bản", self.duplicate),
                            ("Đổi tên", self.rename), ("Xóa", self.remove)):
            selectors.addWidget(button(label, slot))
        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, 1)
        form_body = QWidget()
        form = QFormLayout(form_body)
        form.setContentsMargins(16, 14, 16, 16)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        heading = QLabel("Ngưỡng phát hiện")
        heading.setObjectName("sectionTitle")
        form.addRow(heading)
        self.inputs = {}
        self.input_notes = {}
        self.input_help = {}
        for key, (label, low, high, step, unit, tip) in NUMERIC.items():
            w = GuardedDoubleSpinBox() if isinstance(low, float) else GuardedSpinBox()
            w.setRange(low, high)
            w.setSingleStep(step)
            w.setSuffix(unit)
            w.setToolTip(tip)
            w.setAccessibleName(label)
            w.setAlignment(Qt.AlignmentFlag.AlignCenter)
            w.setMinimumWidth(120)
            self.inputs[key] = w
            row = QHBoxLayout()
            row.setSpacing(12)
            row.addWidget(w)
            if key == "minimum_eye_openness":
                slider = GuardedSlider(Qt.Orientation.Horizontal)
                slider.setAccessibleName(label)
                slider.setMaximumWidth(112)
                slider.setRange(4, 35)
                slider.valueChanged.connect(lambda n, w=w: w.setValue(n / 100))
                w.valueChanged.connect(lambda n, s=slider: s.setValue(round(100*n)))
                row.addWidget(slider)
                self.ear_slider = slider
            self.input_help[key] = f"Gốc {PARAMS[key]}{unit} · {tip}"
            note = QLabel(self.input_help[key])
            note.setObjectName("studioHint")
            self.input_notes[key] = note
            note.setWordWrap(True)
            row.addWidget(note, 1)
            form.addRow(label, row)
        heading = QLabel("Tùy chọn và cách chọn đại diện")
        heading.setObjectName("sectionTitle")
        form.addRow(heading)
        for key, label in TOGGLES.items():
            self.inputs[key] = QCheckBox("Bật (gốc: " + ("bật" if PARAMS[key] else "tắt") + ")")
            form.addRow(label, self.inputs[key])
        for key, (label, choices) in CHOICES.items():
            self.inputs[key] = combo(choices, GuardedComboBox)
            form.addRow(label + " · gốc " + choices[PARAMS[key]], self.inputs[key])
        heading = QLabel("Giới hạn số ảnh")
        heading.setObjectName("sectionTitle")
        form.addRow(heading)
        self.v9_compact = QCheckBox("Bật")
        self.v9_compact.setToolTip("Chỉ thu gọn các lượt chụp đã xác minh. Giữ nguyên lựa chọn của bạn.")
        form.addRow("Thu gọn cùng lượt chụp", self.v9_compact)
        self.v9_cap = combo({1: "1 ảnh", 2: "2 ảnh"}, GuardedComboBox)
        self.v9_cap.setObjectName("otis-compact-shoot-cap")
        self.v9_cap.setToolTip("1 ảnh: giữ ảnh chất lượng tốt nhất. 2 ảnh: thêm ảnh khác biệt phù hợp. Lựa chọn tay được ưu tiên.")
        form.addRow("Số ảnh tối đa mỗi lượt", self.v9_cap)
        self.upgrade_button = button("Cập nhật cách chọn ảnh", self.upgrade_profile)
        self.upgrade_button.setToolTip("Giữ nguyên quy tắc của gu và thêm giới hạn riêng cho ảnh đơn, đôi, nhóm và ảnh tĩnh. Bấm Lưu gu để xác nhận.")
        form.addRow("Bộ chọn ảnh", self.upgrade_button)
        self.delivery_enabled = QCheckBox("Bật")
        self.delivery_enabled.setToolTip("Bật để chỉnh giới hạn cụm của Gu này.")
        form.addRow("Thu gọn theo cụm nội dung", self.delivery_enabled)
        self.limit_time = QCheckBox("Giới hạn theo thời gian chụp")
        self.limit_time.setToolTip("Chỉ so sánh ảnh chụp gần nhau trong cùng thư mục và có cùng nguồn giờ chụp. Ảnh thiếu giờ chụp được xét riêng.")
        form.addRow("Thời gian cụm", self.limit_time)
        self.delivery_form = form
        self.delivery_inputs = {}
        self.shoot_inputs = {}
        for fields, controls in ((DELIVERY_FIELDS,self.delivery_inputs),(SHOOT_FIELDS,self.shoot_inputs)):
            for key, (label, lo, hi, unit) in fields.items():
                spin = GuardedSpinBox()
                spin.setRange(lo, hi)
                spin.setSuffix(unit)
                controls[key] = spin
                form.addRow(label, spin)
        self.shoot_reference = QLabel("Chỉnh tỷ lệ trong Ngân sách giữ ảnh")
        form.addRow("Mục tiêu đầu ra",self.shoot_reference)
        self.keep_budget_enabled = QCheckBox("Bật")
        self.keep_budget_enabled.setToolTip("Ảnh Đạt trùng với một ảnh đã giữ vào Dự phòng; phiên tạo dáng dài (từ 20 ảnh cùng người) giữ tối đa số ảnh đã đặt; nếu vẫn vượt trần đầu ra thì cắt ở đoạn nhiều ảnh Đạt nhất. Ảnh giữ tay được bảo vệ; ảnh đi bàn giữ 1 mỗi khoảnh khắc. Vượt trần hoặc dưới mốc sẽ có cảnh báo.")
        form.addRow("Ngân sách giữ ảnh", self.keep_budget_enabled)
        self.budget_tooltip_v3 = self.keep_budget_enabled.toolTip()
        self.keep_budget_inputs = {}
        for key, (label, lo, hi, unit) in KEEP_BUDGET_FIELDS.items():
            spin = GuardedSpinBox()
            spin.setRange(lo, hi)
            spin.setSuffix(unit)
            self.keep_budget_inputs[key] = spin

        self.range_tip = "Giữ tỷ lệ ảnh Đạt trong khoảng đã chọn. OTIS luôn giữ ảnh bạn đã chọn. Ảnh chụp tại bàn được chuyển vào Dự phòng sau cùng."
        self.fit_mode = GuardedComboBox()
        for text, value in FIT_CHOICES:
            self.fit_mode.addItem(text, value)
        self.fit_mode.setToolTip("Chọn Theo nội dung để giữ kết quả lọc. Khi đặt mục tiêu, "
                                 "OTIS điều chỉnh số ảnh Đạt bằng cách chuyển ảnh sang hoặc từ Dự phòng.")
        self.fit_mode.setItemData(self.fit_mode.findData("range"), self.range_tip, Qt.ItemDataRole.ToolTipRole)
        form.addRow(FIT_LABEL, self.fit_mode)
        for key in ("target_min_percent", "target_max_percent"):
            form.addRow(KEEP_BUDGET_FIELDS[key][0], self.keep_budget_inputs[key])
        self.fit_percent = GuardedSpinBox()
        self.fit_percent.setRange(5, 100)
        self.fit_percent.setSuffix("%")
        form.addRow(FIT_PERCENT_LABEL, self.fit_percent)
        self.fit_count = GuardedSpinBox()
        self.fit_count.setRange(1, 50000)
        self.fit_count.setSuffix(" ảnh")
        form.addRow(FIT_COUNT_LABEL, self.fit_count)
        self.fit_absolute = QCheckBox("Bật")
        self.fit_absolute.setToolTip("Khi tắt, mỗi loạt còn ít nhất một ảnh Đạt nên tổng số có thể vượt mục tiêu. "
                                     "Khi bật, OTIS có thể chuyển cả ảnh cuối của một loạt vào Dự phòng.")
        form.addRow(FIT_ABSOLUTE_LABEL, self.fit_absolute)
        self.budget_rules = QLabel("Quy tắc giữ ảnh")
        self.budget_rules.setObjectName("sectionTitle")
        form.addRow(self.budget_rules)
        for key, spin in self.keep_budget_inputs.items():
            if key not in ("target_min_percent", "target_max_percent"):
                form.addRow(KEEP_BUDGET_FIELDS[key][0], spin)
        self.moment_scope = GuardedComboBox()
        for text, value in MOMENT_SCOPE_CHOICES:
            self.moment_scope.addItem(text, value)
        self.moment_scope.setToolTip("So sánh cả loạt để giảm ảnh trùng. Chỉ so sánh trong cùng tư thế "
                                     "để giữ được nhiều dáng khác nhau hơn.")
        form.addRow(MOMENT_SCOPE_LABEL, self.moment_scope)
        self.keep_orientations = QCheckBox("Bật")
        form.addRow(ORIENTATION_LABEL, self.keep_orientations)
        self.decor_layout = QCheckBox("Bật")
        self.decor_layout.setToolTip("Bật để giữ riêng các bố cục khác nhau của ảnh phong cảnh, "
                                     "trang trí hoặc chi tiết không có người.")
        form.addRow(DECOR_LABEL, self.decor_layout)
        self.tau = QLabel()
        self.tau.hide()
        self.saved_learning = self.win.session_store.load_settings().learn_preferences
        self.learn_preferences = QCheckBox("Lưu thống kê trên máy này cho lần lọc sau (mọi gu)")
        self.learn_preferences.setChecked(self.saved_learning)
        form.addRow("Học từ lựa chọn của bạn", self.learn_preferences)
        for index in range(form.rowCount()):
            item = form.itemAt(index, QFormLayout.ItemRole.LabelRole)
            if item is not None:
                item.widget().setFixedWidth(220)
                item.widget().setWordWrap(True)
        self.tabs.addTab(self.scroll(form_body), "Thiết lập gu")
        rule_body = QWidget()
        grid = QGridLayout(rule_body)
        grid.setContentsMargins(16, 14, 16, 16)
        grid.setSpacing(12)
        grid.setColumnStretch(1, 2)
        grid.setColumnStretch(2, 3)
        for i, label in enumerate(("Bật", "Điều kiện", "Ngưỡng / căn cứ", "Khi đủ", "Khi thiếu")):
            heading = QLabel(label)
            heading.setObjectName("studioWarning")
            grid.addWidget(heading, 0, i)
        self.rule_inputs = {}
        self.rule_conditions = {}
        for i, (key, label) in enumerate([(k, v) for k, v in RULES.items() if k not in EDITOR_HIDDEN_RULES], 1):
            enabled = QCheckBox()
            action = GuardedComboBox()
            fallback = combo({a:ACTIONS[a] for a in ("keep", "review")}, GuardedComboBox)
            enabled.setAccessibleName("Bật · " + label)
            action.setAccessibleName("Khi đủ · " + label)
            fallback.setAccessibleName("Khi thiếu · " + label)
            self.rule_inputs[key] = (enabled, action, fallback)
            name = QLabel(label)
            name.setWordWrap(True)
            condition = QLabel(CONDITIONS.get(key, "Dấu hiệu đo được"))
            condition.setObjectName("studioHint")
            condition.setWordWrap(True)
            self.rule_conditions[key] = condition
            for j, w in enumerate((enabled, name, condition, action, fallback)):
                grid.addWidget(w, i, j)
        self.tabs.addTab(self.scroll(rule_body), "Quyết định theo gu")
        self.tabs.setCurrentIndex(tab)
        self.changes = QPlainTextEdit()
        self.changes.setAccessibleName("Thay đổi so với gu đã lưu")
        self.changes.setReadOnly(True)
        self.changes.setFixedHeight(68)
        outer.addWidget(self.changes)
        self.impact = QLabel()
        self.impact.setObjectName("studioHint")
        self.impact.setWordWrap(True)
        outer.addWidget(self.impact)
        tools = QHBoxLayout()
        tools.setSpacing(8)
        outer.addLayout(tools)
        tools.addWidget(button("Khôi phục mặc định", self.reset))
        tools.addWidget(button("Xem ảnh ví dụ", self.examples))
        tools.addStretch()
        self.preview_button = button("Thử trên phiên đang xem", self.preview)
        self.preview_button.setEnabled(bool(self.win.analysis_finished and self.win._active_catalog_run_id))
        tools.addWidget(self.preview_button)
        footer.addWidget(button("Đóng", self.reject))
        footer.addStretch()
        footer.addWidget(button("Lưu cho lần quét sau", lambda: self.save(default=True)))
        save = button("Lưu gu", self.save)
        save.setObjectName("primary")
        footer.addWidget(save)
        self.styles.setFocus()
        self.loading = False
        self.select_profile(controller.identifier, controller.mode)
        self.styles.currentIndexChanged.connect(self.change_selection)
        self.modes.currentIndexChanged.connect(self.change_selection)
        self.v9_compact.toggled.connect(self.update_diff)
        self.v9_cap.currentIndexChanged.connect(self.update_diff)
        self.limit_time.toggled.connect(self.update_diff)
        self.delivery_enabled.toggled.connect(self.update_diff)
        for spin in (*self.delivery_inputs.values(),*self.shoot_inputs.values(),*self.keep_budget_inputs.values()):
            spin.valueChanged.connect(self.update_diff)
        self.keep_budget_enabled.toggled.connect(self._fit_rows)
        self.keep_budget_enabled.toggled.connect(self.update_diff)
        self.moment_scope.currentIndexChanged.connect(self.update_diff)
        self.keep_orientations.toggled.connect(self.update_diff)
        self.decor_layout.toggled.connect(self.update_diff)
        self.fit_mode.currentIndexChanged.connect(self._fit_rows)
        self.fit_mode.currentIndexChanged.connect(self.update_diff)
        self.fit_percent.valueChanged.connect(self.update_diff)
        self.fit_count.valueChanged.connect(self.update_diff)
        self.fit_absolute.toggled.connect(self.update_diff)
        for w in self.inputs.values():
            signal = (w.currentIndexChanged if isinstance(w,QComboBox) else
                      w.toggled if isinstance(w,QCheckBox) else w.valueChanged)
            signal.connect(self.update_diff)
        for check, act, fallback in self.rule_inputs.values():
            check.toggled.connect(self.update_diff)
            act.currentIndexChanged.connect(self.update_diff)
            fallback.currentIndexChanged.connect(self.update_diff)

    @staticmethod
    def scroll(body):
        area = QScrollArea()
        area.setObjectName("studioScroll")
        area.viewport().setObjectName("studioViewport")
        body.setObjectName("filterPage")
        area.setWidgetResizable(True)
        area.setWidget(body)
        return area

    def select_profile(self, identifier, mode):
        self.loading = True
        self.styles.clear()
        for key, name in self.store.choices():
            self.styles.addItem(name, key)
        choose(self.styles, identifier)
        choose(self.modes, mode)
        self.loading = False
        self.change_selection()

    def change_selection(self):
        if not self.loading:
            self.original = self.c.selection_snapshot(self.styles.currentData(), self.modes.currentData())
            self.saved_profile = self.original
            if mode_key(self.original) != self.modes.currentData():
                self.modes.blockSignals(True)
                choose(self.modes, mode_key(self.original))
                self.modes.blockSignals(False)
            self.fill(self.original)

    def upgrade_profile(self):
        try:
            self.original = self.store.upgrade_delivery(self.draft())
        except ValueError as exc:
            QMessageBox.warning(self, "Không thể nâng cấp Gu", str(exc))
            return
        self.fill(self.original)

    def fill(self, snapshot):
        template = factory_snapshot(snapshot["mode"], policy_version=policy_schema(snapshot),
                                    variant_policy_version=snapshot.get("variant_policy_version", 0),
                                    less_review_policy_version=snapshot.get("less_review_policy_version", 0))
        self.loading = True
        self.v9_compact.setEnabled(policy_schema(snapshot) == 1 and snapshot.get("variant_policy_version", 0) == 0)
        self.v9_compact.setChecked(snapshot.get("v9_recipe_version", 0) == 1)
        choose(self.v9_cap, compact_cap(snapshot))
        options = snapshot.get("delivery_options", DELIVERY_DEFAULTS)
        v2 = self.original.get("delivery_selector_version") in (2,3,4)
        v10 = self.original.get("delivery_selector_version") == 4
        # v11.14 PD-05: the per-shot compaction rows never apply once a shoot selector is active.
        self.delivery_form.setRowVisible(self.v9_compact, not v2)
        self.delivery_form.setRowVisible(self.v9_cap, not v2)
        shoot = snapshot.get("shoot_options",SHOOT_DEFAULTS)
        upgrade = not v10 and (can_add_delivery(self.original) or self.original.get("custom_delivery_version") == 1)
        self.delivery_form.setRowVisible(self.upgrade_button, upgrade)
        self.delivery_form.setRowVisible(self.limit_time, v10)
        self.limit_time.setChecked(shoot.get("limit_context_time", False))
        allowed = delivery_options(self.original) is not None
        self.delivery_enabled.setEnabled(allowed)
        self.delivery_enabled.setChecked(allowed and "delivery_options" in snapshot and (shoot if v2 else options)["enabled"])
        for key, spin in self.delivery_inputs.items():
            spin.setValue(options[key])
            self.delivery_form.setRowVisible(spin,not v2)
        for key, spin in self.shoot_inputs.items():
            spin.setValue(shoot[key])
            self.delivery_form.setRowVisible(spin, v2)

        budget_scope = "keep_budget" in self.original
        budget = snapshot.get("keep_budget", KEEP_BUDGET_DEFAULTS_V3)
        self._budget_keys = set(budget) if budget_scope else set()
        self.delivery_form.setRowVisible(self.shoot_reference, v2 and not budget_scope)
        self.keep_budget_enabled.setChecked(budget["enabled"])
        self.delivery_form.setRowVisible(self.keep_budget_enabled, budget_scope)
        warn = budget.get("version") in (5, 6, 7)
        fit = "fit_mode" in budget
        for key, spin in self.keep_budget_inputs.items():
            spin.setValue(budget.get(key, BUDGET_FIELD_DEFAULTS[key]))
            self.delivery_form.setRowVisible(spin, budget_scope and key in budget and not (
                fit and key in ("target_max_percent", "target_min_percent")))
        scope_index = self.moment_scope.findData(budget.get("moment_scope", KEEP_BUDGET_DEFAULTS_V6["moment_scope"]))
        self.moment_scope.setCurrentIndex(max(0, scope_index))
        self.delivery_form.setRowVisible(self.moment_scope, budget_scope and "moment_scope" in budget)
        self.keep_orientations.setChecked(budget.get("keep_orientations", KEEP_BUDGET_DEFAULTS_V6["keep_orientations"]))
        self.delivery_form.setRowVisible(self.keep_orientations, budget_scope and "keep_orientations" in budget)
        self.decor_layout.setChecked(budget.get("decor_layout", KEEP_BUDGET_DEFAULTS_V7["decor_layout"]))
        self.delivery_form.setRowVisible(self.decor_layout, budget_scope and "decor_layout" in budget)
        self._fit_scope = budget_scope and fit
        self.fit_mode.setCurrentIndex(max(0, self.fit_mode.findData(budget.get("fit_mode", "content"))))
        self.fit_percent.setValue(budget.get("fit_percent", KEEP_BUDGET_DEFAULTS_V8["fit_percent"]))
        self.fit_count.setValue(budget.get("fit_count", KEEP_BUDGET_DEFAULTS_V8["fit_count"]))
        self.fit_absolute.setChecked(budget.get("fit_absolute", KEEP_BUDGET_DEFAULTS_V8["fit_absolute"]))
        self._fit_rows()
        ceiling = self.delivery_form.labelForField(self.keep_budget_inputs["target_max_percent"])
        if ceiling is not None and not fit:
            ceiling.setText(WARNING_CEILING_LABEL if warn else KEEP_BUDGET_FIELDS["target_max_percent"][0])
        self.keep_budget_enabled.setToolTip({5: BUDGET_TOOLTIP_V5, 6: BUDGET_TOOLTIP_V6, 7: BUDGET_TOOLTIP_V7,
                                             8: BUDGET_TOOLTIP_V8, 9: self.range_tip}.get(
            budget.get("version"), self.budget_tooltip_v3))
        for key, w in self.inputs.items():
            if key not in snapshot["params"] and key == "edge_reject_min_area":
                w.setValue(PARAMS[key])
        for key, value in snapshot["params"].items():
            w = self.inputs.get(key)
            if w is None:
                continue
            if isinstance(w, QComboBox):
                choose(w, value)
            elif isinstance(w, QCheckBox):
                w.setChecked(value)
            else:
                w.setValue(value)
        for key, values in snapshot["rules"].items():
            controls = self.rule_inputs.get(key)
            if controls is None:
                continue
            check, action, fallback = controls
            check.setChecked(values["enabled"])
            action.clear()
            allowed = rule_actions(key, policy_schema(snapshot))
            for item in allowed:
                action.addItem(ACTIONS[item], item)
            if values["action"] not in allowed and values["action"] in ACTIONS:
                action.addItem(ACTIONS[values["action"]] + " · đã lưu từ gu cũ", values["action"])
                action.model().item(action.count() - 1).setEnabled(False)
            fallback.clear()
            for item in ("keep", "review"):
                fallback.addItem(ACTIONS[item], item)
            if values["fallback"] == "technical":
                fallback.addItem(ACTIONS["technical"], "technical")
            choose(action, values["action"])
            choose(fallback, values["fallback"])
            base = template["rules"].get(key, values)
            for control, field in ((action, "action"), (fallback, "fallback")):
                control.setToolTip("OTIS: " + ACTIONS[base[field]] + " · Đã lưu: " + ACTIONS[self.original["rules"].get(key, values)[field]])
        self.loading = False
        self.update_diff()

    def draft(self):
        snapshot = deepcopy(self.original)
        if self.delivery_enabled.isEnabled() and (
                "delivery_options" in snapshot or self.delivery_enabled.isChecked()):
            if snapshot.get("delivery_selector_version") in (2,3,4):
                snapshot["shoot_options"]=dict(enabled=self.delivery_enabled.isChecked(),
                                               **{k:w.value() for k,w in self.shoot_inputs.items()})
                if snapshot.get("delivery_selector_version") == 4 and self.limit_time.isChecked():
                    snapshot["shoot_options"]["limit_context_time"] = True
                snapshot["delivery_options"]["enabled"]=snapshot["shoot_options"]["enabled"]
            else:
                snapshot["delivery_options"] = dict(enabled=self.delivery_enabled.isChecked(),
                                                     **{k:w.value() for k,w in self.delivery_inputs.items()})
        if "keep_budget" in snapshot:
            old_budget = snapshot["keep_budget"]
            snapshot["keep_budget"] = dict(
                {"version": old_budget["version"]} if old_budget.get("version") in (2, 3, 4, 5, 6, 7, 8, 9) else {},
                enabled=self.keep_budget_enabled.isChecked(),
                **{k: w.value() for k, w in self.keep_budget_inputs.items() if k in old_budget})
            if "moment_scope" in old_budget:
                snapshot["keep_budget"]["moment_scope"] = self.moment_scope.currentData()
            if "keep_orientations" in old_budget:
                snapshot["keep_budget"]["keep_orientations"] = self.keep_orientations.isChecked()
            if "decor_layout" in old_budget:
                snapshot["keep_budget"]["decor_layout"] = self.decor_layout.isChecked()
            if "fit_mode" in old_budget:
                snapshot["keep_budget"].update(fit_mode=self.fit_mode.currentData(),
                                               fit_percent=self.fit_percent.value(),
                                               fit_count=self.fit_count.value(),
                                               fit_absolute=self.fit_absolute.isChecked())
                if self.fit_mode.currentData() == "range":
                    snapshot["keep_budget"].update(version=9, fit_mode="range", fit_absolute=False)
        if self.v9_compact.isEnabled():
            if self.v9_compact.isChecked():
                snapshot["v9_recipe_version"] = 1
            else:
                snapshot.pop("v9_recipe_version", None)
            if self.v9_cap.currentData() == 1:
                snapshot["compact_shoot_cap"] = 1
            else:
                snapshot.pop("compact_shoot_cap", None)
        for key, w in self.inputs.items():
            if key not in snapshot["params"]:
                continue
            snapshot["params"][key] = (w.currentData() if isinstance(w, QComboBox) else
                                       w.isChecked() if isinstance(w,QCheckBox) else w.value())
        for key, (check, act, fallback) in self.rule_inputs.items():
            if key not in snapshot["rules"]:
                continue
            snapshot["rules"][key] = dict(enabled=check.isChecked(), action=act.currentData(), fallback=fallback.currentData())
        return snapshot

    def _mark_inactive_controls(self, snapshot):
        params = snapshot["params"]
        for key, widget in self.inputs.items():
            note = ""
            if key not in params:
                note = "Gu cũ chưa dùng ngưỡng này."
            elif key == "review_quota_percent" and less_review_v7(snapshot):
                note = "Ít duyệt không tự bổ sung ảnh vào Duyệt. Giá trị này chỉ dùng ở chế độ khác."
            elif key == "review_quota_percent" and snapshot.get("quota_strategy") != "soft":
                note = ("Chế độ này dùng mức 10% cố định." if snapshot.get("quota_strategy") == "hard"
                        else "Chế độ này không giới hạn hàng Cần duyệt.")
            elif key == "intentional_tilt_deg" and not params["tilt_enabled"]:
                note = "Bật Phát hiện ảnh nghiêng để dùng ngưỡng này."
            elif key in ("dark_fraction", "dark_pixel_level") and not params["dark_warning_enabled"]:
                note = "Bật Đo vùng tối để dùng ngưỡng này."
            elif key in ("moment_style", "representative", "burst_gap_s", "keep_wide_and_close") and not params["duplicate_sensitivity"]:
                note = "Tăng độ nhạy ảnh tương tự để dùng thiết lập này."
            elif key in ("burst_gap_s", "keep_wide_and_close") and params["moment_style"] == "off":
                note = "Bật chọn đại diện mỗi khoảnh khắc để dùng thiết lập này."
            elif key == "minimum_eye_openness" and not params["eye_sensitivity"]:
                note = "Bật phát hiện nhắm mắt để chỉnh độ mở mắt tối thiểu."
            widget.setEnabled(not note)
            if key in self.input_notes:
                self.input_notes[key].setText(note or self.input_help[key])
                widget.setToolTip(note or self.input_help[key])
            else:
                widget.setToolTip(note)
        self.ear_slider.setEnabled(self.inputs["minimum_eye_openness"].isEnabled())
        for key, (check, action, fallback) in self.rule_inputs.items():
            available = key in snapshot["rules"]
            always_keep = key == "TURNED_AWAY" and params["allow_group_turned_away"]
            check.setEnabled(available and not always_keep)
            action.setEnabled(available and check.isChecked() and not always_keep)
            fallback.setEnabled(action.isEnabled())
            hint = CONDITIONS.get(key, "Dấu hiệu đo được")
            if not available:
                hint = "Không áp dụng trong chế độ này."
            elif always_keep:
                hint = "Gu cho phép quay ngang hoặc quay lưng trong ảnh nhóm."
            elif key == "FACE_CHECK_UNAVAILABLE":
                hint = "Lỗi bộ đo bắt buộc vẫn được ghi là Chưa đo được."
            self.rule_conditions[key].setText(hint)

    def update_diff(self):
        if self.loading:
            return
        from ..face import _tau
        phase2 = self.delivery_enabled.isEnabled() and self.delivery_enabled.isChecked()
        v2=self.original.get("delivery_selector_version") in (2,3,4)
        self.v9_compact.setEnabled(not v2 and not phase2 and policy_schema(self.original) == 1
                                   and self.original.get("variant_policy_version", 0) == 0)
        self.v9_cap.setEnabled(self.v9_compact.isEnabled() and self.v9_compact.isChecked())
        for spin in self.delivery_inputs.values():
            spin.setEnabled(phase2 and not v2)
        v10=self.original.get("delivery_selector_version")==4
        self.limit_time.setEnabled(phase2 and v10)
        for key, spin in self.shoot_inputs.items():
            timed = not v10 or key not in TIME_FIELDS or self.limit_time.isChecked()
            spin.setEnabled(phase2 and v2 and timed)
        snapshot = self.draft()
        self._mark_inactive_controls(snapshot)
        tau = _tau(snapshot["params"]["eye_sensitivity"])
        self.tau.setText("Tắt" if tau is None else f"{tau:.2f} · điểm thô cho từng mắt")
        text = describe_diff(self.saved_profile, snapshot)
        if snapshot == self.saved_profile:
            text.insert(0, "Đang dùng thông số đã lưu.")
        elif not text:
            text.append("Đang chỉnh bản nháp.")
        if any(r["enabled"] and "review" in (r["action"], r["fallback"]) for r in snapshot["rules"].values()):
            text.append("Gu này có thể tạo hàng chờ Cần duyệt.")
        self.changes.setPlainText("\n".join(text))

        if self.preview_button.isEnabled():
            self.impact.setText("Thử để xem số ảnh đổi nhóm. Chỉ Áp dụng mới thay đổi phiên đang xem.")
        else:
            self.impact.setText("Mở một phiên đã lọc để thử gu trên ảnh của phiên đó.")

    def reset(self):
        snapshot=factory_snapshot(self.original["mode"], policy_version=policy_schema(self.original),
                                  variant_policy_version=self.original.get("variant_policy_version", 0),
                                  less_review_policy_version=self.original.get("less_review_policy_version", 0))
        if self.original.get("delivery_selector_version") in (2,3,4):
            snapshot.update(delivery_selector_version=self.original["delivery_selector_version"],shoot_options=dict(SHOOT_DEFAULTS,duo_cap=1) if self.original["delivery_selector_version"]==4 else dict(SHOOT_DEFAULTS),
                            delivery_options=deepcopy(self.original["delivery_options"]))
            snapshot["delivery_options"]["enabled"]=SHOOT_DEFAULTS["enabled"]
        if "keep_budget" in self.original:
            snapshot["keep_budget"] = dict({2: KEEP_BUDGET_DEFAULTS_V2, 3: KEEP_BUDGET_DEFAULTS_V3,
                                            4: KEEP_BUDGET_DEFAULTS_V4, 5: KEEP_BUDGET_DEFAULTS_V5,
                                            6: KEEP_BUDGET_DEFAULTS_V6, 7: KEEP_BUDGET_DEFAULTS_V7,
                                            8: KEEP_BUDGET_DEFAULTS_V8, 9: KEEP_BUDGET_DEFAULTS_V9}.get(
                self.original["keep_budget"].get("version"), KEEP_BUDGET_DEFAULTS))
        self.fill(snapshot)

    def _fit_rows(self):
        """v11.19 T1: show the fit rows that apply to the chosen mode."""
        keys = getattr(self, "_budget_keys", set())
        enabled = bool(keys and self.keep_budget_enabled.isChecked())
        scope = enabled and getattr(self, "_fit_scope", False)
        mode = self.fit_mode.currentData()
        form = self.delivery_form
        self.fit_mode.setEnabled(scope)
        form.setRowVisible(self.fit_mode, scope)
        form.setRowVisible(self.fit_percent, scope and mode == "percent")
        form.setRowVisible(self.fit_count, scope and mode == "count")
        form.setRowVisible(self.fit_absolute, scope and mode in ("percent", "count"))
        bounds = {"target_min_percent": "Tỷ lệ Đạt tối thiểu", "target_max_percent": "Tỷ lệ Đạt tối đa"}
        for key, spin in self.keep_budget_inputs.items():
            visible = enabled and key in keys
            if key in bounds:
                visible = visible and (not scope or mode == "range")
                if "fit_mode" in keys:
                    form.labelForField(spin).setText(bounds[key])
                elif key == "target_min_percent":
                    form.labelForField(spin).setText(KEEP_BUDGET_FIELDS[key][0])
            form.setRowVisible(spin, visible)
        form.setRowVisible(self.budget_rules, enabled)
        for key in ("moment_scope", "keep_orientations", "decor_layout"):
            form.setRowVisible(getattr(self, key), enabled and key in keys)

    def persist(self, snapshot, title, *, new=False, default=False, learn_preferences=None):
        try:
            shoot = snapshot.get("shoot_options", {})
            if shoot and shoot["context_gap_s"] > shoot["context_max_span_s"]:
                raise ValueError("Khoảng gián đoạn không được lớn hơn thời lượng tối đa của cụm.")
            budget = snapshot.get("keep_budget", {})
            if budget and budget["target_min_percent"] > budget["target_max_percent"]:
                raise ValueError("Tỷ lệ Đạt tối thiểu không được lớn hơn tỷ lệ tối đa.")
            validate_decision_policy(snapshot)
            delivery_only = factory_delivery_only(self.original, snapshot)
        except ValueError as exc:
            QMessageBox.warning(self,"Không thể lưu gu",str(exc))
            return
        custom_factory = snapshot["id"] == FACTORY and snapshot != self.original and not delivery_only
        needs_name = new or custom_factory or title == "Đổi tên"
        name, ok = (QInputDialog.getText(self, title, "Tên gu", text="" if new or custom_factory else snapshot["name"])
                    if needs_name else (snapshot["name"], True))
        if not ok:
            return
        try:
            with atomic_write(self.store.db):
                if snapshot["id"] == FACTORY and not (new or custom_factory):
                    identifier = (self.store.save_factory_delivery(snapshot, expected=self.original)
                                  if delivery_only and snapshot != self.original else FACTORY)
                else:
                    identifier = self.store.save(snapshot, name, copy=new)
                if default:
                    self.store.set_default(identifier, mode_key(snapshot))
                if learn_preferences is not None:
                    prior = self.win.session_store.load_settings()
                    if prior.learn_preferences != self.saved_learning:
                        raise ValueError("Tùy chọn học gu đã thay đổi. Hãy mở lại.")
                    if not self.win.session_store.save_settings(replace(prior, learn_preferences=learn_preferences)):
                        raise OSError("Không thể lưu tùy chọn học gu.")
        except (ValueError, OSError, sqlite3.Error) as exc:
            QMessageBox.warning(self, "Không thể lưu gu", str(exc))
            return
        if learn_preferences is not None:
            self.saved_learning = learn_preferences
        self.c.identifier, self.c.mode = identifier, mode_key(snapshot)
        self.c.refresh()
        self.select_profile(identifier, mode_key(snapshot))
        self.changes.setPlainText("Đã lưu cho lần quét sau." if default else "Đã lưu gu.")

    def create(self):
        self.persist(self.store.snapshot(FACTORY, self.modes.currentData()), "Tạo từ mặc định", new=True)

    def duplicate(self):
        draft = self.draft()
        if draft.get("delivery_selector_version") != 4 and (
                can_add_delivery(draft) or draft.get("custom_delivery_version") == 1):
            try:
                draft = self.store.upgrade_delivery(draft)
            except ValueError as exc:
                QMessageBox.warning(self, "Không thể nhân bản Gu", str(exc))
                return
        self.persist(draft, "Nhân bản gu", new=True)

    def rename(self):
        if self.original["id"] != FACTORY:
            self.persist(self.draft(), "Đổi tên")

    def remove(self):
        if self.original["id"] == FACTORY:
            return
        if QMessageBox.question(self, "Xóa gu", f"Xóa {self.original['name']}?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.store.delete(self.original)
        except (ValueError, sqlite3.Error) as exc:
            QMessageBox.warning(self, "Không thể xóa", str(exc))
            return
        if self.c.identifier == self.original["id"]:
            self.c.identifier, self.c.mode = self.store.default()
        self.c.refresh()
        self.select_profile(FACTORY, self.modes.currentData())

    def save(self, default=False):
        draft = self.draft()
        learning = self.learn_preferences.isChecked()
        self.persist(draft, "Lưu gu", new=(draft["id"] == FACTORY and draft != self.original and not factory_delivery_only(self.original, draft)),
                     default=default, learn_preferences=learning if learning != self.saved_learning else None)

    def examples(self):
        rows = list(self.win.model.analyses)
        if not rows:
            QMessageBox.information(self, "Xem ảnh ví dụ", "Mở một phiên ảnh để xem ảnh và số đo của phiên.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Ảnh ví dụ · Số đo đã lưu (chỉ đọc)")
        layout, footer = dialog_layout(dialog, 680, 620, filter_controls=True)
        picker = QComboBox()
        picker.setAccessibleName("Ảnh ví dụ")
        picker.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        picker.currentTextChanged.connect(picker.setToolTip)
        picker.view().setTextElideMode(Qt.TextElideMode.ElideMiddle)
        for row in rows:
            picker.addItem(row.asset.relative_path)
        layout.addWidget(picker)
        image = QLabel()
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image.setAccessibleName("Ảnh xem trước và vùng đo")
        layout.addWidget(image)
        evidence = QPlainTextEdit()
        evidence.setAccessibleName("Đường dẫn và số đo của ảnh")
        evidence.setReadOnly(True)
        layout.addWidget(evidence, 1)
        footer.addStretch()
        footer.addWidget(button("Đóng", dialog.reject))
        picker.setFocus()
        def display(index):
            row = rows[index]
            pix = QPixmap()
            if row.thumbnail_png and pix.loadFromData(row.thumbnail_png):
                from .subject_controls import group_regions
                pix = pix.scaled(540, 280, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                paint = QPainter(pix)
                for label, person, region in group_regions(row, (pix.width(), pix.height())):
                    paint.setPen(QPen(QColor("#ffb46c" if label == "Tách cụm" else "#78e4bd"), 2))
                    paint.drawRect(QRectF(*region))
                    paint.drawText(int(region[0]), max(13, int(region[1])), f"{label} · {person}")
                paint.end()
                image.setPixmap(pix)
            else:
                image.setText("Chưa có ảnh xem trước.")
            from ..models.face_observations import scene_eye_status
            from ..face import _tau
            old = self.win.settings
            draft = snapshot_settings(old, self.draft())
            lines = [row.asset.relative_path]
            roles = {"SUBJECT": "Chủ thể", "PINNED": "Chủ thể đã ghim", "BACKGROUND": "Người ở hậu cảnh"}
            eyes = {"OPEN": "Mở mắt", "CLOSED": "Nhắm mắt", "HEAD_DOWN": "Nhìn xuống",
                    "SQUINT_SMILE": "Nheo mắt khi cười", "UNKNOWN": "Chưa xác định"}
            for index, face in enumerate(row.face_evidence.get("face_observations", []), 1):
                def state(settings):
                    return scene_eye_status(face, settings.eye_sensitivity, settings.minimum_eye_openness,
                                            settings.studio_pitch_deg if settings.learn_preferences else None)
                factor = 1.
                reference = face.get("open_ear_baseline")
                if face.get("match_confidence") == "HIGH" and isinstance(reference, (int,float)) and .09 <= reference <= .55:
                    factor = max(.55, min(1.3, reference / .25))
                ref = "tham chiếu riêng theo người" if factor != 1. else "ngưỡng của gu"
                lines.extend([
                    f"Người {index} · {roles.get(face.get('significance'), 'Chưa rõ vai trò')} · {eyes.get(state(old), 'Chưa xác định')} → {eyes.get(state(draft), 'Chưa xác định')}",
                    f"Độ mở mắt trái / phải: {face.get('left_ear','—')} / {face.get('right_ear','—')}",
                    f"Độ mở mắt tối thiểu: {old.minimum_eye_openness * factor:.3f} → {draft.minimum_eye_openness * factor:.3f} ({ref})",
                    f"Điểm nhắm mắt trái / phải: {face.get('left_blink_score','—')} / {face.get('right_blink_score','—')} · ngưỡng {_tau(draft.eye_sensitivity)}",
                    f"Độ nét vùng mặt: {face.get('normalized_face_blur','—')}",
                ])
            quality = row.quality_evidence
            tilt = (quality.get("frame_tilt") or {}).get("measured_degrees")
            lines.append(f"Góc khung: {tilt if tilt is not None else 'Chưa đo'} · giới hạn {old.intentional_tilt_deg:g}° → {draft.intentional_tilt_deg:g}°")
            exposure = quality.get("exposure") or {}
            histogram = exposure.get("luma_histogram") or []
            params = draft.decision_policy["params"]
            level = params["dark_pixel_level"]
            dark = (sum(histogram[:level])/sum(histogram) if len(histogram)==256 and sum(histogram) else
                    exposure.get("low_luma_fraction") if level==30 else None)
            lines.append(f"Tỷ lệ điểm ảnh dưới mức {level}: " + (f"{dark:.1%}" if dark is not None else "Chưa đo") +
                         f" · ngưỡng {params['dark_fraction']:.1%}")
            outside = quality.get("outsider_group") or {}
            if outside:
                lines.append(f"Nhóm chính: {len(outside.get('members') or [])} người · "
                             f"Tách khỏi nhóm: {len(outside.get('outsiders') or [])} người")
                if outside.get("reason"):
                    lines.append(str(outside["reason"]))
            rel = quality.get("burst_v3") or {}
            if rel.get("representative_name"):
                lines.append("Đại diện: " + rel["representative_name"])
            evidence.setPlainText("\n".join(lines))
        picker.currentIndexChanged.connect(display)
        display(0)
        dialog.exec()

    def _verified_draft(self, settings, updated, proof, cache, metrics, operation):
        from .reclassification_worker import ReclassificationWorker
        from ..diagnostics.delivery_patch import fresh_cache_path, saved_fresh_token
        from ..culling.preview_budget import evidence_stamp
        win = self.win
        def identity():
            return (win._active_catalog_run_id, win._live_generation, win.source_folder, win.raw_folder,
                    replace(win.settings), {r.asset.asset_id: r.decision.revision for r in win.model.analyses})

        expected = identity()
        if (win._history_loading or win._active_workers()
                or win.task_manager.conflicts_read((win.source_folder, win.raw_folder))
                or cache is not win._budget_preview or cache.run_id != expected[0]):
            raise ValueError("Phiên đang thay đổi. Hãy bấm Thử lại.")
        path = fresh_cache_path(win.session_store.root, saved_fresh_token(win.model.analyses))
        worker = ReclassificationWorker(win.model.analyses, settings=settings, parent=win,
                                        require_current_evidence=True, identity_cache_path=path,
                                        source_scope=win._source_family_scope())
        worker.preview_generation = win._live_generation
        worker.preview_metrics = metrics
        worker.apply_request = (cache, proof, updated)
        _, checked = win._run_evidence_validation(worker, operation=operation)
        if (identity() != expected or cache is not win._budget_preview
                or win.task_manager.conflicts_read((win.source_folder, win.raw_folder))
                or (checked is not None and evidence_stamp(path) != cache.evidence_stamp)):
            raise ValueError("Phiên hoặc dữ liệu phân tích đã thay đổi. Hãy bấm Thử lại.")
        return checked

    def _apply_state(self):
        from ..workflows.verified_apply import ApplyState
        win = self.win
        selected = (row.asset.asset_id for index in win.grid.selectedIndexes()
                    if (row := win.model.get(index)) is not None)
        return ApplyState.capture(win._active_catalog_run_id, win._live_generation,
                                  win._source_family_scope(), win.settings, self.draft(),
                                  selected, win.model.analyses)

    def preview(self):
        from ..workflows.work_scheduler import Foreground
        from .folder_queue_controller import release_when_idle
        operation = Foreground()
        try:
            self._preview(operation)
        finally:
            for proof in operation.proofs:
                proof.close()
            release_when_idle(operation)

    def _preview(self, operation):
        from ..core import disposition
        from ..diagnostics.fit_preview import PreviewLog
        from ..diagnostics.refilter_parity import decision_snapshot
        trace = PreviewLog(self.win.session_store.root, len(self.win.model.analyses))
        state = self._apply_state()
        draft = deepcopy(state.draft)
        if draft != self.saved_profile:
            draft["name"] += " (bản nháp)"
        try:
            settings = snapshot_settings(self.win.settings, draft, refilter=True)
            budget = settings.decision_policy.get("keep_budget") or {}
            from ..culling.preview_budget import CAPS
            shoot = settings.decision_policy.get("shoot_options") or {}
            trace.data.update(caps={k: shoot[k] for k in CAPS if k in shoot},
                              pose_cap=budget.get("pose_cap"), budget_enabled=budget.get("enabled"),
                              mode=budget.get("fit_mode"), count=budget.get("fit_count"),
                              percent=budget.get("fit_percent"), absolute=budget.get("fit_absolute"),
                              minimum=budget.get("target_min_percent"), maximum=budget.get("target_max_percent"))
            updated = self.win._verified_reclassification(
                settings, require_current_evidence=True, budget_preview=True, preview_metrics=trace.data,
                operation=operation)
        except (OSError, ValueError, sqlite3.Error) as exc:
            trace.write("failed_or_cancelled")
            QMessageBox.warning(self, "Không thể thử", str(exc))
            return
        run_id = state.run_id
        dialog = QDialog(self)
        dialog.setWindowTitle("Xem trước tác động")
        layout, footer = dialog_layout(dialog, 720, 540, filter_controls=True)
        from .review_filters import LABELS as filter_labels
        reason_labels = {**filter_labels, **RULES, "MANUAL": "Bạn đã chọn thủ công",
                         "KEEP_BUDGET_RESERVE": "Chuyển vào Dự phòng theo ngân sách giữ ảnh",
                         "KEEP_BUDGET_FIT": "Điều chỉnh theo mục tiêu số ảnh Đạt",
                         "SHOOT_CONTEXT_REDUNDANT": "Đã đủ ảnh trong cụm"}
        counts, changes, missing, rejected = Counter(), [], [], []
        for row in updated:
            prior = self.win.model.find(row.asset.asset_id)
            before, after = disposition(prior), disposition(row)
            result = row.quality_evidence.get("policy_result", {})
            why = result.get("final_reason") or result.get("winning") or sorted(row.decision.issues)
            reasons = [why] if isinstance(why, str) else why
            why = ", ".join(reason_labels.get(str(k), str(k)) for k in reasons)
            name = row.asset.relative_path
            counts[after] += 1
            if before != after:
                changes.append(f"{name} · {LABELS.get(before,before)} → {LABELS.get(after,after)} · {why}")
            if after == "reject" and before != "reject":
                rejected.append(f"{name} · {why}")
            absent = result.get("needs_reanalysis", [])
            if absent or "METRICS_CACHE_STALE_REANALYZE" in row.diagnostics:
                missing.append(f"{name} · " + (", ".join(reason_labels.get(k, k) for k in absent) or "Ảnh nguồn hoặc cách đo đã thay đổi"))
        summary = f"{len(changes)} ảnh đổi nhóm · " + " · ".join(f"{label}: {counts[k]}" for k,label in LABELS.items())
        self.impact.setText("Kết quả thử · " + summary)
        headline = QLabel(summary)
        headline.setObjectName("studioLabel")
        headline.setWordWrap(True)
        layout.addWidget(headline)
        layout.addWidget(QLabel("Chưa áp dụng. Bấm Hủy để giữ nguyên phiên đang xem."))
        output = QPlainTextEdit()
        output.setAccessibleName("Thay đổi dự kiến của phiên")
        output.setReadOnly(True)
        sections = (("Thông số thay đổi", describe_diff(getattr(self.win.settings,"decision_policy",None) or factory_snapshot("automatic"),draft)),
                    ("Sắp tự bỏ", rejected), ("Cần phân tích lại", missing), ("Tính từ số đo đã lưu", changes))
        output.setPlainText("\n\n".join(title+"\n"+("\n".join(lines) or "Không có") for title,lines in sections))
        layout.addWidget(output, 1)
        footer.addStretch()
        cancel = button("Hủy", dialog.reject)
        footer.addWidget(cancel)
        apply_button = button("Áp dụng cho phiên này", dialog.accept)
        apply_button.setObjectName("primary")
        footer.addWidget(apply_button)
        cancel.setFocus()
        fast = trace.data["hit"]
        cache = getattr(self.win, "_budget_preview", None)
        proof = None
        verify_apply = fast or (settings.decision_policy or {}).get("delivery_selector_version") == 4
        if verify_apply:
            from ..workflows.verified_apply import start_proof
            from PySide6.QtCore import QTimer
            proof = start_proof(cache, settings, self.win.model.analyses)
            operation.hold(proof)
            status = QLabel("Khi áp dụng, OTIS sẽ kiểm tra lại từng ảnh.")
            status.setObjectName("studioHint")
            status.setWordWrap(True)
            layout.insertWidget(1, status)
            if proof is not None:
                messages = {"pending": "Đang kiểm tra ảnh nguồn · Các tệp đang kiểm tra tạm thời chỉ đọc.",
                            "ready": "Đã kiểm tra nguồn · Tệp tạm thời chỉ đọc tối đa 30 giây khi chờ áp dụng.",
                            "expired": "Đã hết thời gian chờ. OTIS sẽ kiểm tra lại khi áp dụng.",
                            "closed": "OTIS sẽ kiểm tra lại đầy đủ khi áp dụng."}
                timer = QTimer(dialog)
                def refresh():
                    status.setText(messages[proof.state])
                    operation.release()
                timer.timeout.connect(refresh)
                refresh()
                timer.start(250)
        if proof is None:
            operation.release()
        trace.data.update(kept=counts["keep"], changed=len(changes), background=proof is not None)
        trace.write("ready")
        try:
            accepted = dialog.exec()
        finally:
            if proof is not None:
                timer.stop()
                if not dialog.result():
                    proof.close()
        if not accepted:
            return
        trace.start("apply")
        try:
            from ..sources.verification import require_same_mode
            require_same_mode(settings, self.win.general_settings_dialog.verification_enabled())
            state.check(self._apply_state())
            reused = False
            if verify_apply:
                # Even a cold preview can sit in the dialog while files change.
                verified = None
                if proof is not None and proof.state == "expired":
                    trace.data["proof_restarted"] = True
                    # After expiry the previous lease can belong to another
                    # operation. Reacquire through the normal full verification.
                    proof = None
                if proof is not None and operation.ticket is not None:
                    verified = self._verified_draft(settings, updated, proof, cache, trace.data, operation)
                    reused = verified is not None
                if not reused:
                    if proof is not None:
                        proof.close()
                    verified = self.win._verified_reclassification(
                        settings, require_current_evidence=True, preview_metrics=trace.data, operation=operation)
                if decision_snapshot(verified, settings) != decision_snapshot(updated, settings):
                    self.win._budget_preview = None
                    trace.write("selection_mismatch")
                    QMessageBox.warning(self, "Kết quả đã thay đổi",
                                        "Chưa áp dụng. Hãy bấm Thử lại để xem kết quả tính đầy đủ.")
                    return
                updated = verified
            from time import perf_counter
            writing = perf_counter()
            from ..workflows.verified_apply import commit_preview
            require_same_mode(settings, self.win.general_settings_dialog.verification_enabled())
            with atomic_write(self.store.db):
                from ..workflows.folder_scope import guard_window
                guard_window(self.win)
                if verify_apply and self.c.selection_snapshot(
                        self.styles.currentData(), self.modes.currentData()) != self.saved_profile:
                    raise ValueError("Gu đã thay đổi. Hãy bấm Thử lại.")
                commit_preview(self.win.session_catalog, state, self._apply_state(), updated, settings,
                               proof=proof if reused else None)
            trace.data["write_ms"] = round((perf_counter() - writing) * 1000, 2)
        except (ValueError, OSError, sqlite3.Error) as exc:
            if proof is not None:
                proof.close()
            trace.write("failed_or_cancelled")
            QMessageBox.warning(self, "Không thể áp dụng", str(exc))
            return
        finally:
            if proof is not None:
                proof.close()
        from ..diagnostics import timing
        timing.mark_committed(self.win.session_store.root / "diagnostics" / ("v9-refilter-" + trace.token + ".jsonl"),
                              kind="apply", run_id=run_id, generation=self.win._live_generation,
                              trace_id=trace.token, records=updated, settings=settings, metrics=trace.data)
        self.win.settings = settings
        self.win.model.replace(updated, reset_exclusions=True)
        cache = getattr(self.win, "_budget_preview", None)
        if cache is not None:
            from .reclassification_worker import _snapshot_record
            cache.bind(map(_snapshot_record, self.win.model.analyses), self.win._live_generation,
                       preserve_quantity=reused and trace.data.get("retain_measurements", False))
        trace.write("verified_preview_applied" if reused else "verified_match" if fast else "applied")
        self.win._refresh_counters()
        self.c.show_history(settings)
        self.impact.setText(summary)
        self.changes.setPlainText("Đã áp dụng cho phiên này.")
