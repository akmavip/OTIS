from contextlib import closing
from datetime import datetime, timedelta, timezone
import os
import sqlite3
import time

from otis_culling.storage import maintenance as m


def make_cache(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE raw_observations_v1(last_access INTEGER, payload BLOB)")
        db.executemany("INSERT INTO raw_observations_v1 VALUES(?,zeroblob(4096))", [(i,) for i in range(150)])
        db.execute("CREATE TABLE analysis_checkpoints(id INTEGER)")
        db.execute("INSERT INTO analysis_checkpoints VALUES(42)")


def test_budget_across_databases(tmp_path, monkeypatch):
    first = tmp_path / "analysis-checkpoints.db"
    second = tmp_path / ("analysis-fresh-" + "a" * 32 + ".db")
    make_cache(first)
    make_cache(second)
    os.utime(first, (1, 1))
    monkeypatch.setattr(m, "CACHE_LIMIT", 1024 ** 2)
    assert m.maintain(tmp_path) == 0
    assert m.usage(tmp_path)["Cache phân tích"] <= m.CACHE_LIMIT
    with closing(sqlite3.connect(second)) as db:
        assert db.execute("SELECT count(*) FROM raw_observations_v1").fetchone()[0] == 150
    assert m.maintain(tmp_path, manual=True) == 0
    for path in (first, second):
        with closing(sqlite3.connect(path)) as db:
            assert db.execute("SELECT * FROM analysis_checkpoints").fetchall() == [(42,)]
            assert not db.execute("SELECT * FROM raw_observations_v1").fetchall()


def test_owned_files_only(tmp_path, monkeypatch):
    logs = tmp_path / "diagnostics"
    logs.mkdir()
    images = tmp_path / "thumbnails" / "v11.2"
    images.mkdir(parents=True)
    thumb = images / ("a"*64 + ".png")
    thumb.write_bytes(b"x")
    protected = [images / "original.png", logs / "mine.log", tmp_path / "sessions.db",
                 tmp_path / "profile.json", tmp_path / "review_actions.db"]
    for path in protected:
        path.write_bytes(b"preserve")
    traces = [logs / ("v9-" + str(i)*32 + ".jsonl") for i in range(3)]
    for path, days in zip(traces, (15, 7, 1)):
        path.write_bytes(b"log")
        stamp = time.time() - days * 86400
        os.utime(path, (stamp, stamp))
    assert m.maintain(tmp_path) == 0
    assert [p.exists() for p in traces] == [False, True, True]
    assert thumb.exists()
    monkeypatch.setattr(m, "LOG_LIMIT", 3)
    assert m.maintain(tmp_path, manual=True) == 0
    assert [p.exists() for p in traces] == [False, False, True]
    assert not thumb.exists()
    assert all(p.read_bytes() == b"preserve" for p in protected)


def test_history_boundary():
    now = datetime.now(timezone.utc)
    assert not m.expired_run((now - timedelta(days=30)).isoformat(), now)
    assert m.expired_run((now - timedelta(days=30, seconds=1)).isoformat(), now)
    assert not m.expired_run("unknown", now)


def test_locked_cache(tmp_path):
    path = tmp_path / "analysis-checkpoints.db"
    make_cache(path)
    with closing(sqlite3.connect(path)) as db:
        db.execute("BEGIN EXCLUSIVE")
        assert m.maintain(tmp_path, manual=True) == 1
        assert db.execute("SELECT count(*) FROM raw_observations_v1").fetchone()[0] == 150


def test_compact_preserves_history_and_learning(tmp_path, monkeypatch):
    path = tmp_path / "sessions-v3.db"
    monkeypatch.setattr(m, "MIB", 1024)
    with closing(sqlite3.connect(path)) as db, db:
        for table in ("session_catalog", "profiles", "learning"):
            db.execute(f"CREATE TABLE {table}(id TEXT PRIMARY KEY, data BLOB)")
            db.execute(f"INSERT INTO {table} VALUES('old', 'saved')")
        db.execute("CREATE TABLE waste(x BLOB)")
        db.execute("INSERT INTO waste VALUES(zeroblob(200000))")
        db.execute("DROP TABLE waste")
    before = path.stat().st_size
    assert m.maintain(tmp_path) == 0
    assert path.stat().st_size < before
    with closing(sqlite3.connect(path)) as db:
        for table in ("session_catalog", "profiles", "learning"):
            assert db.execute(f"SELECT * FROM {table}").fetchall() == [('old', 'saved')]


def test_expire_real_catalog_keeps_training(tmp_path, monkeypatch):
    from otis_culling.storage.session_catalog import SessionCatalog
    from otis_culling.learning import studio
    path = tmp_path / "sessions-v3.db"
    now = datetime.now(timezone.utc)
    catalog = SessionCatalog(path)
    db = catalog.connection
    for rid, age in (("old", 31), ("recent", 29)):
        db.execute("""INSERT INTO session_catalog
            (run_id,project_id,source_root,source_mode,total,kept,rejected,created_at_utc)
            VALUES(?, 'project', 'root', 'JPG',2,1,1,?)""", (rid, (now-timedelta(days=age)).isoformat()))
    db.execute("CREATE TABLE ui_review_history(run_id TEXT)")
    db.execute("INSERT INTO ui_review_history VALUES('old')")
    db.execute("CREATE TABLE saved_gu(name TEXT)")
    db.execute("INSERT INTO saved_gu VALUES('My profile')")
    db.execute("INSERT INTO studio_shoots VALUES('project','shoot')")
    db.execute("""INSERT INTO local_preference_votes(run_id,asset_id,asset_key,revision,choice,issues_json)
                  VALUES('old','a','key',1,1,'[]')""")
    for aid, protected in (("a",0), ("b",1)):
        db.execute("INSERT INTO run_photo_snapshots VALUES('old',?,?)",
                   (aid, '{"quality_evidence":{"merge_protected":%d}}' % protected))
        db.execute("""INSERT INTO studio_reviews VALUES(NULL,'old',?,?,1,0,'[]',?)""",
                   (aid, aid, studio.VERSION))
    db.execute("""INSERT INTO studio_pairs VALUES(NULL,'old','scene','a','b','x','y',1,0,'preference','[]',?)""",
               (studio.VERSION,))
    db.execute("UPDATE session_catalog SET review_dirty=0")
    profile = catalog.preferences._refresh_project("project")
    catalog.close()
    assert m.maintain(tmp_path, manual=True) == 0
    with closing(sqlite3.connect(path)) as check:
        assert check.execute("SELECT count(*) FROM session_catalog").fetchone()[0] == 2
    assert m.maintain(tmp_path) == 0
    assert m.maintain(tmp_path) == 0
    catalog = SessionCatalog(path)
    try:
        db = catalog.connection
        assert [e.run_id for e in catalog.list_runs()] == ["recent"]
        for table in ("session_catalog", "run_photo_snapshots", "ui_review_history"):
            assert not db.execute(f"SELECT * FROM {table} WHERE run_id='old'").fetchall()
        assert db.execute("SELECT name FROM saved_gu").fetchone()[0] == "My profile"
        assert catalog.preferences._refresh_project("project") == profile
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        from types import SimpleNamespace
        counts = []
        def inspect_votes(votes, **kwargs):
            counts.append(len(votes))
            return SimpleNamespace(active=False)
        monkeypatch.setattr(studio, "evaluate", inspect_votes)
        catalog.preferences.studio.evaluate()
        catalog.preferences.studio.evaluate("formal")
        assert counts == [1, 0]
        assert db.execute("SELECT count(*) FROM studio_pairs").fetchone()[0] == 1
    finally:
        catalog.close()


def test_failed_expiry_rolls_back(tmp_path):
    from otis_culling.storage.session_catalog import SessionCatalog
    path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(path)
    db = catalog.connection
    db.execute("""INSERT INTO session_catalog
                (run_id,project_id,source_mode,total,kept,rejected,created_at_utc)
                VALUES('old','project','JPG',1,1,0,'2000-01-01')""")
    db.execute("INSERT INTO studio_members VALUES('old','digest')")
    db.execute("""CREATE TRIGGER fail_delete BEFORE DELETE ON session_catalog
                  BEGIN SELECT RAISE(ABORT,'fail'); END""")
    catalog.close()
    assert m.maintain(tmp_path) == 1
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT run_id FROM session_catalog").fetchall() == [('old',)]
        assert db.execute("SELECT * FROM studio_members").fetchall() == [('old','digest')]
