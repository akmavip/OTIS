import json

from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9 as V9, KEEP_BUDGET_DEFAULTS_V8 as V8
from otis_culling.otis_profiles import FACTORY
from test_keep_fit_logic import _store, kb, rec, kept, by_sharpness, settings


def test_new_factory_range_and_content_roundtrip():
    db, store = _store()
    snap = store.snapshot(FACTORY, "less_review")
    assert snap["keep_budget"] == V9
    off = dict(snap, keep_budget=dict(V9, fit_mode="content"))
    store.save_factory_delivery(off, expected=snap)
    assert store.snapshot(FACTORY, "less_review") == off


def test_legacy_fit_unchanged_until_opt_in():
    db, store = _store()
    old = dict(V8, fit_mode="count", fit_count=99)
    db.execute("CREATE TABLE factory_keep_budget_v8 (slot INTEGER PRIMARY KEY, payload TEXT)")
    db.execute("INSERT INTO factory_keep_budget_v8 VALUES(1,?)", (json.dumps(old),))
    snap = store.snapshot(FACTORY, "less_review")
    assert snap["keep_budget"] == old
    store.save_factory_delivery(dict(snap, keep_budget=V9), expected=snap)
    assert store.snapshot(FACTORY, "less_review")["keep_budget"] == V9
    assert json.loads(db.execute("SELECT payload FROM factory_keep_budget_v8").fetchone()[0]) == old


def test_range_hard_backfills_to_floor_content_does_not():
    # Owner 2026-12-25: range is hard — shortage is filled to ceil(25% * 20) = 5.
    rows = [rec(f"p{i}", 1, sharp=100-i) for i in range(20)]
    result = kb.apply_keep_budget(rows, settings(V9, fit_mode="range"), rank=by_sharpness)
    assert kept(rows) == ["p0", "p1", "p2", "p3", "p4"]
    assert result["below_min"] is False and result["fit_short"] == 0
    rows = [rec(f"p{i}", 1, sharp=100-i) for i in range(20)]
    result = kb.apply_keep_budget(rows, settings(V9, fit_mode="content"), rank=by_sharpness)
    assert kept(rows) == ["p0"] and result["below_min"] is False


def test_editor_soft_range_and_fit_are_exclusive(qtbot, tmp_path):
    from otis_culling.app import MainWindow
    from otis_culling.desktop.profile_editor import ProfileEditor
    win = MainWindow(tmp_path, workflow_version=3)
    qtbot.addWidget(win)
    editor = ProfileEditor(win.profiles, 1)
    qtbot.addWidget(editor)
    assert editor.fit_mode.currentData() == "range"
    assert editor.draft()["keep_budget"] == V9
    editor.fit_mode.setCurrentIndex(editor.fit_mode.findData("content"))
    assert editor.draft()["keep_budget"]["fit_mode"] == "content"
    editor.fit_mode.setCurrentIndex(editor.fit_mode.findData("count"))
    editor.fit_absolute.setChecked(True)
    editor.fit_mode.setCurrentIndex(editor.fit_mode.findData("range"))
    assert editor.draft()["keep_budget"] == V9
    editor.keep_budget_enabled.setChecked(False)
    assert not editor.fit_mode.isEnabled()
