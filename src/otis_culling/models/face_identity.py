"""Optional local SFace evidence. No enrollment, named identity or exported vectors."""
from __future__ import annotations

from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import sqlite3
import numpy as np

from .installed import model_directory
from .manifest import verify_model_manifest
from .pilot_assets import pilot_path, verified_pilot_file
from ..storage.identity_cache import IdentityCache, MODEL_SHA, PREPROCESS, identity_key, normalize_vector
from ..sources.fingerprints import FingerprintCancelled
from ..diagnostics.timing import timed

MODEL_NAME = "face_recognition_sface_2021dec.onnx"
MAX_FACES = 32
MAX_RUN_VECTORS = 20000


def valid_box(box):
    return (isinstance(box, (list, tuple)) and len(box) == 4
            and all(type(v) in (int, float) and isfinite(v) for v in box)
            and 0 <= box[0] < 1 and 0 <= box[1] < 1 and 0 < box[2] <= 1 and 0 < box[3] <= 1
            and box[0]+box[2] <= 1.001 and box[1]+box[3] <= 1.001)


class SFaceAdapter:
    def __init__(self, directory=None):
        self.recognizer = self.detector = None
        self.failure = "SFACE_UNAVAILABLE"
        directory = Path(directory) if directory else model_directory()
        model = directory / MODEL_NAME
        auth = verify_model_manifest(model)
        if (not auth.approved or auth.manifest.sha256.lower() != MODEL_SHA
                or auth.manifest.preprocess_version != PREPROCESS or auth.manifest.license != "Apache-2.0"
                or not (directory / "SFACE-LICENSE.txt").is_file()
                or not verified_pilot_file(pilot_path("yunet"), "yunet")):
            return
        try:
            notice = json.loads((directory / "SFACE-PROVENANCE.json").read_text(encoding="utf-8"))
            license_bytes = (directory / "SFACE-LICENSE.txt").read_bytes().replace(b"\r\n", b"\n")
            if (notice.get("model_sha256") != MODEL_SHA
                    or notice.get("license_sha256") != "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"
                    or sha256(license_bytes).hexdigest() != notice["license_sha256"]):
                return
            import cv2
            empty = np.empty(0, np.uint8)
            self.recognizer = cv2.FaceRecognizerSF.create("onnx", np.frombuffer(model.read_bytes(), np.uint8), empty)
            self.detector = cv2.FaceDetectorYN.create("onnx", np.frombuffer(pilot_path("yunet").read_bytes(), np.uint8),
                                                       empty, (320,320), .90)
            self.failure = None
        except Exception:
            self.recognizer = self.detector = None
            self.failure = "SFACE_LOAD_FAILED"

    @timed("SFACE_VECTOR")
    def vector(self, rgb, box):
        if self.failure or not valid_box(box):
            return None
        try:
            import cv2
            h,w = rgb.shape[:2]
            x,y,bw,bh = box
            if min(w*bw,h*bh) < 48:
                return None
            left,top = max(0,int((x-.35*bw)*w)),max(0,int((y-.35*bh)*h))
            right,bottom = min(w,int((x+1.35*bw)*w)),min(h,int((y+1.35*bh)*h))
            crop = cv2.cvtColor(rgb[top:bottom,left:right],cv2.COLOR_RGB2BGR)
            self.detector.setInputSize((crop.shape[1],crop.shape[0]))
            _, detections = self.detector.detect(crop)
            if detections is None:
                return None
            matched=[]
            for det in detections[:MAX_FACES]:
                if len(det)!=15 or not np.isfinite(det).all() or det[-1]<.90:
                    continue
                px,py,pw,ph=det[:4]
                if not (.6*bw*w <= pw <= 1.5*bw*w and .6*bh*h <= ph <= 1.5*bh*h):
                    continue
                if abs(left+px+pw/2-(x+bw/2)*w)>.25*bw*w or abs(top+py+ph/2-(y+bh/2)*h)>.25*bh*h:
                    continue
                points=det[4:14].reshape(5,2)
                if (np.any(points<0) or np.any(points[:,0]>=crop.shape[1])
                        or np.any(points[:,1]>=crop.shape[0]) or np.linalg.norm(points[0]-points[1])<12):
                    continue
                matched.append(det)
            if len(matched)!=1:
                return None
            aligned=self.recognizer.alignCrop(crop,matched[0])
            if aligned.shape!=(112,112,3):
                return None
            return normalize_vector(self.recognizer.feature(aligned))
        except Exception:
            return None


class IdentityRun:
    """One model and bounded private vectors per finalization; cache-only never decodes."""
    def __init__(self, store=None, *, should_cancel=None, cached_only=False):
        self.should_cancel=should_cancel
        self.cached_only=cached_only
        self.adapter=None
        self.cache=None
        self.count=0
        if store is not None and getattr(store,"connection",None) is not None:
            try:
                self.cache=IdentityCache(store.connection, create=not cached_only)
            except sqlite3.Error:
                pass

    def check(self):
        if self.should_cancel and self.should_cancel():
            raise FingerprintCancelled()

    def collect(self, record):
        self.check()
        if (record.status!="OK" or record.asset.pair_conflict or record.quality_evidence.get("source_requires_reanalysis")
                or "METRICS_CACHE_STALE_REANALYZE" in record.diagnostics):
            return {}
        faces=record.face_evidence.get("face_observations", ())
        if not faces or len(faces)>MAX_FACES or self.count+len(faces)>MAX_RUN_VECTORS:
            return {}
        digest=record.source_fingerprints.get(str(record.asset.path),{}).get("sha256")
        scope=sha256(str(record.asset.root).encode()).hexdigest()
        keys={}
        for face in faces:
            if face.get("validity")=="VALID" and valid_box(face.get("face_region")):
                fid=face.get("face_id")
                key=identity_key(digest,scope,fid,face["face_region"])
                if key:
                    keys[fid]=(key,face["face_region"])
        if not keys:
            return {}
        result={}
        if self.cache:
            try:
                result={fid:v for fid,(key,_) in keys.items() if (v:=self.cache.get(key)) is not None}
            except sqlite3.Error:
                result={}
        if self.cached_only or len(result)==len(keys):
            self.count+=len(result)
            return result
        if self.adapter is None:
            self.adapter=SFaceAdapter()
        if self.adapter.failure:
            self.count+=len(result)
            return result
        from ..analysis import load_rgb
        from ..workflows.reclassification_evidence import source_matches_saved
        if not source_matches_saved(record,should_cancel=self.should_cancel):
            return {}
        try:
            rgb=load_rgb(record.asset.path)
        except (OSError,ValueError,RuntimeError,MemoryError):
            return {}
        pending={}
        for fid,(key,box) in keys.items():
            self.check()
            if fid not in result:
                v=self.adapter.vector(rgb,box)
                if v is not None:
                    pending[key]=v
                    result[fid]=v
        if not source_matches_saved(record,should_cancel=self.should_cancel):
            return {}
        self.check()
        if self.cache:
            try:
                self.cache.put_many(pending)
            except sqlite3.Error:
                pass
        self.count+=len(result)
        return result
