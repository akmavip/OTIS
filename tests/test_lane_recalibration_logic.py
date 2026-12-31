"""Non-Qt tests: D014 second recalibration (owner 2026-12-25 fix package, part 2)."""
from otis_culling.performance.perf_planner import (
    GIB, ThroughputWindows, io_workers_for, lane_cap, lane_guard, plan_lanes)


def test_lane_cap_max_capped_at_8_never_below_balanced():
    assert lane_cap(14, "max") == 8
    assert lane_cap(16, "max") == 8
    assert lane_cap(12, "max") == 8
    assert lane_cap(10, "max") == 8
    assert lane_cap(8, "max") == 6          # small machine: old formula
    assert lane_cap(24, "max") >= lane_cap(24, "balanced") == 11
    assert lane_cap(14, "balanced") == 6    # balanced unchanged


def test_plan_lanes_owner_machine_max_8_balanced_6():
    total, avail = 16 * GIB, 14 * GIB
    typical, spike = int(0.554 * GIB), int(0.752 * GIB)
    assert plan_lanes(total, avail, 14, typical, spike, 2, mode="balanced").workers == 6
    assert plan_lanes(total, avail, 14, typical, spike, 4, mode="max").workers == 8


def test_cap_limit_label():
    plan = plan_lanes(64 * GIB, 50 * GIB, 24, int(0.65 * GIB), int(1.2 * GIB))
    assert plan.workers == 16 and plan.limit == "CAP"


def test_io_workers_by_mode():
    assert io_workers_for(14) == 4
    assert io_workers_for(14, "balanced") == 4
    assert io_workers_for(14, "max") == 6
    assert io_workers_for(4, "max") == 2
    assert io_workers_for(None, "max") == 2


def test_lane_guard_requires_busy_workers_and_no_lost_work():
    result = lane_guard({"3": 100.0}, {"3": 99.0})
    assert result["status"] == "PASS"
    assert result["occupancy"] == .99
    assert lane_guard({"3": 100.0}, {"3": 60.0})["reason"] == "idle_lanes"
    assert lane_guard({"3": 100.0}, {"3": 99.0}, serial_retries=1)["status"] == "INVESTIGATE"
    assert lane_guard({"3": 100.0}, {"3": 99.0}, spawn_cost_s=6)["reason"] == "lane_churn"


def _windows(tw, lanes, rate_per_s, count=3, start_completed=0, start_now=0.0):
    completed, now = start_completed, start_now
    tw.observe(lanes, completed, now, busy=True)
    for _ in range(count):
        completed += 24
        now += 24 / rate_per_s
        tw.observe(lanes, completed, now, busy=True)
    return completed, now


def test_throughput_probe_when_only_one_lane_count_observed():
    tw = ThroughputWindows()
    completed, now = _windows(tw, 8, 1.0)
    assert tw.limit(8) == 6                 # probe 3/4 of safe once
    completed, now = _windows(tw, 6, 1.05, start_completed=completed, start_now=now)
    assert tw.limit(8) == 6                 # 6 lanes >=95% of 8: stay
    assert tw.limit(8) == 6                 # no re-probe loop


def test_throughput_probe_returns_to_safe_when_probe_slower():
    tw = ThroughputWindows()
    completed, now = _windows(tw, 8, 1.2)
    assert tw.limit(8) == 6
    _windows(tw, 6, 1.0, start_completed=completed, start_now=now)
    assert tw.limit(8) == 8


def test_throughput_no_probe_small_or_unmeasured():
    tw = ThroughputWindows()
    assert tw.limit(8) == 8                 # nothing observed yet
    _windows(tw, 4, 1.0)
    assert tw.limit(4) == 3                 # probe still applies at 4
    tw2 = ThroughputWindows()
    _windows(tw2, 2, 1.0)
    assert tw2.limit(2) == 2
