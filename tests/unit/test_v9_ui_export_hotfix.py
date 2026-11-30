"""Approved isolated non-Qt contracts for V9 UI/export hotfix."""
import json
import sqlite3
from copy import deepcopy
from dataclasses import replace

import pytest

from otis_culling.core import CullingSettings
from otis_culling.otis_profiles import FACTORY, ProfileStore, factory_snapshot


def test_default_ui_profile_migration_once_and_preserves_snapshots():
    marker = "otis_v9_ui_default_less_review_v1"
    settings = CullingSettings()
    modes = ("automatic", "less_review", "cautious", "standard")
    before = {mode: factory_snapshot(mode) for mode in modes}
    with sqlite3.connect(":memory:") as db:
        assert ProfileStore(db, settings, migrate_v7_default=False,
                            ui_less_review_default=True).default() == (FACTORY, "less_review")
    with sqlite3.connect(":memory:") as db:
        assert ProfileStore(db, settings).default() == (FACTORY, "automatic")
    for mode in modes:
        with sqlite3.connect(":memory:") as db:
            old = ProfileStore(db, settings, migrate_v7_default=False)
            old.set_default(FACTORY, mode)
            custom = old.save(factory_snapshot("cautious", policy_version=0),
                              "Legacy", copy=True)
            old.save_factory_delivery(old.snapshot(FACTORY, "less_review"))
            db.execute("CREATE TABLE saved_fixture(payload TEXT)")
            db.execute("INSERT INTO saved_fixture VALUES(?)", (json.dumps(before[mode]),))
            db.commit()
            payload = db.execute("SELECT * FROM decision_profiles").fetchall()
            delivery = db.execute("SELECT * FROM factory_delivery_options").fetchall()
            saved = db.execute("SELECT * FROM saved_fixture").fetchall()
            snapshots = [old.snapshot(FACTORY, m) for m in modes]
            new = ProfileStore(db, settings, migrate_v7_default=False, ui_less_review_default=True)
            assert new.default() == (FACTORY, "less_review" if mode == "automatic" else mode)
            assert db.execute("SELECT * FROM decision_profiles").fetchall() == payload
            assert db.execute("SELECT * FROM factory_delivery_options").fetchall() == delivery
            assert db.execute("SELECT * FROM saved_fixture").fetchall() == saved
            assert [new.snapshot(FACTORY, m) for m in modes] == snapshots
            assert new.snapshot(custom, "cautious")["policy_version"] == 0
            new.set_default(FACTORY, "automatic")
            assert ProfileStore(db, settings, migrate_v7_default=False,
                                ui_less_review_default=True).default() == (FACTORY, "automatic")
            assert db.execute("SELECT COUNT(*) FROM ui_migrations WHERE name=?", (marker,)).fetchone() == (1,)
    with sqlite3.connect(":memory:") as db:
        old = ProfileStore(db, replace(settings, blur_sensitivity=50), migrate_v7_default=False)
        chosen = old.default()
        assert chosen[0] != FACTORY and chosen[1] == "automatic"
        assert ProfileStore(db, settings, migrate_v7_default=False,
                            ui_less_review_default=True).default() == chosen
    with sqlite3.connect(":memory:") as db:
        fresh_custom = ProfileStore(db, replace(settings, blur_sensitivity=50),
                                    migrate_v7_default=False, ui_less_review_default=True)
        assert fresh_custom.default()[0] != FACTORY and fresh_custom.default()[1] == "automatic"
    with sqlite3.connect(":memory:") as db:
        old = ProfileStore(db, settings, migrate_v7_default=False)
        db.execute("CREATE TRIGGER fail_marker BEFORE INSERT ON ui_migrations "
                   "WHEN NEW.name='otis_v9_ui_default_less_review_v1' "
                   "BEGIN SELECT RAISE(ABORT, 'marker failure'); END")
        with pytest.raises(sqlite3.IntegrityError, match="marker failure"):
            ProfileStore(db, settings, migrate_v7_default=False, ui_less_review_default=True)
        assert old.default() == (FACTORY, "automatic")
        assert db.execute("SELECT COUNT(*) FROM ui_migrations WHERE name=?", (marker,)).fetchone() == (0,)
    assert factory_snapshot() == before["automatic"]
    assert {m: factory_snapshot(m) for m in modes} == before
