"""Native virtual photo grid: caption, hover and issue labels."""
from __future__ import annotations

from bisect import bisect_left
from collections import OrderedDict
from math import isfinite
from numbers import Real
from PySide6.QtCore import (
    QByteArray, QAbstractListModel, QModelIndex, QItemSelection, QItemSelectionModel, Qt, QSize, QRect, QRectF, Signal, QEvent, QTimer
)
from PySide6.QtGui import (
    QPainter, QImage, QColor, QFont, QPen, QFontMetrics, QContextMenuEvent, QPainterPath, QCursor
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication, QListView, QStyledItemDelegate, QStyle, QMenu, QLabel, QToolTip

from .desktop import card_tags
from .desktop.result_icons import (
    CORNER_RESULT_ICON_SIZE,
    RESULT_SVG,
    corner_result_state,
)
from .desktop.theme import STUDIO
from .desktop.detail_decision import review_shortcut_allowed
from .desktop.gallery_order import filename_key, gallery_rows
from .desktop.review_order import capture_key, review_order
from .desktop.otis_gallery_layout import CAPTION_HEIGHT, GRID_MARGIN, GalleryRows, preview_ratio
from .core import needs_review, record_outcome, visible_override
from .culling.scenes import relation_label
from .desktop.review_filters import (
    BATCH_ACTIONS, MaskHistory, DEFAULT_KEEP_EXCLUSIONS, ReviewFilterIndex, batch_variant_mask, batch_moment_mask,
    gallery_tags, keep_excluded, matches, reset_keep_exclusions,
)
from .engine import PhotoAnalysis
from .ui import source_border_kind
from .desktop.display_decode import DisplayDecoder, decode
from .desktop.issue_presentation import (
    ISSUE_ORDER, ISSUE_MEANINGS, decision_label, displayed_outcome, dominant_issue, issue_badges, measured_face_rectangles,
    raw_preview_label,
)


GRID_SPACING = 8


def _valid_region_box(box):
    return (isinstance(box, (list, tuple)) and len(box) == 4
            and all(isinstance(v, Real) and not isinstance(v, bool) and isfinite(v) for v in box)
            and box[2] > 0 and box[3] > 0)


def defect_face_regions(item, face_issues) -> list:
    """A new policy owns affected subjects; legacy snapshots retain their original ROI."""
    evidence = item.quality_evidence
    if "policy_result" not in evidence:
        return item.face_regions
    policy = evidence.get("policy_result")
    if not isinstance(policy, dict):
        return []
    return [region["box"] for region in (policy.get("subject_regions") or [])
            if isinstance(region, dict) and region.get("code") in face_issues
            and _valid_region_box(region.get("box"))]


def edge_boxes(item) -> list:
    """Display typed measured edge boxes only for an actual edge warning/defect."""
    if "EDGE_INTRUDER" not in item.decision.issues:
        return []
    return [region["box"] for region in (item.quality_evidence.get("edge_regions") or [])
            if isinstance(region, dict) and _valid_region_box(region.get("box"))]


def _card_relation(record):
    if record.decision.group_id is None:
        return ""
    label = relation_label(record)
    rel = record.quality_evidence.get("burst_v3", {})
    if label and rel.get("group_name") and rel.get("representative_id") and not rel.get("exception"):
        if rel["representative_id"] == record.asset.asset_id:
            return f"Chọn từ nhóm {rel['group_name']} · {rel['duplicate_count'] + 1} ảnh"
        return "Đã giữ " + rel["representative_name"]
    return label


def _group_label(record):
    if label := relation_label(record):
        return label
    decision = record.decision
    if decision.group_id is None:
        return "Ảnh đơn"
    text = f"Nhóm {decision.group_id}"
    if decision.machine_rank is not None:
        text += f" · hạng #{decision.machine_rank}"
    return text


class PhotoListModel(QAbstractListModel):
    # A detail opened from a live lane can show an asset hidden by the grid filter.
    recordUpdated = Signal(str)

    def __init__(self, parent=None, *, related_order=True, strict_categories=False):
        super().__init__(parent)
        self.related_order = related_order
        self.strict_categories = strict_categories
        self.filter_index = ReviewFilterIndex() if strict_categories else None
        self._album_order = None
        self.analyses: list[PhotoAnalysis] = []
        self.visible: list[int] = []
        self._by_asset_id: dict[str, int] = {}
        self.active_filter = "ALL"
        self.issue_filter = "ANY"
        self.mask_history = MaskHistory()
        self.excluded_keep_keys = DEFAULT_KEEP_EXCLUSIONS if strict_categories else frozenset()
        self.context_ids = set()
        self._has_links = False
        self._order_signatures = {}

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(self.visible)

    def get(self, index: QModelIndex) -> PhotoAnalysis | None:
        if not index.isValid() or index.row() < 0 or index.row() >= len(self.visible):
            return None
        return self.analyses[self.visible[index.row()]]

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        record = self.get(index)
        if record is None:
            return None
        context = "Ảnh đối chiếu" if record.asset.asset_id in self.context_ids else ""
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.AccessibleTextRole):
            return record.asset.path.name
        if role == Qt.ItemDataRole.AccessibleDescriptionRole:
            badges = ", ".join(badge.label for badge in issue_badges(self.signs(record)))
            manual = "Bạn đã giữ" if visible_override(record) is True else ""
            return ". ".join(filter(None, (context, decision_label(record), manual, _group_label(record), badges)))
        if role == Qt.ItemDataRole.UserRole:
            return record.asset.asset_id
        return None

    def signs(self, record):
        if self.filter_index is not None:
            return self.filter_index.photos[record.asset.asset_id].signs
        return gallery_tags(record)

    def append(self, record: PhotoAnalysis):
        if self.filter_index is not None:
            self.filter_index.update(record)
        index = len(self.analyses)
        self.analyses.append(record)
        self._by_asset_id[record.asset.asset_id] = index
        self._order_signatures[record.asset.asset_id] = self._signature(record)
        if self.strict_categories and self._album_order is not None:
            # New live results can arrive out of order, including within a scene.
            position = bisect_left(self._album_order, self._row_key(index), key=self._row_key)
            self._album_order.insert(position, index)
        else:
            self._album_order = None
        if self._has_links or self._linked(record):
            self._sync_order()
        elif self._accept(record):
            row = self._insertion_row(index)
            self.beginInsertRows(QModelIndex(), row, row)
            self.visible.insert(row, index)
            self.endInsertRows()

    def replace(self, records: list[PhotoAnalysis], *, reset_filters=False, reset_exclusions=False,
                preserve_variant=False):
        self.beginResetModel()
        if self.filter_index is not None and (reset_exclusions or (reset_filters and not records)):
            self.mask_history = MaskHistory()
            self.excluded_keep_keys = reset_keep_exclusions(
                self.excluded_keep_keys, preserve_variant=preserve_variant,
            )
        if reset_filters:
            self.active_filter = "ALL"
            self.issue_filter = "ANY"
        self._album_order = None
        if self.filter_index is not None:
            self.filter_index = ReviewFilterIndex()
            for record in records:
                self.filter_index.update(record)
        self.analyses = list(records)
        self._by_asset_id = {a.asset.asset_id: i for i, a in enumerate(records)}
        self._set_order()
        self.endResetModel()

    def upsert(self, record: PhotoAnalysis, *, thumbnail_only=False):
        """Update an existing preview card in-place, preserving grid scroll.

        For a filter transition only the affected row is inserted/removed;
        do not reset the model on every live worker event.
        """
        index = self._by_asset_id.get(record.asset.asset_id)
        if index is None:
            self.append(record)
            return
        key = record.asset.asset_id
        if self.filter_index is not None and not thumbnail_only:
            self.filter_index.update(record)
        signature = self._signature(record)
        previous_signature = self._order_signatures[key]
        self.analyses[index] = record
        if signature == previous_signature:
            current = self.visible_index(key)
            if current.isValid():
                self.dataChanged.emit(current, current, [])
            else:
                self.recordUpdated.emit(key)
            return
        self._order_signatures[key] = signature
        if previous_signature[0] != signature[0] or (
                not self.strict_categories and previous_signature[2:] != signature[2:]):
            self._album_order = None
        if (self._has_links or self._linked(record) or
                previous_signature[0] != signature[0]):
            self._sync_order()
        else:
            row = self._insertion_row(index)
            visible = row < len(self.visible) and self.visible[row] == index
            if visible and not self._accept(record):
                self.beginRemoveRows(QModelIndex(), row, row)
                self.visible.pop(row)
                self.endRemoveRows()
            elif not visible and self._accept(record):
                self.beginInsertRows(QModelIndex(), row, row)
                self.visible.insert(row, index)
                self.endInsertRows()
        current = self.visible_index(record.asset.asset_id)
        if current.isValid():
            self.dataChanged.emit(current, current, [])
        else:
            self.recordUpdated.emit(record.asset.asset_id)

    def _row_key(self, index):
        return self._order_signatures[self.analyses[index].asset.asset_id][0]

    def _insertion_row(self, index):
        if self.strict_categories:
            return bisect_left(self.visible, self._row_key(index), key=self._row_key)
        if not self.related_order:
            return bisect_left(self.visible, index)
        return bisect_left(self.visible, capture_key(self.analyses[index]),
                           key=lambda i: capture_key(self.analyses[i]))

    def _linked(self, record):
        return self.related_order and bool(
            record.decision.group_id or record.quality_evidence.get("merge_plan_v3")
            or record.quality_evidence.get("burst_v3", {}).get("peer_id")
        )

    def _signature(self, record):
        if not self.related_order and not self.strict_categories:
            return (None, self._accept(record))
        rel = record.quality_evidence.get("burst_v3", {})
        plan = record.quality_evidence.get("merge_plan_v3") or {}
        membership = self.filter_index.photos[record.asset.asset_id] if self.filter_index else self._accept(record)
        key = filename_key(record) if self.strict_categories else capture_key(record)
        return (key, membership, record.decision.group_id,
                rel.get("peer_id"), rel.get("representative_id"), plan.get("base"),
                tuple(p.get("donor") for p in plan.get("assignments", ())))

    def album_order(self):
        """Gallery order before masks, including temporarily hidden variants."""
        if self._album_order is None and self.strict_categories:
            self._album_order = sorted(range(len(self.analyses)), key=self._row_key)
        elif self._album_order is None:
            ordered, _ = review_order(self.analyses)
            self._album_order = [self._by_asset_id[r.asset.asset_id] for r in ordered]
        return self._album_order

    def _visible_rows(self):
        if self.strict_categories:
            # In ALL/ANY every non-masked photo is already a member.
            return gallery_rows(
                self.analyses, self.album_order(), self._accept,
                with_context=self.active_filter == "ALL" and self.issue_filter != "ANY",
                excluded=self._keep_excluded,
            )
        if not self.related_order:
            return [i for i, row in enumerate(self.analyses) if self._accept(row)], set()
        rows, context = review_order(self.analyses, self._accept)
        return [self._by_asset_id[r.asset.asset_id] for r in rows], context

    def _set_order(self):
        self._order_signatures = {r.asset.asset_id: self._signature(r) for r in self.analyses}
        self.visible, self.context_ids = self._visible_rows()
        self._has_links = any(self._linked(r) for r in self.analyses)

    def _sync_order(self):
        visible, context = self._visible_rows()
        if visible != self.visible or context != self.context_ids:
            self.beginResetModel()
            self.visible = visible
            self.context_ids = context
            self.endResetModel()
        self._has_links = any(self._linked(r) for r in self.analyses)

    def matches_outcome(self, item: PhotoAnalysis) -> bool:
        if self.active_filter == "ALL":
            return True
        if self.filter_index is not None:
            return self.filter_index.photos[item.asset.asset_id].category == self.active_filter
        if self.active_filter == "REVIEW":
            return needs_review(item)
        from .culling.keep_budget import REASON
        from .core import policy_disposition
        reserve = bool(item.quality_evidence.get("policy_result")) and policy_disposition(
            item.status, item.decision, item.quality_evidence) == ("reject", REASON)
        if self.active_filter == "RESERVE":
            return reserve
        return not reserve and record_outcome(item) is (self.active_filter == "KEEP")

    def _keep_excluded(self, item):
        if not self.excluded_keep_keys or self.filter_index is None:
            return False
        entry = self.filter_index.photos[item.asset.asset_id]
        return keep_excluded(entry, item.asset.asset_id, self.excluded_keep_keys)

    def set_excluded_keep_keys(self, keys):
        if self.filter_index is None:
            return
        excluded = frozenset(keys) - {"ANY"}
        if excluded != self.excluded_keep_keys:
            self.excluded_keep_keys = excluded
            self._apply_filter()

    def _accept(self, item: PhotoAnalysis) -> bool:
        if self.filter_index is not None:
            entry = self.filter_index.photos[item.asset.asset_id]
            return ((self.active_filter == "ALL" or entry.category == self.active_filter)
                    and self.issue_filter in entry.keys and not self._keep_excluded(item))
        return self.matches_outcome(item) and matches(item, self.issue_filter)

    def set_filter(self, name: str):
        assert name in ("ALL", "KEEP", "REJECT", "REVIEW", "RESERVE")
        if self.filter_index is None or "/" not in self.issue_filter:
            self.issue_filter = "ANY"
        self.active_filter = name
        self._apply_filter()

    def set_issue(self, issue: str):
        self.issue_filter = issue
        self._apply_filter()

    def _apply_filter(self):
        if self.filter_index is None:
            self.refilter()
            return
        self.beginResetModel()
        self.visible, self.context_ids = self._visible_rows()
        self.endResetModel()

    def refilter(self, *, changed=()):
        self.beginResetModel()
        if changed and self.filter_index is not None:
            self._album_order = None
            for record in changed:
                self.filter_index.update(record)
        self._set_order()
        self.endResetModel()

    def asset_ids(self):
        return self._by_asset_id.keys()

    def find(self, asset_id: str) -> PhotoAnalysis | None:
        index = self._by_asset_id.get(asset_id)
        return self.analyses[index] if index is not None else None

    def visible_index(self, asset_id: str | None) -> QModelIndex:
        position = self._by_asset_id.get(asset_id)
        if position is not None:
            try:
                return self.index(self.visible.index(position), 0)
            except ValueError:
                pass
        return QModelIndex()


