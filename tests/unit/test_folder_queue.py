"""P1: exercise only the calculation boundary, without importing Qt."""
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
