"""Reclassification validates cached physical and model evidence before use."""
from hashlib import sha256
import json
import os
from threading import Barrier, Event, get_ident

import pytest

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.desktop.reclassification_worker import ReclassificationWorker
from otis_culling.engine import PhotoAnalysis
from otis_culling.sources.fingerprints import FingerprintCancelled, capture_source_fingerprints
from otis_culling.workflows.reclassification_evidence import build_reclassification_contexts
from otis_culling.workflows.reclassify import CachedReclassifier


def fixture_model(tmp_path, name, *, payload=b"local licensed fixture", preprocess="rgb-v1"):
    weights = tmp_path / name
    weights.write_bytes(payload)
    digest = sha256(payload).hexdigest()
    weights.with_name(weights.name + ".manifest.json").write_text(json.dumps({
        "model_id": name, "sha256": digest, "license": "Apache-2.0",
        "preprocess_version": preprocess,
    }), encoding="utf-8")
    return weights, digest


def fixture_record(tmp_path, face_sha):
    jpg = tmp_path / "source.jpg"
    raw = tmp_path / "source.CR3"
    xmp = tmp_path / "source.xmp"
    jpg.write_bytes(b"photo")
    raw.write_bytes(b"raw bytes")
    xmp.write_bytes(b"<meta>old</meta>")
    return PhotoAnalysis(
        PhotoAsset("id", jpg, tmp_path, jpg.name, companions=(raw, xmp)),
        PhotoDecision("id", {"EYES_CLOSED"}, False, False, revision=4),
        phash=b"test-hash",
        sharpness=120,
        color_signature=(0.1, 0.2),
        eye_status="CLOSED",
        face_regions=[(0.1, 0.2, 0.3, 0.4)],
        face_count=1,
        face_evidence={
            "model_sha256": face_sha, "preprocess_version": "rgb-v1", "review_only": True,
        },
        quality_evidence={"exposure": {"low_luma_fraction": .9},
                          "frame_tilt": {"measured_degrees": 15.0}},
        source_fingerprints=capture_source_fingerprints((jpg, raw, xmp)),
    )


def updated(record, contexts):
    return CachedReclassifier().reclassify(
        [record], CullingSettings(dark_warning_enabled=True, tilt_enabled=True, duplicate_sensitivity=0),
        contexts=contexts,
    )[0]


def raw_records(root, count=5):
    records = []
    for i in range(count):
        path = root / f"{i}.ARW"
        path.write_bytes(b"fixture")
        records.append(PhotoAnalysis(
            PhotoAsset(path.name, path, root, path.name, media_type="RAW"),
            PhotoDecision(path.name), source_fingerprints=capture_source_fingerprints([path]),
        ))
    return records


def test_raw_pair_preserves_perf_context_and_order(tmp_path, monkeypatch):
    from otis_culling.diagnostics.timing import perf_run
    from otis_culling.workflows import reclassification_evidence as evidence

    records = raw_records(tmp_path)
    original = evidence.source_matches_saved
    threads = set()
    both = Barrier(2, timeout=3)

    def verify(record, **kwargs):
        threads.add(get_ident())
        if record in records[:2]:
            both.wait()
        return original(record, **kwargs)

    monkeypatch.setattr(evidence, "source_matches_saved", verify)
    with perf_run() as counters:
        result = build_reclassification_contexts(records, face_path=None)
    assert len(threads) == 2 and get_ident() not in threads
    assert list(result) == [r.asset.asset_id for r in records]
    assert all(c.source_valid for c in result.values())
    assert counters.snapshot() == {"hash_calls|purpose=verify": 5, "logical_bytes|purpose=verify": 35}


