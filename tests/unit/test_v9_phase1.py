"""V9 scene fallback: original JPEG geometry, subjects, opt-in, and stale source."""
from hashlib import sha256

import cv2
import numpy as np
from PIL import Image

from otis_culling.culling.groups import DuplicateService
from otis_culling.culling.scenes import KEY
from v3_records import face, photo, settings


def _write_photo(root, name, rgb, stamp, face_box, body_box, phash):
    path = root / name
    Image.fromarray(rgb).save(path, quality=95)
    r = photo(root, name, t=stamp)
    r.asset.width, r.asset.height = rgb.shape[1], rgb.shape[0]
    r.face_count = 1
    r.face_evidence["face_observations"] = [face(face_region=list(face_box))]
    r.quality_evidence["variant_observation"] = {
        "version": 1, "status": "MEASURED", "people": [
            {"face_index": 0, "region": list(body_box), "pose": {}, "hands": {}}]}
    r.phash = phash
    r.color_signature = (10., 20., 30.)
    r.source_fingerprints[str(path)] = {"sha256": sha256(path.read_bytes()).hexdigest()}
    return r


def _zoom_pair(root, *, other_subject=False):
    rng = np.random.default_rng(9)
    rgb = np.full((480, 640, 3), 80, dtype=np.uint8)
    for _ in range(350):
        x, y = rng.integers([0, 0], [640, 480])
        c = tuple(map(int, rng.integers(10, 245, 3)))
        cv2.circle(rgb, (int(x), int(y)), int(rng.integers(3, 16)), c, -1)
    matrix = np.array([[1.36, 0., -110.], [0., 1.36, -85.]])
    fb, bb = (.42, .32, .13, .14), (.36, .28, .24, .46)
    def project(box):
        x, y, w, h = box
        return (1.36*x-110/640, 1.36*y-85/480, 1.36*w, 1.36*h)
    zoom = cv2.warpAffine(rgb, matrix, (640, 480))
    if other_subject:
        x, y, w, h = project(fb)
        zoom[round(y*480):round((y+h)*480), round(x*640):round((x+w)*640)] = 230
    a = _write_photo(root, "a.jpg", rgb, 100., fb, bb, bytes(32))
    b = _write_photo(root, "b.jpg", zoom, 102.2, project(fb), project(bb), bytes([255]*16 + [0]*16))
    return a, b


def _scene_ids(rows, enabled):
    opts = settings()
    if enabled:
        opts.decision_policy["v9_recipe_version"] = 1
    DuplicateService(lambda a, b: False).apply_groups(list(rows), opts)
    return {r.quality_evidence[KEY]["scene_id"] for r in rows}


def test_zoom_fallback_opt_in_joins_scene_without_lowering_dino(tmp_path):
    a, b = _zoom_pair(tmp_path)
    assert len(_scene_ids((a, b), False)) == 2
    assert len(_scene_ids((a, b), True)) == 1


def test_zoom_fallback_abstains_for_changed_subject_or_stale_original(tmp_path):
    a, b = _zoom_pair(tmp_path, other_subject=True)
    assert len(_scene_ids((a, b), True)) == 2
    a, b = _zoom_pair(tmp_path)
    b.asset.path.write_bytes(b"replaced source")
    assert len(_scene_ids((a, b), True)) == 2


def _body_pair(tmp_path):
    from copy import deepcopy
    a, _ = _zoom_pair(tmp_path)
    rgb = np.array(Image.open(a.asset.path))
    b = _write_photo(tmp_path, "c.jpg", rgb, 101.2, (.42,.32,.13,.14), (.36,.28,.24,.46), bytes(32))
    for r in (a,b):
        r.face_count = 2
        r.face_evidence["face_observations"] = [
            face(face_region=[.42,.32,.13,.14], scene_person_id="one", match_confidence="HIGH"),
            face(face_id="face-1", face_region=[.70,.27,.10,.12], scene_person_id="two", match_confidence="HIGH")]
        r.quality_evidence[KEY] = {"scene_id":"s"}
        r.quality_evidence["subject_context"] = {"body_ids":["body-0","body-1"],"face_ids":[]}
    extra = deepcopy(b.quality_evidence["variant_observation"]["people"][0])
    extra.update(face_index=1, region=[.65,.23,.20,.50])
    b.quality_evidence["variant_observation"]["people"].append(extra)
    return a,b


