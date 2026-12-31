"""Pure resource admission. A plan is a cap, never a promise of throughput."""
from __future__ import annotations
from dataclasses import dataclass
import math
import os
GIB=1024**3

# Preflight profile from the controlled 576-photo RAW_ONLY runs on the owner
# machine. These are p90 values, so the gate does not depend on one lucky
# minimum sample. The worker remains adaptive after admission.
ANALYSIS_GATE_PHOTOS = 5000
ANALYSIS_GATE_LANES = 8
ANALYSIS_GATE_TYPICAL_BYTES = 576_165_666
ANALYSIS_GATE_SPIKE_BYTES = 729_833_472
ANALYSIS_GATE_SPIKES_CONCURRENT = 4
ANALYSIS_GATE_RECORD_BYTES = 91_701
ANALYSIS_GATE_RECORD_FACTOR = 1.5
ANALYSIS_GATE_RESERVE_BYTES = GIB
ANALYSIS_GATE_SAFETY_FACTOR = 1.10


def lane_guard(actual_durations, busy_durations, *, serial_retries=0, stale=0,
               spawn_cost_s=0.0, pop_cost_s=0.0):
    """Classify lane telemetry without changing admission or filter decisions.

    This is deliberately a reporting gate. A run must show that workers were
    busy and did not lose work before its timing can be treated as evidence.
    """
    total = float(sum(actual_durations.values()))
    busy = float(sum(busy_durations.values()))
    occupancy = busy / total if total > 0 else 0.0
    churn = (float(spawn_cost_s) + float(pop_cost_s)) / total if total > 0 else 0.0
    if serial_retries or stale:
        status, reason = "INVESTIGATE", "retries_or_stale"
    elif occupancy < 0.85:
        status, reason = "INVESTIGATE", "idle_lanes"
    elif churn > 0.05:
        status, reason = "INVESTIGATE", "lane_churn"
    else:
        status, reason = "PASS", "lanes_busy"
    return dict(status=status, reason=reason,
                occupancy=round(occupancy, 4), churn=round(churn, 4),
                measured_seconds=round(total, 3))

@dataclass(frozen=True)
class AnalysisPlan:
    workers: int
    reserve_bytes: int
    budget_bytes: int
    per_worker_bytes: int
    reason: str


@dataclass(frozen=True)
class AnalysisMemoryGate:
    allowed: bool
    photo_count: int
    available_bytes: int
    required_available_bytes: int
    worker_bytes: int
    catalog_bytes: int
    reserve_bytes: int
    lanes: int
    reason: str


def analysis_memory_gate(photo_count, available_bytes, *,
                         lanes=ANALYSIS_GATE_LANES,
                         typical_bytes=ANALYSIS_GATE_TYPICAL_BYTES,
                         spike_bytes=ANALYSIS_GATE_SPIKE_BYTES,
                         spikes_concurrent=ANALYSIS_GATE_SPIKES_CONCURRENT,
                         record_bytes=ANALYSIS_GATE_RECORD_BYTES,
                         record_factor=ANALYSIS_GATE_RECORD_FACTOR,
                         reserve_bytes=ANALYSIS_GATE_RESERVE_BYTES,
                         safety_factor=ANALYSIS_GATE_SAFETY_FACTOR,
                         photo_floor=ANALYSIS_GATE_PHOTOS):
    """Check whether the fastest measured profile can start safely.

    The gate is intentionally independent of selection rules. It estimates
    bounded worker memory plus the result/catalog footprint for at least 5,000
    photos and reports a pass or a fail before an AnalysisWorker is created.
    ``available_bytes`` is used because installed RAM can be occupied by other
    applications and cannot be admitted by the planner.
    """
    valid = all(isinstance(value, int) and not isinstance(value, bool) and value > 0
                for value in (available_bytes, lanes, typical_bytes, spike_bytes,
                              spikes_concurrent, record_bytes, reserve_bytes))
    valid = valid and isinstance(photo_count, int) and not isinstance(photo_count, bool)
    valid = valid and isinstance(record_factor, (int, float)) and record_factor > 0
    valid = valid and isinstance(safety_factor, (int, float)) and safety_factor > 0
    if not valid:
        return AnalysisMemoryGate(False, ANALYSIS_GATE_PHOTOS,
                                  int(available_bytes) if isinstance(available_bytes, int) else 0,
                                  0, 0, 0, 0, lanes if isinstance(lanes, int) else 0,
                                  "UNKNOWN_RESOURCES")
    photos = max(photo_floor, photo_count)
    spike = max(spike_bytes, typical_bytes)
    worker_bytes = lanes * typical_bytes + spikes_concurrent * (spike - typical_bytes)
    catalog_bytes = math.ceil(photos * record_bytes * float(record_factor))
    raw_required = worker_bytes + catalog_bytes + reserve_bytes
    required = math.ceil(raw_required * float(safety_factor))
    return AnalysisMemoryGate(
        available_bytes >= required, photos, available_bytes, required,
        worker_bytes, catalog_bytes, reserve_bytes, lanes,
        "PASS" if available_bytes >= required else "INSUFFICIENT_AVAILABLE_RAM",
    )

