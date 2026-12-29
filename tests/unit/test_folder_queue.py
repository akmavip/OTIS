"""Queue calculation, admission and lifecycle boundaries without Qt."""
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.culling import keep_series
from otis_culling.culling.delivery_context import reconcile_delivery
from otis_culling.culling.merge_review import stage_review_plans
from otis_culling.culling.scenes import resolve_manual_choices
from otis_culling.desktop.review_controller import ReviewHistory
from otis_culling.desktop.review_filters import indexed_photo, select_export_records
from otis_culling.diagnostics.refilter_parity import decision_snapshot
from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9
from otis_culling.engine import PhotoAnalysis
from otis_culling.culling.keep_budget import apply_keep_budget
from otis_culling.otis_profiles import FACTORY, ProfileStore, enable_raw_quality_revision, snapshot_settings
from otis_culling.sources.fingerprints import capture_source_fingerprints
from otis_culling.storage.analysis_checkpoints import AnalysisCheckpointStore
from otis_culling.storage.review_locks import remember_review_lock, restore_scan_choice
from otis_culling.storage.session_catalog import SessionCatalog
from otis_culling.workflows.folder_run import finalize_results, mark_fresh_results, prepare_settings, restore_choices
from tests.test_keep_pose_logic import png, rec


def _original(rows, settings, lookup, choice, token):
    """Frozen single-run calculation from app.py at ddf8847."""
    for row in rows:
        prior = lookup(row.asset.asset_id)
        if not row.thumbnail_png and prior is not None:
            row.thumbnail_png = prior.thumbnail_png
        saved = choice(row)
        if saved is not None:
            row.decision.set_manual(saved, restored=(
                prior is None or prior.decision.override is not saved or prior.decision.restored_override
            ))
        if prior is not None and saved == prior.decision.override:
            row.decision.revision = max(row.decision.revision, prior.decision.revision)
    if token:
        for row in rows:
            row.quality_evidence["fresh_cache_token_v9"] = token
    locked = {r.asset.asset_id for r in rows if r.decision.override is not None}
    updates, _ = stage_review_plans(rows, [], locked, settings)
    by_id = {r.asset.asset_id: r for r in updates}
    rows = [by_id.get(r.asset.asset_id, r) for r in rows]
    resolve_manual_choices(rows)
    if any(r.quality_evidence.get("delivery_v9", {}).get("selector_version") in (2, 3, 4) for r in rows):
        reconcile_delivery(rows)
    return rows


def _measurements(root):
    rows = []
    for i in range(4):
        path = root / f"{i}.jpg"
        path.write_bytes(png([]))
        asset = PhotoAsset(str(i), path, root, path.name, media_type="JPG",
                           capture_clock=dict(version=1, seconds=1700000000. + i * 500, kind="LOCAL"))
        rows.append(PhotoAnalysis(
            asset, PhotoDecision(str(i)), status="OK", workflow_version=3, sharpness=30. + i,
            source_fingerprints=capture_source_fingerprints([path]),
            quality_evidence={"variant_observation": dict(version=1, status="MEASURED", people=[])},
        ))
    return rows


def _snapshot(rows, settings):
    return (decision_snapshot(rows, settings),
            [(r.asset.asset_id, r.decision.revision, indexed_photo(r).category) for r in rows],
            [r.asset.asset_id for r in select_export_records(rows, keep=True)])


def test_frozen_queue_identity_survives_reextraction_only_for_bundled_face(tmp_path, monkeypatch):
    import sys
    from otis_culling.diagnostics import timing
    from otis_culling.models import bundled
    from otis_culling.workflows.folder_queue import Runtime

    monkeypatch.setattr(timing, "build_identity", lambda: {"build_commit": "same"})

    def identity(root, *, custom=None, digest=bundled.FACE_SHA256):
        monkeypatch.setattr(sys, "_MEIPASS", str(root), raising=False)
        path = custom or bundled.bundled_face_candidate()
        return Runtime.from_health([dict(name="face", path=str(path), sha256=digest)])

    first, second = tmp_path / "_MEI1", tmp_path / "_MEI2"
    expected = identity(first)
    assert identity(second) == expected
    assert identity(second, digest="a" * 64) != expected
    custom = tmp_path / "custom" / "face_landmarker.task"
    assert identity(second, custom=custom) != expected
    assert identity(second, custom=custom) != identity(second, custom=tmp_path / custom.name)


