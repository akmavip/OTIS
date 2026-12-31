"""Round2 đợt 1 pure-logic lane control tests. No Qt/photos/inference."""
from threading import Lock
from types import SimpleNamespace

from otis_culling.performance.perf_planner import (
    CpuFeedback, GIB, ThroughputWindows, effective_lane_target, plan_lanes)


def _windows_with_probe():
    """Safe target 8 sustained 3 windows -> probe suggests 6."""
    tw = ThroughputWindows()
    now = 0.0
    completed = 0
    tw.observe(8, completed, now, busy=True)
    for _ in range(3):
        completed += 24
        now += 10.0
        tw.observe(8, completed, now, busy=True)
    return tw


def test_throughput_suggests_6_cpu_low_c_shrinks_d_holds():
    tw = _windows_with_probe()
    suggested, reason = tw.limit_with_reason(8)
    assert (suggested, reason) == (6, "probe_75")
    assert tw.window_count == 3 and tw.last_window["lanes"] == 8
    low = lambda interval: 30.0
    fb_c, fb_d = CpuFeedback(), CpuFeedback()
    # First sample never trims; C applies throughput, D holds planner cap.
    assert effective_lane_target(8, suggested, throughput_may_shrink=True,
                                 feedback=fb_c, active=8, now=0.0, sample=low) == 6
    assert effective_lane_target(8, suggested, throughput_may_shrink=False,
                                 feedback=fb_d, active=8, now=0.0, sample=low) == 8
    assert fb_d.last_decision["cpu_reason"] == "first_sample"
    assert fb_d.last_decision["cpu_sample_valid"] is True


def test_cpu_high_trims_even_when_throughput_does_not_shrink():
    fb = CpuFeedback()
    high = lambda interval: 90.0
    out = [effective_lane_target(8, 8, throughput_may_shrink=False,
                                 feedback=fb, active=8, now=t, sample=high)
           for t in (0, 2, 4, 6)]
    assert out == [8, 8, 8, 7]
    d = fb.last_decision
    assert d["cpu_reason"] == "trim" and d["cpu_cap_before"] == 16
    assert d["cpu_cap_after"] == 7 and d["cpu_sample_percent"] == 90.0
    assert d["cpu_sample_interval_ms"] == 2000.0
    # Skipped interval is recorded, not sampled.
    assert fb.limit(8, 8, 7, high) == 7
    assert fb.last_decision["cpu_reason"] == "skipped_interval"
    assert fb.last_decision["cpu_sample_valid"] is False


def test_cpu_sample_error_preserves_legacy_return():
    fb = CpuFeedback()
    def boom(interval):
        raise RuntimeError("x")
    assert fb.limit(6, 8, 0.0, boom) == 6
    assert fb.last_decision["cpu_reason"] == "sample_error"


def test_ram_drop_reduces_planner_target():
    plenty = plan_lanes(16*GIB, 14*GIB, 14, GIB, GIB, mode="max", logical=28)
    tight = plan_lanes(16*GIB, 3*GIB, 14, GIB, GIB, mode="max", logical=28)
    assert plenty.workers == 8
    assert tight.workers < plenty.workers
    assert plan_lanes(16*GIB, GIB, 14, GIB, GIB, mode="max",
                      logical=28).reason == "SERIAL_MEMORY"


def test_busy_worker_not_closed_losing_photo():
    from otis_culling.performance.analysis_pool import OrderedAnalysisPool
    pool = object.__new__(OrderedAnalysisPool)
    closed = []
    released = []
    pool.gpu_service = SimpleNamespace(release=released.append)
    busy = SimpleNamespace(pending=3, close=lambda: closed.append("busy"))
    idle = SimpleNamespace(pending=None, close=lambda: closed.append("idle"), gpu_client="idle-client")
    pool.lanes = [busy, idle]
    pool._lanes_lock = Lock()
    pool.lane_telemetry = False
    pool._pop_count = 0; pool._pop_cost_s = 0.0; pool._pop_reasons = {}
    pool._lane_state = None; pool._last_effective_target = 1
    pool._target_durations = {}; pool._actual_durations = {}; pool._busy_durations = {}
    pool._pop_lanes(2, "ADAPTIVE")
    assert closed == ["idle"] and pool.lanes == [busy]
    assert released == ["idle-client"]


def test_cancel_while_waiting_for_lane_result():
    from otis_culling.performance.analysis_pool import _Lane
    from otis_culling.sources.fingerprints import FingerprintCancelled
    lane = object.__new__(_Lane)
    lane.pending = 0
    try:
        lane.receive(lambda: True, 10**9)
        raise AssertionError("expected cancellation")
    except FingerprintCancelled:
        pass


def test_median_95_reason_and_insufficient_data():
    tw = ThroughputWindows()
    assert tw.limit_with_reason(8) == (8, "insufficient_data")
    # 8 lanes slow, 6 lanes nearly as fast -> median_95 chooses 6.
    for lanes, rate in ((8, 1.0), (6, 0.97)):
        tw.rates[lanes] = [rate, rate, rate]
    assert tw.limit_with_reason(8) == (6, "median_95_shrink")
    tw.rates[6] = [0.5, 0.5, 0.5]
    assert tw.limit_with_reason(8) == (8, "median_95_keep")