def test_raw_pair_checks_primary_and_companion_even_with_same_metadata(tmp_path):
    records = raw_records(tmp_path, 3)
    side = tmp_path / "1.xmp"
    side.write_bytes(b"fixture")
    records[1].asset.companions = (side,)
    records[1].source_fingerprints.update(capture_source_fingerprints([side]))
    for path in (records[0].asset.path, side):
        stat = path.stat()
        path.write_bytes(b"changed")
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        assert path.stat().st_mtime_ns == stat.st_mtime_ns and path.stat().st_size == stat.st_size
    result = build_reclassification_contexts(records, face_path=None)
    assert [ctx.source_valid for ctx in result.values()] == [False, False, True]


def test_raw_pair_keeps_source_proof_on_caller(tmp_path, monkeypatch):
    from otis_culling.workflows import reclassification_evidence as evidence

    records = raw_records(tmp_path, 2)
    caller = get_ident()

    class Proof:
        def covers(self, record):
            assert get_ident() == caller
            return record is records[0]

    monkeypatch.setattr(evidence, "source_matches_saved", lambda *a, **kw: pytest.fail("unexpected rehash"))
    result = build_reclassification_contexts(records, face_path=None, source_proof=Proof())
    assert [ctx.source_valid for ctx in result.values()] == [True, False]


@pytest.mark.parametrize("cancel", [True, False])
def test_raw_pair_worker_never_publishes_success_on_cancel_or_read_error(tmp_path, qtbot, monkeypatch, cancel):
    from otis_culling.sources import fingerprints

    records = raw_records(tmp_path, 4)
    worker = ReclassificationWorker(records, model_paths=(None, None), require_current_evidence=True)
    original = fingerprints._hash_member
    started = []
    completed = []
    worker.completed.connect(completed.append)

    def read(path, before, digest, should_cancel):
        started.append(path)
        if path == records[0].asset.path:
            if not cancel:
                raise PermissionError("denied")
            # Cancel between blocks. The next read must see the cancellation.
            update = digest.update

            class CancelAfterBlock:
                def update(self, block):
                    update(block)
                    worker.cancel_token.cancel()

            digest = CancelAfterBlock()
        return original(path, before, digest, should_cancel)

    monkeypatch.setattr(fingerprints, "_hash_member", read)
    terminal = worker.cancelled if cancel else worker.failed
    with qtbot.waitSignal(terminal, timeout=5000):
        worker.start()
    assert not worker.isRunning() and not completed and worker.updated_records is None
    if cancel:
        assert worker.contexts is None and worker.error is None
        assert set(started) <= {r.asset.path for r in records[:2]}
    else:
        assert worker.evidence_unavailable and not worker.contexts[records[0].asset.asset_id].source_valid
        assert "ảnh nguồn hoặc tệp đi kèm" in worker.error and "quyền đọc" in worker.error


def test_valid_family_and_optional_provider_absence_keep_real_measurements(tmp_path):
    face, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    contexts = build_reclassification_contexts([record], face_path=face)
    assert contexts["id"].matches(record)
    result = updated(record, contexts)
    assert {"EYES_CLOSED", "DARK_IMAGE", "TILT_WARNING"} <= result.decision.issues
    assert result.phash == record.phash
    assert result.decision.override is False
    assert result.decision.revision == 4


