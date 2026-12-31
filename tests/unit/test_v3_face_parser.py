import numpy as np
from otis_culling.models.face_parsing import region_fractions


def test_eye_overlap_requires_hair_class_while_forehead_and_foreground_stay_distinct():
    logits = np.full((256,256,6), -8., dtype=np.float32)
    logits[:,:,3] = 0
    logits[10:40,40:150,1] = 8
    logits[50:65,50:85,1] = 8
    logits[50:65,110:145,5] = 8
    boxes = {"forehead":[40/256,10/256,100/256,30/256],
             "left_eye":[50/256,53/256,34/256,8/256],
             "right_eye":[110/256,53/256,34/256,8/256],
             "mouth":[70/256,110/256,40/256,10/256]}
    data = region_fractions(logits, boxes, (0,0,256,256), (256,256))
    assert data["forehead"]["state"] == data["left_eye"]["state"] == "HAIR_OVERLAP"
    assert data["right_eye"]["state"] == "UNCERTAIN_FOREGROUND"
    assert data["mouth"]["state"] == "NO_SIGNAL"


def test_tiny_or_empty_mask_abstains():
    assert not region_fractions(np.zeros((12,12,5)), {}, (0,0,256,256), (256,256))
    assert not region_fractions(np.zeros((256,256,6)), {"left_eye":[0,0,.003,.001]},
                                (0,0,256,256), (256,256))


def test_softmax_only_touches_valid_regions_but_rejects_nonfinite_frame(monkeypatch):
    values = np.random.default_rng(73).standard_normal((256, 256, 6), dtype=np.float32)
    boxes = {"mouth": [0, 0, .125, .125], "tiny": [0, 0, .001, .001]}
    exp = np.exp
    shapes = []

    def track(x):
        shapes.append(x.shape)
        return exp(x)

    monkeypatch.setattr(np, "exp", track)
    result = region_fractions(values, boxes, (0, 0, 256, 256), (256, 256))
    assert shapes == [(32, 32, 6)]
    full = exp(values - values.max(axis=-1, keepdims=True))
    patch = (full / full.sum(axis=-1, keepdims=True))[:32, :32]
    assert result["mouth"]["hair_fraction"] == round(float((patch[:, :, 1] >= .75).mean()), 3)
    assert result["mouth"]["foreign_fraction"] == round(
        float((patch[:, :, [0, 2, 4, 5]].max(axis=2) >= .70).mean()), 3)
    values[-1, -1, 0] = np.nan
    assert region_fractions(values, boxes, (0, 0, 256, 256), (256, 256)) == {}


def test_region_thresholds_match_full_normalization_at_pixel_and_area_boundaries():
    boxes = {"mouth": [7/256, 11/256, 10/256, 10/256]}
    for channel, threshold, rows, key, state in (
        (1, .75, 3, "hair_fraction", "HAIR_OVERLAP"),
        (5, .70, 4, "foreign_fraction", "UNCERTAIN_FOREGROUND"),
    ):
        for offset in (-1e-6, 0, 1e-6):
            values = np.zeros((256, 256, 6), dtype=np.float32)
            values[11:11+rows, 7:17, channel] = np.log(5 * threshold / (1 - threshold)) + offset
            exp = np.exp(values - values.max(axis=-1, keepdims=True))
            full = exp / exp.sum(axis=-1, keepdims=True)
            fraction = (full[11:21, 7:17, channel] >= threshold).mean()
            result = region_fractions(values, boxes, (0, 0, 256, 256), (256, 256))["mouth"]
            assert result[key] == fraction
            assert result["state"] == (state if fraction else "NO_SIGNAL")
