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
