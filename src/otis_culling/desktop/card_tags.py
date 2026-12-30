"""Presentation only. Keep the original issue codes for evidence and filtering."""
from dataclasses import replace
from typing import NamedTuple

from .issue_presentation import IssueBadge


HEIGHT, GAP, INSET, PAD = 20, 4, 8, 6
_MANUAL = ("MANUAL_KEEP", "MANUAL_REJECT")
_GROUPS = (
    _MANUAL,
    ("UNREADABLE", "RAW_UNSUPPORTED", "UNSUPPORTED"),
    ("EYES_CLOSED", "POSED_CLOSED_EYES"),
    ("BLUR", "MOTION_BLUR", "BLUR_SUSPECTED_GLOBAL"),
    ("FACE_REGION_UNCERTAIN", "FACE_NOT_VISIBLE", "FACE_CHECK_UNAVAILABLE",
     "AWAY_FROM_CAMERA", "HEAD_DOWN_EYE", "EYE_UNCERTAIN", "TURNED_AWAY"),
    ("TILT_WARNING", "DARK_IMAGE"),
    ("DUPLICATE", "SAME_MOMENT", "CONFIRMED_DUPLICATE"),
    ("VARIANT",),
    ("POSE", "COORDINATED_POSE", "CAUTIOUS_POSE_REVIEW"),
    ("GROUP", "REPRESENTATIVE", "REPRESENTATIVE_MOMENT", "REVIEW_PAIR", "SIMILAR_REVIEW"),
)
_ORDER = {code: (i, j) for i, group in enumerate(_GROUPS) for j, code in enumerate(group)}
_STATES = {"Bỏ", "Đạt", "Giữ", "Cần duyệt", "Dự phòng"}


def ordered_tags(badges, *, manual=None, relation="", variant=False, context=False):
    items = {badge.code: badge for badge in badges}
    if manual is not None:
        for code in _MANUAL:
            items.pop(code, None)
        code = "MANUAL_KEEP" if manual else "MANUAL_REJECT"
        items[code] = IssueBadge(code, "Bạn đã giữ" if manual else "Bạn đã bỏ", "#8CD9B2")
    if relation:
        code = "POSE" if variant else "GROUP"
        items[code] = IssueBadge(code, relation, "#abe0c7")
    if context:
        items["CONTEXT"] = IssueBadge("CONTEXT", "Ảnh đối chiếu", "#8CD9B2")

    result = []
    seen = set()
    for code in sorted(items, key=lambda c: (_ORDER.get(c, (len(_GROUPS), 0)), c)):
        badge = items[code]
        prefix, separator, suffix = badge.label.partition(" · ")
        if separator and (prefix in _STATES or prefix in seen):
            badge = replace(badge, label=suffix[:1].upper() + suffix[1:])
        if badge.label and badge.label not in _STATES and badge.label not in seen:
            result.append(badge)
            seen.add(badge.label)
    return tuple(result)


class TagBox(NamedTuple):
    badge: IssueBadge
    x: int
    y: int
    width: int


def pack_tags(tags, width, height, measure):
    """Pack from the left, then anchor the finished rows above the filename."""
    available = width - 2 * INSET
    rows = min(3, (height * 35 // 100 - INSET + GAP) // (HEIGHT + GAP))
    if not tags or rows < 1 or available <= 0:
        return ()
    boxes = []
    x = row = 0
    for tag in tags:
        size = min(available, measure(tag.label) + 2 * PAD)
        if x + size > available:
            if row + 1 == rows:
                break
            row += 1
            x = 0
        boxes.append(TagBox(tag, x, row * (HEIGHT + GAP), size))
        x += size + GAP

    if len(boxes) < len(tags):
        # Recompute the count when making room crosses a digit boundary.
        last_y = row * (HEIGHT + GAP)
        while True:
            label = f"+{len(tags) - len(boxes)}"
            size = min(available, measure(label) + 2 * PAD)
            last = boxes[-1] if boxes and boxes[-1].y == last_y else None
            x = last.x + last.width + GAP if last else 0
            if x + size <= available:
                break
            # Keep a readable start of the first reason on this line.
            # The grid's 96px minimum also fits the short manual label.
            if last.x == 0 and available - size - GAP >= 2 * PAD + measure("…"):
                x = available - size
                boxes[-1] = last._replace(width=x - GAP)
                break
            boxes.pop()
        hidden = "\n".join(tag.label for tag in tags[len(boxes):])
        boxes.append(TagBox(IssueBadge("MORE", hidden, "#dddddd", label), x, last_y, size))

    top = height - INSET - HEIGHT - row * (HEIGHT + GAP)
    return tuple(TagBox(b.badge, b.x + INSET, b.y + top, b.width) for b in boxes)
