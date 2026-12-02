"""Spawned CPU scoring lanes; ordered coordinator owns all DB and UI state.

One in-flight source per lane; no decoded frames cross IPC. The first actual
asset is the calibration witness, never a duplicate synthetic warm-up. Unknown
resources, worker failure or memory pressure drain/fallback to the serial path.
"""
from __future__ import annotations

import multiprocessing as mp
from pathlib import Path
from time import monotonic
import os
from dataclasses import dataclass

from ..sources.fingerprints import FingerprintCancelled


class _FaceInWorker:
    """Same model authorization and result provenance as isolated_face._serve_face."""
    review_only=True
    model_diagnostic="MODEL_PROVIDER_UNCALIBRATED_REVIEW_ONLY"

    def __init__(self,face_path,blink_path,settings):
        from ..models.manifest import verify_model_manifest
        from ..models.pilot_assets import blink_signature
        from ..face import LocalFaceAnalyzer
        auth=verify_model_manifest(Path(face_path))
        if not auth.approved:raise RuntimeError("MODEL_MANIFEST_UNAPPROVED")
        blink=Path(blink_path) if blink_path else None
        self.identity=blink_signature(blink)
        self.auth=auth.manifest
        self.analyzer=LocalFaceAnalyzer(Path(face_path),blink if self.identity else None,settings)
        self.analyzer._ensure()
        if not self.analyzer.available:raise RuntimeError("MODEL_PROVIDER_UNAVAILABLE")

    def analyze(self,rgb):
        result=self.analyzer.analyze(rgb)
        result.update(model_provider="CPU",worker_pid=os.getpid(),model_sha256=self.auth.sha256,
                      preprocess_version=self.auth.preprocess_version)
        if self.identity and any(f.get("blink_score") is not None for f in result.get("face_observations",())):
            result["blink_model_sha256"],result["blink_preprocess_version"]=self.identity
        return result

    def close(self):
        self.analyzer.close()


def _serve(conn,stop,face,blink,settings,strategy):
    analyzer=None
    try:
        # Native libraries otherwise create a full machine-sized pool per process.
        os.environ["OMP_NUM_THREADS"]="1"
        os.environ["OPENBLAS_NUM_THREADS"]="1"
        os.environ["MKL_NUM_THREADS"]="1"
        import cv2
        cv2.setNumThreads(1)
        from .session_factory import set_worker_thread_limit
        set_worker_thread_limit(1)
        from ..engine import analyze_asset
        from ..diagnostics import timing
        from ..models.variant_landmarks import close_variant_worker
        analyzer=_FaceInWorker(face,blink,settings)
        conn.send(("ready",os.getpid()))
        while not stop.is_set():
            if not conn.poll(.1):continue
            request=conn.recv()
            if request is None:return
            seq,asset=request
            started=monotonic()
            with timing.capture_events() as events:
                row=analyze_asset(asset,settings,face_analyzer=analyzer,
                                  force_cold=True,publish_raw=False,should_cancel=stop.is_set,
                                  strategy=strategy)
            conn.send(("ok",seq,row,events,monotonic()-started))
    except (EOFError,BrokenPipeError,FingerprintCancelled):
        pass
    except Exception as exc:
        try:conn.send(("failed",type(exc).__name__))
        except (OSError,EOFError):pass
    finally:
        try:
            if analyzer is not None:analyzer.close()
            from ..models.variant_landmarks import close_variant_worker
            close_variant_worker()
        finally:conn.close()


@dataclass
class Result:
    row: object
    events: list
    elapsed: float
    worker_pid: int


class _Lane:
    def __init__(self,ctx,face,blink,settings,strategy):
        self.stop=ctx.Event()
        self.conn,other=ctx.Pipe()
        self.process=ctx.Process(target=_serve,args=(other,self.stop,face,blink,settings,strategy),
                                 name="OTIS analysis lane",daemon=True)
        self.peak=0
        self.pending=None
        try:self.process.start()
        finally:other.close()

    def sample(self):
        try:
            import psutil
            self.peak=max(self.peak,psutil.Process(self.process.pid).memory_info().rss)
        except Exception:pass

    def receive(self,cancel,deadline):
        while True:
            if cancel():raise FingerprintCancelled()
            self.sample()
            if self.conn.poll(.05):
                try:return self.conn.recv()
                except (OSError,EOFError):raise RuntimeError("ANALYSIS_LANE_EXITED")
            if not self.process.is_alive():raise RuntimeError("ANALYSIS_LANE_EXITED")
            if monotonic()>deadline:raise RuntimeError("ANALYSIS_LANE_TIMEOUT")

    def close(self):
        self.stop.set()
        try:
            if self.pending is None and self.process.is_alive():self.conn.send(None)
        except (OSError,EOFError):pass
        self.conn.close()
        self.process.join(2)
        if self.process.is_alive():
            self.process.terminate();self.process.join(2)
        if self.process.is_alive():
            self.process.kill();self.process.join(2)
        self.process.close()