def test_same_size_same_mtime_changed_companion_invalidates_whole_family(tmp_path):
    face, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    xmp = record.asset.companions[-1]
    stat = xmp.stat()
    xmp.write_bytes(b"<meta>new</meta>")
    os.utime(xmp, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    contexts = build_reclassification_contexts([record], face_path=face)
    assert not contexts["id"].source_matches(record)
    result = updated(record, contexts)
    assert not {"EYES_CLOSED", "DARK_IMAGE", "TILT_WARNING"} & result.decision.issues
    assert result.phash is None and result.eye_status == "UNKNOWN"
    assert not result.face_regions
    assert result.decision.override is False
    assert xmp.read_bytes() == b"<meta>new</meta>"


@pytest.mark.parametrize("change", ["weights", "preprocess"])
def test_changed_model_preserves_valid_image_warnings(tmp_path, change):
    face, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    fixture_model(tmp_path, "face.task",
                  payload=b"changed" if change == "weights" else b"local licensed fixture",
                  preprocess="rgb-v2" if change == "preprocess" else "rgb-v1")
    contexts = build_reclassification_contexts([record], face_path=face)
    assert contexts["id"].source_matches(record)
    assert not contexts["id"].model_matches(record)
    result = updated(record, contexts)
    assert "EYES_CLOSED" not in result.decision.issues and result.eye_status == "UNKNOWN"
    assert {"DARK_IMAGE", "TILT_WARNING"} <= result.decision.issues
    assert result.phash == record.phash and result.decision.override is False
    assert not result.face_regions


def test_legacy_unversioned_blink_scores_and_missing_source_hash_abstain(tmp_path):
    face, digest = fixture_model(tmp_path, "face.task")
    blink, _ = fixture_model(tmp_path, "blink.onnx")
    record = fixture_record(tmp_path, digest)
    record.face_evidence["face_observations"] = [{"blink_score": .95}]
    contexts = build_reclassification_contexts([record], face_path=face, blink_path=blink)
    assert not contexts["id"].model_matches(record)
    record.source_fingerprints = {}
    contexts = build_reclassification_contexts([record], face_path=face)
    assert not contexts["id"].source_matches(record)
    assert "METRICS_CACHE_STALE_REANALYZE" in updated(record, contexts).diagnostics


@pytest.mark.parametrize("changed", ["pose", "hand", "parser", "provider", "preprocess"])
def test_versioned_raw_provenance_controls_saved_reclassification(tmp_path, monkeypatch, changed):
    from otis_culling.models import health
    from otis_culling.models.face_parsing import MODEL_SHA256 as parser_sha
    from otis_culling.otis_profiles import factory_snapshot, snapshot_settings
    from otis_culling.storage.observation_cache import production_measurement_signature

    face, face_sha = fixture_model(tmp_path, "face.task")
    blink, blink_sha = fixture_model(tmp_path, "blink.onnx", payload=b"blink fixture")
    config = snapshot_settings(CullingSettings(workflow_version=3), factory_snapshot("cautious"))
    entries = [
        dict(name=name, status="OK", provider=provider, sha256=digest)
        for name, provider, digest in (
            ("face", "CPU", face_sha), ("blink", "CPUExecutionProvider", blink_sha),
            ("pose", "MediaPipe CPU", "a" * 64), ("hand", "MediaPipe CPU", "b" * 64),
            ("yunet", "OpenCV CPU", "c" * 64), ("parser", "CPUExecutionProvider", parser_sha),
        )
    ]
    signature = production_measurement_signature(entries, face_identity=face_sha + ":rgb-v1",
                                                 blink_identity=(blink_sha, "rgb-v1"))
    assert signature is not None
    record = fixture_record(tmp_path, face_sha)
    record.workflow_version = 3
    record.quality_evidence.update(
        raw_measurement_signature_v1=signature, merge_protected=True,
        variant_observation={"status": "MEASURED", "people": [{"region": [.1, .2, .3, .4]}]},
    )
    actual = {entry["name"]: {**entry, "provider": None} for entry in entries}

    def verify_without_loading(_settings, *, probe, **_):
        assert probe is False
        return list(actual.values())

    monkeypatch.setattr(health, "check_model_health", verify_without_loading)
    matching = build_reclassification_contexts([record], face_path=face, blink_path=blink)
    assert matching["id"].matches(record)

    if changed in {"pose", "hand", "parser"}:
        actual[changed]["sha256"] = "d" * 64
    elif changed == "provider":
        signature["provider"]["pose"] = "unknown"
    else:
        signature["preprocess"]["body_mask"] = -1
    contexts = build_reclassification_contexts([record], face_path=face, blink_path=blink)
    assert contexts["id"].source_matches(record)
    assert not contexts["id"].model_matches(record)
    [result] = CachedReclassifier().reclassify([record], config, contexts=contexts)
    assert "METRICS_CACHE_STALE_REANALYZE" in result.diagnostics
    assert not result.quality_evidence.get("variant_observation", {}).get("people")
    assert result.decision.override is False
    assert result.quality_evidence["merge_protected"] is True
    assert record.quality_evidence["variant_observation"]["people"]


@pytest.mark.parametrize("shape", ["versioned", "older", "partial"])
def test_strict_refilter_abstains_on_unsigned_pose(tmp_path, qtbot, monkeypatch, shape):
    from otis_culling.models import health

    face, face_sha = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, face_sha)
    record.workflow_version = 3
    pose = {"status": "MEASURED", "people": []}
    if shape == "versioned":
        pose["version"] = 1
    elif shape == "partial":
        pose = {"status": "UNKNOWN", "people": [{"region": [.1, .2, .3, .4]}]}
    record.quality_evidence["variant_observation"] = pose
    monkeypatch.setattr(health, "check_model_health", lambda *args, **kwargs: [])
    worker = ReclassificationWorker(
        [record], settings=CullingSettings(workflow_version=3, duplicate_sensitivity=0),
        model_paths=(face, None), require_current_evidence=True,
    )
    with qtbot.waitSignal(worker.finished, timeout=4000):
        worker.start()
    assert worker.evidence_unavailable
    assert "không còn khớp" in worker.error and "quyền đọc" not in worker.error
    assert worker.updated_records is None
    assert record.quality_evidence["variant_observation"] == pose


