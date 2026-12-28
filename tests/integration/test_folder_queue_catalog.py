"""Queue boundaries: no GUI, Qt, models, real albums or user databases."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import os
import sqlite3
from threading import Barrier
from types import SimpleNamespace

import pytest

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.desktop.review_controller import ReviewHistory
from otis_culling.engine import PhotoAnalysis
from otis_culling.otis_profiles import FACTORY, ProfileStore, enable_raw_quality_revision, snapshot_settings
from otis_culling.sources.fingerprints import capture_source_fingerprints
from otis_culling.storage import folder_queue as storage
from otis_culling.storage.maintenance import _expire_history
from otis_culling.storage.notification_snapshot import ensure_schema, read_notifications
from otis_culling.storage.review_locks import remember_review_lock
from otis_culling.storage.session_catalog import SessionCatalog
from otis_culling.workflows.folder_queue import JobInputs, Runtime, Snapshot
from otis_culling.workflows.folder_scope import WriteScope
from tests.test_keep_pose_logic import png


RUNTIME = Runtime("v11", "test-build", "test-manifest", "CPU")
CANCEL = SimpleNamespace(is_cancelled=lambda: False)


def _album(root, settings, name, on=True):
    root.mkdir()
    settings = replace(settings, verify_images=on, decision_policy=dict(settings.decision_policy, name=name))
    snap = Snapshot.freeze(root, settings, RUNTIME, auto=True, max_resources=False)
    rows = []
    for key in ("a", "b"):
        path = root / (key + ".jpg")
        path.write_bytes(png([]))
        members = [path]
        if key == "b":
            sidecar = path.with_suffix(".xmp")
            sidecar.write_bytes(b"test")
            members.append(sidecar)
        fast = () if on else (str(root), None)
        asset = PhotoAsset(key, path, root, path.name, companions=tuple(members[1:]), fast_roots=fast)
        rows.append(PhotoAnalysis(asset, PhotoDecision(key, auto_keep=False), workflow_version=3,
                                  source_fingerprints=capture_source_fingerprints(members, fast_roots=fast)))
    return snap, rows


def _counts(db):
    return tuple(db.execute("SELECT count(*) FROM " + table).fetchone()[0] for table in (
        "session_catalog", "run_photo_snapshots", "folder_outbox_v1",
        "ui_review_history", "local_preference_votes", "studio_reviews"))


def _seal(q, ticket, rows):
    q.record_scan(ticket, [r.asset for r in rows], lambda: None)
    q.checkpoint(ticket, rows)


def _ready(q, ticket, rows):
    _seal(q, ticket, rows)
    return dict(settings=q.inputs(ticket).settings, ledger=q.ledger(ticket, rows), cancel=CANCEL)


def _faults(path, snapshot, rows, monkeypatch):
    # Each storage fault requires a new owner. None of these errors can
    # convert RUNNING into success, cancellation or a new dispatch.
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        (waiting,) = q.enqueue("fault", [snapshot])
        q.db.execute("PRAGMA busy_timeout=1")
        with owner.connect() as writer:
            writer.db.execute("BEGIN IMMEDIATE")
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                q.start("fault")
            writer.db.rollback()
            with pytest.raises(RuntimeError):
                writer.start("fault")
    for point in ("after_catalog", "after_photos", "before_commit", "lost_ack"):
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            before = _counts(q.db)
            with pytest.raises(ValueError, match="RESUME"):
                q.start("fault")
            q.start("fault", resume=True)
            (pending,) = q.tickets("fault")
            t = q.claim(pending)
            assert t.attempt == pending.attempt + 1
            args = _ready(q, t, rows)
            if point == "after_catalog":
                q.db.execute("""CREATE TEMP TRIGGER simulated_full BEFORE INSERT ON run_photo_snapshots
                    BEGIN SELECT RAISE(ABORT,'disk full'); END""")
            elif point == "after_photos":
                q.db.execute("""CREATE TEMP TRIGGER simulated_fault BEFORE UPDATE OF run_id ON folder_jobs_v1
                    BEGIN SELECT RAISE(ABORT,'after photos'); END""")
            else:
                atomic = storage.atomic_write

                @contextmanager
                def inject(db):
                    with atomic(db):
                        yield
                        assert q.job(t.job_id)["state"] == "DONE"
                        assert _counts(db)[2] == before[2] + 2
                        if point == "before_commit":
                            raise sqlite3.OperationalError("before commit")
                    raise sqlite3.OperationalError("lost ack")

                monkeypatch.setattr(storage, "atomic_write", inject)
            with pytest.raises(sqlite3.Error, match={"after_catalog": "disk full", "after_photos": "after photos",
                                      "before_commit": "before commit", "lost_ack": "lost ack"}[point]):
                q.commit(t, rows, **args)
            if point in ("before_commit", "lost_ack"):
                monkeypatch.setattr(storage, "atomic_write", atomic)
            assert not q.db.in_transaction and owner.blocked
            if point != "lost_ack":
                assert _counts(q.db) == before and q.job(t.job_id)["state"] == "RUNNING"
            else:
                assert _counts(q.db) == (before[0]+1, before[1]+2, before[2]+2, *before[3:])
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        (done,) = q.enqueue("fault", [snapshot])
        assert done.job_id == waiting.job_id and q.job(done.job_id)["state"] == "DONE"
        assert q.claim(done) is None
        with pytest.raises(ValueError, match="STALE"):
            q.commit(t, rows, **args)


def test_atomic_outcome(tmp_path, monkeypatch):
    path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(path)
    db = catalog.connection
    ReviewHistory(path, connection=db)
    ensure_schema(db)
    base = CullingSettings(workflow_version=3)
    policy = ProfileStore(db, base, enable_shoot_v4=True).snapshot(FACTORY, "less_review")
    settings = enable_raw_quality_revision(snapshot_settings(base, policy))
    a, b, c = (tmp_path / name for name in ("A", "B", "C"))
    sa, ra = _album(a, settings, "Gu A")
    sb, rb = _album(b, settings, "Gu B", False)
    sc, rc = _album(c, settings, "Gu C")
    # Existing catalog and legacy API before queue schema installation.
    old = catalog.record_run(a, None, source_mode="JPG_PLUS_RAW", records=ra, settings=settings)
    original = [tuple(r) for r in db.execute("SELECT * FROM run_photo_snapshots ORDER BY asset_id")]
    assert not db.execute("SELECT 1 FROM sqlite_master WHERE name LIKE 'folder_%'").fetchone()
    catalog.close()
    catalog = SessionCatalog(path)
    db = catalog.connection
    try:
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q, owner.connect() as other:
            with pytest.raises(OSError), storage.own_queue(path, RUNTIME):
                pytest.fail("second owner acquired")
            assert q.db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
            assert q.db.execute("PRAGMA synchronous").fetchone()[0] == 2
            assert not db.execute("""SELECT 1 FROM sqlite_master m,pragma_foreign_key_list(m.name) f
                WHERE m.name LIKE 'folder_%' AND f."table"='session_catalog'""").fetchone()
            scope = WriteScope.capture((a, None), (), run_id=old.run_id, revisions={"a": 0})
            current = dict(run_id=old.run_id, revisions={"a": 0})
            with q.guarded_write(scope, (a, None), **current) as connection:
                assert connection.in_transaction
            with pytest.raises(ValueError, match="REVISION"), q.guarded_write(
                    replace(scope, revisions=(("a", 1),)), (a, None), run_id=old.run_id, revisions={"a": 1}):
                pytest.fail("stale revision")
            jobs = q.enqueue("main", [sa, sa, sb, sc])
            assert q.enqueue("main", [sa, sa, sb, sc]) == jobs
            with pytest.raises(ValueError, match="REUSED"):
                q.enqueue("main", [sa])
            j1, j2, j3 = jobs
            with pytest.raises(ValueError, match="RESERVED"), other.guarded_write(scope, (a, None), **current):
                pytest.fail("stale dialog wrote")
            with pytest.raises(ValueError, match="RESERVED"):
                q.enqueue("overlap", [Snapshot.freeze(a, settings, RUNTIME, auto=False, max_resources=True)])
            assert q.claim(j1) is None
            q.cancel(j3)
            assert q.job(j3.job_id)["state"] == "WITHDRAWN"
            q.start("main")
            assert q.claim(j2) is None
            barrier = Barrier(2)

            def race(_):
                with owner.connect() as contender:
                    barrier.wait(timeout=5)
                    return contender.claim(j1)

            with ThreadPoolExecutor(max_workers=2) as pool:
                winners = [t for t in pool.map(race, range(2)) if t]
            assert len(winners) == 1
            first = winners[0]
            with pytest.raises(ValueError, match="INCOMPLETE"):
                q.checkpoint(first, ra, scan_codes=["SOURCE_ENTRY_IO"])
            assert not q.job(first.job_id)["manifest"]
            _seal(q, first, ra)
            q.stop(first, "FOREGROUND")
            active = other.claim(first)
            assert active.attempt == 2
            with pytest.raises(ValueError, match="STALE"):
                q.cancel(first)
            args = _ready(q, active, ra)
            # A revision-only foreground update can bypass the manual ledger.
            db.execute("""UPDATE run_photo_snapshots SET payload_json=json_set(payload_json,'$.decision.revision',1)
                WHERE run_id=? AND asset_id='a'""", (old.run_id,))
            with pytest.raises(ValueError, match="LEDGER"):
                q.commit(active, ra, **args)
            db.execute("UPDATE run_photo_snapshots SET payload_json=? WHERE run_id=? AND asset_id='a'",
                       (original[0][2], old.run_id))
            args = _ready(q, active, ra)
            with pytest.raises(ValueError, match="STALE"):
                q.commit(first, ra, **args)
            with pytest.raises(ValueError, match="INPUT"):
                q.commit(active, ra, **dict(args, settings=sb.open(RUNTIME).settings))
            # A second connection commits after the optimistic ledger read,
            # while the final source check runs outside the writer transaction.
            verify = JobInputs.verify

            def change_lock(job, records, mark, cancel):
                verify(job, records, mark, cancel)
                assert not q.db.in_transaction
                remember_review_lock(db, ra[0], (a, None))

            with monkeypatch.context() as patch:
                patch.setattr(JobInputs, "verify", change_lock)
                with pytest.raises(ValueError, match="LEDGER"):
                    q.commit(active, ra, **args)
            args = _ready(q, active, ra)
            q.checkpoint(active, ra, scan_codes=["SOURCE_SCAN_RETRY"])
            result = q.commit(active, ra, **args, elapsed_s=5)
            assert json.loads(q.job(active.job_id)["detail"])["scan_codes"] == ["SOURCE_SCAN_RETRY"]
            other.cancel(active)
            assert q.job(active.job_id)["hidden"] and q.job(active.job_id)["state"] == "DONE"
            assert result.run_id != old.run_id and result.kept == 0
            assert db.execute("SELECT project_id,review_dirty FROM session_catalog WHERE run_id=?",
                              (result.run_id,)).fetchone()[:] == (old.run_id, 0)
            assert original == [tuple(r) for r in db.execute(
                "SELECT * FROM run_photo_snapshots WHERE run_id=? ORDER BY asset_id", (old.run_id,))]
            assert _counts(db) == (2, 4, 1, 0, 0, 0)
            saved, photos, gu = SessionCatalog.load_run_snapshot_readonly(path, result.run_id)
            assert saved == result and gu.verify_images and gu.decision_policy["name"] == "Gu A"
            assert photos[1].asset.companions == ra[1].asset.companions
            second = q.claim(j2)
            args = _ready(q, second, rb)
            q.progress(second, "VERIFY", 1, 2)
            other.cancel(second)
            with pytest.raises(ValueError, match="STALE"):
                q.commit(second, rb, **args)
            assert _counts(db) == (2, 4, 1, 0, 0, 0)

        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            j1, j2, j3 = q.tickets("main")
            assert q.job(j2.job_id)["state"] == "CANCEL_REQUESTED"
            assert q.claim(j2) is None
            q.cancelled(j2)
            cancelled = q.job(j2.job_id)
            assert cancelled["processed"] == 1 and cancelled["snapshot"] is None and not cancelled["run_id"]
            assert json.loads(cancelled["detail"])["gu"] == "Gu B"
            assert not q.reservations()
            assert _counts(db) == (2, 4, 3, 0, 0, 0)
            db.execute("UPDATE run_photo_snapshots SET payload_json=payload_json WHERE run_id=?", (result.run_id,))
            assert db.execute("SELECT review_dirty FROM session_catalog WHERE run_id=?", (result.run_id,)).fetchone()[0]
            assert result in catalog.list_runs()
            assert q.deliver_next()["result"]["elapsed_s"] == 5
            assert q.deliver_next()["status"] == "CANCELLED"
            assert json.loads(q.deliver_next()["diagnostic"]) == {"DONE": 1, "WITHDRAWN": 1, "CANCELLED": 1}
            assert q.deliver_next() is None and len(read_notifications(db)) == 3
            assert catalog.forget(result.run_id)
            assert q.job(j1.job_id)["detail"] is None and q.claim(j1) is None
            assert len(read_notifications(db)) == 3
            db.execute("UPDATE folder_jobs_v1 SET finished=? WHERE job_id=?",
                       ((datetime.now(timezone.utc) - timedelta(days=31)).isoformat(), j2.job_id))

        _faults(path, sb, rb, monkeypatch)
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            done = q.tickets("fault")[0]
            rid = q.job(done.job_id)["run_id"]
            _, rows, gu = catalog.load_run_snapshot(rid)
            assert not gu.verify_images and gu.decision_policy["name"] == "Gu B"
            assert rows[1].source_fingerprints == rb[1].source_fingerprints
            pair = catalog.record_run(a, b, source_mode="JPG_PLUS_RAW", records=ra, settings=settings)
            swapped = catalog.record_run(b, a, source_mode="JPG_PLUS_RAW", records=ra, settings=settings)
            for entry in (pair, swapped):
                assert db.execute("SELECT project_id FROM session_catalog WHERE run_id=?",
                                  (entry.run_id,)).fetchone()[0] == entry.run_id
            db.execute("""INSERT INTO local_preference_votes(run_id,asset_id,asset_key,revision,choice,issues_json)
                VALUES(?,'a','old',1,1,'[]')""", (rid,))
            now = datetime.now(timezone.utc)
            db.execute("UPDATE session_catalog SET created_at_utc=? WHERE run_id=?",
                       ((now - timedelta(days=31)).isoformat(), rid))
            _expire_history(db, now)
            assert rid not in {r.run_id for r in catalog.list_runs()}
            assert db.execute("""SELECT source_mode FROM local_preference_votes
                JOIN session_catalog USING(run_id)""").fetchone()[0] == "LEARNING_ONLY"
            assert "LEARNING_ONLY" not in {r.source_mode for r in catalog.list_runs()}
            assert q.job(done.job_id)["detail"] is None
            assert q.deliver_next()["status"] == "SUMMARY" and q.deliver_next() is None
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            assert q.claim(q.tickets("fault")[0]) is None
            assert q.claim(q.tickets("main")[0]) is None
            assert q.job(j2.job_id)["detail"] is None and q.job(j2.job_id)["hidden"]
            (pending,) = q.enqueue("bad", [sc])
            q.start("bad")
            bad = q.claim(pending)
            q.record_scan(bad, [r.asset for r in rc], lambda: None)
            with pytest.raises(ValueError, match="NO_READABLE"):
                q.checkpoint(bad, [replace(r, status="UNREADABLE") for r in rc])
            with pytest.raises(ValueError, match="EXPECTED_CODE"):
                q.fail(bad, "raw failure with private path")
            q.fail(bad, "NO_READABLE_PHOTOS")
            assert q.job(bad.job_id)["run_id"] is None and not q.reservations()
            assert q.deliver_next()["status"] == "FAILED"
            assert q.deliver_next()["status"] == "SUMMARY"
            assert q.deliver_next() is None
    finally:
        catalog.close()


class _Cut(Exception):
    """Simulate losing the process at a stream boundary."""


def _stream_fixture(tmp_path, monkeypatch, on=True):
    from otis_culling.workflows import stream_analysis

    path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(path)
    db = catalog.connection
    ReviewHistory(path, connection=db)
    ensure_schema(db)
    base = CullingSettings(workflow_version=3, recursive_scan=False, verify_images=on)
    policy = ProfileStore(db, base, enable_shoot_v4=True).snapshot(FACTORY, "less_review")
    settings = enable_raw_quality_revision(snapshot_settings(base, policy))
    root = tmp_path / "fixture"
    _album(root, settings, "fixture", on)
    snapshot = Snapshot.freeze(root, settings, RUNTIME, auto=False, max_resources=False)
    catalog.close()

    def measure(asset, settings, **kwargs):
        if kwargs.get("on_sample"):
            kwargs["on_sample"]((asset.asset_id, 0, 1, "reject", "INFERENCE"))
        members = (asset.path, *asset.companions)
        return PhotoAnalysis(asset, PhotoDecision(asset.asset_id, auto_keep=False), workflow_version=3,
                             source_fingerprints=capture_source_fingerprints(members, fast_roots=asset.fast_roots))

    monkeypatch.setattr(stream_analysis, "analyze_asset", measure)
    monkeypatch.setattr(stream_analysis, "finalize_groups", lambda *args, **kwargs: None)
    return path, root, snapshot


def _stream(q, ticket):
    from otis_culling.desktop.folder_queue_controller import _Attempt

    return _Attempt(q, ticket, CANCEL, q.inputs(ticket), tuple)._analyze(None, None)


def test_grouping_fence(tmp_path, monkeypatch):
    from otis_culling.workflows import stream_analysis

    path, _, snap = _stream_fixture(tmp_path, monkeypatch)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        ticket = q.claim(job)

        def cut(*args, **kwargs):
            assert q.job(job.job_id)["phase"] == "GROUPING"
            assert not q.db.in_transaction
            raise _Cut

        monkeypatch.setattr(stream_analysis, "finalize_groups", cut)
        with pytest.raises(_Cut):
            _stream(q, ticket)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        row = q.job(job.job_id)
        assert row["state"] == "INTERRUPTED" and row["processed"] == row["total"] == 2
        assert _counts(q.db)[:3] == (0, 0, 0)
        assert row["manifest"] is not None


def _dispatch(owner, q, monkeypatch):
    from otis_culling.desktop import folder_queue_controller as fifo

    monkeypatch.setattr(fifo, "probe_hardware", lambda worker: None)
    monkeypatch.setattr(fifo, "measure_folder", lambda worker, analyze, **kw: analyze(None, None))
    controller = fifo.FolderQueueController(owner, occupied=tuple)
    assert controller._next(q, fifo.CancelToken()) == (True, None)


def _outcome(q, ticket, status):
    row = q.job(ticket.job_id)
    assert row["state"] == status
    saved = int(status == "DONE")
    assert _counts(q.db)[:3] == (saved, 2 * saved, 2)
    event = q.deliver_next()
    assert event["status"] == ("COMMITTED" if saved else status)
    assert event["run_id"] == row["run_id"]
    summary = q.deliver_next()
    assert summary["status"] == "SUMMARY" and json.loads(summary["diagnostic"]) == {status: 1}
    assert q.deliver_next() is None and q.next_ticket() is None


def _change(root, change):
    if change == "root":
        root.rename(root.with_name("previous"))
        root.mkdir()
    elif change == "empty":
        for child in root.iterdir():
            child.unlink()
    elif change == "add_primary":
        (root / "c.jpg").write_bytes(png([]))
    elif change == "add_companion":
        (root / "a.xmp").write_bytes(b"new")
    elif change != "same":
        path = root / ("b.xmp" if change.endswith("companion") else "a.jpg")
        if change.startswith("remove"):
            path.unlink()
        elif change.startswith("resize"):
            path.write_bytes(path.read_bytes() + b"x")
        else:
            old = path.stat()
            data = path.read_bytes()
            if change.startswith("replace"):
                other = root.parent / "replacement"
                other.write_bytes(data)
                other.replace(path)
            else:
                path.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
            new = path.stat()
            assert (old.st_size, old.st_mtime_ns) == (new.st_size, new.st_mtime_ns)
            assert (old.st_ino != new.st_ino) == change.startswith("replace")


@pytest.mark.parametrize("on", [True, False])
@pytest.mark.parametrize("change", [
    "same", "root", "empty", "add_primary", "remove_primary", "add_companion", "remove_companion",
    "resize_primary", "resize_companion", "replace_primary", "replace_companion", "bytes_primary", "bytes_companion",
])
def test_verified_restart(tmp_path, monkeypatch, on, change):
    from otis_culling.diagnostics import timing

    path, root, snap = _stream_fixture(tmp_path, monkeypatch, on)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        ticket = q.claim(job)
        mark = timing.mark

        def cut(name, *args, **kw):
            if name == "FINAL_VERIFY_END":
                assert not q.db.in_transaction
                with owner.connect() as reader:
                    row = reader.job(job.job_id)
                    assert row["phase"] == "VERIFY" and row["manifest"] and row["scan_v1"]
                raise _Cut
            return mark(name, *args, **kw)

        with monkeypatch.context() as patch, pytest.raises(_Cut):
            patch.setattr(timing, "mark", cut)
            _stream(q, ticket)
    _change(root, change)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        assert next(q.cards()).recovery == "VERIFIED"
        prompt, = q.pending_restart()
        q.decide_restart(prompt, resume=True)
        with pytest.raises(ValueError, match="STALE"):
            q.progress(ticket, "VERIFY", 1)
        _dispatch(owner, q, monkeypatch)
        # fast-v1 binds identity and metadata, never bytes.
        if change == "same" or (not on and change.startswith("bytes")):
            _outcome(q, ticket, "DONE")
        else:
            assert q.job(job.job_id)["reason"] == "QUEUE_SOURCE_CHANGED"
            _outcome(q, ticket, "FAILED")


@pytest.mark.parametrize("on", [True, False])
@pytest.mark.parametrize("stage", ["SCAN", "VERIFY"])
def test_unverified_restart(tmp_path, monkeypatch, on, stage):
    from otis_culling.desktop import folder_queue_controller as fifo

    path, _, snap = _stream_fixture(tmp_path, monkeypatch, on)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        assert next(q.cards()).recovery == "WAITING"
        ticket = q.claim(job)
        progress = fifo._Attempt._progress

        def stop(worker, phase, done=0, total=None):
            progress(worker, phase, done, total)
            if (stage == "SCAN" and phase == "ANALYZING") or (stage == phase == "VERIFY" and done == 1):
                raise _Cut

        monkeypatch.setattr(fifo._Attempt, "_progress", stop)
        with pytest.raises(_Cut):
            _stream(q, ticket)
        q.stop(ticket, "FOREGROUND")
        assert next(q.cards()).recovery == stage
        assert not q.next_ticket() and not q.claim(ticket)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        prompt, = q.pending_restart()
        assert next(q.cards()).recovery == stage
        assert not q.job(job.job_id)["manifest"]
        with pytest.raises(ValueError, match="INCOMPLETE_MANIFEST"):
            q.decide_restart(prompt, resume=True)
        with pytest.raises(ValueError, match="INCOMPLETE_MANIFEST"):
            q.start("batch", resume=True)
        assert not q.next_ticket() and not q.claim(prompt[1][0])
        q.decide_restart(prompt, resume=False)
        _outcome(q, ticket, "CANCELLED")
        assert next(q.cards()).recovery == "TERMINAL"


@pytest.mark.parametrize("after", [False, True])
def test_fence_ack(tmp_path, monkeypatch, after):
    path, _, snap = _stream_fixture(tmp_path, monkeypatch)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        ticket = q.claim(job)
        atomic = storage.atomic_write

        @contextmanager
        def fault(db):
            with atomic(db):
                yield
                if not q.job(job.job_id)["manifest"]:
                    return
                if not after:
                    raise sqlite3.OperationalError("before_commit")
            raise sqlite3.OperationalError("lost_ack")

        error = "lost_ack" if after else "before_commit"
        with monkeypatch.context() as patch, pytest.raises(sqlite3.OperationalError, match=error):
            patch.setattr(storage, "atomic_write", fault)
            _stream(q, ticket)
        assert owner.blocked and _counts(q.db)[:3] == (0, 0, 0)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        prompt, = q.pending_restart()
        assert bool(q.job(job.job_id)["manifest"]) == after
        q.decide_restart(prompt, resume=after)
        if after:
            _dispatch(owner, q, monkeypatch)
        _outcome(q, job, "DONE" if after else "CANCELLED")


@pytest.mark.parametrize("race", ["yield", "cancel", "stale", "io"])
def test_fence_race(tmp_path, monkeypatch, race):
    from otis_culling.desktop import folder_queue_controller as fifo

    path, _, snap = _stream_fixture(tmp_path, monkeypatch)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        ticket = q.claim(job)
        token = fifo.CancelToken()
        manifest = JobInputs.manifest

        def race_write(inputs, rows):
            assert not q.db.in_transaction
            mark = manifest(inputs, rows)
            if race == "io":
                raise OSError("fixture")
            if race == "yield":
                token.cancel()
            else:
                with owner.connect() as other:
                    if race == "cancel":
                        other.cancel(ticket)
                    else:
                        other.stop(ticket, "FOREGROUND")
            return mark

        monkeypatch.setattr(JobInputs, "manifest", race_write)
        expected = {"yield": fifo.FingerprintCancelled, "io": OSError}.get(race, ValueError)
        with pytest.raises(expected, match="STALE" if expected is ValueError else None):
            fifo._Attempt(q, ticket, token, q.inputs(ticket), tuple)._analyze(None, None)
        assert not q.job(job.job_id)["manifest"] and _counts(q.db)[:3] == (0, 0, 0)
        if race == "yield":
            q.stop(ticket, "FOREGROUND")
        if race in ("yield", "stale"):
            assert not q.next_ticket()
            q.cancel(ticket)
        else:
            q.settle(ticket, "SOURCE_ENTRY_IO")
        _outcome(q, job, "FAILED" if race == "io" else "CANCELLED")


@pytest.mark.parametrize("where", ["before", "after"])
@pytest.mark.parametrize("change", ["order", "missing", "extra", "id", "role", "path", "members", "conflict"])
def test_fence_members(tmp_path, monkeypatch, where, change):
    from otis_culling.desktop import folder_queue_controller as fifo
    from otis_culling.workflows import stream_analysis

    path, _, snap = _stream_fixture(tmp_path, monkeypatch)

    def mutate(rows, *args, **kwargs):
        if change == "order":
            rows.reverse()
        elif change == "missing":
            rows.pop()
        elif change == "extra":
            rows.append(rows[0])
        else:
            asset = rows[0].asset
            fields = {"id": dict(asset_id="unexpected"), "role": dict(media_type="RAW"),
                      "path": dict(path=rows[1].asset.path), "members": dict(companions=(asset.path,)),
                      "conflict": dict(pair_conflict=not asset.pair_conflict)}
            rows[0].asset = replace(asset, **fields[change])

    stream = fifo.analyze_stream

    def intercept(*args, **kw):
        verified = kw["on_verified"]

        def inject(rows):
            altered = list(rows)
            mutate(altered)
            verified(tuple(altered))

        return stream(*args, **dict(kw, on_verified=inject))

    if where == "before":
        monkeypatch.setattr(fifo, "analyze_stream", intercept)
    else:
        monkeypatch.setattr(stream_analysis, "finalize_groups", mutate)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        ticket = q.claim(job)
        with pytest.raises(ValueError, match="QUEUE_SOURCE_CHANGED"):
            _stream(q, ticket)
        assert bool(q.job(job.job_id)["manifest"]) == (where == "after")
        assert _counts(q.db)[:3] == (0, 0, 0)


def test_legacy_fence(tmp_path, monkeypatch):
    path, _, snap = _stream_fixture(tmp_path, monkeypatch)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        done, = q.enqueue("done", [snap], start=True)
        _dispatch(owner, q, monkeypatch)
        _outcome(q, done, "DONE")
        old = dict(q.job(done.job_id))
        del old["scan_v1"]
        pending, = q.enqueue("partial", [snap], start=True)
        t = q.claim(pending)
        q.progress(t, "GROUPING", 2, 2)
        q.db.execute("ALTER TABLE folder_jobs_v1 DROP COLUMN scan_v1")
    for _ in range(2):
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            assert dict(q.job(done.job_id)) == dict(old, scan_v1=None)
            row = q.job(pending.job_id)
            assert row["snapshot"] == snap.payload and row["checksum"] == snap.checksum
            assert row["scan_v1"] is row["manifest"] is None
            prompt, = q.pending_restart()
            with pytest.raises(ValueError, match="INCOMPLETE_MANIFEST"):
                q.decide_restart(prompt, resume=True)
            assert not q.next_ticket() and _counts(q.db)[:3] == (1, 2, 2)


def test_fence_postflight(tmp_path, monkeypatch):
    from otis_culling.desktop import folder_queue_controller as fifo
    from otis_culling.models import health, isolated_face
    from otis_culling.storage import observation_cache
    from otis_culling.storage.analysis_checkpoints import AnalysisCheckpointStore

    path, _, snap = _stream_fixture(tmp_path, monkeypatch)
    model = dict(name="test", path="fixture", sha256="b"*64, required=False, status="OK")
    monkeypatch.setattr(fifo, "probe_hardware", lambda worker: None)
    monkeypatch.setattr(health, "worker_health_provider", lambda *a, **kw: [model])
    monkeypatch.setattr(health, "check_model_health", lambda *a, **kw: [dict(model, sha256="a"*64)])
    monkeypatch.setattr(Runtime, "from_health", staticmethod(
        lambda entries: RUNTIME if entries == [model] else replace(RUNTIME, models="changed")))
    monkeypatch.setattr(isolated_face, "IsolatedFaceAnalyzer", lambda *a, **kw: SimpleNamespace(close=lambda: None))
    monkeypatch.setattr(observation_cache, "production_measurement_signature", lambda *a, **kw: {"test": 1})
    monkeypatch.setattr(AnalysisCheckpointStore, "publish_observations", lambda *a, **kw: pytest.fail("published"))
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        controller = fifo.FolderQueueController(owner, occupied=tuple)
        with pytest.raises(fifo.QueueBlocked, match="QUEUE_RUNTIME_CHANGED"):
            controller._next(q, fifo.CancelToken())
        assert q.job(job.job_id)["manifest"] and _counts(q.db)[:3] == (0, 0, 0)


@pytest.mark.parametrize("on", [True, False])
def test_yield_fence(tmp_path, monkeypatch, on):
    path, root, snap = _stream_fixture(tmp_path, monkeypatch, on)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        first = q.claim(job)
        _stream(q, first)
        before = q.job(job.job_id)
        q.stop(first, "FOREGROUND")
        second = q.claim(q.next_ticket())
        assert second.attempt == first.attempt + 1
        _change(root, "replace_companion")
        with pytest.raises(ValueError, match="QUEUE_SOURCE_CHANGED"):
            _stream(q, second)
        after = q.job(job.job_id)
        for key in ("scan_v1", "manifest", "snapshot", "checksum"):
            assert before[key] and before[key] == after[key]
        q.settle(second, "QUEUE_SOURCE_CHANGED")
        _outcome(q, second, "FAILED")


@pytest.mark.parametrize("column", ["scan_v1", "manifest"])
def test_damaged_fence(tmp_path, monkeypatch, column):
    path, _, snap = _stream_fixture(tmp_path, monkeypatch)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        job, = q.enqueue("batch", [snap], start=True)
        ticket = q.claim(job)
        _stream(q, ticket)
        q.stop(ticket, "FOREGROUND")
        q.db.execute(f"UPDATE folder_jobs_v1 SET {column}='broken' WHERE job_id=?", (job.job_id,))
        assert not q.next_ticket() and not q.claim(ticket)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        prompt, = q.pending_restart()
        with pytest.raises(ValueError, match="INCOMPLETE_MANIFEST"):
            q.decide_restart(prompt, resume=True)
        assert q.job(job.job_id)[column] == "broken"
        assert _counts(q.db)[:3] == (0, 0, 0)


def test_restart(tmp_path, monkeypatch):
    from threading import Event
    from otis_culling.desktop import folder_queue_controller as fifo
    from otis_culling.workflows.work_scheduler import WorkScheduler

    path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(path)
    db = catalog.connection
    ReviewHistory(path, connection=db)
    ensure_schema(db)
    base = CullingSettings(workflow_version=3)
    policy = ProfileStore(db, base, enable_shoot_v4=True).snapshot(FACTORY, "less_review")
    settings = enable_raw_quality_revision(snapshot_settings(base, policy))
    a, b, c, d = (tmp_path / name for name in "ABCD")
    sa, ra = _album(a, settings, "Gu A")
    sb, rb = _album(b, settings, "Gu B", False)
    sc, rc = _album(c, settings, "Gu C")
    sd, rd = _album(d, settings, "Gu D")
    old = catalog.record_run(d, None, source_mode="JPG_PLUS_RAW", records=rd, settings=settings)
    now = [0.]
    work = WorkScheduler(lambda: now[0])
    slow, finish, retried = Event(), Event(), Event()
    calls = []

    def attempt(self):
        t, q = self.ticket, self.queue
        calls.append((self.settings.verify_images, self.settings.decision_policy["name"]))
        if len(calls) == 1:
            _seal(q, t, ra)
            slow.set()
            assert finish.wait(5)
            self._check()
        else:
            retried.set()
            assert self.cancel_token._stop.wait(5)
            self._check()

    monkeypatch.setattr(fifo._Attempt, "run", attempt)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        first, second, third = q.enqueue("run", [sa, sb, sc])
        q.start("run")
        partial = q.claim(first)
        _seal(q, partial, ra)
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        controller = fifo.FolderQueueController(owner, occupied=tuple, work=work)
        assert not controller.recover(lambda prompt: None)
        assert not q.next_ticket() and q.job(first.job_id)["manifest"] is not None
        assert controller.recover(lambda prompt: True)
        assert not controller.busy() and q.next_ticket().attempt == 1
        settings.decision_policy["name"] = "edited after enqueue"
        thread = controller.start()
        assert slow.wait(5) and controller.start() is thread
        settings.verify_images = False
        settings.decision_policy.clear()
        # A foreground writer on another run needs no heavy ticket.
        scope = WriteScope.capture((d, None), q.reservations(), run_id=old.run_id)
        with storage.atomic_write(db):
            scope.check((d, None), q.reservations(), run_id=old.run_id)
            rd[0].decision.override = True
            rd[0].decision.revision += 1
            catalog.update_decisions(old.run_id, rd[:1], expected_revisions={"a": 0}, manual_review=True)
        fg = work.request("full")
        now[0] += 150
        assert not work.take(fg)
        finish.set()
        with work._changed:
            assert work._changed.wait_for(lambda: work.take(fg), timeout=5)
        assert q.job(first.job_id)["state"] == "YIELDED" and q.next_ticket().attempt == 2
        work.release(fg)
        now[0] += 2
        work.wake()
        assert retried.wait(5)
        controller.request_close()
        thread.join(5)
        assert not controller.busy() and not controller.blocker
        assert q.job(first.job_id)["state"] == "INTERRUPTED" and not q.next_ticket()
        assert calls == [(True, "Gu A")] * 2

    # Reopen at increasingly late boundaries. No attempt may publish a partial R.
    for cut in ("claim", "scan", "manifest", "postflight", "before_commit", "lost_ack"):
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            assert not q.next_ticket() and _counts(q.db)[:3] == (1, 2, 0)
            prompt, = q.pending_restart()
            q.decide_restart(prompt, resume=True)
            with pytest.raises(ValueError, match="STALE"):
                q.decide_restart(prompt, resume=False)
            t = q.claim(q.next_ticket())
            assert t.job_id == first.job_id
            if cut == "claim":
                continue
            q.progress(t, "SCANNING", 1)
            if cut == "scan":
                continue
            args = _ready(q, t, ra)
            if cut == "manifest":
                continue
            q.inputs(t).verify(ra, q.job(t.job_id)["manifest"], CANCEL)
            if cut == "postflight":
                continue
            atomic = storage.atomic_write

            @contextmanager
            def fault(conn):
                with atomic(conn):
                    yield
                    if cut == "before_commit":
                        raise sqlite3.OperationalError(cut)
                raise sqlite3.OperationalError(cut)

            with monkeypatch.context() as patch, pytest.raises(sqlite3.Error, match=cut):
                patch.setattr(storage, "atomic_write", fault)
                q.commit(t, ra, **args)
            assert owner.blocked

    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        assert _counts(q.db)[:3] == (2, 4, 1)
        assert not q.next_ticket() and not q.claim(q.tickets("run")[0])
        prompt, = q.pending_restart()
        q.decide_restart(prompt, resume=True)
        t = q.claim(q.next_ticket())
        assert t.job_id == second.job_id and not q.inputs(t).settings.verify_images
        _seal(q, t, rb)
        q.stop(t, "FOREGROUND")
        t = q.claim(q.next_ticket())
        assert not q.inputs(t).settings.verify_images and q.inputs(t).settings.decision_policy["name"] == "Gu B"
        q.checkpoint(t, rb)
        q.cancel(t)
        with monkeypatch.context() as patch, pytest.raises(sqlite3.Error, match="lost_ack"):
            patch.setattr(storage, "atomic_write", fault)
            q.deliver_next()

    for _ in range(2):
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            controller = fifo.FolderQueueController(owner, occupied=tuple, work=work)
            controller.recover(lambda prompt: False)
            assert not q.pending_restart() and not q.next_ticket() and not q.deliver_next()
            assert [q.job(t.job_id)["state"] for t in q.tickets("run")] == ["DONE", "CANCELLED", "WITHDRAWN"]
            assert _counts(q.db)[:3] == (2, 4, 3)
            notices = read_notifications(db)
            assert len(notices) == 3 and len(catalog.list_runs()) == 2
            assert [(n["job_id"], n["status"]) for n in notices] == [
                ("run", "SUMMARY"), (second.job_id, "CANCELLED"), (first.job_id, "COMMITTED")]
            assert notices[-1]["run_id"] == q.job(first.job_id)["run_id"]
            assert notices[-1]["result"]["name"] == "Gu A"
            assert not notices[1]["run_id"] and not notices[0]["run_id"]
            assert not (tmp_path / "transfer_journals").exists()
            _, saved, _ = SessionCatalog.load_run_snapshot_readonly(path, old.run_id)
            assert saved[0].decision.override is True and saved[0].decision.revision == 1
    catalog.close()


def test_history_outbox(tmp_path):
    path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(path)
    db = catalog.connection
    ensure_schema(db)
    base = CullingSettings(workflow_version=3)
    policy = ProfileStore(db, base, enable_shoot_v4=True).snapshot(FACTORY, "less_review")
    settings = enable_raw_quality_revision(snapshot_settings(base, policy))
    albums = []
    for i, name in enumerate(("Trùng", "Trùng", "Hủy", "Lỗi", "Rút")):
        root = tmp_path / str(i)
        root.mkdir()
        albums.append(_album(root / name, settings, "Gu " + str(i), on=i != 1))
    snaps = [s for s, _ in albums]
    assert not list(storage.cancelled_history(db))
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        jobs = q.enqueue("batch", [*snaps, snaps[0]], start=True)
        assert len(jobs) == 5 and q.enqueue("batch", [*snaps, snaps[0]], start=True) == jobs
        cards = list(q.cards())
        assert cards[0].percent is None and cards[0].intent == ("WAITING", "withdraw")
        q.cancel(jobs[4], intent=cards[4].intent)
        settings.decision_policy.clear()
        entries = []
        for i in range(2):
            rows = albums[i][1]
            t = q.claim(jobs[i])
            with pytest.raises(ValueError, match="STALE"):
                q.cancel(jobs[i], intent=cards[i].intent)
            args = _ready(q, t, rows)
            q.progress(t, "SAVING", 2, 2)
            saving = list(q.cards())[i]
            assert saving.percent == 99 and saving.intent == ("RUNNING", "cancel")
            entries.append(q.commit(t, rows, **args))
            with pytest.raises(ValueError, match="STALE_ACTION"):
                q.cancel(t, intent=saving.intent)
        a, b, *_ = q.cards()
        assert a.folder == b.folder == "Trùng" and a.run_id != b.run_id
        for i, card in enumerate((a, b)):
            assert card.run_id == entries[i].run_id and card.percent == 100
            assert card.gu == f"Gu {i}" and bool(card.verify) == (i == 0)
            _, _, gu = catalog.load_run_snapshot(card.run_id)
            assert gu.verify_images == (i == 0) and gu.decision_policy["name"] == card.gu
        # A later manual edit changes R, never the pending notice.
        changed = albums[0][1][0]
        changed.decision.override = True
        changed.decision.revision += 1
        catalog.update_decisions(a.run_id, [changed], expected_revisions={"a": 0}, manual_review=True)
        assert catalog._entry(a.run_id).kept != entries[0].kept
        q.cancel(a.ticket, intent=a.intent)
        t = q.claim(jobs[2])
        q.progress(t, "VERIFY", 1, 2)
        q.cancel(t, intent=("RUNNING", "cancel"))
        assert list(q.cards())[1].intent == ("CANCEL_REQUESTED", None)
        assert not list(storage.cancelled_history(db))
        q.cancelled(t)
        cancelled = list(q.cards())[1]
        q.cancel(t, intent=cancelled.intent)
        q.fail(jobs[3], "QUEUE_EMPTY_SOURCE")
        assert [card.state for card in q.cards()] == ["DONE", "FAILED"]
        assert len(catalog.list_runs()) == 2
        (_, metadata, count, total), = storage.cancelled_history(db)
        assert (metadata["folder"], metadata["gu"], count, total) == ("Hủy", "Gu 2", 1, 2)
        assert not q.job(t.job_id)["snapshot"] and not q.job(t.job_id)["run_id"]
        # Roll back a failed notice insertion without disabling the analysis owner.
        q.db.execute("""CREATE TEMP TRIGGER fail_notice BEFORE INSERT ON otis_notifications
                      BEGIN SELECT RAISE(ABORT,'notice failed'); END""")
        with pytest.raises(sqlite3.Error, match="notice failed"):
            q.deliver_next()
        assert not owner.blocked and not read_notifications(db)
        q.db.execute("DROP TRIGGER fail_notice")
        notices = list(iter(q.deliver_next, None))
        assert len(notices) == 5
        for i, n in enumerate(notices[:2]):
            assert n["run_id"] == entries[i].run_id and n["job_id"] == jobs[i].job_id
            assert n["result"]["kept"] == entries[i].kept and n["result"]["name"] == f"Gu {i}"
        assert [json.loads(n["diagnostic"])["folder"] for n in notices[2:4]] == ["Hủy", "Lỗi"]
        assert json.loads(notices[-1]["diagnostic"]) == {"DONE": 2, "CANCELLED": 1, "FAILED": 1, "WITHDRAWN": 1}
        db.execute("DELETE FROM otis_notifications WHERE id=?", (notices[0]["id"],))
        assert catalog.forget(a.run_id)
    for _ in range(2):
        with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
            assert not q.pending_restart() and not q.next_ticket() and not q.deliver_next()
            assert len(read_notifications(db)) == 4
            assert [r.run_id for r in catalog.list_runs()] == [b.run_id]
    with storage.own_queue(path, RUNTIME) as owner, owner.connect() as q:
        fresh, = q.enqueue("again", snaps[:1], start=True)
        assert fresh.job_id != a.ticket.job_id and q.next_ticket() == fresh
    catalog.close()


def test_queue_receipt(tmp_path, monkeypatch):
    """No Qt. Only the executable, catalog and checkout inside tmp_path are used."""
    from hashlib import sha256
    import sys
    from unittest.mock import Mock
    import psutil
    from otis_culling import __version__
    from otis_culling.desktop.folder_queue_controller import FolderQueueController, enable_queue
    from otis_culling.diagnostics import timing
    from otis_culling.workflows.queue_receipt import verify_queue_build

    folder = tmp_path / "dist" / "dev-candidate-abcdef012345-1-2"
    folder.mkdir(parents=True)
    (tmp_path / "models").mkdir()
    (tmp_path / "pyproject.toml").touch()
    resolver = tmp_path / "src/otis_culling/models/installed.py"
    resolver.parent.mkdir(parents=True)
    resolver.touch()
    exe = folder / "OTIS_CULLING.exe"
    exe.write_bytes(b"MZ" + b"fixture" * 100)
    report = folder / "build-report.json"
    (tmp_path / "OTIS_CULLING.spec").write_bytes(b"spec")
    (tmp_path / "requirements-windows-build.txt").write_bytes(b"psutil==7.2.2\n")
    fields = dict(
        status="PACKAGE_CONTENTS_VERIFIED", version=__version__, build_mode="DEV_CANDIDATE",
        runtime_model_layout="SHARED_CHECKOUT", runtime_model_relative_path="../../models",
        source_git_commit="abcdef012345" + "1"*28, source_date_epoch="1798393570",
        started_at_utc="2026-12-27T17:46:35+00:00", finished_at_utc="2026-12-27T17:48:55+00:00",
        python="3.12.10", platform="Windows-10", native_gui_smoke="NOT_RUN", authenticode_status="NotSigned",
        exe=exe.name, exe_size_bytes=exe.stat().st_size, exe_sha256=sha256(exe.read_bytes()).hexdigest(),
        spec_sha256=sha256(b"spec").hexdigest(), dependency_lock_sha256=sha256(b"psutil==7.2.2\n").hexdigest(),
        dependency_versions={"psutil": "7.2.2"}, runtime_model_sha256={"model": "b"*64},
        model_asset_sha256={"asset": "c"*64},
        archive_native_entries={k: [k] for k in ("rawpy_extension", "libraw", "onnxruntime", "mediapipe")},
        runtime_backend=dict(distribution="onnxruntime", providers=["CPUExecutionProvider"], native_sha256={}))
    monkeypatch.delenv("OTIS_CULLING_MODELS", raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(path)
    action = Mock()
    window = SimpleNamespace(session_catalog=catalog, _close_pending=False, status_label=Mock(),
                             otis_actions=SimpleNamespace(menu_actions={"queue": action}))

    def denied():
        action.reset_mock()
        build = verify_queue_build()
        assert build is None
        assert not enable_queue(window, None, build)
        action.setEnabled.assert_called_once_with(False)
        assert "biên nhận" in action.setToolTip.call_args.args[0].lower()
        assert not hasattr(window, "_folder_queue_controller")

    try:
        with storage.lock_catalog(path) as owner:
            owner.initialize()
            controller = FolderQueueController(owner, occupied=tuple)
            session = SimpleNamespace(controller=controller, timer=SimpleNamespace(isActive=lambda: True))
            denied()  # missing
            report.mkdir()
            denied()  # unreadable as a file
            report.rmdir()
            for raw in (b"[]", b"null", b"{}", b'"text"', b"1", b"{", b"\xff", b"["*2000 + b"]"*2000):
                report.write_bytes(raw)
                denied()
                assert timing.build_identity() == {"build_commit": "UNKNOWN"}
            for missing in fields:
                report.write_text(json.dumps({k: v for k, v in fields.items() if k != missing}))
                denied()
            for bad in (
                dict(source_git_commit="qa", exe_sha256=""), dict(source_git_commit="UNKNOWN"),
                dict(source_git_commit=""), dict(source_git_commit="a"*39+"g"), dict(source_git_commit=123),
                dict(exe_sha256="a"*64), dict(exe_sha256="z"*64), dict(exe_sha256=[]),
                dict(exe="wrong.exe"), dict(exe_size_bytes=True), dict(exe_size_bytes=123),
                dict(schema_version=2), dict(version="0.0"), dict(build_mode="HANDOFF_PORTABLE"),
                dict(runtime_model_layout="LOCAL"), dict(runtime_model_relative_path="models"),
                dict(status="FAILED"), dict(python=None), dict(archive_native_entries=[]),
                dict(runtime_backend=None), dict(dependency_versions={}), dict(runtime_model_sha256=[]),
                dict(spec_sha256="b"*64), dict(dependency_lock_sha256="c"*64),
            ):
                report.write_text(json.dumps(dict(fields, **bad)))
                denied()
            good = json.dumps(fields)
            report.write_text('{"status":"FAILED",' + good[1:])
            denied()
            report.write_text(good)
            with monkeypatch.context() as change:
                change.setattr(sys, "frozen", False)
                denied()
            original = exe.read_bytes()
            exe.write_bytes(original[::-1])
            denied()  # equal length, different bytes
            exe.write_bytes(original)
            verified = verify_queue_build()
            assert verified and verified.commit == fields["source_git_commit"]
            report.write_text("[]")
            assert not enable_queue(window, session, verified)
            report.write_text(good)
            verified = verify_queue_build()
            with monkeypatch.context() as change:
                change.setattr(psutil.Process, "children", Mock(side_effect=psutil.AccessDenied()))
                assert not enable_queue(window, session, verified)
            with monkeypatch.context() as change:
                change.setattr(session.timer, "isActive", lambda: False)
                assert not enable_queue(window, session, verified)
            assert not hasattr(window, "_folder_queue_controller")
            action.reset_mock()
            assert enable_queue(window, session, verified)
            action.setEnabled.assert_called_once_with(True)
            assert window._folder_queue_controller is controller and session.build is verified
            assert owner.runtime is None and not controller.busy()

            # A clean install has no checkout, DEV dist tree or external models.
            installed = tmp_path / "installed"
            models = installed / "models"
            models.mkdir(parents=True)
            installed_exe = installed / exe.name
            installed_exe.write_bytes(original)
            monkeypatch.setattr(sys, "executable", str(installed_exe))
            for name in ("OTIS_CULLING.spec", "requirements-windows-build.txt"):
                (installed / name).write_bytes((tmp_path / name).read_bytes())
            names = (
                "blinkcnn.onnx", "clip_vision_uint8.onnx", "dinov2_small_uint8.onnx",
                "face_detection_yunet_2023mar.onnx", "face_recognition_sface_2021dec.onnx",
                "face_recognition_sface_2021dec.onnx.manifest.json", "hand_landmarker.task",
                "pca_dinov2_32.npz", "pose_landmarker_lite.task", "selfie_multiclass.onnx",
                "SFACE-LICENSE.txt", "SFACE-PROVENANCE.json",
            )
            for name in names:
                (models / name).write_bytes(b"fixture")
            hashes = dict.fromkeys(names, sha256(b"fixture").hexdigest())
            portable = dict(fields, build_mode="HANDOFF_PORTABLE", runtime_model_layout="LOCAL",
                            runtime_model_relative_path="models", runtime_model_sha256=hashes)
            installed_report = installed / report.name
            installed_report.write_text(json.dumps(portable))
            assert verify_queue_build() is not None
            for mismatch in (dict(build_mode="DEV_CANDIDATE"), dict(runtime_model_relative_path="../models"),
                             dict(runtime_model_sha256={names[0]: hashes[names[0]]}),
                             dict(spec_sha256="e"*64), dict(dependency_lock_sha256="f"*64)):
                installed_report.write_text(json.dumps(dict(portable, **mismatch)))
                assert verify_queue_build() is None
            installed_report.write_text(json.dumps(portable))
            (models / names[0]).write_bytes(b"changed")
            assert verify_queue_build() is None
            (models / names[0]).unlink()
            assert verify_queue_build() is None
    finally:
        catalog.close()