def test_single_parity(tmp_path, monkeypatch):
    monkeypatch.setattr(keep_series, "_open_dino", lambda: object())
    monkeypatch.setattr(keep_series, "_subject_cls", lambda *a: None)
    monkeypatch.setenv("OTIS_DINO_WORKERS", "1")
    catalog = SessionCatalog(tmp_path / "sessions.db")
    try:
        ReviewHistory(catalog.db_path, connection=catalog.connection)
        base = CullingSettings(workflow_version=3)
        store = ProfileStore(catalog.connection, base, enable_shoot_v4=True)
        policy = store.snapshot(FACTORY, "less_review")
        policy["keep_budget"] = dict(KEEP_BUDGET_DEFAULTS_V9, enabled=True, fit_mode="count", fit_count=2, fit_absolute=True)
        resumed = prepare_settings(
            base, base, configure=lambda value: snapshot_settings(value, policy),
            studio=catalog.preferences.studio.for_new_analysis, fresh=False, resume_cached=True,
        )
        assert resumed == snapshot_settings(base, policy)
        for folder in ("a", "b"):
            root = tmp_path / folder
            root.mkdir()
            measured = _measurements(root)
            live = deepcopy(measured[0])
            live.thumbnail_png = png([])
            live.decision.set_manual(True)
            live.decision.revision = 7
            if folder == "a":
                remember_review_lock(catalog.connection, live, (root, None))
            for token in (None, "a" * 32):
                draft = deepcopy(policy)
                expected = enable_raw_quality_revision(snapshot_settings(
                    replace(base, learn_preferences=not token), draft))
                settings = prepare_settings(
                    replace(base, learn_preferences=False, destination_root=root), base,
                    configure=lambda value: snapshot_settings(value, draft),
                    studio=catalog.preferences.studio.for_new_analysis,
                    fresh=bool(token), resume_cached=False,
                )
                draft["keep_budget"]["fit_count"] = 3
                assert settings == expected and settings.decision_policy["keep_budget"]["fit_count"] == 2
                window = SimpleNamespace(
                    source_folder=root, raw_folder=None, session_catalog=catalog, settings=settings,
                    _analysis_worker=SimpleNamespace(fresh_cache_token=token, run_generation=1),
                    _live_generation=1, _live_run_id="live", _active_catalog_run_id=None,
                    analysis_finished=False)
                def choice(row):
                    return restore_scan_choice(window, row, final=True)

                lookup = {"0": live}.get if folder == "a" and not token else {}.get
                with AnalysisCheckpointStore(tmp_path / "cache.db", root, None, settings, "fake") as cp:
                    assert all(cp.get(r.asset.asset_id) is None for r in measured)
                    for r in measured:
                        cp.put(r)
                    warm = [cp.get(r.asset.asset_id) for r in measured]
                    assert warm == measured
                    cp.clear()
                for origin, rows in (("cold", deepcopy(measured)), ("warm", warm)):
                    for row in rows:
                        row.thumbnail_png = png([])
                        # Fixed group evidence at the post-measurement boundary.
                        row.quality_evidence.update(rec(row.asset.asset_id, 0, people=0).quality_evidence)
                        row.decision.group_id = "g" if row.asset.asset_id in ("2", "3") else None
                    rows[1].quality_evidence["table_coverage"] = {"fixture": folder}
                    apply_keep_budget(rows, settings)
                    assert any("keep_budget_v6" in r.quality_evidence for r in rows)
                    rows[0].thumbnail_png = b""
                    reference = _original(deepcopy(rows), expected, lookup, choice, token)
                    restore_choices(rows, choice=choice, lookup=lookup)
                    mark_fresh_results(rows, token)
                    actual = finalize_results(rows, settings)
                    assert actual == reference
                    assert {indexed_photo(r).category for r in actual} >= {"KEEP", "RESERVE"}
                    assert _snapshot(actual, settings) == _snapshot(reference, expected)
                    assert actual[0].decision.override is (True if folder == "a" and not token else None)
                    if folder == "a" and not token:
                        assert actual[0].decision.revision >= 7 and actual[0].thumbnail_png
                    expected_keep = ["1", "3"]
                    if folder == "a" and not token:
                        expected_keep.insert(0, "0")
                    assert _snapshot(actual, settings)[2] == expected_keep
                    if origin == "cold":
                        baseline = _snapshot(actual, settings)
                    else:
                        assert _snapshot(actual, settings) == baseline
                    print(folder, bool(token), origin, baseline[1], "diff=0")
        changed = deepcopy(actual)
        changed[0].decision.override, changed[1].decision.override = True, False
        before = decision_snapshot(changed, settings)
        changed[0].decision.override, changed[1].decision.override = False, True
        after = decision_snapshot(changed, settings)
        assert Counter(x["action"] for x in before.values()) == Counter(x["action"] for x in after.values())
        assert {key for key in before if before[key]["action"] != after[key]["action"]} == {"0", "1"}
    finally:
        catalog.close()


