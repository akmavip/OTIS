"""Optional, digest-pinned semantic evidence on a tightly framed portrait crop."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image

from .installed import model_directory

MODEL_NAME = "selfie_multiclass.onnx"
MODEL_SHA256 = "35ec1ecd9ee7f85073c99c00020b7f6751b69506eeacf683bc8665f6117f85b0"
LABELS = ("background", "hair", "body_skin", "face_skin", "clothes", "accessory")


def model_path():
    return model_directory() / MODEL_NAME


def model_fingerprint(path=None):
    file = Path(path) if path is not None else model_path()
    try:
        if file.is_file() and file.stat().st_size == 16454560:
            with file.open("rb") as stream:
                return sha256(stream.read()).hexdigest()
    except OSError:
        pass
    return None


def _tile_box(box, size):
    W, H = size
    x, y, w, h = box
    return (max(0, int(W*(x-.65*w))), max(0, int(H*(y-.60*h))),
            min(W, int(W*(x+1.65*w))), min(H, int(H*(y+1.8*h))))


def region_fractions(logits, regions, tile, size):
    """Measure high-probability class coverage within an observed image ROI."""
    values = np.asarray(logits)
    if values.shape != (256,256,6) or not np.isfinite(values).all():
        return {}
    exp = np.exp(values - values.max(axis=-1, keepdims=True))
    probs = exp / exp.sum(axis=-1, keepdims=True)
    W, H = size
    left, top, right, bottom = tile
    result = {}
    for name, box in regions.items():
        if not box:
            continue
        x,y,w,h = box
        if name.endswith("_eye"):
            # Closed-eyelid landmarks can collapse to a line. Sample the tissue
            # immediately on either side at a size proportional to this eye.
            height = max(h*H, w*W*.32)
            y -= (height-h*H) / (2*H)
            h = height/H
        u, v = 256*(W*x-left)/(right-left), 256*(H*y-top)/(bottom-top)
        du, dv = 256*W*w/(right-left), 256*H*h/(bottom-top)
        if u < 0 or v < 0 or u+du > 256 or v+dv > 256 or min(du,dv) < 3:
            continue
        patch = probs[int(v):int(np.ceil(v+dv)), int(u):int(np.ceil(u+du))]
        hair = float(np.mean(patch[:,:,1] >= .75))
        # Foreign appearance can be skin of a hand, an accessory, clothes,
        # or background. Its exact source is deliberately left unspecified.
        foreground = float(np.mean((patch[:,:,[0,2,4,5]].max(axis=2)) >= .70))
        state = "HAIR_OVERLAP" if hair >= .30 else "UNCERTAIN_FOREGROUND" if foreground >= .40 else "NO_SIGNAL"
        result[name] = {"hair_fraction":round(hair,3), "foreign_fraction":round(foreground,3), "state":state}
    return result


class FaceParser:
    def __init__(self, path=None):
        self.session = None
        self.status = "UNAVAILABLE"
        try:
            file = Path(path) if path is not None else model_path()
            if not file.is_file():
                return
            if model_fingerprint(file) != MODEL_SHA256:
                self.status = "DIGEST_MISMATCH"
                return
            import onnxruntime as ort
            options = ort.SessionOptions()
            options.intra_op_num_threads = 1
            options.inter_op_num_threads = 1
            self.session = ort.InferenceSession(str(file), options, providers=["CPUExecutionProvider"])
            self.status = "READY"
        except Exception:
            # Optional native runtimes expose provider errors through platform-specific classes.
            self.status = "MODEL_ERROR"

    def analyze(self, rgb, face):
        if self.session is None:
            return
        box = face.get("face_region")
        if not box or face.get("face_width_px",0) < 55:
            return
        size = (rgb.shape[1], rgb.shape[0])
        tile = _tile_box(box, size)
        if tile[2] <= tile[0] or tile[3] <= tile[1]:
            return
        crop = Image.fromarray(rgb[tile[1]:tile[3],tile[0]:tile[2]]).resize((256,256),Image.Resampling.BILINEAR)
        inputs = (np.asarray(crop, dtype=np.float32) / 255.)[None]
        try:
            logits = self.session.run(["Identity"], {"input_29":inputs})[0][0]
        except Exception:
            self.status = "INFERENCE_ERROR"
            self.session = None
            return
        x,y,w,h = box
        regions = dict(face.get("region_boxes", {}))
        regions["forehead"] = [x+.23*w, y+.07*h, .54*w, .18*h]
        measurements = region_fractions(logits, regions, tile, size)
        face["semantic_regions"] = measurements
        face["parser_sha256"] = MODEL_SHA256
        for name, evidence in measurements.items():
            if name != "forehead" and evidence["state"] != "NO_SIGNAL":
                face["visibility_measured"][name] = "UNCERTAIN"
                face["visibility"][name] = "UNCERTAIN"