def test_worker_cancellation_is_reported_after_thread_stops(tmp_path, qtbot, monkeypatch):
    from otis_culling.desktop import reclassification_worker as worker_module

    face, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    began = Event()
    release = Event()

    def validation(records, *, face_path, blink_path, should_cancel):
        assert records[0] is not record
        assert face_path == face
        began.set()
        while not should_cancel():
            release.wait(.005)
        raise FingerprintCancelled()

    monkeypatch.setattr(worker_module, "build_reclassification_contexts", validation)
    worker = ReclassificationWorker([record], model_paths=(face, None))
    observed = []
    worker.cancelled.connect(lambda: observed.append(worker.isRunning()))
    try:
        worker.start()
        qtbot.waitUntil(began.is_set)
        with qtbot.waitSignal(worker.cancelled, timeout=4000):
            worker.cancel()
        assert observed == [False]
        assert worker.contexts is None and worker.error is None
    finally:
        worker.cancel()
        release.set()
        assert worker.wait(5000)

def test_worker_delivers_reclassified_records_after_thread_exit(tmp_path, qtbot):
    face, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    settings = CullingSettings(dark_warning_enabled=True, duplicate_sensitivity=0)
    worker = ReclassificationWorker([record], settings=settings, model_paths=(face, None))
    observed = []
    worker.completed.connect(lambda _contexts: observed.append(worker.isRunning()))
    try:
        with qtbot.waitSignal(worker.completed, timeout=4000):
            worker.start()
        assert observed == [False]
        [result] = worker.updated_records
        assert "DARK_IMAGE" in result.decision.issues
        assert "DARK_IMAGE" not in record.decision.issues
        assert result.decision.override is False
    finally:
        assert worker.wait(5000)

