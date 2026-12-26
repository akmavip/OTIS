"""Boost toggle migration + planner mapping (owner 2026-12-26).

One "Boost tốc độ lọc ảnh" toggle replaces the auto + max-resources
checkboxes. Migration must not surprise existing users: only legacy
both-on becomes Boost on; fresh settings default Boost on.
"""
from otis_culling.desktop.general_settings import boost_to_legacy, resolve_boost
from otis_culling.performance.perf_planner import plan_lanes

GIB = 1024 ** 3


def test_migration_matrix():
    assert resolve_boost({}) is True  # fresh install: default on
    assert resolve_boost({"auto": True, "max_resources": True}) is True
    assert resolve_boost({"auto": True, "max_resources": False}) is False
    assert resolve_boost({"auto": False, "max_resources": True}) is False
    assert resolve_boost({"auto": False, "max_resources": False}) is False
    # Partial legacy state follows the old defaults (auto on, max off).
    assert resolve_boost({"auto": True}) is False
    assert resolve_boost({"max_resources": True}) is True
    # QSettings INI may hand back strings.
    assert resolve_boost({"auto": "true", "max_resources": "true"}) is True
    assert resolve_boost({"auto": "true", "max_resources": "false"}) is False
    # Explicit new key wins over legacy keys.
    assert resolve_boost({"boost": False, "auto": True, "max_resources": True}) is False
    assert resolve_boost({"boost": True, "auto": False, "max_resources": False}) is True
    assert resolve_boost({"boost": "false"}) is False


def test_boost_maps_to_measured_planner_modes():
    assert boost_to_legacy(True) == (True, True)
    assert boost_to_legacy(False) == (True, False)
    # Owner PC shape (14 cores / 28 logical): on = max 8 lanes, off = balanced 6.
    on = plan_lanes(16 * GIB, 14 * GIB, 14, GIB, GIB, mode="max", logical=28)
    off = plan_lanes(16 * GIB, 14 * GIB, 14, GIB, GIB, mode="balanced", logical=28)
    assert on.workers == 8
    assert off.workers == 6


def test_settings_dialog_has_single_boost_toggle():
    import pathlib

    source = pathlib.Path(
        "src/otis_culling/desktop/general_settings.py").read_text(encoding="utf-8")
    assert "Boost tốc độ lọc ảnh" in source
    assert "Tự động tối ưu theo cấu hình máy" not in source
    assert "gsBoostHint" not in source
    assert "Tối ưu hiệu năng tự động" not in source
    assert "Tăng tốc lọc ảnh (mục tiêu khoảng 70% CPU)" not in source
