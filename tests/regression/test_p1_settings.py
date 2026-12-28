"""Run real settings persistence methods without importing the Qt desktop."""

import ast
import json
import sqlite3
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from otis_culling.core import CullingSettings
from otis_culling.storage.session_store import SessionStore as Store
from otis_culling.storage.transactions import atomic_write


def _settings_api():
    path = Path(__file__).parents[2] / "src/otis_culling/app.py"
    tree = ast.parse(path.read_bytes())
    classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
    save = next(
        node
        for node in classes["MainWindow"].body
        if isinstance(node, ast.FunctionDef) and node.name == "save_destination_root"
    )
    tree.body = [save]
    scope = dict(
        __package__="otis_culling",
        sqlite3=sqlite3,
        replace=replace,
        Path=Path,
        CullingSettings=CullingSettings,
        atomic_write=atomic_write,
    )
    exec(compile(tree, str(path), "exec"), scope)
    return scope["save_destination_root"]


save_destination = _settings_api()


@pytest.fixture
def window(tmp_path):
    db = sqlite3.connect(":memory:", isolation_level=None)
    try:
        store = Store(tmp_path)
        store.bind_settings(db)
        yield SimpleNamespace(session_store=store, session_catalog=SimpleNamespace(connection=db))
    finally:
        db.close()


def _stored(db):
    return db.execute("SELECT payload FROM ui_settings WHERE id=1").fetchone()[0]


@pytest.mark.parametrize(
    "extra", [{"unknown": True}, {"schema_version": 3}, {"keep_count": 0}, None]
)
def test_unreadable_row_survives_destination_and_settings_save(window, extra):
    db = window.session_catalog.connection
    raw = json.dumps({"keep_percent": 70, **extra}) if extra else "{"
    db.execute("UPDATE ui_settings SET payload=?", (raw,))
    with pytest.raises(ValueError):
        save_destination(window, None)
    assert _stored(db) == raw
    with pytest.raises(ValueError), atomic_write(db):
        db.execute("CREATE TABLE pending_change(x)")
        window.session_store.save_settings(CullingSettings())
    assert _stored(db) == raw
    assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='pending_change'").fetchone()
    assert not db.in_transaction


def test_first_use_and_destination_only_save(window, tmp_path):
    db = window.session_catalog.connection
    original = json.loads(_stored(db))
    assert original["keep_percent"] == 30
    original.update(keep_percent=70, recursive_scan=False, worker_count=8)
    db.execute("UPDATE ui_settings SET payload=?", (json.dumps(original),))
    save_destination(window, tmp_path)
    assert json.loads(_stored(db)) == dict(original, destination_root=str(tmp_path))


def test_legacy_json_never_shadowed_by_defaults(tmp_path):
    store = Store(tmp_path)
    store.settings_path.write_bytes(b'{"schema_version": 3}')
    db = sqlite3.connect(":memory:", isolation_level=None)
    try:
        store.bind_settings(db)
        assert not db.execute("SELECT 1 FROM ui_settings").fetchone()
        assert store.load_settings().keep_percent == 30
        with pytest.raises(ValueError):
            store.save_settings(CullingSettings())
        assert store.settings_path.read_bytes() == b'{"schema_version": 3}'
        store.settings_path.write_bytes(b'{"keep_percent": 70}')
        store.bind_settings(db)
        assert json.loads(_stored(db))["keep_percent"] == 70
    finally:
        db.close()


def test_failed_mirror_keeps_decisions_and_reports_warning(tmp_path):
    store = Store(tmp_path)
    store.save_overrides({"first": True})
    store.path.with_suffix(".tmp").mkdir()
    assert store.save_overrides({"second": False}) is False
    assert store.mirror_warning.startswith("LEGACY_JSON_MIRROR_FAILED:")
    assert store.load_override("second") is False
    assert json.loads(store.path.read_text()) == {"first": True}
