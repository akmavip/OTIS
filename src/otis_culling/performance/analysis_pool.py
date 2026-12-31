"""Spawned CPU scoring lanes; ordered coordinator owns all DB and UI state.

One in-flight source per lane; only bounded compressed crops may accompany
the usual result, never full decoded frames. The first actual
asset is the calibration witness, never a duplicate synthetic warm-up. Unknown
resources, worker failure or memory pressure drain/fallback to the serial path.
"""
from __future__ import annotations

import multiprocessing as mp
from collections import deque
from pathlib import Path
from queue import Empty, Queue
from threading import Condition, Event, Lock, Thread, current_thread
from time import monotonic, sleep
import os
from dataclasses import dataclass

from ..sources.fingerprints import FingerprintCancelled


class _FaceInWorker:
    """Same model authorization and result provenance as isolated_face._serve_face."""
    review_only=True
    model_diagnostic="MODEL_PROVIDER_UNCALIBRATED_REVIEW_ONLY"

    def __init__(self,face_path,blink_path,settings,gpu_client=None):
        from ..models.manifest import verify_model_manifest
        from ..models.pilot_assets import blink_signature
        from ..face import LocalFaceAnalyzer
        auth=verify_model_manifest(Path(face_path))
        if not auth.approved:raise RuntimeError("MODEL_MANIFEST_UNAPPROVED")
        blink=Path(blink_path) if blink_path else None
        self.identity=blink_signature(blink)
        self.auth=auth.manifest
        self.analyzer=LocalFaceAnalyzer(Path(face_path),blink if self.identity else None,settings,
                                        gpu_client=gpu_client)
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


def _serve(conn,stop,face,blink,settings,strategy,gpu_client=None,counters=None):
    analyzer=None
    try:
        # Native libraries otherwise create a full machine-sized pool per
        # process. v11.20 T2/T6: thread counts come from the pool plan;
        # RAW decode pixels are identical for any OpenMP thread count
        # (hash-verified on real ARW, 1 vs 2 vs 4 vs 8 threads).
        decode_threads=max(1,int(getattr(strategy,"decode_threads",1) or 1))
        onnx_threads=max(1,int(getattr(strategy,"onnx_threads",1) or 1))
        # Round2 đợt 3A: split native thread budgets for measurement
        # (env experiment; unset = planned values, cv2 follows onnx).
        try:
            onnx_threads=max(1,min(8,int(os.environ.get("OTIS_ONNX_THREADS",onnx_threads))))
        except ValueError:
            pass
        cv_threads=onnx_threads
        try:
            cv_threads=max(1,min(8,int(os.environ.get("OTIS_CV_THREADS",cv_threads))))
        except ValueError:
            pass
        os.environ["OMP_NUM_THREADS"]=str(decode_threads)
        os.environ["OPENBLAS_NUM_THREADS"]="1"
        os.environ["MKL_NUM_THREADS"]="1"
        import cv2
        cv2.setNumThreads(cv_threads)
        from .session_factory import set_worker_thread_limit
        set_worker_thread_limit(onnx_threads)
        from ..engine import analyze_asset
        from ..diagnostics import timing
        from ..sources.fingerprints import set_io_gate
        set_io_gate(getattr(strategy,"io_gate",None))
        from ..models.variant_landmarks import close_variant_worker
        analyzer=_FaceInWorker(face,blink,settings,gpu_client)
        analyzer.analyzer.parser_counters = counters
        conn.send(("ready",os.getpid()))
        while not stop.is_set():
            if not conn.poll(.1):continue
            request=conn.recv()
            if request is None:return
            seq,asset=request[:2]
            crops = [] if len(request) == 3 and request[2] else None
            started=monotonic()
            with timing.capture_events() as events:
                row=analyze_asset(asset,settings,face_analyzer=analyzer,
                                  force_cold=True,publish_raw=False,should_cancel=stop.is_set,
                                  strategy=strategy, raw_crops=crops)
            conn.send(("ok",seq,row,events,monotonic()-started,crops[0] if crops else None))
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
    raw_crops: object = None