class PhotoCardDelegate(QStyledItemDelegate):
    CARD_W = 194
    CARD_H = 231
    IMAGE_HEIGHT = 183

    def __init__(self, parent=None):
        super().__init__(parent)
        self._result_icons = {
            state: QSvgRenderer(QByteArray(data), self)
            for state, data in RESULT_SVG.items()
        }
        self.cache: OrderedDict[tuple[str, bool, int], QImage] = OrderedDict()
        self.max_cache_bytes = 24 * 1024 * 1024
        self.max_cache_entries = 512
        self._cache_bytes = 0
        self.bad_png = set()
        self.decoder = DisplayDecoder(self)
        self.decoder.refresh_budget()
        self.card_width = self.CARD_W
        self.card_height = self.CARD_H
        self.image_height = self.IMAGE_HEIGHT
        self.badge_font = QFont("Segoe UI Variable", 8, QFont.Weight.Medium)
        self.tag_font = QFont("Segoe UI Variable")
        self.tag_font.setPixelSize(12)
        self.tag_font.setWeight(QFont.Weight.Medium)

    def set_card_size(self, width: int, height: int):
        self.card_width = int(width)
        if self.parent().display_mode == "LIST":
            self.card_height = int(height)
            self.image_height = 52
            return
        metrics = QFontMetrics(self.badge_font, self.parent())
        left, top = self._badge_margins()
        rows = self._compact_badge_rows(issue_badges(ISSUE_ORDER), width - 18 - left - 4, metrics)
        minimum_height = self.status_height() + 48 + top + 5 + len(rows) * (max(18, metrics.height() + 2) + 1)
        self.card_height = max(int(height), minimum_height)
        self.image_height = self.card_height - 48

    def minimum_image_height(self, row, width):
        record = self.parent().model().get(self.parent().model().index(row, 0))
        if record is None:
            return 65
        badges = issue_badges(self.parent().model().signs(record))
        metrics = QFontMetrics(self.badge_font, self.parent())
        lines = self._compact_badge_rows(badges, max(1, width - 8), metrics)
        return 68 + self._grid_overlay_height() + len(lines) * (max(18, metrics.height() + 2) + 1)

    def _grid_overlay_height(self):
        # Reserve space inside the preview for both the group link and status.
        return self.status_height() + 20

    def image_rect(self, item_rect: QRect) -> QRect:
        if self.parent().display_mode == "LIST":
            return self.list_columns(item_rect)["thumbnail"]
        if self.parent().display_mode == "GRID":
            return item_rect.adjusted(GRID_MARGIN, GRID_MARGIN, -GRID_MARGIN, -GRID_MARGIN - CAPTION_HEIGHT)
        bounds = item_rect.adjusted(3, 3, -3, -3)
        height = bounds.height() - 48 - self.status_height()
        height = min(height, self.image_height)
        return QRect(bounds.x() + 6, bounds.y() + 6,
                     max(1, bounds.width() - 12), max(1, height))

    def status_height(self):
        font = QFont("Segoe UI Variable", 8, QFont.Weight.Bold)
        return QFontMetrics(font, self.parent()).height() + 6

    def status_rect(self, rect, label):
        font = QFont("Segoe UI Variable", 8, QFont.Weight.Bold)
        height = self.status_height()
        margins = min(3, max(0, (rect.width() - 1) // 2))
        width = min(rect.width() - 2 * margins,
                    QFontMetrics(font, self.parent()).horizontalAdvance(label) + 12)
        left = min(11, rect.width() - width - margins)
        if self.parent().display_mode == "GRID":
            return QRect(rect.left() + left, self.image_rect(rect).bottom() - height - 2, width, height)
        return QRect(rect.left() + left, rect.bottom() - 44 - height, width, height)

    def card_action_rects(self, item_rect: QRect) -> dict[str, QRect]:
        """Share painted and clickable controls, keeping selection clear of rank."""
        if self.parent().display_mode == "LIST":
            columns = self.list_columns(item_rect)
            thumb = columns["thumbnail"]
            return {"select": columns["select"], "group": columns["group"],
                    "keep": columns["keep"], "expand": QRect(thumb.right() - 20, thumb.top(), 21, 21)}
        inner = self.image_rect(item_rect)
        compact = self.parent().display_mode == "GRID"
        # Keep the hover cluster to the left of the permanent result badge.
        # A narrow portrait uses a second row clear of both corner controls.
        if compact:
            keep = QRect(inner.right() - 145, inner.y() + 5, 67, 27)
            expand = QRect(inner.right() - 72, inner.y() + 5, 23, 23)
            if inner.width() < 160:
                keep.moveTo(inner.center().x() - 33, inner.y() + 48)
                expand.moveTo(inner.right() - 27, inner.y() + 48)
        else:
            keep = QRect(inner.right() - 99, inner.y() + 5, 67, 27)
            expand = QRect(inner.right() - 27, inner.y() + 5, 23, 23)
        return {
            "select": (QRect(inner.x() + 8, inner.y() + 8, 24, 24) if compact else
                       QRect(inner.x() + 5, inner.y() + 5, 23, 23)),
            "expand": expand,
            # Result actions live in the upper-right hover cluster so they
            # never cover the filename footer.
            "keep": keep,
            "group": QRect(inner.x() + 35, inner.y() + 5,
                           min(96, max(1, inner.width() - 70)), 20),
        }

    def _badge_margins(self) -> tuple[int, int]:
        return (4, 63)

    def list_columns(self, item_rect):
        inner = item_rect.adjusted(11, 8, -11, -8)
        middle = item_rect.center().y()
        thumb = QRect(inner.left(), middle - 26, 42, 52)
        select = QRect(inner.right() - 21, middle - 11, 22, 22)
        metrics = QFontMetrics(self.badge_font, self.parent())
        decision_width = max(metrics.horizontalAdvance("Chưa duyệt") + 6,
                             metrics.horizontalAdvance("Máy chọn #9") + 6,
                             min(100, inner.width() // 8))
        decision_x = select.left() - 12 - decision_width
        name_x = thumb.right() + 12
        space = max(2, decision_x - 20 - name_x)
        name_width = round(space * .52)
        badges_x = name_x + name_width + 10
        return {
            "thumbnail": thumb,
            "filename": QRect(name_x, middle - 20, name_width, 20),
            "group": QRect(name_x, middle + 1, name_width, 20),
            "badges": QRect(badges_x, inner.top(), space - name_width, inner.height()),
            "decision": QRect(decision_x, middle - 21, decision_width, 20),
            "keep": QRect(decision_x, middle + 1, min(54, decision_width), 22),
            "select": select,
        }

    @staticmethod
    def _compact_badge_rows(badges, available_width: int, metrics: QFontMetrics):
        rows = [[]]
        used = 0
        for badge in badges:
            label = badge.compact_label or badge.label
            width = metrics.horizontalAdvance(label) + 6
            if used and used + width > available_width:
                rows.append([])
                used = 0
            rows[-1].append((badge, label, used, width))
            used += width + 3
        return rows

    def _grid_tags(self, item_rect, badges, record):
        relation = ""
        rel = {}
        manual = None
        context = False
        if record is not None:
            manual = visible_override(record)
            context = record.asset.asset_id in self.parent().model().context_ids
            decision = record.decision
            relation = _card_relation(record)
            rel = record.quality_evidence.get("burst_v3", {})
            if not relation and decision.group_id is not None and decision.machine_rank is not None:
                prefix = "Máy chọn" if displayed_outcome(record) is True else "Nhóm"
                relation = f"{prefix} #{decision.machine_rank}"

        tags = card_tags.ordered_tags(badges, manual=manual, relation=relation,
                                      variant=rel.get("state") == "VARIANT", context=context)
        if not tags:
            return ()
        inner = self.image_rect(item_rect)
        metrics = QFontMetrics(self.tag_font, self.parent())
        result = []
        for badge, x, y, width in card_tags.pack_tags(tags, inner.width(), inner.height(), metrics.horizontalAdvance):
            box = QRect(inner.x() + x, inner.y() + y, width, card_tags.HEIGHT)
            space = max(0, width - 2 * card_tags.PAD)
            label = badge.compact_label if badge.code == "MORE" else badge.label
            if badge.code in ("MANUAL_KEEP", "MANUAL_REJECT") and metrics.horizontalAdvance(label) > space:
                label = "Giữ" if badge.code == "MANUAL_KEEP" else "Bỏ"
            result.append((badge, metrics.elidedText(label, Qt.TextElideMode.ElideRight, space), box))
        return tuple(result)

    def badge_layout(self, item_rect: QRect, issues, *, record=None):
        """Use the same text and box positions for painting, mouse and help."""
        if not self.parent().show_results:
            return ()
        badges = issue_badges(issues)
        if self.parent().display_mode == "GRID":
            return self._grid_tags(item_rect, badges, record)
        if not badges:
            return ()
        metrics = QFontMetrics(self.badge_font, self.parent())
        if self.parent().display_mode == "LIST":
            area = self.list_columns(item_rect)["badges"]
            rows = self._compact_badge_rows(badges, area.width(), metrics)
            if len(badges) == 1:
                badge = badges[0]
                full_width = metrics.horizontalAdvance(badge.label) + 6
                if full_width <= area.width():
                    rows = [[(badge, badge.label, 0, full_width)]]
            height = max(18, metrics.height() + 2)
            top = area.center().y() - (len(rows) * (height + 1) - 1) // 2
            return tuple((badge, label, QRect(area.x() + offset, top + line * (height + 1), width, height))
                         for line, row in enumerate(rows) for badge, label, offset, width in row)
        inner = self.image_rect(item_rect)
        left, top = self._badge_margins()
        width = inner.width() - left - 4
        if (metrics.height() <= 18
                and inner.height() - top - 5 >= len(badges) * 19
                and all(metrics.horizontalAdvance(badge.label) + 10 <= width for badge in badges)):
            y = inner.bottom() - 4 - len(badges) * 19
            return tuple((badge, badge.label, QRect(inner.x() + left, y + row * 19,
                                                     metrics.horizontalAdvance(badge.label) + 10, 18))
                         for row, badge in enumerate(badges))

        rows = self._compact_badge_rows(badges, width, metrics)
        height = max(18, metrics.height() + 2)
        y = inner.bottom() - 4 - len(rows) * (height + 1)
        x = inner.x() + left
        return tuple((badge, label, QRect(x + offset, y + row_index * (height + 1), size, height))
                     for row_index, row in enumerate(rows)
                     for badge, label, offset, size in row)

    def badge_at(self, item_rect, issues, point, *, record=None):
        return next((badge for badge, _, box in self.badge_layout(item_rect, issues, record=record)
                     if box.contains(point)), None)

    def helpEvent(self, event, view, option, index):
        if event.type() == QEvent.Type.ToolTip:
            record = index.model().get(index) if index.isValid() else None
            if view.display_mode == "GRID" and view.show_results and record is not None:
                layout = self.badge_layout(option.rect, index.model().signs(record), record=record)
                for badge, label, box in layout:
                    if box.contains(event.pos()) and label != badge.label:
                        QToolTip.showText(event.globalPos(), badge.label, view.viewport(), box)
                        return True
            QToolTip.hideText()
            return True
        return super().helpEvent(event, view, option, index)

    def invalidate(self, asset_id: str):
        for key in tuple(self.cache):
            if key[0] == asset_id:
                image = self.cache.pop(key)
                self._cache_bytes -= image.sizeInBytes()

    def image_key(self, item):
        original = self.parent().display_mode == "GRID" or displayed_outcome(item) is not False
        return item.asset.asset_id, original, hash(item.thumbnail_png)

    def display_image(self, item, row):
        key = self.image_key(item)
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        if key not in self.bad_png:
            self.decoder.request(key, row)
        return QImage()

    def _thumbnail_image(self, item: PhotoAnalysis) -> QImage:
        """Synchronous access for explicit requests outside viewport painting."""
        key = self.image_key(item)
        if key not in self.cache:
            image = decode(item.thumbnail_png, key[1])
            self.store_image(key, image)
            return image
        self.cache.move_to_end(key)
        return self.cache[key]

    def store_image(self, key, image):
        size = image.sizeInBytes()
        if image.isNull() or size > self.max_cache_bytes or self.max_cache_entries <= 0 or key in self.cache:
            return
        self.cache[key] = image
        self._cache_bytes += size
        self.trim_cache()

    def trim_cache(self):
        while self._cache_bytes > self.max_cache_bytes or len(self.cache) > self.max_cache_entries:
            _, evicted = self.cache.popitem(last=False)
            self._cache_bytes -= evicted.sizeInBytes()

    def sizeHint(self, option, index):
        grid = self.parent()
        if grid.display_mode == "GRID" and index.isValid():
            # QListView wraps when a cell's right edge reaches its layout boundary.
            width = grid.gallery_layout_width()
            target = max(80, self.card_width - (self.CARD_W - self.IMAGE_HEIGHT))
            size = grid.gallery_rows.size(index.row(), index.model().rowCount(), width, target,
                                          spacing=grid.spacing())
            return QSize(*size)
        if self.parent().display_mode == "LIST":
            view = self.parent()
            width = max(1, view.viewport().width() - 2 * view.spacing())
            badges_width = self.list_columns(QRect(0, 0, width, 70))["badges"].width()
            metrics = QFontMetrics(self.badge_font, view)
            rows = self._compact_badge_rows(issue_badges(ISSUE_ORDER), badges_width, metrics)
            height = max(self.card_height, 20 + len(rows) * (max(18, metrics.height() + 2) + 1))
            return QSize(width, height)
        return QSize(self.card_width, self.card_height)

    def paint(self, painter: QPainter, option, index):
        item: PhotoAnalysis | None = index.model().get(index)
        if item is None:
            return
        grid = self.parent()
        results = grid.show_results
        if (item.status == "PENDING" and not item.thumbnail_png
                and grid.viewport().rect().intersects(option.rect)):
            grid.thumbnailNeeded.emit(item.asset)
        painter.save()
        try:
            bounds = option.rect.adjusted(3, 3, -3, -3)
            list_mode = self.parent().display_mode == "LIST"
            compact = grid.display_mode == "GRID"
            if compact:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setPen(QColor("#34363D") if list_mode else Qt.PenStyle.NoPen)
            high_contrast = bool(self.parent().property("highContrastReview"))
            painter.setBrush(QColor("#000000" if high_contrast else "#202126" if list_mode else "#17181B"))
            if not compact:
                painter.drawRoundedRect(QRectF(bounds), 8, 8)
            inner = self.image_rect(option.rect)
            controls = self.card_action_rects(option.rect)
            if compact:
                card = inner.adjusted(0, 0, 0, CAPTION_HEIGHT)
                clip = QPainterPath()
                clip.addRoundedRect(QRectF(card), 8, 8)
                painter.setClipPath(clip, Qt.ClipOperation.IntersectClip)
            painter.fillRect(inner, QColor("#000000" if high_contrast else STUDIO.background if compact else "#101113"))
            target = None
            image = self.display_image(item, index.row()) if item.thumbnail_png else QImage()
            if grid._paint_rows is not None and grid.viewport().rect().intersects(option.rect):
                grid._paint_rows.append(index.row())
            if not image.isNull():
                scaled = image.size()
                scaled.scale(inner.size(), Qt.AspectRatioMode.KeepAspectRatio)
                target = QRect(inner.center().x() - scaled.width() // 2,
                               inner.center().y() - scaled.height() // 2,
                               scaled.width(), scaled.height())
                if compact:
                    target.moveCenter(inner.center())
                painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
                painter.drawImage(QRectF(target), image)
            else:
                painter.setPen(QColor("#FFFFFF" if high_contrast else "#AEB3BE"))
                placeholder = {
                    "PENDING": "Chưa phân tích",
                    "UNREADABLE": "Không đọc được",
                }.get(item.status, "Không có ảnh xem trước")
                if item.status == "UNSUPPORTED":
                    placeholder = raw_preview_label(item)
                history_status = grid.history_preview_status(item.asset.asset_id)
                if history_status is not None:
                    placeholder = history_status
                if item.thumbnail_png:
                    placeholder = ("Không tải được ảnh xem trước" if self.image_key(item) in self.bad_png
                                   else "Đang tải ảnh…")
                if compact:
                    placeholder = painter.fontMetrics().elidedText(
                        placeholder, Qt.TextElideMode.ElideRight, max(0, inner.width() - 4))
                painter.drawText(inner, Qt.AlignmentFlag.AlignCenter,
                                 "—" if list_mode and history_status is None else placeholder)
            if grid._history_paint_ids is not None and grid.viewport().rect().intersects(option.rect):
                # An invalid PNG is terminal too. Do not loop forever on its placeholder.
                complete = not image.isNull() or (bool(item.thumbnail_png) and self.image_key(item) in self.bad_png)
                grid._history_paint_ids.append((item.asset.asset_id, complete))

            owner = self.parent()
            hovered = (bool(option.state & QStyle.StateFlag.State_MouseOver)
                       or (getattr(owner, "_hover_row", None) is not None
                           and owner._hover_row == index.row()))
            if compact and hovered:
                # A stationary pointer can move to another row during scrolling.
                hovered = option.rect.contains(grid.viewport().mapFromGlobal(QCursor.pos()))
            focused = bool(option.state & QStyle.StateFlag.State_HasFocus)
            selected = bool(option.state & QStyle.StateFlag.State_Selected)
            marked = selected and not (list_mode or compact) and index.model().active_filter == "KEEP"
            if marked and target is not None:
                painter.fillRect(target, QColor(0, 0, 0, 38))
            # Source-fidelity: outer border describes decision/review state,
            # not the first issue badge color. All issues keep their own badges.
            outcome = displayed_outcome(item)
            review = needs_review(item)
            filters = index.model().filter_index if compact else None
            entry = filters.photos.get(item.asset.asset_id) if filters is not None else None
            reserve = entry is not None and entry.category == "RESERVE"
            corner_state = corner_result_state(
                reserve=reserve,
                review=review,
                outcome=outcome,
            )
            issue_set=set(item.decision.issues)
            border_type = source_border_kind(
                manual_kept=visible_override(item) is True,
                head_down_unreviewed=(
                    review or ("HEAD_DOWN_EYE" in issue_set and item.decision.override is None)
                ),
                duplicate_tab=(
                    index.model().active_filter == "REJECT"
                    and index.model().issue_filter == "DUPLICATE"
                ),
                machine_selected=(
                    item.decision.machine_rank is not None
                    and item.decision.auto_keep
                ),
                # Warnings (such as darkness) are separate from NAC_LOI.
                originally_error=bool(issue_set & {"BLUR", "EYES_CLOSED", "UNREADABLE"})
                and "MODEL_REVIEW_ONLY_NO_AUTO_REJECT" not in item.diagnostics,
                rejected=outcome is False,
            )
            colors = {"giu": "#8CD9B2", "xam": "#686F7B", "canh_bao": "#EAC589"}
            # Selection/focus rings must never fill over the thumbnail.
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if not results:
                border_type = None
            if not compact and (border_type or hovered):
                painter.setPen(QPen(QColor(colors.get(border_type, "#777D88")), 2))
                painter.drawRoundedRect(QRectF(bounds).adjusted(1, 1, -1, -1), 8, 8)
            if selected and not compact:
                painter.setPen(QPen(QColor("#FFD740" if high_contrast else "#EAC589"), 2))
                painter.drawRoundedRect(QRectF(bounds).adjusted(3, 3, -3, -3), 7, 7)
            keyboard_focus = focused and (high_contrast or bool(
                option.state & QStyle.StateFlag.State_KeyboardFocusChange))
            if focused and not compact:
                focus_color = "#FFD740" if high_contrast else "#9ACBFF"
                painter.setPen(QPen(QColor(focus_color), 2))
                painter.drawRoundedRect(QRectF(bounds).adjusted(5, 5, -5, -5), 7, 7)

            if compact and index.model().active_filter == "ALL" and corner_state is not None:
                self._paint_corner_result(painter, inner, corner_state)

            face_issues = set(item.decision.issues).intersection(
                {"BLUR", "EYES_CLOSED", "HEAD_DOWN_EYE", "EYE_UNCERTAIN"}
            )
            regions = defect_face_regions(item, face_issues) if results else []
            if face_issues and regions and target is not None:
                face_color = issue_badges(face_issues)[0].color
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(QColor(face_color), 2))
                for x, y, width, height in measured_face_rectangles(
                    issues=face_issues, face_regions=regions,
                    bounds=(target.x(), target.y(), target.width(), target.height())
                ):
                    painter.drawRect(QRectF(x, y, width, height))
            if results and target is not None:
                boxes = edge_boxes(item)
                if boxes:
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.setPen(QPen(QColor("#D99758"), 2, Qt.PenStyle.DashLine))
                    for x, y, width, height in boxes:
                        rect = QRectF(target.x() + x * target.width(),
                                      target.y() + y * target.height(),
                                      width * target.width(), height * target.height())
                        clipped = rect.intersected(QRectF(target))
                        if not clipped.isEmpty():
                            painter.drawRect(clipped)
            large_results = results and not (compact or list_mode)
            named_relation = _card_relation(item) if large_results else ""
            card_label = ""
            if large_results:
                if item.asset.asset_id in index.model().context_ids:
                    card_label = "Ảnh đối chiếu"
                elif review:
                    card_label = "Cần duyệt"
                elif visible_override(item) is not None:
                    card_label = "Bạn đã giữ" if item.decision.override else "Bạn đã bỏ"
                elif outcome is False:
                    card_label = "Bỏ"
                elif not named_relation and item.decision.group_id and item.decision.machine_rank is not None:
                    prefix = "Máy chọn" if outcome is True else "Nhóm"
                    card_label = f"{prefix} #{item.decision.machine_rank}"
            if card_label:
                tag = self.status_rect(option.rect, card_label)
                painter.setBrush(QColor("#000000" if high_contrast else "#40321e" if review else "#214037"))
                painter.setPen(QColor("#ffffff" if high_contrast else "#EAC589" if review else "#8CD9B2"))
                painter.drawRoundedRect(QRectF(tag), 4, 4)
                painter.setFont(QFont("Segoe UI Variable", 8, QFont.Weight.Bold))
                text_rect = tag.adjusted(6, 0, -6, 0)
                text = painter.fontMetrics().elidedText(
                    card_label, Qt.TextElideMode.ElideRight, text_rect.width()
                )
                painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text)

            if list_mode:
                self._paint_list_labels(painter, option.rect, item, selected, hovered or focused, high_contrast)

            if marked:
                painter.save()
                painter.setBrush(QColor("#EAC589"))
                painter.setPen(QColor("#191710"))
                painter.drawEllipse(QRectF(controls["select"]))
                painter.setFont(QFont("Segoe UI Variable", 10, QFont.Weight.Bold))
                painter.drawText(controls["select"], Qt.AlignmentFlag.AlignCenter, "✓")
                painter.restore()
            if compact and (selected or focused):
                if not hovered:
                    self._paint_selector(painter, controls["select"], selected)
            if hovered or (focused and not compact):
                painter.setBrush(QColor("#17181B"))
                painter.setPen(QColor("#F4F3F1"))
                chooser = controls["select"]
                if compact:
                    self._paint_selector(painter, chooser, selected)
                elif not list_mode and not marked:
                    painter.drawEllipse(QRectF(chooser))
                    if selected:
                        painter.drawText(chooser, Qt.AlignmentFlag.AlignCenter, "✓")
                expand = controls["expand"]
                painter.drawRoundedRect(QRectF(expand), 4, 4)
                painter.drawText(expand, Qt.AlignmentFlag.AlignCenter, "⤢")
                action = controls["keep"]
                offer_keep = outcome is not True
                painter.setBrush(QColor("#17382B" if offer_keep else "#40242A"))
                painter.setPen(QColor("#82C7A2" if offer_keep else "#D98282"))
                painter.drawRoundedRect(QRectF(action), 6, 6)
                painter.setPen(QColor("#FFFFFF"))
                painter.setFont(QFont("Segoe UI Variable", 9, QFont.Weight.DemiBold))
                painter.drawText(action, Qt.AlignmentFlag.AlignCenter,
                                 ("Giữ" if compact else "✓ Giữ") if offer_keep else "× Bỏ")

            painter.setFont(self.tag_font if compact else self.badge_font)
            for badge, label, pill in self.badge_layout(option.rect, index.model().signs(item), record=item):
                if compact:
                    self._paint_tag(painter, badge, label, pill, high_contrast)
                    continue
                painter.setPen(QColor(badge.color))
                painter.setBrush(QColor(23, 24, 27, 242))
                painter.drawRoundedRect(QRectF(pill), 4, 4)
                painter.drawText(pill.adjusted(3, 0, -3, 0),
                                 Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, label)

            if list_mode:
                return
            if named_relation:
                group_box = self.scene_caption_rect(option.rect)
                painter.setFont(QFont("Segoe UI Variable", 8, QFont.Weight.Medium))
                painter.setPen(QColor("#abe0c7"))
                label = painter.fontMetrics().elidedText(named_relation, Qt.TextElideMode.ElideRight, group_box.width())
                painter.drawText(group_box, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, label)
            if compact:
                self._paint_grid_caption(painter, inner, item.asset.path, selected, keyboard_focus,
                                         high_contrast, None)
                gold = "#FFD740" if high_contrast else STUDIO.accent
                edge = "#FFFFFF" if high_contrast else STUDIO.muted if hovered else STUDIO.edge
                thickness = 2 if selected else 1
                inset = thickness / 2
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(QColor(gold if selected else edge), thickness))
                painter.drawRoundedRect(QRectF(card).adjusted(inset, inset, -inset, -inset), 8, 8)
                return
            painter.setFont(QFont("Segoe UI Variable", 9, QFont.Weight.Medium))
            painter.setPen(QColor("#F4F3F1" if named_relation or not results or outcome is not False else "#AEB3BE"))
            caption = QRect(bounds.x() + 8, bounds.bottom() - (39 if named_relation else 31),
                            bounds.width() - 16, 24)
            text = QFontMetrics(painter.font()).elidedText(
                item.asset.path.name, Qt.TextElideMode.ElideMiddle,
                caption.width())
            painter.drawText(caption, Qt.AlignmentFlag.AlignVCenter |
                             Qt.AlignmentFlag.AlignLeft, text)
        finally:
            painter.restore()

    @staticmethod
    def _paint_selector(painter, box, selected):
        painter.save()
        painter.setBrush(QColor("#3B82F6" if selected else "#17181B"))
        painter.setPen(Qt.PenStyle.NoPen if selected else QPen(QColor("#ffffff"), 1))
        painter.drawEllipse(QRectF(box).adjusted(.5, .5, -.5, -.5) if not selected else QRectF(box))
        if selected:
            painter.translate(box.x() + 4, box.y() + 4)
            tick = QPainterPath()
            tick.moveTo(1.5, 8)
            tick.lineTo(6, 12.5)
            tick.lineTo(14.5, 3.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#ffffff"), 2.5, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPath(tick)
        painter.restore()

    def _paint_corner_result(self, painter, inner, state):
        size = CORNER_RESULT_ICON_SIZE
        icon = QRectF(inner.right() - size - 8, inner.top() + 8, size, size)
        self._result_icons[state].render(painter, icon)

    @staticmethod
    def _paint_tag(painter, badge, label, box, high_contrast):
        background = QColor(25, 29, 35, 230)
        if badge.code == "MORE":
            background = QColor("#35383e")
        elif badge.code in ("MANUAL_KEEP", "MANUAL_REJECT", "CONTEXT"):
            background = QColor("#214037")
        painter.setBrush(QColor("#000000") if high_contrast else background)
        painter.setPen(QColor("#ffffff" if high_contrast else badge.color))
        painter.drawRoundedRect(QRectF(box).adjusted(.5, .5, -.5, -.5), 5, 5)
        painter.drawText(box.adjusted(card_tags.PAD, 0, -card_tags.PAD, 0),
                         Qt.AlignmentFlag.AlignCenter, label)

    def _paint_grid_caption(self, painter, inner, path, selected, keyboard_focus, high_contrast, state):
        box = QRect(inner.left(), inner.bottom() + 1, inner.width(), CAPTION_HEIGHT)
        painter.save()
        painter.fillRect(box, QColor("#000000") if high_contrast else QColor(12, 14, 18, 230))
        if keyboard_focus:
            painter.setPen(QPen(QColor("#FFFFFF" if high_contrast else STUDIO.focus), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(box.adjusted(4, 2, -4, -4), 4, 4)
        font = QFont("Segoe UI Variable")
        font.setPixelSize(13)
        font.setWeight(QFont.Weight.DemiBold if selected else QFont.Weight.Medium)
        painter.setFont(font)
        gold = "#FFD740" if high_contrast else STUDIO.accent
        painter.setPen(QColor(gold if selected else "#FFFFFF" if high_contrast else "#E5E6EA"))
        text_box = box.adjusted(10, 0, -10, 0)
        stem = painter.fontMetrics().elidedText(path.stem, Qt.TextElideMode.ElideRight,
                                                max(0, text_box.width()))
        painter.drawText(text_box, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, stem)
        painter.restore()

    def scene_caption_rect(self, item_rect):
        if self.parent().display_mode == "GRID":
            inner = self.image_rect(item_rect)
            y = inner.bottom() - (self.status_height() if self.parent().show_results else 0) - 20
            return QRect(inner.left() + 3, y, inner.width() - 6, 17)
        bounds = item_rect.adjusted(3, 3, -3, -3)
        return QRect(bounds.left()+8, bounds.bottom()-18, max(1,bounds.width()-16), 17)

    def _paint_list_labels(self, painter, bounds, item, selected, interactive, high_contrast):
        columns = self.list_columns(bounds)
        align = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        decision = ("Ảnh đối chiếu" if item.asset.asset_id in self.parent().model().context_ids
                    else decision_label(item))
        results = self.parent().show_results
        if not results:
            decision = ""
        status = columns["decision"]
        provenance = ""
        if visible_override(item) is True:
            provenance = "Bạn đã giữ"
        elif (item.decision.override is None and displayed_outcome(item) is True
              and item.decision.machine_rank is not None):
            provenance = f"Máy chọn #{item.decision.machine_rank}"
        if not interactive and not provenance:
            status.moveTop(bounds.center().y() - status.height() // 2)
        for rect, text, point_size, color in (
            (columns["filename"], item.asset.path.name, 9, "#F4F3F1"),
            (columns["group"], _group_label(item) if results else "", 8, "#AEB3BE"),
            (status, decision, 8, {"Giữ lại": "#8CD9B2", "Cần duyệt": "#EAC589"}.get(decision, "#AEB3BE")),
        ):
            painter.setFont(QFont("Segoe UI Variable", point_size, QFont.Weight.Medium))
            painter.setPen(QColor("#ffffff" if high_contrast else color))
            label = painter.fontMetrics().elidedText(text, Qt.TextElideMode.ElideMiddle, rect.width())
            painter.drawText(rect, align, label)
        if results and provenance and not interactive:
            tag = QRect(status.x(), columns["keep"].y(), status.width(), 20)
            painter.setPen(QColor("#ffffff" if high_contrast else "#8CD9B2"))
            painter.setBrush(QColor("#22352e"))
            painter.drawRoundedRect(QRectF(tag), 4, 4)
            label = painter.fontMetrics().elidedText(provenance, Qt.TextElideMode.ElideRight, tag.width() - 6)
            painter.drawText(tag.adjusted(3, 0, -3, 0), align, label)
        chooser = columns["select"]
        painter.setPen(QColor("#EAC589" if selected else "#9ca7b5"))
        painter.setBrush(QColor("#EAC589") if selected else Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QRectF(chooser))
        if selected:
            painter.setPen(QColor("#201a10"))
            painter.drawText(chooser, Qt.AlignmentFlag.AlignCenter, "✓")


class PhotoMenu(QMenu):
    def __init__(self, title, parent):
        super().__init__(title, parent)
        self.setStyleSheet("""
            QMenu {background:#202126; color:#F4F3F1; border:1px solid #454850; padding:5px;}
            QMenu::item {padding:7px 16px; border-radius:5px;}
            QMenu::item:selected {background:#393127; color:#EAC589;}
            QMenu::item:disabled {color:#9FA5AF;}
            QMenu::separator {height:1px; background:#454850; margin:4px 8px;}
        """)

    def close_variant_menu(self):
        if self.isVisible() and any(action.data() == "variants" for action in self.actions()):
            self.close()

    def initStyleOption(self, option, action):
        super().initStyleOption(option, action)
        color = {"keep": "#8CD9B2", "reject": "#F09D9D", "variants": "#ffffff"}.get(action.data())
        if color and action.isEnabled():
            from PySide6.QtGui import QPalette
            for role in (QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText, QPalette.ColorRole.HighlightedText):
                option.palette.setColor(role, QColor(color))


class PhotoGrid(QListView):
    thumbnailNeeded = Signal(object)
    historyViewportPainted = Signal(int, object)
    displayModeChanged = Signal(str)
    batchRequested = Signal(str, str, object)
    keepRequested = Signal(str)
    keepOnlyRequested = Signal(str)
    rejectOnlyRequested = Signal(str)
    openRequested = Signal(str)
    detailsRequested = Signal(str)
    groupRequested = Signal(str)
    manualDecisionRequested = Signal(str,bool)
    issueRequested = Signal(str,str)

    def __init__(self, model: PhotoListModel, parent=None):
        super().__init__(parent)
        self.keep_only_keyboard = False
        self.variant_batch_ready = None
        self.setModel(model)
        self.display_mode = "GRID"
        self._history_generation = None
        self._history_paint_ids = None
        self._history_preview_errors = {}
        self._history_banner = QLabel("Đang mở kết quả đã lưu...", self.viewport())
        self._history_banner.setStyleSheet("background:#222b39;color:white;padding:8px;border-radius:4px")
        self._history_banner.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._history_banner.hide()
        self.show_results = True
        self._pressed_action = None
        self._hover_row: int | None = None
        self.card_delegate = PhotoCardDelegate(self)
        self._paint_rows = None
        self._scroll_position = None
        self._ahead = QTimer(self)
        self._ahead.setSingleShot(True)
        self._ahead.timeout.connect(self._warm_display)
        model.modelReset.connect(self._reset_display_requests)
        self._gallery_width = None
        self._gallery_resize_timer = QTimer(self)
        self._gallery_resize_timer.setSingleShot(True)
        self._gallery_resize_timer.setInterval(100)
        self._gallery_resize_timer.timeout.connect(self._commit_gallery_resize)
        self.gallery_rows = GalleryRows(
            lambda row: preview_ratio(model.get(model.index(row, 0))),
            self.card_delegate.minimum_image_height,
        )
        model.modelAboutToBeReset.connect(self.gallery_rows.reset)
        model.rowsAboutToBeInserted.connect(self._gallery_rows_changing)
        model.rowsAboutToBeRemoved.connect(self._gallery_rows_changing)
        model.dataChanged.connect(self._gallery_data_changed)
        self.setItemDelegate(self.card_delegate)
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setFlow(QListView.Flow.LeftToRight)
        self.setWrapping(True)
        self.setMovement(QListView.Movement.Static)
        self.setResizeMode(QListView.ResizeMode.Fixed)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setUniformItemSizes(False)
        self.setGridSize(QSize())
        self.setSpacing(GRID_SPACING)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.viewport().installEventFilter(self)
        self.setSelectionMode(QListView.SelectionMode.ExtendedSelection)
        self._selected_asset_ids: set[str] = set()
        self._restoring_selection = False
        self.selectionModel().selectionChanged.connect(self._remember_selection)
        model.modelAboutToBeReset.connect(self._begin_selection_reset)
        model.modelReset.connect(self._restore_selection)
        self.setStyleSheet(
            f"QListView {{background:{STUDIO.background}; border:0; outline:none;}}"
            "QScrollBar:vertical {background:#111319; width:10px;}"
            "QScrollBar::handle:vertical {background:#434751; border-radius:4px;}"
        )
        self.doubleClicked.connect(self._double_click)

    def set_history_tracking(self, generation):
        if generation is None or generation != self._history_generation:
            self._history_preview_errors.clear()
        self._history_generation = generation
        self.viewport().update()

    def set_history_preview_status(self, asset_id, status):
        self._history_preview_errors[asset_id] = status
        index = self.model().visible_index(asset_id)
        if index.isValid():
            self.viewport().update(self.visualRect(index))

    def history_preview_status(self, asset_id):
        status = self._history_preview_errors.get(asset_id)
        if status == "STALE":
            return "Tệp nguồn đã thay đổi"
        if status == "UNAVAILABLE":
            return "Không tải được ảnh xem trước"
        if self._history_generation is not None:
            return "Đang tải ảnh xem trước…"
        return None

    def set_history_loading(self, loading):
        self.setEnabled(not loading)
        if loading:
            self._history_banner.adjustSize()
            self._history_banner.move(8, 8)
            self._history_banner.raise_()
            self._history_banner.show()
        else:
            self._history_banner.hide()

    def history_visible_ids(self):
        # Layout has already executed when called from the queued paint slot.
        viewport = self.viewport().rect()
        return tuple(self.model().get(index).asset.asset_id
                     for row in range(self.model().rowCount())
                     if self.visualRect(index := self.model().index(row, 0)).intersects(viewport))

    def _reset_display_requests(self):
        self._ahead.stop()
        self._scroll_position = None
        self.card_delegate.decoder.pending.clear()
        self.card_delegate.decoder.warm.clear()
        self.card_delegate.bad_png.clear()

    def _warm_display(self):
        delegate = self.card_delegate
        # Reserve most of the cache for visible rows, including on low-memory PCs.
        average = delegate._cache_bytes // max(1, len(delegate.cache))
        limit = min(32, delegate.max_cache_bytes // (4 * max(1, average)))
        for row in self._ahead_rows[:limit]:
            if not 0 <= row < self.model().rowCount():
                break
            item = self.model().get(self.model().index(row, 0))
            if item is not None and item.thumbnail_png:
                key = delegate.image_key(item)
                if key not in delegate.cache and key not in delegate.bad_png:
                    delegate.decoder.request(key, row, ahead=True)

    def paintEvent(self, event):
        position = self.verticalScrollBar().value()
        previous = self._scroll_position
        if previous != position:
            # A scroll can repaint just the newly exposed strip. Retain
            # pending rows in the overlapping part of the viewport.
            self._ahead.stop()
            decoder = self.card_delegate.decoder
            decoder.warm.clear()
            for key, row in tuple(decoder.pending.items()):
                if not self.viewport().rect().intersects(self.visualRect(self.model().index(row, 0))):
                    decoder.pending.pop(key)
            self._scroll_position = position
        self.card_delegate.decoder.refresh_budget()
        self._paint_rows = []
        generation = self._history_generation
        self._history_paint_ids = [] if generation is not None else None
        try:
            super().paintEvent(event)
            ids = tuple(dict.fromkeys(self._history_paint_ids or ()))
            if self._paint_rows and previous != position:
                step = -1 if previous is not None and position < previous else 1
                edge = min(self._paint_rows) if step < 0 else max(self._paint_rows)
                self._ahead_rows = range(edge + step, edge + 33 * step, step)
                self._ahead.start(65)
        finally:
            self._paint_rows = None
            self._history_paint_ids = None
        if generation is not None:
            self.historyViewportPainted.emit(generation, ids)

    def gallery_layout_width(self):
        # QListView reserves one leading/trailing spacing around IconMode rows.
        # Include those margins so justified cards end flush instead of wrapping
        # the last card early when the zoom step or viewport changes.
        if self._gallery_width is None:
            self._gallery_width = max(1, self.viewport().width() - 2 * self.spacing() - 1)
        return self._gallery_width

    def resizeEvent(self, event):
        super().resizeEvent(event)
        timer = getattr(self, "_gallery_resize_timer", None)
        if timer is not None and self.display_mode == "GRID":
            width = max(1, self.viewport().width() - 2 * self.spacing() - 1)
            if self._gallery_width is None:
                self._gallery_width = width
            elif width != self._gallery_width:
                timer.start()
            else:
                timer.stop()

    def _commit_gallery_resize(self):
        if self.display_mode != "GRID":
            return
        width = max(1, self.viewport().width() - 2 * self.spacing() - 1)
        if width == self._gallery_width:
            return
        self._gallery_width = width
        self.doItemsLayout()
        self.viewport().update()

    def _gallery_rows_changing(self, parent, first, last):
        self.gallery_rows.invalidate(first)

    def _gallery_data_changed(self, first, last, roles):
        if self.display_mode == "GRID" and self.gallery_rows.changed(first.row(), last.row()):
            self.scheduleDelayedItemsLayout()

    def _remember_selection(self, selected: QItemSelection, deselected: QItemSelection):
        if self._restoring_selection:
            return
        model = self.model()
        for index in deselected.indexes():
            record = model.get(index)
            if record is not None:
                self._selected_asset_ids.discard(record.asset.asset_id)
        for index in selected.indexes():
            record = model.get(index)
            if record is not None:
                self._selected_asset_ids.add(record.asset.asset_id)

    def _begin_selection_reset(self):
        self._pressed_action = None
        self._hover_row = None
        self._restoring_selection = True
        self._reset_anchor = self.currentIndex().data(Qt.ItemDataRole.UserRole)

    def _restore_selection(self):
        model = self.model()
        # Hidden selections survive filtering. Removed assets do not survive a source change.
        self._selected_asset_ids.intersection_update(model.asset_ids())
        selection = QItemSelection()
        if self._selected_asset_ids:
            for row, record_index in enumerate(model.visible):
                if model.analyses[record_index].asset.asset_id in self._selected_asset_ids:
                    index = model.index(row, 0)
                    selection.select(index, index)
            self.selectionModel().select(selection, QItemSelectionModel.SelectionFlag.Select)
        anchor = model.visible_index(self._reset_anchor)
        if anchor.isValid():
            self.selectionModel().setCurrentIndex(anchor, QItemSelectionModel.SelectionFlag.NoUpdate)
        self._restoring_selection = False

    def set_display_mode(self, mode: str):
        """Three native QListView layouts share one virtual model."""
        if mode not in ("GRID", "LARGE", "LIST"):
            raise ValueError("INVALID_VIEW_MODE")
        self._gallery_resize_timer.stop()
        self.display_mode = mode
        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOn if mode == "GRID" else Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setResizeMode(QListView.ResizeMode.Fixed if mode == "GRID" else QListView.ResizeMode.Adjust)
        self._gallery_width = None
        self.setUniformItemSizes(mode != "GRID")
        self.setSpacing(GRID_SPACING if mode == "GRID" else 4)
        if mode == "LIST":
            self.setViewMode(QListView.ViewMode.ListMode)
            self.setFlow(QListView.Flow.TopToBottom)
            self.setWrapping(False)
            self.card_delegate.set_card_size(720, 70)
            self.setGridSize(QSize())
        else:
            self.setViewMode(QListView.ViewMode.IconMode)
            self.setFlow(QListView.Flow.LeftToRight)
            self.setWrapping(True)
            width, height = (308, 345) if mode == "LARGE" else (194, 231)
            self.card_delegate.set_card_size(width, height)
            self.setGridSize(QSize() if self.display_mode == "GRID" else QSize(width, self.card_delegate.card_height))
        self.doItemsLayout()
        self.viewport().update()

        self.displayModeChanged.emit(mode)

    def clearSelection(self):
        self._selected_asset_ids.clear()
        super().clearSelection()

    def set_show_results(self, shown: bool):
        """Toggle presentation without resetting the model or requesting source pixels."""
        shown = bool(shown)
        if self.show_results != shown:
            self.show_results = shown
            if not shown:
                QToolTip.hideText()
            self.viewport().update()

    def set_thumbnail_size(self, width: int):
        if self.display_mode == "LIST":
            return
        width = max(130, min(420, int(width)))
        height = round(width * 1.18)
        self._gallery_resize_timer.stop()
        if self.display_mode == "GRID":
            self._gallery_width = max(1, self.viewport().width() - 1)
        self.card_delegate.set_card_size(width, height)
        self.setGridSize(QSize() if self.display_mode == "GRID" else QSize(width, self.card_delegate.card_height))
        self.doItemsLayout()
        self.viewport().update()

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()
        if key == Qt.Key.Key_Menu or (
            key == Qt.Key.Key_F10 and modifiers == Qt.KeyboardModifier.ShiftModifier
        ):
            if self._show_card_keyboard_menu():
                event.accept()
                return
        if modifiers in (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.KeypadModifier):
            record = self.model().get(self.currentIndex())
            if key == Qt.Key.Key_Delete:
                if (self.keep_only_keyboard and record is not None and not event.isAutoRepeat()
                        and review_shortcut_allowed(self)):
                    self.rejectOnlyRequested.emit(record.asset.asset_id)
                event.accept()
                return
            if key == Qt.Key.Key_Escape:
                self._pressed_action = None
                self.clearSelection()
                event.accept()
                return
            if record is not None and key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
                if not event.isAutoRepeat():
                    signal = self.openRequested
                    if key == Qt.Key.Key_Space:
                        signal = self.keepOnlyRequested if self.keep_only_keyboard else self.keepRequested
                        if modifiers != Qt.KeyboardModifier.NoModifier or not review_shortcut_allowed(self):
                            event.accept()
                            return
                    signal.emit(record.asset.asset_id)
                event.accept()
                return
        super().keyPressEvent(event)

    def _context_target(self, target):
        selection = self.selectionModel()
        flags = QItemSelectionModel.SelectionFlag
        if not selection.isSelected(target):
            self.clearSelection()
            selection.setCurrentIndex(target, flags.ClearAndSelect)
        else:
            selection.setCurrentIndex(target, flags.NoUpdate)

    def _batch_menu(self, menu, index):
        model = self.model()
        category = model.active_filter
        if category not in BATCH_ACTIONS or not self.selectionModel().isSelected(index):
            return False
        ids = frozenset(model.get(i).asset.asset_id for i in self.selectedIndexes())
        if len(ids) < 2:
            return False
        header = menu.addAction(f"Đã chọn {len(ids)} ảnh")
        header.setEnabled(False)
        menu.addSeparator()
        labels = {"keep": "Giữ ảnh", "reject": "Bỏ ảnh", "variants": "Tắt biến thể khác",
                  "moments": "Tắt cùng khoảnh khắc"}
        for key in BATCH_ACTIONS[category]:
            if key in {"variants", "moments"} and model.filter_index is None:
                continue
            action = menu.addAction(labels[key])
            action.setData(key)
            if key in {"variants", "moments"}:
                menu.setToolTipsVisible(True)
                ready = self.variant_batch_ready is None or self.variant_batch_ready()
                current = model.excluded_keep_keys
                mask_fn = batch_variant_mask if key == "variants" else batch_moment_mask
                enabled = ready and mask_fn(model.filter_index, category, ids, current) != current
                action.setEnabled(enabled)
                if not ready:
                    action.setToolTip("Chờ phiên lọc sẵn sàng để tắt biến thể.")
                elif not enabled:
                    action.setToolTip(("Không có biến thể Đạt hợp lệ trong vùng chọn."
                                       if key == "variants" else
                                       "Không có ảnh cùng khoảnh khắc Đạt hợp lệ trong vùng chọn."))
                else:
                    action.setToolTip(("Chỉ loại biến thể Đạt đã chọn khỏi COPY. Giữ nguyên quyết định."
                                       if key == "variants" else
                                       "Chỉ loại ảnh cùng khoảnh khắc Đạt đã chọn khỏi COPY. Giữ nguyên quyết định."))
            action.triggered.connect(
                lambda checked=False, value=key: self.batchRequested.emit(category, value, ids))
        return True

    def contextMenuEvent(self, event):
        if event.reason() == QContextMenuEvent.Reason.Mouse:
            target = self.indexAt(event.pos())
            if target.isValid():
                self._context_target(target)
            else:
                return
        if self._show_card_keyboard_menu():
            event.accept()
            return
        super().contextMenuEvent(event)

    def _show_card_keyboard_menu(self) -> bool:
        index = self.currentIndex()
        record = self.model().get(index)
        if record is None:
            return False
        menu = self.findChild(QMenu, "photoKeyboardMenu")
        if menu is None:
            menu = PhotoMenu("Thao tác với ảnh", self)
            menu.setObjectName("photoKeyboardMenu")
            self.model().modelAboutToBeReset.connect(menu.close_variant_menu)
        elif menu.isVisible():
            return True
        else:
            menu.clear()
            menu.setToolTipsVisible(False)

        asset_id = record.asset.asset_id
        if self._batch_menu(menu, index):
            menu.popup(self.viewport().mapToGlobal(self.visualRect(index).center()))
            return True
        menu.addAction("Mở ảnh").triggered.connect(lambda: self.openRequested.emit(asset_id))
        pending = record.status == "PENDING" and record.decision.override is None
        keep_label = "Bỏ ảnh" if displayed_outcome(record) is True else "Giữ ảnh"
        menu.addAction(keep_label).triggered.connect(lambda: self.keepRequested.emit(asset_id))
        if pending:
            menu.addAction("Bỏ ảnh chưa phân tích").triggered.connect(
                lambda: self.manualDecisionRequested.emit(asset_id, False)
            )
        group_id = record.decision.group_id
        if group_id is not None:
            menu.addAction("Xem nhóm trùng").triggered.connect(
                lambda: self.groupRequested.emit(asset_id if record.quality_evidence.get("burst_v3") else group_id)
            )
        if self.model()._has_links:
            peers, related = review_order(self.model().analyses, lambda row: row is record)
            for peer in peers:
                if peer.asset.asset_id in related:
                    name = peer.quality_evidence.get("burst_v3", {}).get("display_name") or str(peer.asset.path)
                    menu.addAction("So với " + name).triggered.connect(
                        lambda _checked=False, key=peer.asset.asset_id: self.openRequested.emit(key))
        for badge in issue_badges(self.model().signs(record)):
            menu.addAction("Xem bằng chứng " + badge.label).triggered.connect(
                lambda _checked=False, code=badge.code: self.issueRequested.emit(asset_id, code)
            )
        menu.popup(self.viewport().mapToGlobal(self.visualRect(index).center()))
        return True

    def _double_click(self, index):
        record = self.model().get(index)
        if record is not None:
            self.openRequested.emit(record.asset.asset_id)

    def _issue_at(self, index: QModelIndex, pos) -> str | None:
        """Hit-test the same badge boxes drawn by the delegate."""
        record = self.model().get(index)
        if record is None:
            return None
        badge = self.card_delegate.badge_at(self.visualRect(index), self.model().signs(record), pos, record=record)
        return badge.code if badge is not None else None

    def _hit_card_action(self, index: QModelIndex, pos) -> str | None:
        """Keep click geometry in sync with the delegate; no invisible controls."""
        record = self.model().get(index)
        if record is None:
            return None
        controls = self.card_delegate.card_action_rects(self.visualRect(index))
        if controls["select"].contains(pos):
            return "select"
        if controls["expand"].contains(pos):
            return "expand"
        if self.display_mode == "GRID":
            if controls["keep"].contains(pos):
                return "keep"
            issue = self._issue_at(index, pos)
            if issue == "MORE":
                return "details"
            if issue in ("GROUP", "POSE"):
                return "group"
            if issue is not None:
                return "issue:" + issue
            return None
        if self.show_results and record.decision.group_id and relation_label(record):
            zone = controls["group"] if self.display_mode == "LIST" else self.card_delegate.scene_caption_rect(self.visualRect(index))
            if zone.contains(pos):
                return "group"
        if (self.show_results and record.decision.group_id is not None and not relation_label(record) and
                record.decision.machine_rank is not None and
                (controls["group"] if self.display_mode == "LIST" else
                 self.card_delegate.status_rect(self.visualRect(index),
                     ("Máy chọn" if displayed_outcome(record) is True else "Nhóm") +
                     f" #{record.decision.machine_rank}")).contains(pos)):
            return "group"
        if controls["keep"].contains(pos):
            return "keep"
        issue = self._issue_at(index,pos)
        if issue is not None:
            return "issue:"+issue
        return None

    def _set_hover_position(self, point):
        index = self.indexAt(point) if point is not None else QModelIndex()
        row = index.row() if index.isValid() else None
        if row != self._hover_row:
            previous = self._hover_row
            self._hover_row = row
            for changed in (previous, row):
                if changed is not None:
                    self.viewport().update(self.visualRect(self.model().index(changed, 0)))

    def eventFilter(self, watched, event):
        if watched is self.viewport():
            if event.type() == QEvent.Type.MouseMove:
                self._set_hover_position(event.position().toPoint())
            elif event.type() == QEvent.Type.Leave:
                self._set_hover_position(None)
        return super().eventFilter(watched,event)

    def focusOutEvent(self, event):
        self._pressed_action = None
        super().focusOutEvent(event)

    def _cancel_dragged_action(self, point):
        # A drag may return to the original button before release.
        if self._pressed_action is not None:
            origin = self._pressed_action[-1]
            if (point - origin).manhattanLength() >= QApplication.startDragDistance():
                self._pressed_action = None

    def mouseMoveEvent(self, event):
        self._cancel_dragged_action(event.position().toPoint())
        super().mouseMoveEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self.display_mode == "GRID" and event.button() == Qt.MouseButton.LeftButton:
            point = event.position().toPoint()
            if self._hit_card_action(self.indexAt(point), point) in ("details", "select"):
                event.accept()
                return
        super().mouseDoubleClickEvent(event)

    def leaveEvent(self, event):
        self._set_hover_position(None)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        self._pressed_action = None
        if event.button() == Qt.MouseButton.RightButton:
            target = self.indexAt(event.position().toPoint())
            if target.isValid():
                self._context_target(target)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            index = self.indexAt(event.position().toPoint())
            action = self._hit_card_action(index, event.position().toPoint())
            if action:
                record = self.model().get(index)
                self._pressed_action = (
                    action, record.asset.asset_id,
                    record.asset.asset_id if record.quality_evidence.get("burst_v3") else record.decision.group_id,
                    event.position().toPoint(),
                )
                if action == "select":
                    self.selectionModel().select(
                        index, QItemSelectionModel.SelectionFlag.Toggle
                    )
                    self.viewport().update(self.visualRect(index))
                event.accept()
                return
        super().mousePressEvent(event)

    def _pending_context_menu(self, point):
        index = self.indexAt(point)
        record = self.model().get(index)
        if record is None or record.status != "PENDING":
            return
        menu = PhotoMenu("Ảnh chưa phân tích", self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose,True)
        reject = menu.addAction("Bỏ ảnh chưa phân tích")
        reject.triggered.connect(
            lambda _checked=False,asset_id=record.asset.asset_id:
            self.manualDecisionRequested.emit(asset_id,False)
        )
        self._pending_menu = menu
        menu.aboutToHide.connect(lambda: setattr(self,"_pending_menu",None))
        # Do not use QMenu.exec(): a blocking context menu can freeze Qt tests
        # and interfere with queued analysis progress events.
        menu.popup(self.viewport().mapToGlobal(point))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            if len(self.selectedIndexes()) <= 1:
                self._pending_context_menu(event.position().toPoint())
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self._pressed_action:
            self._cancel_dragged_action(event.position().toPoint())
            if self._pressed_action is None:
                event.accept()
                return
            action, asset_id, group_id, _ = self._pressed_action
            self._pressed_action = None
            index = self.indexAt(event.position().toPoint())
            record = self.model().get(index)
            if (record is not None and record.asset.asset_id == asset_id and
                    self._hit_card_action(index,event.position().toPoint()) == action):
                if action == "keep":
                    self.keepRequested.emit(asset_id)
                elif action == "expand":
                    self.openRequested.emit(asset_id)
                elif action == "details":
                    QToolTip.hideText()
                    self.detailsRequested.emit(asset_id)
                elif action == "group" and group_id is not None:
                    self.groupRequested.emit(group_id)
                elif action.startswith("issue:"):
                    self.issueRequested.emit(asset_id,action.split(":",1)[1])
            event.accept()
            return
        super().mouseReleaseEvent(event)
