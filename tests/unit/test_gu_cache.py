"""G1c–G3c. Isolated policy snapshots, deterministic measurements, no Qt."""
from copy import deepcopy
from dataclasses import replace
import sqlite3

import pytest

from otis_culling.core import CullingSettings
from otis_culling.culling import preview_budget as pb, quantity_preview as qp
from otis_culling.otis_profiles import FACTORY, ProfileStore, enable_raw_quality_revision, snapshot_settings


def resolved(policy, verify=True):
    return enable_raw_quality_revision(snapshot_settings(
        CullingSettings(workflow_version=3, verify_images=verify), policy, refilter=True))


def test_effective_gu_keys():
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, CullingSettings(workflow_version=3), enable_shoot_v4=True)
    factory = store.snapshot(FACTORY, "less_review")
    first = store.save(factory, "NEW", copy=True)
    original = store.snapshot(first, "less_review")
    clone = store.save(original, "Copy", copy=True)
    store.save(original, "Rename")
    saved = store.snapshot(first, "less_review")
    assert saved["version"] == original["version"] + 1
    with pytest.raises(ValueError, match="Gu đã thay đổi"):
        store.save(original, "stale")

    def keys(cfg):
        return pb.quantity_settings(cfg), pb.fit_settings(cfg), qp.config_key(cfg)

    cfg = resolved(original)
    baseline = keys(cfg)
    assert all(baseline)
    for policy in (factory, saved, store.snapshot(clone, "less_review"), dict(original, name="Draft")):
        assert keys(resolved(policy)) == baseline
    db.close()
    for field, value in (("fit_count", 10), ("fit_mode", "count"), ("fit_percent", 50),
                         ("fit_absolute", True), ("target_min_percent", 10), ("target_max_percent", 50),
                         ("pose_cap", 2), ("decor_layout", False), ("keep_orientations", False),
                         ("moment_scope", "pose"), ("enabled", False)):
        changed = deepcopy(cfg)
        changed.decision_policy["keep_budget"][field] = value
        if field == "fit_absolute":
            assert keys(changed) == (None, None, None)  # range forbids hard-fit
            changed.decision_policy["keep_budget"]["fit_mode"] = "count"
        quantity, fit, recent = keys(changed)
        assert quantity == baseline[0] and recent != baseline[2], field
        assert (fit == baseline[1]) == field.startswith(("fit_", "target_")), field
    for cap in pb.CAPS:
        changed = deepcopy(cfg)
        changed.decision_policy["shoot_options"][cap] = 4
        assert pb.refilter_path(cfg, changed, verified=True) == "quantity"
    for field, value in (("learn_preferences", False), ("studio_pitch_deg", 14.),
                         ("workflow_version", 2), ("source_mode", "RAW_ONLY"), ("verify_images", False)):
        assert all(a != b for a, b in zip(keys(replace(cfg, **{field: value})), baseline))
    from otis_culling.domain.settings import CullingSettings as DomainSettings
    domain = DomainSettings(**vars(cfg))
    assert qp.config_key(domain) and qp.config_key(domain) != qp.config_key(replace(domain, use_gpu=True))
    for field, value in (("context_review_version", 1), ("raw_quality_version", 3),
                         ("delivery_selector_version", 3), ("policy_version", 0), ("version", 0),
                         ("unknown", 1), ("mode", "cautious"), ("id", FACTORY)):
        changed = deepcopy(cfg)
        changed.decision_policy[field] = value
        assert pb.refilter_path(cfg, changed, verified=True) == "full", field
    for section in ("shoot_options", "keep_budget", "params", "rules"):
        changed = deepcopy(cfg)
        changed.decision_policy[section]["future"] = True
        assert not any(keys(changed))
    incomplete = deepcopy(cfg)
    del incomplete.decision_policy["rules"]["BLUR"]
    assert not any(keys(incomplete))
    assert pb.refilter_path(cfg, cfg, verified=False) == "full"


