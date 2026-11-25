"""Run snapshots are independent of the user's mutable profile catalog."""
from copy import deepcopy
from dataclasses import replace
import sqlite3
import pytest

from otis_culling.core import CullingSettings
from otis_culling.otis_profiles import FACTORY, ProfileStore, factory_snapshot, snapshot_settings
from otis_culling.storage.session_catalog import SessionCatalog


def test_profile_migration_and_atomic_independent_modes(tmp_path):
    db = sqlite3.connect(tmp_path / "profiles.db")
    store = ProfileStore(db, replace(CullingSettings(), minimum_eye_openness=.16))
    custom, mode = store.default()
    inherited = store.snapshot(custom, mode)
    assert inherited["name"] == "Cấu hình đang dùng của tôi"
    assert inherited["params"]["minimum_eye_openness"] == .16
    edited = deepcopy(inherited)
    edited["params"]["intentional_tilt_deg"] = 20
    edited["params"]["tilt_enabled"] = True
    edited["rules"]["EYE_UNCERTAIN"]["action"] = "review"
    portrait = store.save(edited, "Chân dung", copy=True)
    group = store.save(factory_snapshot("automatic"), "Ảnh nhóm")
    store.set_default(portrait, "automatic")
    db.close()

    db = sqlite3.connect(tmp_path / "profiles.db")
    store = ProfileStore(db, CullingSettings())
    assert store.default() == (portrait, "automatic")
    assert store.snapshot(group, mode)["params"]["intentional_tilt_deg"] == 10
    auto = store.snapshot(portrait, "automatic")
    assert auto["rules"]["EYE_UNCERTAIN"]["action"] == "review"
    assert auto["rules"]["EYES_CLOSED"]["action"] == "reject"
    stale = deepcopy(auto)
    store.save(auto, "Thử lại")
    with pytest.raises(ValueError):
        store.save(stale, "Xung đột")
    assert store.snapshot(portrait, "automatic")["name"] == "Thử lại"
    db.close()


def test_archived_profile_survives_rename_edit_delete(tmp_path):
    catalog = SessionCatalog(tmp_path / "catalog.db")
    store = ProfileStore(catalog.connection, CullingSettings())
    assert store.choices() == [(FACTORY, "OTIS mặc định")]
    assert store.default() == (FACTORY, "less_review")
    draft = store.snapshot(FACTORY, "automatic")
    draft["params"]["minimum_eye_openness"] = .10
    key = store.save(draft, "Tự nhiên")
    store.set_default(key, "automatic")
    snapshot = store.snapshot(key, "automatic")
    settings = snapshot_settings(CullingSettings(workflow_version=3), snapshot)
    entry = catalog.record_run(tmp_path, None, source_mode="JPG_PLUS_RAW", records=[], settings=settings)
    snapshot["params"]["minimum_eye_openness"] = .16
    store.save(snapshot, "Đổi tên")
    store.delete(store.snapshot(key, "automatic"))
    archived = catalog.load_run_snapshot(entry.run_id)[2].decision_policy
    assert (archived["name"], archived["version"], archived["params"]["minimum_eye_openness"]) == ("Tự nhiên", 1, .10)
    assert store.default() == (FACTORY, "automatic")
    catalog.close()