def test_scope_guard(tmp_path, monkeypatch):
    import os
    from pathlib import Path
    import pytest
    from otis_culling.workflows.folder_scope import Folder, WriteScope, require_free
    from otis_culling.workflows.folder_queue import JobInputs

    a, b = tmp_path / "album", tmp_path / "album2"
    child = a / "raw"
    child.mkdir(parents=True)
    b.mkdir()
    held = (Folder.inspect(a),)
    assert held[0].overlaps(Folder.inspect(child))
    assert Folder.inspect(child).overlaps(held[0])
    assert not Folder.inspect(b).overlaps(held[0])
    for alias in (r"C:\album\raw", r"C:\ALBUM", r"C:\ALBUM~1", r"\\server\share\mapped"):
        physical = Folder(r"C:\Album", ((1, 7), (1, 1)))
        other = Folder(alias, ((1, 7 if alias.endswith(("~1", "mapped")) else 8),))
        with pytest.raises(ValueError, match="RESERVED"):
            require_free([other], [physical])
    with pytest.raises(OSError):
        Folder.inspect(tmp_path / "missing")
    original = Path.lstat
    with monkeypatch.context() as patch:
        patch.setattr(Path, "lstat", lambda p: SimpleNamespace(
            st_mode=original(p).st_mode, st_file_attributes=0x400) if p == a else original(p))
        with pytest.raises(ValueError, match="UNSAFE"):
            Folder.inspect(child)

    for roots in ((a, None), (b, a), (child, b), (tmp_path, None)):
        with pytest.raises(ValueError, match="RESERVED"):
            WriteScope.capture(roots, held)
    # Selected A never substitutes for open B. A stale editor / merge dialog
    # or a previously free relink, COPY, recovery or export target must recheck.
    args = dict(run_id="B", revisions={"same": 2})
    scope = WriteScope.capture((b, None), held, **args)
    scope.check((b, None), held, **args)
    for stale in (dict(args, run_id="A"), dict(args, revisions={"same": 3})):
        with pytest.raises(ValueError, match="STALE"):
            scope.check((b, None), held, **stale)
    with pytest.raises(ValueError, match="RESERVED"):
        scope.check((b, None), (Folder.inspect(b),), **args)
    for target in (child, a, tmp_path):
        operation = WriteScope.capture((b, None), (), targets=[target], **args)
        with pytest.raises(ValueError, match="RESERVED"):
            operation.check((b, None), held, targets=[target], **args)

    # Live command gates: a stale scene/merge/undo dialog, an unrelated
    # picker, both relink roles and a yet-to-exist COPY/recovery destination.
    from otis_culling.storage.folder_queue import own_queue
    from otis_culling.workflows.folder_queue import Runtime, Snapshot
    from otis_culling.workflows.folder_scope import guard_catalog, reserve_action, review_write
    db_path = tmp_path / "scope.db"
    catalog = SessionCatalog(db_path)
    runtime = Runtime("v11", "build1", "manifest1", "CPU")
    base = CullingSettings(workflow_version=3)
    policy = ProfileStore(catalog.connection, base, enable_shoot_v4=True).snapshot(FACTORY, "less_review")
    settings = enable_raw_quality_revision(snapshot_settings(base, policy))
    old = catalog.record_run(b, None, source_mode="JPG_PLUS_RAW", records=_measurements(b), settings=settings)
    window = SimpleNamespace(session_catalog=catalog, source_folder=b, raw_folder=None,
                             _selected_jpg=a, _active_catalog_run_id=old.run_id)
    job_a = Snapshot.freeze(a, settings, runtime, auto=True, max_resources=False)
    alternate = replace(settings, verify_images=False, decision_policy=dict(settings.decision_policy, name="other"))
    with own_queue(db_path, runtime) as owner, owner.connect() as queue:
        db = catalog.connection
        with reserve_action(db, (b, None), targets=(child / "out",)):
            assert not db.in_transaction
            with pytest.raises(ValueError, match="RESERVED"):
                queue.enqueue("during-file", [job_a])
        with review_write(window):
            assert db.in_transaction
        waiting, = queue.enqueue("waiting", [job_a])
        with pytest.raises(ValueError, match="RESERVED"):
            queue.enqueue("new-gu", [Snapshot.freeze(a, alternate, runtime, auto=False, max_resources=False)])
        queue.start("waiting")
        for state in ("WAITING", "RUNNING", "YIELDED"):
            assert queue.job(waiting.job_id)["state"] == state
            with review_write(window):
                assert db.in_transaction
            for dest in (a, child, child / "not-created", tmp_path):
                with pytest.raises(ValueError), reserve_action(db, (b, None), targets=(dest,)):
                    pytest.fail("overlapping COPY/recovery or relink")
            with pytest.raises(ValueError):
                guard_catalog(db, (a, None))
            window.source_folder = a
            with pytest.raises(ValueError), review_write(window):
                pytest.fail("stale run")
            window.source_folder = b
            if state == "WAITING":
                current = queue.claim(waiting)
            elif state == "RUNNING":
                queue.stop(current, "FOREGROUND")
        queue.cancel(current)
        assert queue.job(current.job_id)["state"] == "CANCELLED"
        with reserve_action(db, (b, None), targets=(a,)):
            assert not queue.reservations()
    catalog.close()

    rows = _measurements(b)
    job = JobInputs(Folder.inspect(b), CullingSettings(workflow_version=3), False, False)
    cancel = SimpleNamespace(is_cancelled=lambda: False)
    mark = job.manifest(rows)
    job.verify(rows, mark, cancel)
    with pytest.raises(ValueError):
        job.manifest([rows[0], rows[0]])
    with pytest.raises(ValueError):
        job.verify(rows[::-1], mark, cancel)
    xmp = b / "0.xmp"
    xmp.write_bytes(b"new")
    with pytest.raises(ValueError):
        job.verify(rows, mark, cancel)
    xmp.unlink()
    path = rows[0].asset.path
    old = path.stat()
    path.rename(tmp_path / "still-open.jpg")
    path.write_bytes(b"x" * old.st_size)
    os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
    assert path.stat().st_ino != old.st_ino and path.stat().st_mtime_ns == old.st_mtime_ns
    with pytest.raises(ValueError, match="SOURCE_CHANGED"):
        job.verify(rows, mark, cancel)
    rows[0].asset.path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        job.verify(rows, mark, cancel)
    b.rename(tmp_path / "old")
    b.mkdir()
    with pytest.raises(ValueError):
        scope.check((b, None), held, **args)