def test_gu_stage_reuse(tmp_path, monkeypatch):
    from dataclasses import asdict
    from types import SimpleNamespace as NS
    import numpy as np

    from otis_culling.culling import groups, keep_series, lean_selector_v10
    from otis_culling.diagnostics.refilter_parity import decision_snapshot
    from otis_culling.media.global_blur import GlobalBlurObservation
    from otis_culling.sources.verification import capture_fast
    from otis_culling.workflows.reclassify import CachedReclassifier, EvidenceContext
    from tests.test_keep_pose_logic import png
    from tests.unit.test_refilter_parity import photo

    calls = []
    monkeypatch.setattr(pb, "_model_ready", lambda: True)
    monkeypatch.setenv("OTIS_DINO_WORKERS", "1")
    monkeypatch.setattr(keep_series, "_open_dino", lambda: object())
    monkeypatch.setattr(keep_series, "_subject_cls",
                        lambda *a: calls.append("encode") or np.array([1., 0.], np.float32))

    def count(owner, name):
        original = getattr(owner, name)

        def counted(*args, **kwargs):
            calls.append(name)
            return original(*args, **kwargs)
        monkeypatch.setattr(owner, name, counted)

    count(groups.DuplicateService, "apply_groups")
    count(groups.DuplicateService, "apply_delivery_and_budget")
    count(lean_selector_v10, "retrieve")
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, CullingSettings(workflow_version=3), enable_shoot_v4=True)
    factory = store.snapshot(FACTORY, "less_review")
    for verify in (True, False):
        rows = [photo(tmp_path, f"{i}.jpg") for i in range(4)]
        for i, row in enumerate(rows):
            row.thumbnail_png = png([])
            row.asset.capture_clock = dict(version=1, seconds=1700000000. + i * 500, kind="LOCAL")
            row.sharpness = 30. + i
            row.quality_evidence["variant_observation"] = dict(version=1, status="MEASURED", people=[])
            if not verify:
                row.asset.fast_roots = (str(tmp_path), None)
                row.source_fingerprints = capture_fast([row.asset.path], row.asset.fast_roots)
        rows[0].decision.override = True
        rows[1].quality_evidence["global_blur"] = asdict(GlobalBlurObservation("OK", 10., 20., 10., 6.))
        rows[2].face_evidence = dict(schema_version="face-observations-v1", face_observations=[
            dict(face_id="F", significance="SUBJECT", face_width_px=90, normalized_face_blur=.048)])
        contexts = {r.asset.asset_id: EvidenceContext() for r in rows}
        cache = pb.PreviewBudget("session")
        policy = deepcopy(factory)

        def replay(expected, stamp=("db",)):
            nonlocal rows
            cfg = resolved(policy, verify)
            ref = CachedReclassifier(replay_metrics={}).reclassify(rows, cfg, contexts=contexts)
            calls.clear()
            metrics = {}
            updated = cache.verified_refilter(rows, cfg, 1, stamp, contexts, None, lambda: False, metrics)
            assert metrics["path"] == expected, metrics
            assert decision_snapshot(updated, cfg) == decision_snapshot(ref, cfg)
            assert [r.quality_evidence.get("delivery_v9") for r in updated] == [
                r.quality_evidence.get("delivery_v9") for r in ref]
            assert [r.quality_evidence["policy_result"]["profile"] for r in updated] == [
                r.quality_evidence["policy_result"]["profile"] for r in ref]
            assert updated[0].decision.override is True
            if expected == "fit":
                assert not calls
            elif expected == "quantity":
                assert calls == ["apply_delivery_and_budget"] and metrics["pre_cap_hit"]
                assert metrics["ranking_hit"]
            else:
                assert "apply_groups" in calls and "retrieve" in calls
            for r in updated:
                r.decision.revision += 1
            rows = updated
            cache.bind(rows, 1)
            cache.committed = cfg
            return metrics

        replay("full")
        for change in (dict(fit_mode="count", fit_count=2, fit_absolute=True),
                       dict(fit_mode="percent", fit_percent=65, fit_absolute=False),
                       dict(fit_mode="range", target_min_percent=30, target_max_percent=70)):
            policy["keep_budget"].update(change)
            replay("fit")
        cache.committed = None  # A validated Try, followed by Save and Refilter.
        policy = store.snapshot(store.save(policy, "Saved " + str(verify), copy=True), "less_review")
        replay("fit")
        for key in pb.CAPS:
            policy["shoot_options"][key] = 2
            replay("quantity")
        policy["keep_budget"]["pose_cap"] = 2
        replay("quantity")
        cache.base = None
        assert replay("quantity")["fallback"] == "missing_base"
        assert "BLUR_SUSPECTED_GLOBAL" in rows[1].decision.issues
        assert "BLUR" in rows[2].face_evidence["issues"]
        encoder = NS(cache={})
        mapping = cache.seed_vectors(encoder, rows)
        local = ("layout", id(rows[1]))
        encoder.cache[local] = np.array([1., 0.], dtype=np.float32)
        cache.save_vectors(encoder, mapping)
        policy["params"]["blur_sensitivity"] = 10
        assert replay("full")["retained_vectors"] >= 1
        assert "BLUR_SUSPECTED_GLOBAL" not in rows[1].decision.issues
        assert "BLUR" not in rows[2].face_evidence["issues"]
        assert rows[2].face_evidence["face_observations"][0]["normalized_face_blur"] == .048
        local = ("layout", id(rows[1]))
        encoder.cache.clear()
        key = cache.seed_vectors(encoder, rows)[local]
        assert local in encoder.cache
        encoder.cache.clear()
        changed = deepcopy(rows[1])
        changed.thumbnail_png += b"changed"
        cache.seed_vectors(encoder, [changed])
        assert not encoder.cache
        cache.vectors[key] = np.array([float("nan")])
        cache.seed_vectors(encoder, rows)
        assert local not in encoder.cache and key not in cache.vectors
        cache.base = (b"old-schema", *cache.base[1:])
        assert replay("quantity")["fallback"] == "incompatible_base"
        assert not replay("full", ("changed-model",))["retained_vectors"]
        missing = deepcopy(rows)
        missing[0].thumbnail_png = b""
        empty = qp.QuantityPreview()
        empty.capture(missing, None)
        assert empty.before_caps is None
    db.close()
