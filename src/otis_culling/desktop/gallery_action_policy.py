"""Rules scoped to the Studio result toolbar, independent of Qt."""
import re

from ..core import record_outcome
from .review_filters import select_export_records


def actions_available(workers, display_workers, *, blocked):
    """Only specific display handles may be ignored, never a worker class."""
    return not blocked and all(
        any(worker is display for display in display_workers) for worker in workers
    )


def run_refilter(window, *, idle, wait, confirm):
    """Recheck the original request after every nested UI loop."""
    def scope():
        return (window._active_catalog_run_id, window._live_generation, window._history_generation,
                window._selected_source_roots(), window.settings.source_mode)

    expected = scope()

    def ready():
        return (idle() and window.analysis_finished and window._has_selected_sources()
                and window._selected_source_matches_run() and scope() == expected)

    if not wait() or not ready():
        return False
    can_reuse = (window._active_catalog_run_id is not None
                 and len(window._preview_assets) == len(window.model.analyses))
    # Only False requests full analysis. None means validation failed or was cancelled.
    if can_reuse and window.refilter_saved_run() is not False:
        return True
    if not ready() or not confirm() or not ready():
        return False
    from ..diagnostics.delivery_patch import saved_fresh_token
    # Reanalysis of an isolated run remains isolated.
    window.start_analysis(fresh=bool(saved_fresh_token(window.model.analyses)))
    return True


def nearest_asset(previous, visible):
    """Prefer the same camera prefix and closest frame number, then name."""
    def parts(asset):
        stem = asset.path.stem.casefold()
        match = re.fullmatch(r"(.*?)([0-9]+)", stem)
        return (match[1], int(match[2])) if match else (stem, 0)

    prefix, number = parts(previous)

    def distance(asset):
        other, frame = parts(asset)
        common = 0
        for a, b in zip(prefix, other):
            if a != b:
                break
            common += 1
        return (other != prefix, -common, abs(number - frame), other, frame,
                asset.relative_path.casefold(), asset.asset_id)

    closest = min(visible, key=distance, default=None)
    return closest.asset_id if closest else None


def validate_keep_scope(catalog, gallery, *, expected_ids, excluded, current_excluded, stale):
    if current_excluded != excluded:
        raise ValueError("Tag xuất ảnh đã thay đổi. Hãy đóng và mở lại kế hoạch sao chép.")
    for records in (catalog, gallery):
        if any(record_outcome(row) is True and stale(row) for row in records):
            raise ValueError("Có ảnh Đạt đã thay đổi. Hãy phân tích lại trước khi chuyển.")
        # Compare IDs, not counts: a replacement can leave the total unchanged.
        selected = select_export_records(records, keep=True, excluded_keys=excluded)
        if frozenset(row.asset.asset_id for row in selected) != expected_ids:
            raise ValueError("Tập ảnh Đạt đã thay đổi. Hãy đóng và mở lại kế hoạch sao chép.")