def test_job_verification_snapshot(tmp_path):
    import json
    import pytest
    from otis_culling.workflows.folder_queue import Runtime, Snapshot, digest, encode
    from otis_culling.domain.settings import serialize_settings

    runtime = Runtime("v11", "build1", "manifest1", "CPU")
    catalog = SessionCatalog(tmp_path / "sessions-v3.db")
    try:
        base = CullingSettings(workflow_version=3, studio_pitch_deg=12.0)
        store = ProfileStore(catalog.connection, base, enable_shoot_v4=True)
        frozen = []
        for name, on in (("A", True), ("B", False)):
            root = tmp_path / name
            root.mkdir()
            policy = dict(store.snapshot(FACTORY, "less_review"), name=name)
            settings = enable_raw_quality_revision(snapshot_settings(
                replace(base, verify_images=on, source_mode="RAW_ONLY" if on else "JPG_PLUS_RAW"), policy))
            job = Snapshot.freeze(root, settings, runtime, auto=on, max_resources=not on)
            frozen.append((job, json.loads(catalog._encode_settings(settings, settings.source_mode))))
            settings.decision_policy["name"] = "edited"
        for job, expected in frozen:
            loaded = job.open(runtime)
            assert serialize_settings(loaded.settings) == expected
            worker = loaded.worker_settings()
            assert type(worker) is CullingSettings
            assert json.loads(catalog._encode_settings(worker, worker.source_mode)) == expected
            assert loaded.auto == loaded.settings.verify_images != loaded.max_resources
            assert bool(loaded.roots[1]) == loaded.auto
            loaded.settings.decision_policy.clear()
            assert serialize_settings(job.open(runtime).settings) == expected
            with pytest.raises(ValueError):
                job.open(replace(runtime, models="drift"))
            with pytest.raises(ValueError):
                replace(job, checksum="bad").open(runtime)
            for change in ({"version": 2}, {"new": True}, {"auto": 1}, {"evidence": "unknown"}):
                spec = dict(json.loads(job.payload), **change)
                with pytest.raises(ValueError):
                    Snapshot(encode(spec), digest(spec)).open(runtime)
    finally:
        catalog.close()