@dataclass(frozen=True)
class AdaptiveAnalysisAdmission:
    allowed: bool
    workers: int
    gate: AnalysisMemoryGate
    reason: str


def adaptive_analysis_admission(photo_count, available_bytes, physical_cores=None):
    """Choose a safe initial lane cap for this album and machine.

    The selection algorithm never sees this result. It only controls how many
    analysis workers may be admitted at startup. The pool can still shrink
    after live RSS and CPU feedback.
    """
    if type(photo_count) is not int or photo_count < 1:
        photo_count = 1
    if type(available_bytes) is not int or available_bytes < 1:
        gate = analysis_memory_gate(photo_count, available_bytes)
        return AdaptiveAnalysisAdmission(False, 1, gate, gate.reason)
    if type(physical_cores) is not int or physical_cores < 1:
        max_workers = 1
    else:
        # Match the existing high-performance ceiling on capable machines while
        # leaving a small CPU reserve for the desktop and decode work.
        max_workers = min(8, max(1, physical_cores - 2))
    gate = analysis_memory_gate(
        photo_count, available_bytes, lanes=max_workers,
        spikes_concurrent=min(ANALYSIS_GATE_SPIKES_CONCURRENT, max_workers),
        photo_floor=1,
    )
    if not gate.allowed:
        # Performance-first policy. A machine that cannot sustain the measured
        # high-performance profile is stopped at preflight instead of being
        # admitted into an unvalidated low-lane production mode.
        return AdaptiveAnalysisAdmission(False, 1, gate, gate.reason)
    return AdaptiveAnalysisAdmission(True, max_workers, gate, "PERFORMANCE_FIRST")