class OrderedAnalysisPool:
    def __init__(self,face_analyzer,settings,strategy,cancel):
        self.ctx=mp.get_context("spawn")
        self.face=str(face_analyzer.landmarker_path)
        self.blink=str(face_analyzer.blinkcnn_path) if face_analyzer.blinkcnn_path else None
        self.settings=settings
        self.strategy=strategy
        self.cancel=cancel
        self.lanes=[]
        self.peak=0
        self.disabled=False

    def _start(self):
        lane=_Lane(self.ctx,self.face,self.blink,self.settings,self.strategy)
        self.lanes.append(lane)
        if lane.receive(self.cancel,monotonic()+45)[0]!="ready":
            raise RuntimeError("ANALYSIS_LANE_START_FAILED")
        return lane

    def _target(self,assets):
        from .perf_planner import plan_analysis
        from ..workflows.adaptive_prefetch import media_dimensions
        import psutil
        m=psutil.virtual_memory()
        # Include already owned RSS so repeated planning doesn't double count.
        owned=sum(l.peak for l in self.lanes)
        # Reuse idle lanes across discovery batches; never expand merely for a short tail.
        largest=max((w*h for a in assets if (size:=media_dimensions(a)) for w,h in (size,)),default=0)
        # Unknown source dimensions do not grant a parallel admission.
        if not self.peak or not largest:return 1
        cost=max(int(self.peak*1.25),self.peak+12*largest)
        cores=psutil.cpu_count(logical=False) or 1
        plan=plan_analysis(m.total,min(m.total,m.available+owned),cores,cost)
        from ..diagnostics import timing
        timing.mark("V11_ANALYSIS_PLAN",workers=plan.workers,budget_bytes=plan.budget_bytes,
                    peak_worker_bytes=self.peak,reservation_per_worker=cost,reason=plan.reason)
        return plan.workers

    def score_batch(self,assets):
        """Yield (asset, result or None) in input order, at most one result per lane."""
        assets=list(assets)
        if self.disabled or not assets:
            for asset in assets:yield asset,None
            return
        pos=0
        try:
            if not self.lanes:self._start()
            while pos<len(assets):
                if self.cancel():raise FingerprintCancelled()
                if self.peak:
                    target=self._target(assets[pos:])
                    while len(self.lanes)>target:self.lanes.pop().close()
                    while len(self.lanes)<min(target,len(assets)-pos):self._start()
                lanes=self.lanes[:min(len(self.lanes),len(assets)-pos)]
                # Recheck available bytes immediately before each wave, no unbounded queue.
                for j,lane in enumerate(lanes):
                    if self.cancel():raise FingerprintCancelled()
                    seq=pos+j;lane.pending=seq
                    lane.conn.send((seq,assets[seq]))
                from ..diagnostics import timing
                timing.mark("V11_ANALYSIS_WAVE",workers=len(lanes),queue_depth=len(lanes))
                deadline=monotonic()+120
                for lane in lanes:
                    message=lane.receive(self.cancel,deadline)
                    self.peak=max(self.peak,lane.peak)
                    if message[0]!="ok" or message[1]!=lane.pending:
                        raise RuntimeError("ANALYSIS_LANE_RESULT_FAILED")
                    lane.pending=None
                    _,seq,row,events,elapsed=message
                    if seq!=pos or row.asset.asset_id!=assets[pos].asset_id:
                        raise RuntimeError("ANALYSIS_ORDER_MISMATCH")
                    result=Result(row,events,elapsed,lane.process.pid)
                    pos+=1
                    # Let the serial reference path handle source/native failures.
                    if row.status!="OK" or any(x.startswith(("FACE_MODEL_ERROR","VARIANT_EVIDENCE_FAILED","MODEL_WORKER_")) for x in row.diagnostics):
                        result=None
                    yield assets[seq],result
        except FingerprintCancelled:
            raise
        except Exception as exc:
            from ..diagnostics import timing
            timing.mark("V11_ANALYSIS_FALLBACK",reason=type(exc).__name__)
            self.disabled=True
            self.close()
            for asset in assets[pos:]:yield asset,None

    def close(self):
        for lane in self.lanes:
            try:lane.close()
            except Exception:pass
        self.lanes.clear()