def _measurement_order(tmp_path, monkeypatch):
    """Exercise the shared lifecycle without constructing a QThread or native model."""
    import pytest
    from otis_culling.models import health, isolated_face, variant_landmarks
    from otis_culling.storage import observation_cache
    from otis_culling.workflows.folder_run import measure_folder, TeardownError

    events = []
    entry = dict(name="face", status="OK", required=True, sha256="a"*64, path="fixture")
    (tmp_path / "source").mkdir()
    worker = SimpleNamespace(
        settings=CullingSettings(workflow_version=3), source_roots=(tmp_path / "source", None),
        checkpoint_path=tmp_path/"cache.db", cpu_fallback=False,
        model_health_provider=lambda *a, **kw: events.append("probe") or [entry],
        _cancel_requested=lambda: False, should_cancel=lambda: False)
    monkeypatch.setattr(health, "check_model_health", lambda *a, **kw: events.append("postflight") or [entry])
    monkeypatch.setattr(observation_cache, "production_measurement_signature", lambda *a, **kw: {"test": 1})
    monkeypatch.setattr(variant_landmarks, "close_variant_worker", lambda: events.append("variant_close"))
    monkeypatch.setattr(AnalysisCheckpointStore, "publish_observations",
                        lambda *a, **kw: events.append("publish") or True)
    close = AnalysisCheckpointStore.close

    def close_db(store):
        events.append("db_close")
        close(store)

    def close_face():
        events.append("face_close")
        if fault == "close":
            raise RuntimeError("fixture")

    monkeypatch.setattr(AnalysisCheckpointStore, "close", close_db)
    monkeypatch.setattr(isolated_face, "IsolatedFaceAnalyzer", lambda *a, **kw: SimpleNamespace(close=close_face))
    for fault in ("normal", "before_publish", "after_publish", "close"):
        events.clear()
        worker.should_cancel = lambda: ((fault == "before_publish" and "postflight" in events)
                                        or (fault == "after_publish" and "publish" in events))
        analyze = lambda *_: events.append("measure") or []
        if fault == "close":
            with pytest.raises(TeardownError):
                measure_folder(worker, analyze)
        else:
            assert measure_folder(worker, analyze) == ([] if fault == "normal" else None)
        assert events == (["probe", "measure", "postflight"]
                          + ([] if fault == "before_publish" else ["publish"])
                          + ["face_close", "db_close", "variant_close"])


def test_fifo_isolation(tmp_path, monkeypatch):
    with monkeypatch.context() as patch:
        _measurement_order(tmp_path, patch)
    _fifo(tmp_path, monkeypatch)