def test_body_count_noise_requires_source_and_respects_edge(tmp_path):
    from otis_culling.culling.burst import burst_moment
    from otis_culling.culling.variants import PairFinding
    a,b = _body_pair(tmp_path)
    opts = settings()
    finding = PairFinding("REVIEW","fixture","body")
    assert burst_moment(a,b,finding,opts).state == "VARIANT"
    opts.decision_policy["v9_recipe_version"] = 1
    assert burst_moment(a,b,finding,opts).basis == "verified_body_count_v9"
    b.quality_evidence["edge_regions"] = [{"status":"CONFIRMED","region":[.65,.23,.20,.50]}]
    assert burst_moment(a,b,finding,opts).state == "VARIANT"
    b.quality_evidence.pop("edge_regions")
    b.asset.path.write_bytes(b"changed")
    assert burst_moment(a,b,finding,opts).state == "VARIANT"


def test_body_count_recovery_abstains_for_changed_person_pixels(tmp_path):
    from otis_culling.culling.v9_source import body_count_recovery
    a,b = _body_pair(tmp_path)
    rgb = np.array(Image.open(b.asset.path))
    rgb[125:195,445:520] = 230
    Image.fromarray(rgb).save(b.asset.path)
    b.source_fingerprints[str(b.asset.path)] = {"sha256":sha256(b.asset.path.read_bytes()).hexdigest()}
    opts = settings()
    opts.decision_policy["v9_recipe_version"] = 1
    assert not body_count_recovery(a,b,opts)


def _compact_rows(root):
    from otis_culling.otis_profiles import factory_snapshot
    a, _ = _zoom_pair(root)
    rgb = np.array(Image.open(a.asset.path))
    rows = []
    for i in range(3):
        pixels = np.clip(rgb.astype(np.int16) + i, 0, 255).astype(np.uint8)
        r = _write_photo(root, f"compact-{i}.jpg", pixels, 100.+i,
                         (.42,.32,.13,.14), (.36,.28,.24,.46), bytes([i]*32))
        r.face_evidence["face_observations"][0].update(
            scene_person_id="one", match_confidence="HIGH",
            normalized_face_blur=.30-.01*i)
        aid = r.asset.asset_id
        r.quality_evidence[KEY] = dict(
            scene_id="s", set_id=f"M-{i}" if i!=1 else None,
            state="MOMENT" if i!=1 else "VARIANT",
            representative_id=aid if i!=1 else None, display_name=r.asset.path.name,
            representative_name=r.asset.path.name, original_auto_keep=True,
            representative_eligible=True, single_clean_pick=True)
        r.decision.machine_rank = 1
        r.quality_evidence["policy_result"] = dict(
            action="keep", winning="NO_ISSUE", profile=factory_snapshot(v9_recipe_version=1),
            moment_action="reject", duplicate_action="reject")
        rows.append(r)
    return rows


def _compact_opts():
    opts = settings()
    opts.decision_policy["v9_recipe_version"] = 1
    return opts


def test_compact_opt_in_preserves_sets_and_delivery(tmp_path):
    from otis_culling.culling.compact_shoot import apply_compact_shoots
    from otis_culling.core import record_outcome
    rows = _compact_rows(tmp_path)
    sets = [r.quality_evidence[KEY]["set_id"] for r in rows]
    apply_compact_shoots(rows,settings())
    assert all(record_outcome(r) is True for r in rows)
    assert all(not r.quality_evidence[KEY].get("compact_shoot_id") for r in rows)
    apply_compact_shoots(rows,_compact_opts())
    kept = {r.asset.asset_id for r in rows if record_outcome(r) is True}
    assert len(kept)==2
    assert [r.quality_evidence[KEY]["set_id"] for r in rows]==sets
    assert len({r.quality_evidence[KEY]["compact_shoot_id"] for r in rows})==1
    dropped = next(r for r in rows if record_outcome(r) is False)
    assert dropped.quality_evidence[KEY]["replacement_asset_id"] in kept
    assert dropped.quality_evidence["policy_result"]["final_reason"]=="COMPACT_SHOOT"
    apply_compact_shoots(rows,settings())
    assert all(record_outcome(r) is True for r in rows)
    assert all(r.quality_evidence["policy_result"]["final_action"]=="keep" for r in rows)