def test_verified_history_preview_checks_companions_before_decode_and_primary_after(tmp_path):
    from otis_culling.workflows.reclassification_evidence import verified_source_preview

    record = fixture_record(tmp_path, "old-face")
    saw_hashes = []

    def decode(digest):
        saw_hashes.append(digest)
        return b"preview"

    assert verified_source_preview(record, decode) == (True, b"preview")
    assert saw_hashes == [record.source_fingerprints[str(record.asset.path)]["sha256"]]
    companion = record.asset.companions[-1]
    old = companion.read_bytes()
    info = companion.stat()
    companion.write_bytes(b"<meta>new</meta>")
    os.utime(companion, ns=(info.st_atime_ns, info.st_mtime_ns))
    assert verified_source_preview(record, decode) == (False, None)
    assert len(saw_hashes) == 1
    companion.write_bytes(old)
    os.utime(companion, ns=(info.st_atime_ns, info.st_mtime_ns))

    def source_changes_during_decode(digest):
        photo = record.asset.path
        original = photo.stat()
        photo.write_bytes(b"other")
        os.utime(photo, ns=(original.st_atime_ns, original.st_mtime_ns))
        return b"replacement preview"

    assert verified_source_preview(record, source_changes_during_decode) == (False, None)


def test_native_only_interruption_suppresses_successful_terminal_payload(tmp_path, qtbot, monkeypatch):
    from PySide6.QtCore import QThread
    from otis_culling.desktop import reclassification_worker as worker_module

    _, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    started = Event()
    release = Event()

    def validation(*args, **kwargs):
        started.set()
        assert release.wait(4)
        return {"id": object()}

    monkeypatch.setattr(worker_module, "build_reclassification_contexts", validation)
    worker = ReclassificationWorker([record], model_paths=(None, None))
    successes = []
    worker.completed.connect(successes.append)
    try:
        worker.start()
        qtbot.waitUntil(started.is_set)
        with qtbot.waitSignal(worker.cancelled, timeout=5000):
            QThread.requestInterruption(worker)
            release.set()
        assert not successes and worker.contexts is None
        assert not worker.isRunning()
    finally:
        release.set()
        worker.cancel()
        assert worker.wait(5000)


@pytest.mark.parametrize("companion_index", (0, 1), ids=("raw", "xmp"))
def test_verified_preview_rejects_companion_changed_during_decode_with_same_metadata(tmp_path, companion_index):
    from copy import deepcopy
    from otis_culling.workflows.reclassification_evidence import verified_source_preview

    record = fixture_record(tmp_path, "old-face")
    saved = deepcopy(record.source_fingerprints)
    companion = record.asset.companions[companion_index]
    original = companion.read_bytes()
    stamp = companion.stat()

    def change_companion_after_decode(primary_digest):
        assert primary_digest == saved[str(record.asset.path)]["sha256"]
        companion.write_bytes(b"!" * len(original))
        os.utime(companion, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        assert companion.stat().st_size == stamp.st_size
        assert companion.stat().st_mtime_ns == stamp.st_mtime_ns
        return b"decoded-primary-preview"

    assert verified_source_preview(record, change_companion_after_decode) == (False, None)
    assert record.source_fingerprints == saved, "Validation must not rebind old measurements"
    assert companion.read_bytes() == b"!" * len(original)


@pytest.mark.parametrize("variation", ["current", "missing_model", "different_model", "older_schema"])
def test_saved_body_mask_requires_current_parser_and_schema(tmp_path, monkeypatch, variation):
    from otis_culling.models import face_parsing
    from otis_culling.models.body_edge_mask import VERSION

    face, digest = fixture_model(tmp_path, "face.task")
    record = fixture_record(tmp_path, digest)
    mask = dict(version=VERSION if variation != "older_schema" else VERSION - 1,
                model_sha256=face_parsing.MODEL_SHA256, matches=[])
    record.quality_evidence["variant_observation"] = {"body_edge_mask": mask}
    parser_hash = {"missing_model": None, "different_model": "0" * 64}.get(
        variation, face_parsing.MODEL_SHA256)
    monkeypatch.setattr(face_parsing, "model_fingerprint", lambda: parser_hash)
    contexts = build_reclassification_contexts([record], face_path=face)
    assert contexts["id"].model_matches(record) is (variation == "current")
    result = updated(record, contexts)
    assert ("body_edge_mask" in result.quality_evidence["variant_observation"]) is (variation == "current")
    assert record.quality_evidence["variant_observation"]["body_edge_mask"] == mask