def _fifo(tmp_path, monkeypatch):
    import json
    from threading import Event, Lock
    from PIL import Image
    from otis_culling.desktop import folder_queue_controller as fifo
    from otis_culling.diagnostics import timing
    from otis_culling.models import health, isolated_face
    from otis_culling.storage import observation_cache
    from otis_culling.storage.folder_queue import own_queue
    from otis_culling.workflows import stream_analysis
    from otis_culling.workflows.folder_queue import Runtime, Snapshot
    from otis_culling.workflows.folder_scope import Folder

    db_path = tmp_path / "sessions-v3.db"
    catalog = SessionCatalog(db_path)
    db = catalog.connection
    ReviewHistory(db_path, connection=db)
    base = CullingSettings(workflow_version=3, recursive_scan=False)
    store = ProfileStore(db, base, enable_shoot_v4=True)
    policy = store.snapshot(FACTORY, "less_review")
    monkeypatch.setattr(timing, "build_identity", lambda: {"build_commit": "qa"})
    model = dict(name="test", path="fixture", sha256="b"*64, required=False, status="OK")
    runtime = Runtime.from_health([model])
    names = ["withdraw", "scan", "verify", "group", "finalize", "prepublish", "postpublish", "save",
             "empty", "io", "model", "unreadable", "A", "B"]
    roots = {name: tmp_path / "albums" / name for name in names}
    snapshots = {}
    for name, root in roots.items():
        root.mkdir(parents=True)
        if name != "empty":
            for k in range(6 if name in ("A", "B") else 1):
                Image.new("RGB", (32, 32), (k*25, 100, 5)).save(root / f"{k}.jpg")
        if name == "B":
            (root / "0.xmp").write_bytes(b"companion")
        settings = enable_raw_quality_revision(snapshot_settings(
            replace(base, verify_images=name != "B"), dict(policy, name=name)))
        snapshots[name] = Snapshot.freeze(root, settings, runtime, auto=False, max_resources=name=="B")
        settings.decision_policy["name"] = "changed after enqueue"

    active, closed, measured, published, late = [], [], [], [], []
    scan_entered, cancelled = Event(), Event()
    foreground = catalog.record_run(roots["withdraw"], None, source_mode=base.source_mode,
                                    records=_measurements(roots["withdraw"]), settings=base)
    before = [tuple(r) for r in db.execute("SELECT * FROM run_photo_snapshots ORDER BY asset_id")]
    def preflight(settings, **kw):
        name = settings.decision_policy["name"]
        assert not active and fifo.analysis_slot.locked()
        active.append(name)
        measured.append(name)
        return [model]

    def postflight(settings, **kw):
        if active == ["prepublish"]:
            cancel_active()
        return [model]

    def close():
        closed.append(active.pop())

    def cancel_active():
        controller.cancel(controller._active[0])

    def analyze(asset, settings, **kw):
        name = settings.decision_policy["name"]
        assert active == [name]
        paths = (asset.path, *asset.companions)
        row = PhotoAnalysis(asset, PhotoDecision(asset.asset_id, auto_keep=False), workflow_version=3,
                            source_fingerprints=capture_source_fingerprints(paths, fast_roots=asset.fast_roots))
        if name == "unreadable":
            row.status = "UNREADABLE"
        if name == "A" and asset.path.name == "0.jpg":
            # Restored choice must come from this job's ledger, never cache.
            row.decision.override = True
        if kw.get("on_sample"):
            kw["on_sample"]((asset.asset_id, 0, 1, "reject", "INFERENCE"))
        return row

    def stream(roots, settings, **kw):
        assert not any(kw.get(k) for k in ("on_live_groups", "on_photo"))
        name = active[0]
        if name == "scan":
            scan_entered.set()
            assert cancelled.wait(5) and kw["should_cancel"]()
        if name == "io":
            kw["on_manifest"]([], ["SOURCE_SCAN_IO:OSError"])
        if name == "model":
            raise RuntimeError("MODEL_RUNTIME_FAILED:private")
        if name == "B":
            assert not settings.verify_images and kw["strategy"].max_resources
            late[0](42, 42)
        if name == "A":
            assert settings.verify_images and not kw["strategy"].max_resources
        progress = kw["on_progress"]
        late.append(progress)

        def verify(i, n):
            progress(i, n)
            if name == "verify":
                cancel_active()

        kw["on_progress"] = verify
        return stream_analysis.analyze_stream(roots, settings, **kw)

    def group(rows, settings, *args, **kw):
        if active == ["group"]:
            cancel_active()

    finish = fifo.finalize_results
    def finalize(rows, settings):
        if settings.decision_policy["name"] == "finalize":
            cancel_active()
        return finish(rows, settings)

    publish = AnalysisCheckpointStore.publish_observations
    def publish_cache(store, **kw):
        published.append(active[0])
        result = publish(store, **kw)
        if active == ["postpublish"]:
            cancel_active()
        return result

    monkeypatch.setattr(health, "worker_health_provider", preflight)
    monkeypatch.setattr(health, "check_model_health", postflight)
    monkeypatch.setattr(isolated_face, "IsolatedFaceAnalyzer", lambda *a, **kw: SimpleNamespace(close=close))
    monkeypatch.setattr(observation_cache, "production_measurement_signature", lambda *a, **kw: {"test": 1})
    monkeypatch.setattr(AnalysisCheckpointStore, "publish_observations", publish_cache)
    monkeypatch.setattr(stream_analysis, "analyze_asset", analyze)
    monkeypatch.setattr(stream_analysis, "finalize_groups", group)
    monkeypatch.setattr(fifo, "finalize_results", finalize)
    monkeypatch.setattr(fifo, "analyze_stream", stream)
    from otis_culling.storage.folder_queue import FolderQueue
    progress_write = FolderQueue.progress
    mark_committed = timing.mark_committed

    def progress(queue, ticket, phase, *args):
        progress_write(queue, ticket, phase, *args)
        if phase == "SAVING" and ticket.job_id == jobs[names.index("save")].job_id:
            cancel_active()

    def mark(*args, **kwargs):
        if kwargs["settings"].decision_policy["name"] == "A":
            cancel_active()  # durable commit has already won, only hide
        mark_committed(*args, **kwargs)

    monkeypatch.setattr(FolderQueue, "progress", progress)
    monkeypatch.setattr(timing, "mark_committed", mark)
    try:
        with own_queue(db_path, runtime) as owner, owner.connect() as q:
            jobs = q.enqueue("test", snapshots.values())
            occupied = [Folder.inspect(roots["scan"])]
            controller = fifo.FolderQueueController(owner, occupied=lambda: tuple(occupied))
            controller.drain()
            assert not measured
            q.start("test")
            with fifo.analysis_slot:
                controller.drain()
                controller.cancel(jobs[0])
            controller.drain()
            assert not measured and q.next_ticket() == jobs[1]
            occupied.clear()
            thread = controller.start()
            assert scan_entered.wait(5)
            controller.cancel(q.tickets("test")[1])
            cancelled.set()
            thread.join(20)
            assert not thread.is_alive()
            state = [(name, q.job(j.job_id)["state"], q.job(j.job_id)["reason"]) for name,j in zip(names,jobs)]
            assert controller.blocker is None, (controller.blocker, state)
            assert measured == closed == names[1:] and not active and not fifo.analysis_slot.locked()
            assert [s for _,s,_ in state] == ["WITHDRAWN"] + ["CANCELLED"]*7 + ["FAILED"]*4 + ["DONE"]*2, state
            assert [r for _,_,r in state[8:12]] == ["QUEUE_EMPTY_SOURCE", "QUEUE_INCOMPLETE_SCAN",
                                                   "MODEL_RUNTIME_FAILED", "QUEUE_NO_READABLE_PHOTOS"]
            assert published == ["finalize", "postpublish", "save", "A", "B"]
            assert q.job(jobs[-2].job_id)["hidden"]
            assert not q.reservations() and len(catalog.list_runs()) == 3
            assert before == [tuple(r) for r in db.execute(
                "SELECT * FROM run_photo_snapshots WHERE run_id=? ORDER BY asset_id", (foreground.run_id,))]
            for name, j in zip(names[-2:], jobs[-2:]):
                entry, rows, settings = catalog.load_run_snapshot(q.job(j.job_id)["run_id"])
                assert len(rows) == 6 and entry.source_root == roots[name] and entry.kept == 0
                assert settings.decision_policy["name"] == name and settings.verify_images == (name == "A")
                assert all(bool(r.asset.fast_roots) == (name == "B") and r.decision.override is None for r in rows)
            assert not list(tmp_path.rglob("transfer_journals"))
            traces = list((tmp_path / "diagnostics").glob("v9-*.jsonl"))
            assert len(traces) == len(measured)
            linked = set()
            for path in traces:
                events = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]
                start, = [e for e in events if e["event"] == "ANALYSIS_START"]
                assert start["trace_id"] == path.stem[3:] and start["attempt"] == 1
                assert sum(e["event"] == "ANALYSIS_END" for e in events) == 1
                committed = [e["run_id"] for e in events if e["event"] == "RUN_COMMITTED"]
                rid = q.job(start["job_id"])["run_id"]
                assert committed == ([rid] if rid else [])
                linked.add(start["job_id"])
            assert linked == {j.job_id for j in jobs[1:]}
        # Each fault owns a different temporary DB and isolated slot. A
        # quarantined slot is never released by the application on timeout.
        for fault in ("provider", "postflight", "dispatcher", "child", "close"):
            fault_path = tmp_path / ("fault-" + fault) / "sessions-v3.db"
            SessionCatalog(fault_path).close()
            with (monkeypatch.context() as patch, own_queue(fault_path, runtime) as owner,
                  owner.connect() as q):
                patch.setattr(fifo, "analysis_slot", Lock())
                first, next_job = q.enqueue("fault", [snapshots["A"], snapshots["B"]])
                q.start("fault")
                if fault == "provider":
                    patch.setattr(health, "worker_health_provider", lambda *a, **kw: [dict(model, provider="other")])
                elif fault == "postflight":
                    patch.setattr(health, "check_model_health", lambda *a, **kw: [dict(model, sha256="c"*64)])
                elif fault == "dispatcher":
                    busy = iter([False, True])
                    patch.setattr(fifo, "_pipeline_busy", lambda: next(busy))
                elif fault == "child":
                    children = iter([{(100, 12.)}, {(100, 13.)}])
                    patch.setattr(fifo, "_children", lambda: next(children))
                else:
                    def bad_close():
                        close()
                        raise RuntimeError("teardown failed")
                    patch.setattr(isolated_face, "IsolatedFaceAnalyzer",
                                  lambda *a, **kw: SimpleNamespace(close=bad_close))
                controller = fifo.FolderQueueController(owner, occupied=lambda: (), work=fifo.WorkScheduler())
                controller.drain()
                assert owner.blocked and not active
                expected = {"provider": "QUEUE_RUNTIME_REQUIRED", "postflight": "QUEUE_RUNTIME_CHANGED"}
                assert controller.blocker == expected.get(fault, "TEARDOWN_UNVERIFIED"), fault
                assert fifo.analysis_slot.locked() == (fault not in expected)
                assert q.job(first.job_id)["state"] == "RUNNING" and q.job(next_job.job_id)["attempt"] == 0
                assert not q.db.execute("SELECT 1 FROM session_catalog").fetchone()
                assert not q.db.execute("SELECT 1 FROM folder_outbox_v1").fetchone()
    finally:
        catalog.close()


