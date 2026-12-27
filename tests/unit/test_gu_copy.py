"""Detached custom delivery recipes, without Qt or owner data."""
from contextlib import closing
from copy import deepcopy
import sqlite3

import pytest

from otis_culling.core import CullingSettings, _v10_delivery_profile
from otis_culling.domain.settings import DELIVERY_DEFAULTS, validate_decision_policy
from otis_culling.otis_profiles import (
    DELIVERY_FIELDS, FACTORY, ProfileStore, can_add_delivery, delivery_enabled,
    enable_raw_quality_revision, factory_snapshot, mode_key, saved_profile_title, snapshot_settings,
)


@pytest.mark.parametrize("mode,label", [("cautious", "Thận trọng"), ("less_review", "Ít duyệt")])
def test_saved_profile_title_after_reopen(tmp_path, mode, label):
    path = tmp_path / "profiles.db"
    with closing(sqlite3.connect(path)) as db:
        store = ProfileStore(db, CullingSettings(), enable_shoot_v4=True)
        key = store.save(store.snapshot(FACTORY, mode), "Ảnh thử", copy=True)
        store.set_default(key, mode)
        frozen = store.snapshot(key, mode)

    with closing(sqlite3.connect(path)) as db:
        store = ProfileStore(db, CullingSettings(), enable_shoot_v4=True)
        assert store.default() == (key, mode)
        saved = store.snapshot(*store.default())
        assert saved["mode"] == "less_review"
        assert saved_profile_title(saved) == f"Ảnh thử · Bản lưu 1 · {label}"
        assert saved == frozen


def test_legacy_profile_titles():
    for mode, label in (("automatic", "Tự động"), ("standard", "Lọc tiêu chuẩn"), ("cautious", "Thận trọng")):
        assert saved_profile_title(factory_snapshot(mode)) == f"OTIS mặc định · Bản lưu 1 · {label}"


@pytest.mark.parametrize("mode", ["less_review", "cautious"])
def test_independent_copy(mode):
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, CullingSettings(), enable_shoot_v4=True)
    base = store.snapshot(FACTORY, mode)
    first = store.save(base, "First", copy=True)
    draft = store.snapshot(first, mode)
    assert mode_key(draft) == mode
    assert all(draft[k] == v for k, v in base.items() if k not in ("name", "id"))
    second = store.save(draft, "Second", copy=True)
    frozen = snapshot_settings(CullingSettings(workflow_version=3), draft)
    assert delivery_enabled(frozen)
    assert enable_raw_quality_revision(frozen).decision_policy["raw_quality_version"] == 4
    assert _v10_delivery_profile(dict(draft, variant_policy_version=0))
    draft["shoot_options"]["solo_cap"] = 8
    draft["keep_budget"]["enabled"] = not base["keep_budget"]["enabled"]
    draft["params"]["eye_sensitivity"] = 40
    store.save(draft, "First")
    with pytest.raises(ValueError):
        store.save(draft, "Stale")
    with pytest.raises(ValueError):
        store.save_factory_delivery(draft)
    reopened = ProfileStore(db, CullingSettings(), enable_shoot_v4=True)
    current = reopened.snapshot(first, mode)
    for key in ("shoot_options", "keep_budget", "params"):
        assert current[key] == draft[key]
        assert reopened.snapshot(second, mode)[key] == frozen.decision_policy[key] == base[key]
    assert reopened.snapshot(FACTORY, mode) == base
    assert "delivery_options" not in reopened.snapshot(first, "standard")


def test_switch_recipe_and_legacy_opt_in():
    store = ProfileStore(sqlite3.connect(":memory:"), CullingSettings(), enable_shoot_v4=True)
    base = store.snapshot(FACTORY, "less_review")
    identifier = store.save(base, "New", copy=True)
    draft = store.snapshot(identifier, "less_review")
    for selector in (1, 4, 1):
        alt = store.alternate_delivery(draft)
        backup = {k: draft.pop(k) for k in DELIVERY_FIELDS if k in draft}
        if "shoot_options" in backup:
            backup["shoot_options"]["solo_cap"] = 6
        draft.update(alt)
        if selector == 1:
            draft["delivery_options"].update(context_gap_s=45, target_min_percent=21)
        store.save(draft, "New", alternate=backup)
        draft = store.snapshot(identifier, "less_review")
        assert draft.get("delivery_selector_version", 1) == selector
        assert delivery_enabled(snapshot_settings(CullingSettings(workflow_version=3), draft))
        if selector == 4:
            assert draft["shoot_options"]["solo_cap"] == 6
            assert draft["keep_budget"] == base["keep_budget"]
            assert store.alternate_delivery(draft)["delivery_options"]["context_gap_s"] == 45
    legacy = {k: v for k, v in base.items() if k not in DELIVERY_FIELDS}
    old_id = store.save(legacy, "Old", copy=True)
    old = store.snapshot(old_id, "less_review")
    assert can_add_delivery(old) and "delivery_options" not in old
    edited = deepcopy(old)
    edited.update(delivery_context_version=1, delivery_options=dict(DELIVERY_DEFAULTS, solo_cap=7))
    with pytest.raises(ValueError):
        validate_decision_policy(edited)
    edited["custom_delivery_version"] = 1
    store.save(edited, "Old")
    assert store.snapshot(old_id, "less_review")["delivery_options"]["solo_cap"] == 7
    assert "delivery_options" not in old
