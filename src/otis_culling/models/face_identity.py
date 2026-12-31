"""Optional local SFace evidence. No enrollment, named identity or exported vectors."""
from __future__ import annotations

from ..sources.verification import primary_key, fast_key
from contextvars import copy_context
from dataclasses import dataclass
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import os
import sqlite3
import threading
import zlib
import numpy as np

from .installed import model_directory
from .manifest import verify_model_manifest
from .pilot_assets import pilot_path, verified_pilot_file
from ..storage.identity_cache import IdentityCache, MODEL_SHA, PREPROCESS, FALLBACK_PREPROCESS, identity_key, normalize_vector
from ..sources.fingerprints import FingerprintCancelled
from ..diagnostics.timing import timed

MODEL_NAME = "face_recognition_sface_2021dec.onnx"
MAX_FACES = 32
MAX_RUN_VECTORS = 20000
MAX_SOURCE_PIXELS = 40_000_000
MAX_SMALL_FACE_PX = 96
_NO_MATCH = "sface_no_match_v1"
MAX_CROP_BYTES = 384 * 1024


def _attempt_key(record, keys):
    # Both identity keys include the source, root, face ID, crop and model.
    # Bind the JPEG fallback policy too. No vector or raw identifier is saved.
    primary, fallback, _ = keys
    return sha256(f"{primary}:{fallback}:{record.asset.media_type}".encode()).hexdigest()


def _publish_attempt(record, no_match):
    if record is None:
        return
    if no_match:
        record.quality_evidence[_NO_MATCH] = sorted(no_match)
    else:
        record.quality_evidence.pop(_NO_MATCH, None)


def valid_box(box):
    return (isinstance(box, (list, tuple)) and len(box) == 4
            and all(type(v) in (int, float) and isfinite(v) for v in box)
            and 0 <= box[0] < 1 and 0 <= box[1] < 1 and 0 < box[2] <= 1 and 0 < box[3] <= 1
            and box[0]+box[2] <= 1.001 and box[1]+box[3] <= 1.001)


def _bounds(box, w, h):
    x, y, bw, bh = box
    return (max(0, int((x-.35*bw)*w)), max(0, int((y-.35*bh)*h)),
            min(w, int((x+1.35*bw)*w)), min(h, int((y+1.35*bh)*h)))


@dataclass(frozen=True)
class _FaceCrop:
    height: int
    width: int
    pixels: np.ndarray | None


@dataclass(frozen=True)
class _PackedCrops:
    height: int
    width: int
    regions: dict
    size: int

    def unpack(self, boxes):
        images = {}
        try:
            for box in boxes:
                key = tuple(box)
                left, top, right, bottom = _bounds(box, self.width, self.height)
                data = self.regions[key]
                if min(self.width*box[2], self.height*box[3]) < 48:
                    pixels = None
                else:
                    pixels = np.frombuffer(zlib.decompress(data), dtype=np.uint8)
                    pixels = pixels.reshape(bottom-top, right-left, 3)
                images[key] = _FaceCrop(self.height, self.width, pixels)
        except (KeyError, ValueError, zlib.error, MemoryError):
            return None
        return images


def pack_raw_crops(record, rgb):
    """Keep only small, lossless SFace inputs, separate from persisted evidence."""
    faces = record.face_evidence.get("face_observations", ())
    if (record.asset.media_type != "RAW" or record.status != "OK" or not faces
            or len(faces) > MAX_FACES or rgb is None or rgb.dtype != np.uint8
            or rgb.ndim != 3 or rgb.shape[2] != 3):
        return None
    h, w = rgb.shape[:2]
    regions = {}
    remaining = MAX_CROP_BYTES
    try:
        for face in faces:
            box = face.get("face_region")
            if face.get("validity") != "VALID" or not valid_box(box):
                continue
            key = tuple(box)
            if min(w*box[2], h*box[3]) < 48:
                regions[key] = None
                continue
            left, top, right, bottom = _bounds(box, w, h)
            tile = rgb[top:bottom, left:right]
            remaining -= tile.nbytes
            if remaining < 0 or tile.shape == rgb.shape:
                return None
            regions[key] = tile
        if regions:
            packed = {k: zlib.compress(v.tobytes(), 1) if v is not None else b""
                      for k, v in regions.items()}
            size = 512 + sum(256 + len(data) for data in packed.values())
            return _PackedCrops(h, w, packed, size)
    except (MemoryError, zlib.error):
        return None