def test_foreground_lease(tmp_path):
    from threading import Event
    import pytest
    from otis_culling.workflows.work_scheduler import WorkScheduler

    now = [0.]
    work = WorkScheduler(lambda: now[0])
    stop, closing = Event(), Event()

    def background():
        return work.background(stop.set, closing, wait=False)

    _proof_and_viewport(tmp_path)
    copy = work.request("copy")
    assert work.take(copy) and not background()
    manual = work.request("refilter")
    assert not work.take(manual) and not stop.is_set()
    work.release(copy)
    assert work.take(manual)
    work.release(manual)
    now[0] += 1.99
    assert not background()
    now[0] += .01
    for i in range(2):
        stop.clear()
        job = background()
        assert job and not background()
        pending = [work.request(k) for k in ("proof", "gu", "full", "crop", "cleanup", "recovery")]
        assert stop.is_set()
        now[0] += 135
        assert not any(map(work.take, pending))
        assert work.withdraw(pending.pop(2))
        assert not work.take(pending[-1])
        work.release(job, yielded=("job", 0))
        for ticket in pending:
            assert work.take(ticket) and not background()
            with pytest.raises(RuntimeError, match="STALE"):
                work.release(job)
            assert not work.withdraw(ticket)
            work.release(ticket)
        assert work.delay == (2, 10)[i]
        now[0] += work.delay - .1
        assert not background()
        now[0] += .11
    job = background()
    work.release(job, yielded=("job", 1))
    assert work.delay == 2
    stale = background()
    waiting = work.request("analysis")
    work.release(stale, confirmed=False)
    now[0] += 10000
    assert work.blocked and not work.take(waiting)
    with pytest.raises(RuntimeError):
        work.release(stale)
    with pytest.raises(RuntimeError):
        background()