def plan_analysis(total,available,cores,peak_worker,extra_bytes=0):
    if not all(type(v) is int and v>0 for v in (total,available,cores,peak_worker)) or available>total:
        return AnalysisPlan(1,0,0,0,"UNKNOWN_RESOURCES")
    reserve=max(int(2.5*GIB),math.ceil(.15*total))
    budget=max(0,available-reserve-max(0,extra_bytes))
    count=min(16,max(1,cores-2),budget//peak_worker)
    return AnalysisPlan(max(1,count),reserve,budget,peak_worker,
                        "ADAPTIVE" if count>0 else "SERIAL_MEMORY")


@dataclass(frozen=True)
class LanePlan:
    workers: int
    reserve_bytes: int
    budget_bytes: int
    limit: str      # CPU / RAM / CAP
    reason: str     # ADAPTIVE / SERIAL_MEMORY / UNKNOWN_RESOURCES
    onnx_threads: int = 1
    decode_threads: int = 1
    resource_mode: str = "legacy"


MAX_LANES=16


def _env_int(name, default, lo, hi):
    try:
        return max(lo, min(hi, int(os.environ.get(name, default))))
    except ValueError:
        return default


# Owner 2026-12-26: boost may use up to 80% machine capacity (env override
# for measurement; default stays 70 until integration gate passes).
CPU_TARGET = _env_int("OTIS_CPU_TARGET", 70, 10, 95)


class CpuFeedback:
    """Trim or restore one lane after sustained machine load outside 65–75%.

    Round2 đợt 1: decision logic unchanged; ``last_decision`` records the
    exact sample/interval/streak/cap the dispatcher used so throughput
    shrink and CPU trim can be told apart in the plan telemetry.
    """

    def __init__(self):
        self.cap = MAX_LANES
        self.last = None
        self.streak = 0
        self.last_decision = self._decision(None, None, False, "no_sample_yet",
                                            self.cap, self.cap)

    def _decision(self, load, interval_ms, valid, reason, cap_before, cap_after):
        return dict(cpu_sample_percent=load,
                    cpu_sample_interval_ms=interval_ms,
                    cpu_sample_valid=valid, cpu_reason=reason,
                    cpu_streak=self.streak, cpu_cap_before=cap_before,
                    cpu_cap_after=cap_after)

    def limit(self, target, active, now, sample):
        cap_before = self.cap
        if self.last is not None and now - self.last < 2:
            self.last_decision = self._decision(
                None, round((now - self.last) * 1000, 3), False,
                "skipped_interval", cap_before, self.cap)
            return min(target, self.cap)
        try:
            load = sample(interval=None)
        except Exception:
            self.last_decision = self._decision(
                None, None, False, "sample_error", cap_before, self.cap)
            return target
        previous, self.last = self.last, now
        interval_ms = None if previous is None else round((now - previous) * 1000, 3)
        if previous is None or now - previous > 15:  # first sample or a long pause
            self.streak = 0
            self.last_decision = self._decision(
                load, interval_ms, True,
                "first_sample" if previous is None else "long_pause",
                cap_before, self.cap)
            return min(target, self.cap)
        if load > CPU_TARGET + 5:
            self.streak = max(0, self.streak) + 1
        elif load < CPU_TARGET - 5:
            self.streak = min(0, self.streak) - 1
        else:
            self.streak = 0
        reason = "hold"
        if self.streak >= 3 and active >= min(self.cap, target):
            self.cap = max(1, min(target, self.cap) - 1)
            self.streak = 0
            reason = "trim"
        elif self.streak <= -3:
            self.cap = min(MAX_LANES, self.cap + 1)
            self.streak = 0
            reason = "restore"
        self.last_decision = self._decision(load, interval_ms, True, reason,
                                            cap_before, self.cap)
        return min(target, self.cap)


def effective_lane_target(safe_target, throughput_suggested, *,
                          throughput_may_shrink, feedback=None, active=0,
                          now=0.0, sample=None):
    """Round2 đợt 1 single variable.

    C (throughput_may_shrink=True): legacy path, throughput result feeds
    CPU feedback. D (False): throughput only observes; CPU feedback sees
    the planner safe target. No hard-coded lane count either way.
    """
    base = throughput_suggested if throughput_may_shrink else safe_target
    if feedback is None:
        return base
    return feedback.limit(base, active, now, sample)


def boost_layout(cores, logical):
    """Budget concurrent compute threads. Decode and inference run in sequence."""
    budget = max(1, logical * CPU_TARGET // 100)
    lanes = min(lane_cap(cores, "max"), budget)
    threads = min(3, budget // lanes)
    return lanes, threads


def thread_plan(cores, mode, logical=None):
    """(onnx, decode) threads per lane for a resource mode (v11.20 T6).

    Boost uses the logical CPU budget when known. Preserve the calibrated
    defaults for older callers and when hardware detection fails.
    """
    if mode == "max":
        if logical:
            _, threads = boost_layout(cores, logical)
            return threads, threads
        return (1, 2) if cores >= 10 else (2, 2)
    if mode == "balanced":
        return (2, 2)
    return (1, 1)


def lane_cap(cores, mode):
    override = _env_int("OTIS_LANE_CAP", 0, 0, MAX_LANES)
    if override:
        return override
    if mode == "max":
        cap = max(2, cores - 2)
        if cores >= 10:
            # D014 second recalibration (owner 2026-12-25): 12 lanes on the
            # 14-core owner machine ran slower than 6; cap max at 8, never
            # below the balanced cap on many-core machines.
            cap = max(cores // 2 - 1, min(8, cap))
        return min(MAX_LANES, cap)
    if mode == "balanced":
        return min(MAX_LANES, max(2, cores // 2 - 1))
    return min(MAX_LANES, max(1, cores - 2))


def plan_lanes(total,available,cores,typical,spike,k=2,mode=None,*,logical=None):
    """v11.9 PD-02: lanes from measured per-asset RSS.

    n lanes cost n*typical plus at most k concurrent transient spikes
    (spike-typical each). ``mode=None`` is the legacy plan, unchanged.
    v11.20 T6: ``balanced`` caps lanes at cores/2-1 with the legacy OS
    reserve. Boost also respects the measured lane cap and logical CPU budget.
    """
    if (not all(type(v) is int and v>0 for v in (total,available,cores,typical,spike,k))
            or available>total):
        return LanePlan(1,0,0,"RAM","UNKNOWN_RESOURCES")
    spike=max(spike,typical)
    if mode == "max":
        reserve=max(GIB,math.ceil(.06*total))
    else:
        reserve=max(int(2.5*GIB),math.ceil(.15*total))
    budget=max(0,available-reserve)
    extra=spike-typical
    if budget<k*(typical+extra):
        n_ram=budget//spike          # within the first k lanes every lane may spike
    else:
        n_ram=k+(budget-k*spike)//typical
    cpu=lane_cap(cores,mode)
    if mode == "max" and logical:
        cpu, _ = boost_layout(cores, logical)
    workers=min(MAX_LANES,cpu,n_ram)
    raw_cap=max(2,cores-2) if mode=="max" else max(1,cores-2)
    limit="RAM" if n_ram<=min(MAX_LANES,cpu) else ("CAP" if workers>=MAX_LANES and raw_cap>MAX_LANES else "CPU")
    onnx_threads,decode_threads=thread_plan(cores,mode,logical)
    if n_ram<1:
        return LanePlan(1,reserve,budget,"RAM","SERIAL_MEMORY",
                        onnx_threads,decode_threads,mode or "legacy")
    return LanePlan(workers,reserve,budget,limit,"ADAPTIVE",
                    onnx_threads,decode_threads,mode or "legacy")


def batch_limit(available,measured_bytes,supported_batches):
    allowed=[b for b in supported_batches if type(b) is int and 1<=b<=64]
    if not allowed or type(available) is not int or type(measured_bytes) is not int or measured_bytes<=0:
        return 1
    limit=max(1,int(max(0,available)*.6)//measured_bytes)
    return max([1]+[b for b in allowed if b<=limit])


def io_workers_for(cores, mode=None):
    """PR-02: initial concurrent full-file read budget for one run.

    Conservative while source media class (SSD/HDD/removable/network) is
    unknown: 2 readers on small/unknown machines, 4 otherwise. This caps
    one run's lane hash reads, not the whole machine; raising it needs
    observed source throughput, not a guess.
    """
    if type(cores) is not int or cores < 1:
        return 2
    if cores <= 4:
        return 2
    # D014 second recalibration: max mode measured io-gate bound at 4.
    return 6 if mode == "max" else 4


class ThroughputWindows:
    """Compare only sustained, naturally observed worker counts in this run.

    D014 second recalibration (owner 2026-12-25): the planner jumps straight
    to its cap, so only one lane count was ever observed and limit() could
    never compare (12 lanes stayed despite running slower than 6). Once the
    safe target has 3 sustained windows and no smaller count does, probe
    3/4 of the safe target once; the median comparison then decides.
    """
    def __init__(self):
        self.start = None
        self.rates = {}
        self._probed = set()
        # Round2 đợt 1 diagnostics: last completed window + total count.
        self.last_window = None
        self.window_count = 0
        self.last_reason = "insufficient_data"

    def reset_media(self):
        self.rates.clear()
        self.start = None

    def observe(self, lanes, completed, now, *, busy):
        if not busy or lanes < 2:
            self.start = None
            return
        if self.start is None or lanes != self.start[0]:
            self.start = lanes, completed, now
            return
        _, previous, started = self.start
        if completed - previous >= 24 and now > started:
            delta = completed - previous
            duration = now - started
            rates = self.rates.setdefault(lanes, [])
            rates.append(delta / duration)
            del rates[:-3]
            self.window_count += 1
            self.last_window = dict(lanes=lanes, completed=delta,
                                    duration_s=round(duration, 3),
                                    rate=round(delta / duration, 4),
                                    windows_for_lanes=len(rates))
            self.start = lanes, completed, now

    def limit_with_reason(self, safe_target):
        """(suggested_workers, reason); logic identical to legacy limit()."""
        from statistics import median
        observed = {n: median(rates) for n, rates in self.rates.items()
                    if n <= safe_target and len(rates) == 3}
        if safe_target in observed and len(observed) < 2 and safe_target >= 4:
            probe = max(2, safe_target * 3 // 4)
            if probe < safe_target and probe not in self._probed:
                if len(self.rates.get(probe, [])) >= 3:
                    self._probed.add(probe)
                else:
                    self.last_reason = "probe_75"
                    return probe, self.last_reason
        if safe_target not in observed or len(observed) < 2:
            self.last_reason = "insufficient_data"
            return safe_target, self.last_reason
        threshold = .95 * max(observed.values())
        chosen = min(n for n in observed if observed[n] >= threshold)
        self.last_reason = "median_95_shrink" if chosen < safe_target else "median_95_keep"
        return chosen, self.last_reason

    def limit(self, safe_target):
        return self.limit_with_reason(safe_target)[0]