def test_compact_manual_transaction_undo_and_priority(tmp_path):
    from dataclasses import replace
    from otis_culling.culling.compact_shoot import apply_compact_shoots
    from otis_culling.culling.scenes import stage_related_choices, resolve_manual_choices
    from otis_culling.core import record_outcome
    rows = _compact_rows(tmp_path)
    apply_compact_shoots(rows,_compact_opts())
    original = {r.asset.asset_id for r in rows if record_outcome(r) is True}
    assert len(original)==2
    chosen = next(r for r in rows if r.asset.asset_id in original)
    staged = stage_related_choices(rows,[replace(chosen,decision=replace(chosen.decision,override=False))])
    assert len(staged)==3
    assert {r.asset.asset_id for r in rows if record_outcome(r) is True}==original
    assert sum(record_outcome(r) is True for r in staged)==2
    rejected = next(r for r in staged if r.asset.asset_id==chosen.asset.asset_id)
    assert record_outcome(rejected) is False and rejected.decision.override is False
    undone = stage_related_choices(staged,[replace(rejected,decision=replace(rejected.decision,override=None))])
    assert {r.asset.asset_id for r in undone if record_outcome(r) is True}==original
    for r in undone:
        r.decision.override=True
    resolve_manual_choices(undone)
    assert all(record_outcome(r) is True for r in undone)


def test_compact_no_transitive_or_unproven_replacement(tmp_path,monkeypatch):
    from otis_culling.culling import compact_shoot
    from otis_culling.culling.v9_source import episode_pair
    from otis_culling.core import record_outcome
    a,b,c = rows = _compact_rows(tmp_path)
    opts = _compact_opts()
    assert episode_pair(a,b,opts)
    c.face_evidence["face_observations"][0]["scene_person_id"]="new-person"
    assert not episode_pair(a,c,opts)
    c.face_evidence["face_observations"][0]["scene_person_id"]="one"
    c.asset.path.write_bytes(b"stale")
    assert not episode_pair(a,c,opts)
    monkeypatch.setattr(compact_shoot,"episode_pair",
                        lambda left,right,*args: b.asset.asset_id in {left.asset.asset_id,right.asset.asset_id})
    compact_shoot.apply_compact_shoots(rows,opts)
    assert all(record_outcome(r) is True for r in rows)


def test_compact_gu_roundtrip_and_history_snapshot(tmp_path):
    import sqlite3
    import pytest
    from otis_culling.core import CullingSettings
    from otis_culling.otis_profiles import ProfileStore, factory_snapshot, snapshot_settings
    from otis_culling.storage.session_catalog import SessionCatalog
    catalog = SessionCatalog(tmp_path/"catalog.db")
    store = ProfileStore(catalog.connection,CullingSettings())
    legacy = store.save(factory_snapshot("automatic"),"legacy")
    enabled = store.save(factory_snapshot("automatic",v9_recipe_version=1),"compact")
    assert "v9_recipe_version" not in store.snapshot(legacy,"automatic")
    snap = store.snapshot(enabled,"automatic")
    assert snap["v9_recipe_version"]==1
    copied = store.save(snap,"copied",copy=True)
    assert store.snapshot(copied,"cautious")["v9_recipe_version"]==1
    opts = snapshot_settings(CullingSettings(workflow_version=3),snap)
    entry = catalog.record_run(tmp_path,None,source_mode="JPG_PLUS_RAW",records=[],settings=opts)
    snap.pop("v9_recipe_version")
    store.save(snap,"compact")
    assert "v9_recipe_version" not in store.snapshot(enabled,"automatic")
    assert catalog.load_run_snapshot(entry.run_id)[2].decision_policy["v9_recipe_version"]==1
    for marker in (True,2):
        bad = factory_snapshot("automatic")
        bad["v9_recipe_version"]=marker
        with pytest.raises(ValueError,match="v9_recipe_version"):
            snapshot_settings(CullingSettings(),bad)
    catalog.close()


def test_compact_copy_plan_and_filter_counts(tmp_path):
    from otis_culling.culling.compact_shoot import apply_compact_shoots
    from otis_culling.core import record_outcome
    from otis_culling.desktop.review_filters import ReviewFilterIndex, gallery_tags
    from otis_culling.transfers.multi_root_copy import prepare_dual_root_copy
    source=tmp_path/"jpg"
    raw=tmp_path/"raw"
    source.mkdir()
    raw.mkdir()
    rows=_compact_rows(source)
    apply_compact_shoots(rows,_compact_opts())
    kept={r.asset.path.name for r in rows if record_outcome(r) is True}
    rejected=next(r for r in rows if record_outcome(r) is False)
    plan=prepare_dual_root_copy(source,raw,tmp_path/"export",rows)
    assert {m.source_path.name for m in plan.members}==kept
    assert len(kept)==2
    assert gallery_tags(rejected)=={"COMPACT_SHOOT"}
    index=ReviewFilterIndex()
    for r in rows:
        index.update(r)
    assert index.counts["KEEP"]["ANY"]==2
    assert index.counts["REJECT"]["why/COMPACT_SHOOT"]==1