def _proof_and_viewport(tmp_path):
    from threading import Event
    from otis_culling.workflows.verified_apply import SourceProof
    from otis_culling.workflows.work_scheduler import Foreground, WorkScheduler

    now, callbacks, log = [0.], [], []
    work = WorkScheduler(lambda: now[0])

    def later(ms, fn):
        callbacks.append((ms, fn))

    def step(ms):
        delay, fn = callbacks.pop(0)
        assert delay == ms
        now[0] += ms / 1000
        fn()

    def launch(op, kind, **kw):
        op.submit(kind, lambda: log.append(kind), lambda: log.append("skip:" + kind), later, **kw)

    preview = Foreground(work)
    launch(preview, "try")
    pins = set()

    def pin(path):
        pins.add(path)
        return lambda: pins.remove(path)

    proof = SourceProof(_measurements(tmp_path), pin=pin, lifetime=600)
    preview.hold(proof)
    proof.start()
    assert proof.done.wait(5)
    try:
        assert proof.state == "ready" and len(pins) == 4
        assert not preview.release()
        other = Foreground(work)
        launch(other, "cleanup")
        step(25)
        assert log == ["try"]
        proof.close(expired=True)
        proof.timer.join(5)
        assert not pins and preview.release()
        step(25)
        assert log[-1] == "cleanup"
        # Late expiration cannot release cleanup. Apply needs a fresh grant.
        assert preview.release()
        launch(preview, "apply")
        step(25)
        assert log[-1] == "cleanup"
        other.release()
        step(25)
        assert log[-1] == "apply"
        # One operation across a second validation and commit.
        launch(preview, "fallback")
        assert log[-1] == "fallback" and not callbacks
        closing = Event()
        assert not work.background(lambda: None, closing, wait=False)
        preview.release()
    finally:
        proof.close()

    old, fresh = Foreground(work), Foreground(work)
    launch(old, "old", latest="viewport")
    launch(fresh, "fresh", latest="viewport")
    assert not work.background(lambda: None, closing, wait=False)
    step(150)
    step(150)
    assert log[-2:] == ["skip:old", "fresh"]
    launch(old, "crop", cancelled=lambda: True)
    assert log[-1] == "skip:crop"
    fresh.release()
    assert not work.busy()
    # Simulate proof.close() returning before the verifier and Timer retire.
    pending = SimpleNamespace(state="closed", done=Event(), timer=SimpleNamespace(is_alive=lambda: True))
    launch(preview, "verify")
    preview.hold(pending)
    assert not preview.release()
    pending.done.set()
    assert not preview.release()
    pending.timer.is_alive = lambda: False
    assert preview.release() and not work.busy()
    # A lost settle ACK never grants even after an arbitrary wait.
    now[0] += 20
    lease = work.background(lambda: None, closing, wait=False)
    launch(other, "copy")
    work.release(lease, confirmed=False)
    step(25)
    assert log[-1] == "skip:copy" and not callbacks