class RawCropBank:
    """One analysis run only. Never part of a row, checkpoint or GUI message."""
    def __init__(self, limit=96 * 1024**2):
        self.remaining = limit
        self.entries = {}

    def add(self, row, item):
        if item is not None and item.size <= self.remaining:
            source = primary_key(row)
            if source:
                self.entries[row.asset.asset_id, source] = item
                self.remaining -= item.size

    @property
    def accepting(self):
        return self.remaining >= MAX_CROP_BYTES

    def get(self, row):
        return self.entries.get((row.asset.asset_id, primary_key(row)))

    def close(self):
        self.entries.clear()
        self.remaining = 0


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
        # One adapter per worker. Only intentional abstentions can be replayed.
        self.no_match = False
        if self.failure or not valid_box(box):
            return None
        try:
            import cv2
            h,w = (rgb.height, rgb.width) if isinstance(rgb, _FaceCrop) else rgb.shape[:2]
            x,y,bw,bh = box
            if min(w*bw,h*bh) < 48:
                self.no_match = True
                return None
            left,top,right,bottom = _bounds(box, w, h)
            tile = rgb.pixels if isinstance(rgb, _FaceCrop) else rgb[top:bottom,left:right]
            crop = cv2.cvtColor(tile,cv2.COLOR_RGB2BGR)
            self.detector.setInputSize((crop.shape[1],crop.shape[0]))
            _, detections = self.detector.detect(crop)
            if detections is None:
                self.no_match = True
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
                self.no_match = True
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
        self.crops = None
        self.adapter=None
        self.cache=None
        self.count=0
        # Round2 đợt 2C: parallel SFace collect (env experiment, 1=legacy).
        # Coordinator owns order/cache/count; workers own adapter+decode.
        try:self.workers=max(1,min(8,int(os.environ.get("OTIS_SFACE_WORKERS","1"))))
        except ValueError:self.workers=1
        self._pool=None
        self._local=threading.local()
        self._lock=threading.Lock()
        self.connection=getattr(store,"connection",None)
        self._visual_models=None
        if store is not None and getattr(store,"connection",None) is not None:
            try:
                self.cache=IdentityCache(store.connection, create=not cached_only)
            except sqlite3.Error:
                pass

    def enable_pair_overlap(self):
        if self.cached_only or "OTIS_SFACE_WORKERS" in os.environ:
            return
        from ..workflows.adaptive_prefetch import GIB, hardware_budget
        hw = hardware_budget()
        if hw and hw.available_bytes >= 3 * GIB and (hw.physical_cores or 0) >= 4:
            self.workers = 2

    def can_overlap(self, first, second):
        if self.workers <= 1 or self.cached_only or self.count + 2 * MAX_FACES > MAX_RUN_VECTORS:
            return False
        # Same content could produce a cache hit on the second lookup.
        a, b = (primary_key(row)
                for row in (first, second))
        return bool(a and b and a != b and not fast_key(a) and not fast_key(b))

    def close(self):
        if self._pool is not None:
            self._pool.shutdown(wait=True, cancel_futures=True)
            self._pool = None

    def check(self):
        if self.should_cancel and self.should_cancel():
            raise FingerprintCancelled()

    def _worker_adapter(self):
        adapter=getattr(self._local,"adapter",None)
        if adapter is None:
            adapter=SFaceAdapter()
            self._local.adapter=adapter
        return adapter

    def prefetch(self, record, *, requested_face_ids=None, compatible_media=False):
        if self.workers<=1 or self.cached_only:
            return None
        if self._pool is None:
            from concurrent.futures import ThreadPoolExecutor
            self._pool=ThreadPoolExecutor(max_workers=self.workers,
                                          thread_name_prefix="otis-sface")
        # SQLite connections belong to the coordinator. Only pure inference
        # and reads of the photo run in the worker.
        lookup = self._lookup(record, requested_face_ids)
        return self._pool.submit(copy_context().run, self._collect, record, lookup=lookup,
                                 requested_face_ids=requested_face_ids,
                                 compatible_media=compatible_media, worker=True)

    def resolve(self, future):
        # Poll so cancellation stays responsive while a worker decodes.
        # Cache writes and the vector count are applied here, in coordinator
        # order, only for records actually consumed: a prefetched record that
        # is never resolved must not change cache/identity evidence.
        while True:
            self.check()
            try:
                result, pending, record, no_match = future.result(timeout=0.05)
                break
            except TimeoutError:
                if future.done():
                    result, pending, record, no_match = future.result()
                    break
        self.check()
        _publish_attempt(record, no_match)
        if pending and self.cache:
            try:
                with self._lock:
                    self.cache.put_many(pending)
            except sqlite3.Error:
                pass
        with self._lock:
            self.count += len(result)
        return result

    def collect(self, record, *, requested_face_ids=None,compatible_media=False):
        return self._collect(record,requested_face_ids=requested_face_ids,
                             compatible_media=compatible_media,worker=False)

    def _lookup(self, record, requested_face_ids):
        if (record.status!="OK" or record.asset.pair_conflict or record.quality_evidence.get("source_requires_reanalysis")
                or "METRICS_CACHE_STALE_REANALYZE" in record.diagnostics):
            return {}, {}
        faces=record.face_evidence.get("face_observations", ())
        if not faces or len(faces)>MAX_FACES or self.count+len(faces)>MAX_RUN_VECTORS:
            return {}, {}
        digest=primary_key(record)
        scope=sha256(str(record.asset.root).encode()).hexdigest()
        keys={}
        requested = None if requested_face_ids is None else frozenset(requested_face_ids)
        for face in faces:
            if requested is not None and face.get("face_id") not in requested:
                continue
            if face.get("validity")=="VALID" and valid_box(face.get("face_region")):
                fid=face.get("face_id")
                key=identity_key(digest,scope,fid,face["face_region"])
                if key:
                    fallback=identity_key(digest,scope,fid,face["face_region"],preprocess=FALLBACK_PREPROCESS)
                    keys[fid]=(key,fallback,face["face_region"])
        if not keys:
            return {}, {}
        result={}
        if self.cache:
            try:
              with self._lock:
                for fid,(key,fallback,_) in keys.items():
                    v=self.cache.get(key)
                    if v is None and fallback:
                        v=self.cache.get(fallback)
                    if v is not None:
                        result[fid]=v
            except sqlite3.Error:
                result={}
        from ..diagnostics import timing
        timing.mark("SFACE_CACHE_LOOKUP", candidates=len(keys), hits=len(result))
        return keys, result

    def _collect(self, record, *, requested_face_ids=None, compatible_media=False, worker=False, lookup=None):
        self.check()
        # V10 collects a row's observed faces in one request. Never publish
        # prefetched evidence until the coordinator consumes it in resolve().
        publish = record if compatible_media and not self.cached_only else None

        def done(result, pending=None, no_match=()):
            if worker:
                return result, (pending or {}), publish, no_match
            _publish_attempt(publish, no_match)
            if pending and self.cache:
                try:
                    with self._lock:
                        self.cache.put_many(pending)
                except sqlite3.Error:
                    pass
            with self._lock:
                self.count += len(result)
            return result
        from ..diagnostics import timing
        keys, result = self._lookup(record, requested_face_ids) if lookup is None else lookup
        audit = getattr(self, "replay_metrics", None)
        if audit is not None:
            audit["sface_hits"] = audit.get("sface_hits", 0) + len(result)
            saved = record.quality_evidence.get(_NO_MATCH) if compatible_media else None
            known = 0
            if isinstance(saved, list) and len(saved) <= MAX_FACES:
                known = sum(_attempt_key(record, pair) in saved
                            for fid, pair in keys.items() if fid not in result)
            audit["sface_no_match"] = audit.get("sface_no_match", 0) + known
            audit["missing_sface"] = audit.get("missing_sface", 0) + len(keys) - len(result) - known
        if self.cached_only or len(result)==len(keys):
            return done(result)
        if worker:
            adapter=self._worker_adapter()
        else:
            if self.adapter is None:
                self.adapter=SFaceAdapter()
            adapter=self.adapter
        if adapter.failure:
            return done(result)
        from ..analysis import load_rgb
        from ..workflows.reclassification_evidence import source_matches_saved
        def measured(stage,fn,*args,**kwargs):
            return timing.measure_call(stage,fn,*args,**kwargs) if requested_face_ids is not None else fn(*args,**kwargs)

        if not measured("SHOOT_SFACE_SOURCE_VERIFY",source_matches_saved,record,should_cancel=self.should_cancel):
            return done({})
        packed = self.crops.get(record) if self.crops is not None and record.asset.media_type == "RAW" else None
        tiles = packed.unpack(box for fid, (_, _, box) in keys.items() if fid not in result) if packed else None
        if tiles is None:
            try:
                rgb=measured("SHOOT_SFACE_PREVIEW_DECODE",load_rgb,record.asset.path)
            except (OSError,ValueError,RuntimeError,MemoryError):
                return done({})
            h,w=rgb.shape[:2]
        else:
            h,w=packed.height,packed.width
            timing.mark("SFACE_RAW_CROP_REUSE", count=len(tiles))
        pending={}
        no_match = []
        full=None
        attempted_full=False
        for fid,(key,fallback,box) in keys.items():
            self.check()
            if fid not in result:
                v=adapter.vector(tiles[tuple(box)] if tiles is not None else rgb,box)
                used_key=key
                if v is None and fallback and tiles is None and min(w*box[2],h*box[3])<MAX_SMALL_FACE_PX:
                    if not attempted_full:
                        attempted_full=True
                        full=measured("SHOOT_SFACE_FULL_JPEG",self._full_jpeg,record,rgb,**({"compatible_media":True} if compatible_media else {}))
                    if full is not None:
                        v=adapter.vector(full,box)
                        used_key=fallback
                if v is not None:
                    pending[used_key]=v
                    result[fid]=v
                elif publish is not None and getattr(adapter, "no_match", False):
                    no_match.append(_attempt_key(record, keys[fid]))
        if not measured("SHOOT_SFACE_SOURCE_VERIFY",source_matches_saved,record,should_cancel=self.should_cancel):
            return done({})
        self.check()
        from ..diagnostics import timing
        timing.mark("SFACE_COLLECT", candidates=len(keys), vectors=len(result), new_vectors=len(pending), source_fallback=attempted_full)
        return done(result, pending, no_match)

    @staticmethod
    def _full_jpeg(record, preview,*,compatible_media=False):
        # Never decode full RAW or an unbounded image. Original source orientation
        # and dimensions must agree with the already verified preview.
        if compatible_media:
            from ..media.analysis_frame_v3 import raster_dimensions
            if record.asset.media_type=="RAW" or raster_dimensions(record.asset.path) is None:
                return None
        elif record.asset.path.suffix.lower() not in {".jpg",".jpeg"}:
            return None
        try:
            from PIL import Image, ImageOps
            with Image.open(record.asset.path) as im:
                w,h=im.size
                if w*h>MAX_SOURCE_PIXELS or max(w,h)<=max(preview.shape[:2]):
                    return None
                image=ImageOps.exif_transpose(im).convert("RGB")
                w,h=image.size
                if abs((w/h)/(preview.shape[1]/preview.shape[0])-1)>.015:
                    return None
                return np.asarray(image)
        except (OSError,ValueError,MemoryError,RuntimeError):
            return None

    def cached_visual_pair(self,a,b):
        # V9_AB_PATCH: read only the current verified model profile and content
        # digest. Never mutate legacy group evidence or run another inference.
        if self.connection is None:
            return False
        from .embeddings import EmbeddingAdapter, _similar
        from .pilot_assets import group_mode,pilot_path
        if self._visual_models is None:
            mode=group_mode()
            kinds=["dino","clip"] if mode=="dino-clip" else ["dino"] if mode=="dino" else []
            self._visual_models=[EmbeddingAdapter(pilot_path(k),k,pilot_path("pca") if k=="dino" else None) for k in kinds]
        if not self._visual_models or any(m.failure or not m.identity for m in self._visual_models):
            return False
        def get(row,model):
            digest=primary_key(row)
            if not isinstance(digest,str) or (len(digest)!=64 and not fast_key(digest)):
                return None
            try:
                hit=self.connection.execute("SELECT vector FROM group_vectors WHERE source_sha=? AND model=?",(digest,model.identity)).fetchone()
                if hit and len(hit[0]) in (512,2048,6144):
                    v=np.frombuffer(hit[0],dtype="<f4")
                    return v if np.isfinite(v).all() else None
            except sqlite3.Error:
                pass
            return None
        for model in self._visual_models:
            left,right=get(a,model),get(b,model)
            if left is None or right is None or not _similar(left,right,model.kind):
                return False
        return True