class _Lane:
    def __init__(self,ctx,face,blink,settings,strategy,gpu_client=None,counters=None):
        self.stop=ctx.Event()
        self.conn,other=ctx.Pipe()
        self.gpu_client=gpu_client
        self.process=ctx.Process(target=_serve,args=(other,self.stop,face,blink,settings,strategy,gpu_client,counters),
                                 name="OTIS analysis lane",daemon=True)
        self.peak=0
        # v11.9 PD-01: per-asset peak and time-average (reset at dispatch), current RSS.
        self.asset_peak=0
        self.asset_sum=0
        self.asset_n=0
        self.rss_now=0
        self.pending=None
        self.deadline=None
        try:self.process.start()
        finally:other.close()

    def sample(self):
        try:
            import psutil
            rss=psutil.Process(self.process.pid).memory_info().rss
            self.rss_now=rss
            self.peak=max(self.peak,rss)
            self.asset_peak=max(self.asset_peak,rss)
            self.asset_sum+=rss
            self.asset_n+=1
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
    # v11.7 PD-09: cap on dispatched-but-not-yielded results (backpressure).
    REORDER_CAP=24
    # v11.7 PD-03: consecutive low-target evaluations before shrinking lanes.
    SHRINK_STREAK_K=3
    # Per-lane result deadline, same 120s the wave loop used.
    LANE_TIMEOUT_S=120

    # v11.9 PD-01/PD-05/PD-06.
    STAT_SAMPLES=128
    MIN_SAMPLES=8
    SPIKES_CONCURRENT=2
    PIXEL_BYTES=12   # unmeasured larger media, same factor as the pre-v11.9 reservation

    def __init__(self,face_analyzer,settings,strategy,cancel,profile_path=None,
                 lane_experiment=None,lane_telemetry=None):
        # Round2 đợt 1 internal experiment (no GUI setting): C = legacy
        # throughput may shrink lanes (default); D = throughput observes
        # only, CPU feedback + planner ceiling unchanged. Telemetry adds
        # the separated plan fields; OTIS_LANE_TELEMETRY=0 restores the
        # old log shape for the 1A overhead comparison.
        if lane_experiment is None:
            lane_experiment="C"  # env wiring lives in stream_analysis (FRESH only)
        self.lane_experiment="D" if str(lane_experiment).upper()=="D" else "C"
        if lane_telemetry is None:
            lane_telemetry=os.environ.get("OTIS_LANE_TELEMETRY","1")!="0"
        self.lane_telemetry=bool(lane_telemetry)
        self._plan_seq=0
        self._last_effective_target=None
        self._lane_state=None       # (actual,busy,target,monotonic)
        self._target_durations={}
        self._actual_durations={}
        self._busy_durations={}
        self._spawn_count=0;self._spawn_cost_s=0.0;self._spawn_reasons={}
        self._pop_count=0;self._pop_cost_s=0.0;self._pop_reasons={}
        self._throughput_suggested_shrinks=0
        self._throughput_applied_shrinks=0
        self._cpu_trims=0;self._cpu_restores=0
        self.ctx=mp.get_context("spawn")
        self.samples=deque(maxlen=self.STAT_SAMPLES)   # (asset_peak, asset_mean, pixels)
        self.profile_path=profile_path
        self._seed=None
        self._seed_checked=False
        self._media=None
        self._profile_done=False
        self.face=str(face_analyzer.landmarker_path)
        self.blink=str(face_analyzer.blinkcnn_path) if face_analyzer.blinkcnn_path else None
        self.settings=settings
        self.capture_crops = False
        self.strategy=strategy
        cap=getattr(strategy, "initial_lane_cap", None)
        self.initial_lane_cap=max(1, int(cap)) if isinstance(cap, int) and cap > 0 else None
        self.cancel=cancel
        self.lanes=[]
        self.peak=0
        self.disabled=False
        # Async dispatch state (v11.7 PD-01/PD-02): one dispatcher thread owns
        # lane I/O; score_batch generators only take results in seq order.
        self._feed=Queue()
        self._results={}
        self._sent={}
        self._cond=Condition()
        self._lanes_lock=Lock()
        self._dispatch_lock=Lock()
        self._dispatcher=None
        self._dispatch_stop=Event()
        self._dispatch_error=None
        self._abandoned=set()
        self._seq=0
        self._sent_total=0
        self._yielded_total=0
        self._abandoned_total=0
        self._shrink_streak=0
        self._last_target_eval=0
        self._in_backpressure=False
        self._completed_total=0
        self._serial_retries=0
        self._max_outstanding=0
        self._closed=False
        self.gpu_service=None
        self.activity = getattr(face_analyzer, "parser_activity", None)
        if getattr(settings, "use_gpu", False) and (self.activity is None or self.activity.requested):
            try:
                from .gpu_queue import GpuParserQueue
                from ..models.face_parsing import model_path
                self.gpu_service=GpuParserQueue(self.ctx, model_path(), queue_size=8,
                                                max_slots=16, thread_limit=2)
                if self.activity is not None:
                    self.activity.ready(self.gpu_service.adapter_name, self.gpu_service.peak_vram)
            except Exception as exc:
                if self.activity is not None:
                    self.activity.failure = "STARTUP"
                from ..diagnostics import timing
                timing.mark("V11_GPU_QUEUE", status="DISABLED", reason=type(exc).__name__)
        # PR-02: enforce the planner's k concurrent spikes with a real
        # token gate around full-res decode, and bound concurrent lane
        # hash reads with an I/O budget separate from the CPU lane count.
        from .perf_planner import io_workers_for, ThroughputWindows
        self._throughput = ThroughputWindows()
        self._sample_media = None
        try:
            import psutil
            cores=psutil.cpu_count(logical=False)
            available=psutil.virtual_memory().available
        except Exception:
            cores=None
            available=0
        # v11.20 T6: resource mode frozen for the run. Only the auto
        # performance path may raise lane/thread counts.
        self.resource_mode=("max" if getattr(strategy,"max_resources",False) else "balanced") \
            if getattr(strategy,"auto",False) else None
        self.io_workers=io_workers_for(cores,self.resource_mode)
        # D014 second recalibration: max mode was full-res-gate bound at k=2
        # with 12 lanes; at the new 8-lane cap, k=4 lets half the lanes spike.
        self.spikes_concurrent=4 if self.resource_mode=="max" else self.SPIKES_CONCURRENT
        from .perf_planner import CpuFeedback, thread_plan
        self._cpu_feedback = CpuFeedback() if self.resource_mode == "max" else None
        self._logical = None
        if self._cpu_feedback and cores:
            try:
                self._logical = psutil.cpu_count(logical=True)
            except Exception:
                pass
        self._onnx_threads,self._decode_threads=thread_plan(cores or 1,self.resource_mode,self._logical)
        from ..media.analysis_frame_v3 import FrameBudget
        # Retained RGB is a subset of the planner's RSS envelope.
        self._frame_budget = FrameBudget(self.ctx, max(1, available // 10))
        self._full_res_gate=self.ctx.Semaphore(self.spikes_concurrent)
        self._io_gate=self.ctx.Semaphore(self.io_workers)

    def _start(self):
        strategy=self.strategy
        try:
            from dataclasses import replace as _replace
            strategy=_replace(strategy,full_res_gate=self._full_res_gate,io_gate=self._io_gate,
                              frame_budget=self._frame_budget,
                              onnx_threads=self._onnx_threads,decode_threads=self._decode_threads)
        except Exception:
            pass   # strategy without gate fields: lanes run ungated as before
        gpu_client=self.gpu_service.acquire() if self.gpu_service is not None else None
        counters = self.activity.new_counters(self.ctx) if self.activity is not None else None
        lane=_Lane(self.ctx,self.face,self.blink,self.settings,strategy,gpu_client,counters)
        if self.resource_mode == "balanced":
            try:
                import psutil
                psutil.Process(lane.process.pid).nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
            except Exception:
                pass   # priority is a courtesy, never a correctness gate
        with self._lanes_lock:
            self.lanes.append(lane)
        if lane.receive(self.cancel,monotonic()+45)[0]!="ready":
            raise RuntimeError("ANALYSIS_LANE_START_FAILED")
        if self._dispatch_stop.is_set():
            # Pool closed while this lane was starting; do not leak it.
            try:lane.close()
            except Exception:pass
            if self.gpu_service is not None:
                self.gpu_service.release(gpu_client)
            raise RuntimeError("ANALYSIS_POOL_CLOSED")
        return lane

    @staticmethod
    def _p90(values):
        values=sorted(values)
        return values[max(0,-(-9*len(values)//10)-1)]

    def _stats(self):
        """(typical, spike, measured_pixels, samples), seeded if needed.

        typical = p90 of per-asset time-average RSS; spike = largest per-asset peak.
        Probe B1 (attempt 1): every 36 MP RAW peaked ~1 GiB briefly while a lane
        averaged ~0.6 GiB, so per-asset peaks overstated concurrent use.
        """
        peaks=[p for p,_,_ in self.samples]
        pixels=max((x for _,_,x in self.samples),default=0)
        seed=self._seed or {}
        spike=max(max(peaks,default=0),seed.get("spike",0))
        if len(peaks)>=self.MIN_SAMPLES:
            typical=self._p90([m for _,m,_ in self.samples])
        elif seed:
            typical=seed["typical"]
        else:
            typical=spike   # too few measurements: every lane may peak
        return typical,spike,max(pixels,seed.get("max_pixels",0)),len(peaks)

    def _note_lane_state(self,now=None):
        """Attribute elapsed time to previous actual/busy/target levels."""
        if not self.lane_telemetry:
            return
        now=monotonic() if now is None else now
        with self._lanes_lock:
            lanes=list(self.lanes)
        actual=len(lanes)
        busy=sum(1 for lane in lanes if lane.pending is not None)
        target=self._last_effective_target
        if self._lane_state is not None:
            p_actual,p_busy,p_target,p_now=self._lane_state
            dt=max(0.0,now-p_now)
            if dt:
                self._actual_durations[p_actual]=self._actual_durations.get(p_actual,0.0)+dt
                self._busy_durations[p_busy]=self._busy_durations.get(p_busy,0.0)+dt
                if p_target is not None:
                    self._target_durations[p_target]=self._target_durations.get(p_target,0.0)+dt
        self._lane_state=(actual,busy,target,now)

    def _target(self,assets):
        from .perf_planner import CPU_TARGET,GIB,effective_lane_target,plan_lanes
        from ..workflows.adaptive_prefetch import media_dimensions
        from ..diagnostics import timing
        import psutil
        m=psutil.virtual_memory()
        with self._lanes_lock:
            lanes=list(self.lanes)
        # Reuse idle lanes across discovery batches; never expand merely for a short tail.
        largest=max((w*h for a in assets if (size:=media_dimensions(a)) for w,h in (size,)),default=0)
        # Unknown source dimensions do not grant a parallel admission.
        if not self.peak or not largest:return 1,"UNCALIBRATED"
        typical,spike,measured_px,count=self._stats()
        if largest>measured_px:
            spike+=self.PIXEL_BYTES*(largest-measured_px)
        cores=psutil.cpu_count(logical=False) or 1
        fields=dict(peak_worker_bytes=self.peak,typical_bytes=typical,spike_bytes=spike,
                    samples=count,seeded=self._seed is not None)
        busy=sum(1 for lane in lanes if lane.pending is not None)
        # PD-05: real memory pressure releases a lane at once, whatever the plan says.
        if m.available<max(GIB,int(.05*m.total)):
            workers=max(1,len(lanes)-1)
            self._last_effective_target=workers
            if self.lane_telemetry:
                self._plan_seq+=1
                fields.update(plan_seq=self._plan_seq,experiment=self.lane_experiment,
                              planner_workers=len(lanes),throughput_suggested=len(lanes),
                              throughput_applied=False,throughput_applied_workers=workers,
                              throughput_reason="memory_pressure",
                              cpu_sample_percent=None,cpu_sample_interval_ms=None,
                              cpu_sample_valid=False,cpu_reason="memory_pressure",
                              cpu_streak=0,cpu_cap_before=None,cpu_cap_after=None,
                              effective_workers=workers,actual_lanes=len(lanes),
                              busy_lanes=busy,pending_count=len(assets),
                              shrink_streak=self._shrink_streak,
                              available_bytes=m.available,monotonic_s=round(monotonic(),3))
            timing.mark("V11_ANALYSIS_PLAN",workers=workers,budget_bytes=0,limit="RAM",
                        reason="MEMORY_PRESSURE",**fields)
            return workers,"MEMORY_PRESSURE"
        # Include RSS the lanes hold now so repeated planning doesn't double count.
        owned=sum(getattr(l,"rss_now",0) or 0 for l in lanes)
        plan=plan_lanes(m.total,min(m.total,m.available+owned),cores,typical,spike,
                        self.spikes_concurrent,mode=self.resource_mode,logical=self._logical)
        planned_workers = (min(plan.workers, self.initial_lane_cap)
                           if self.initial_lane_cap is not None else plan.workers)
        if plan.reason=="ADAPTIVE":
            suggested,throughput_reason=self._throughput.limit_with_reason(planned_workers)
        else:
            suggested,throughput_reason=planned_workers,"not_adaptive"
        may_shrink=self.lane_experiment!="D"
        applied_workers=suggested if may_shrink else planned_workers
        throughput_applied=applied_workers<planned_workers
        if suggested<planned_workers:
            self._throughput_suggested_shrinks+=1
        if throughput_applied:
            self._throughput_applied_shrinks+=1
            timing.mark("LANE_THROUGHPUT_LIMIT", workers=applied_workers, planner=planned_workers)
        feedback=self._cpu_feedback if (self._cpu_feedback and plan.reason=="ADAPTIVE") else None
        target=effective_lane_target(planned_workers,suggested,
                                     throughput_may_shrink=may_shrink,
                                     feedback=feedback,active=len(lanes),
                                     now=monotonic(),sample=psutil.cpu_percent)
        if feedback is not None:
            fields.update(cpu_target=CPU_TARGET, logical=self._logical, effective_workers=target)
            decision=feedback.last_decision
            if decision.get("cpu_reason")=="trim":
                self._cpu_trims+=1
            elif decision.get("cpu_reason")=="restore":
                self._cpu_restores+=1
        else:
            decision=dict(cpu_sample_percent=None,cpu_sample_interval_ms=None,
                          cpu_sample_valid=False,cpu_reason="no_feedback",
                          cpu_streak=0,cpu_cap_before=None,cpu_cap_after=None)
        self._last_effective_target=target
        if self.lane_telemetry:
            self._plan_seq+=1
            window=self._throughput.last_window or {}
            fields.update(plan_seq=self._plan_seq,experiment=self.lane_experiment,
                          planner_workers=plan.workers,
                          admission_workers=planned_workers,
                          throughput_suggested=suggested,
                          throughput_applied=throughput_applied,
                          throughput_applied_workers=applied_workers,
                          throughput_reason=throughput_reason,
                          throughput_windows=self._throughput.window_count,
                          throughput_last_rate=window.get("rate"),
                          effective_workers=target,actual_lanes=len(lanes),
                          busy_lanes=busy,pending_count=len(assets),
                          shrink_streak=self._shrink_streak,
                          available_bytes=m.available,
                          monotonic_s=round(monotonic(),3),**decision)
        timing.mark("V11_ANALYSIS_PLAN",workers=plan.workers,budget_bytes=plan.budget_bytes,
                    limit=plan.limit,reason=plan.reason,resource_mode=plan.resource_mode,
                    onnx_threads=plan.onnx_threads,decode_threads=plan.decode_threads,**fields)
        return target,plan.reason

    def submit(self,asset):
        """PR-01: admit one asset; returns its sequence identity.

        The caller owns admission bounds (count/bytes): submit never blocks
        on lane capacity, so an unbounded caller can queue unbounded work.
        A disabled/closed pool answers poll() with None (serial fallback).
        """
        seq=self._seq
        self._seq+=1
        from ..diagnostics import timing
        timing.perf_count("submitted")
        if self.disabled or self._closed:
            with self._cond:
                self._results[seq]=None
                self._cond.notify_all()
            return seq
        self._ensure_dispatcher()
        self._feed.put((seq,asset))
        return seq

    def poll(self,seq,timeout=0.0):
        """(ready, result) for one seq; result None means score serially.

        Never blocks past ``timeout``; a slow head does not stop the
        coordinator polling later sequences or reading discovery events.
        """
        deadline=monotonic()+max(0.0,timeout)
        with self._cond:
            while seq not in self._results and self._dispatch_error is None and not self.disabled:
                remaining=deadline-monotonic()
                if remaining<=0:
                    return False,None
                self._cond.wait(timeout=min(remaining,0.05))
            if seq in self._results:
                result=self._results.pop(seq)
            else:
                result=None   # lane failure: serial reference path scores it
            self._sent.pop(seq,None)
            self._yielded_total+=1
            return True,result

    def abandon(self,seq):
        """Drop a submitted seq the coordinator will never commit (stale)."""
        with self._cond:
            if seq in self._abandoned:
                return
            self._abandoned.add(seq)
            self._abandoned_total+=1
            self._results.pop(seq,None)
            self._sent.pop(seq,None)
            self._cond.notify_all()
        from ..diagnostics import timing
        timing.perf_count("stale")

    def score_batch(self,assets):
        """Yield (asset, result or None) in input order; lanes pull from a shared queue.

        Compatibility wrapper over submit/poll (PR-01): assets are fed to
        one dispatcher thread that keeps lanes busy across batch
        boundaries. Results are taken strictly in discovery order, so the
        coordinator contract (ORDER_MISMATCH on any deviation) is unchanged.
        """
        gen=self._score_batch(list(assets))
        next(gen)   # v11.10 PD-06: feed lanes now, not at the caller's first next()
        return gen

    def _score_batch(self,assets):
        if self.disabled or not assets:
            yield None
            for asset in assets:yield asset,None
            return
        seqs=[self.submit(asset) for asset in assets]
        yielded=0
        try:
            yield None   # primed; closing here abandons every fed seq below
            while yielded<len(assets):
                if self.cancel():raise FingerprintCancelled()
                ready,result=self.poll(seqs[yielded],timeout=0.05)
                if not ready:
                    continue
                yield assets[yielded],result
                yielded+=1
        finally:
            # Abandon seqs this batch never yielded so the dispatcher drops
            # their late results instead of buffering them forever.
            for seq in seqs[yielded:]:
                self.abandon(seq)

    def close(self):
        if self._closed:
            return
        self._closed=True
        with self._lanes_lock:
            lane_count = len(self.lanes)
        self._dispatch_stop.set()
        dispatcher=self._dispatcher
        if dispatcher is not None and dispatcher is not current_thread():
            dispatcher.join(timeout=5)
        self._close_lanes()
        if self.gpu_service is not None:
            self.gpu_service.close()
        with self._cond:
            self._cond.notify_all()
        from ..diagnostics import timing
        self._note_lane_state()
        summary={}
        if self.lane_telemetry:
            from .perf_planner import lane_guard
            summary=dict(experiment=self.lane_experiment,plan_events=self._plan_seq,
                         spawn_count=self._spawn_count,
                         spawn_cost_ms=round(self._spawn_cost_s*1000,1),
                         spawn_reasons=dict(self._spawn_reasons),
                         pop_count=self._pop_count,
                         pop_cost_ms=round(self._pop_cost_s*1000,1),
                         pop_reasons=dict(self._pop_reasons),
                         throughput_suggested_shrinks=self._throughput_suggested_shrinks,
                         throughput_applied_shrinks=self._throughput_applied_shrinks,
                         cpu_trims=self._cpu_trims,cpu_restores=self._cpu_restores,
                         target_durations_s={str(k):round(v,2) for k,v in sorted(self._target_durations.items())},
                         actual_durations_s={str(k):round(v,2) for k,v in sorted(self._actual_durations.items())},
                         busy_durations_s={str(k):round(v,2) for k,v in sorted(self._busy_durations.items())})
            summary["lane_guard"] = lane_guard(
                self._actual_durations, self._busy_durations,
                serial_retries=self._serial_retries, stale=self._abandoned_total,
                spawn_cost_s=self._spawn_cost_s, pop_cost_s=self._pop_cost_s)
        timing.mark("PERF_LANE_SUMMARY",submitted=self._seq,
                    completed=self._completed_total,serial_retries=self._serial_retries,stale=self._abandoned_total,
                    max_inflight=self._max_outstanding,workers_io=self.io_workers,
                    lanes_target=lane_count,
                    fallback_reason=type(self._dispatch_error).__name__ if self._dispatch_error else None,
                    **summary)
        self._write_profile()

    def _seed_from_profile(self,assets):
        """PD-06: one lookup per pool; a hit skips the single-lane witness phase."""
        self._seed_checked=True
        if self.profile_path is None:
            return
        from ..diagnostics import timing
        try:
            from .lane_profile import machine_key,media_class,read_lane_profile
            import psutil
            self._media=media_class(assets)
            if self._media is None:
                return
            machine=machine_key()
            entry=read_lane_profile(self.profile_path,machine,self._media)
            timing.mark("V11_LANE_PROFILE",action="seed_hit" if entry else "seed_miss",machine=machine[:12],
                        cores=psutil.cpu_count(logical=False),ram_total=psutil.virtual_memory().total,
                        media_class=self._media)
            if entry:
                self._seed=entry
                self.peak=max(self.peak,entry["spike"])
        except Exception as exc:
            timing.mark("V11_LANE_PROFILE",action="seed_error",reason=type(exc).__name__)

    def _write_profile(self):
        if self._profile_done or self.profile_path is None or self._media is None:
            return
        self._profile_done=True
        if len(self.samples)<self.MIN_SAMPLES:
            return
        from ..diagnostics import timing
        try:
            from .lane_profile import machine_key,write_lane_profile
            typical=self._p90([m for _,m,_ in self.samples])
            spike=max(p for p,_,_ in self.samples)
            machine=machine_key()
            write_lane_profile(self.profile_path,machine,self._media,typical=typical,spike=spike,
                               samples=len(self.samples),max_pixels=max(x for _,_,x in self.samples))
            timing.mark("V11_LANE_PROFILE",action="write",machine=machine[:12],media_class=self._media,
                        typical_bytes=typical,spike_bytes=spike,samples=len(self.samples))
        except Exception as exc:
            timing.mark("V11_LANE_PROFILE",action="write_error",reason=type(exc).__name__)

    def _close_lanes(self):
        with self._lanes_lock:
            lanes,self.lanes=self.lanes,[]
        for lane in lanes:
            try:lane.close()
            except Exception:pass
            if self.gpu_service is not None:
                self.gpu_service.release(lane.gpu_client)

    def _ensure_dispatcher(self):
        with self._dispatch_lock:
            if self._dispatcher is not None and self._dispatcher.is_alive():
                return
            self._dispatch_stop.clear()
            from contextvars import copy_context
            self._dispatcher=Thread(target=copy_context().run,args=(self._dispatch_loop,),name="OTIS analysis dispatcher",daemon=True)
            self._dispatcher.start()

    def _fail(self,exc):
        if self.activity is not None and self.gpu_service is not None:
            self.activity.failure = "POOL"
        first=False
        with self._cond:
            if self._dispatch_error is None:
                self._dispatch_error=exc
                first=True
            self.disabled=True
            self._cond.notify_all()
        if first:
            from ..diagnostics import timing
            timing.mark("V11_ANALYSIS_FALLBACK",reason=type(exc).__name__)
        self._close_lanes()

    def _dispatch_loop(self):
        pending=deque()
        try:
            while not self._dispatch_stop.is_set():
                if self.cancel():
                    break
                while True:
                    try:pending.append(self._feed.get_nowait())
                    except Empty:break
                if self._dispatch_error is not None:
                    return
                collected=self._collect()
                if self._dispatch_error is not None:
                    return
                sent=0
                if not self.peak and not self._seed_checked and pending:
                    self._seed_from_profile([asset for _,asset in pending])
                if not self.peak:
                    # Calibration witness (PD-04): the first asset goes out
                    # alone on one lane; no admission before its peak exists.
                    if not self.lanes:
                        try:self._start()
                        except Exception as exc:self._fail(exc);return
                    if pending and self._sent_total==0:
                        sent=self._send_one(pending)
                else:
                    if pending:
                        now=monotonic()
                        if collected or now-self._last_target_eval>=5:
                            self._last_target_eval=now
                            try:target,reason=self._target([asset for _,asset in pending])
                            except Exception:target,reason=len(self.lanes),"TARGET_UNAVAILABLE"
                            try:self._update_lanes(target,reason)
                            except Exception as exc:self._fail(exc);return
                    sent=self._send_ready(pending)
                # Only compare homogeneous runs under sustained demand. Discard
                # partial windows at starvation, reordering or a media transition.
                if sent or collected:
                    media = {getattr(a, "media_type", None) for a in self._sent.copy().values()}
                    current = next(iter(media)) if len(media) == 1 else None
                    if current != self._sample_media:
                        self._throughput.reset_media()
                        self._sample_media = current
                    self._throughput.observe(len(self.lanes), self._completed_total - self._serial_retries,
                                             monotonic(), busy=bool(pending) and not self._in_backpressure
                                             and current is not None)
                self._note_lane_state()
                if not pending and not sent and not collected:
                    try:pending.append(self._feed.get(timeout=0.02))
                    except Empty:pass
                elif not sent and not collected:
                    sleep(0.005)
        except FingerprintCancelled:
            pass
        except Exception as exc:
            self._fail(exc)
        finally:
            self._close_lanes()

    def _idle_lane(self):
        with self._lanes_lock:
            lanes=list(self.lanes)
        for lane in lanes:
            if lane.pending is None:
                return lane
        return None

    def _dispatch_to_lane(self,lane,seq,asset):
        lane.asset_peak=0
        lane.asset_sum=0
        lane.asset_n=0
        lane.pending=seq
        lane.deadline=monotonic()+self.LANE_TIMEOUT_S
        capture = self.capture_crops and asset.media_type == "RAW"
        lane.conn.send((seq,asset,True) if capture else (seq,asset))
        self._sent[seq]=asset
        self._sent_total+=1
        self._max_outstanding=max(self._max_outstanding,self._outstanding())

    def _send_one(self,pending):
        # Caller guarantees this is the calibration witness.
        lane=self._idle_lane()
        if lane is None or not pending:
            return 0
        seq,asset=pending[0]
        if seq in self._abandoned:
            pending.popleft()
            return 0
        pending.popleft()
        self._dispatch_to_lane(lane,seq,asset)
        return 1

    def _outstanding(self):
        return self._sent_total-self._yielded_total-self._abandoned_total

    def _send_ready(self,pending):
        sent=0
        while pending:
            if self._outstanding()>=self.REORDER_CAP:
                if not self._in_backpressure:
                    self._in_backpressure=True
                    from ..diagnostics import timing
                    timing.mark("V11_REORDER_BACKPRESSURE",outstanding=self._outstanding(),lanes=len(self.lanes))
                return sent
            self._in_backpressure=False
            seq,asset=pending[0]
            if seq in self._abandoned:
                pending.popleft()
                continue
            lane=self._idle_lane()
            if lane is None:
                from ..diagnostics import timing
                timing.perf_count("idle_reason",reason="no_idle_lane")
                return sent
            pending.popleft()
            self._dispatch_to_lane(lane,seq,asset)
            sent+=1
        return sent

    def _collect(self):
        """Poll busy lanes once; store completed results in the reorder buffer."""
        handled=False
        with self._lanes_lock:
            lanes=list(self.lanes)
        for lane in lanes:
            if lane.pending is None:
                continue
            lane.sample()
            try:
                if lane.conn.poll(0):
                    message=lane.conn.recv()
                    handled=True
                    seq=lane.pending
                    lane.pending=None
                    if seq in self._abandoned:
                        continue
                    if message[0]!="ok" or message[1]!=seq:
                        self._fail(RuntimeError("ANALYSIS_LANE_RESULT_FAILED"))
                        return handled
                    _,_,row,events,elapsed=message[:5]
                    crops = message[5] if len(message) == 6 else None
                    asset=self._sent.get(seq)
                    if asset is None or row.asset.asset_id!=asset.asset_id:
                        self._fail(RuntimeError("ANALYSIS_ORDER_MISMATCH"))
                        return handled
                    self.peak=max(self.peak,lane.peak)
                    self._record_sample(lane,asset)
                    result=Result(row,events,elapsed,lane.process.pid,crops)
                    # Let the serial reference path handle source/native failures.
                    if row.status!="OK" or any(x.startswith(("FACE_MODEL_ERROR","VARIANT_EVIDENCE_FAILED","MODEL_WORKER_")) for x in row.diagnostics):
                        self._serial_retries += 1
                        result=None
                    self._completed_total+=1
                    with self._cond:
                        self._results[seq]=result
                        self._cond.notify_all()
                elif not lane.process.is_alive():
                    self._fail(RuntimeError("ANALYSIS_LANE_EXITED"))
                    return handled
                elif lane.deadline is not None and monotonic()>lane.deadline:
                    self._fail(RuntimeError("ANALYSIS_LANE_TIMEOUT"))
                    return handled
            except (OSError,EOFError):
                self._fail(RuntimeError("ANALYSIS_LANE_EXITED"))
                return handled
        return handled

    def _record_sample(self,lane,asset):
        peak=getattr(lane,"asset_peak",0) or 0
        if peak<=0:
            return
        n=getattr(lane,"asset_n",0) or 0
        mean=(lane.asset_sum//n) if n else peak
        try:
            from ..workflows.adaptive_prefetch import media_dimensions
            size=media_dimensions(asset)
            pixels=size[0]*size[1] if size else 0
        except Exception:
            pixels=0
        self.samples.append((peak,mean,pixels))

    def _update_lanes(self,target,reason):
        with self._lanes_lock:
            count=len(self.lanes)
        if target>count:
            self._shrink_streak=0
            self._spawn_many(target-count,reason)
        elif target<count:
            if reason in ("SERIAL_MEMORY","MEMORY_PRESSURE"):
                # Real memory pressure: release lanes at once (PD-03).
                self._shrink_streak=0
                self._pop_lanes(count-target,reason)
            else:
                self._shrink_streak+=1
                if self._shrink_streak>=self.SHRINK_STREAK_K:
                    self._shrink_streak=0
                    self._pop_lanes(count-target,reason)
        else:
            self._shrink_streak=0

    def _spawn_many(self,count,reason="ADAPTIVE"):
        if count<=0:
            return
        started=monotonic()
        errors=[]
        def run():
            try:self._start()
            except Exception as exc:errors.append(exc)
        threads=[Thread(target=run,name="OTIS lane spawn",daemon=True) for _ in range(count)]
        for thread in threads:thread.start()
        for thread in threads:thread.join()
        self._spawn_count+=count-len(errors)
        self._spawn_cost_s+=monotonic()-started
        self._spawn_reasons[reason]=self._spawn_reasons.get(reason,0)+count-len(errors)
        self._note_lane_state()
        if errors:
            raise errors[0]

    def _pop_lanes(self,count,reason="ADAPTIVE"):
        # Only idle lanes may be released: popping a busy lane would lose
        # its in-flight asset. Busy lanes are retried on a later evaluation.
        with self._lanes_lock:
            idle=[lane for lane in reversed(self.lanes) if lane.pending is None][:count]
            for lane in idle:
                self.lanes.remove(lane)
        started=monotonic()
        for lane in idle:
            try:lane.close()
            except Exception:pass
            if self.gpu_service is not None:
                self.gpu_service.release(lane.gpu_client)
        self._pop_count+=len(idle)
        self._pop_cost_s+=monotonic()-started
        if idle:
            self._pop_reasons[reason]=self._pop_reasons.get(reason,0)+len(idle)
        self._note_lane_state()
