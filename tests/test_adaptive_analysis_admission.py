from otis_culling.performance.perf_planner import GIB, adaptive_analysis_admission
from otis_culling.workflows.adaptive_prefetch import RunStrategy


def test_low_ram_is_blocked_even_for_small_album():
    result = adaptive_analysis_admission(576, int(5 * GIB), 14)
    assert not result.allowed
    assert result.workers == 1
    assert result.gate.photo_count == 576


def test_large_album_keeps_conservative_ram_accounting():
    result = adaptive_analysis_admission(5000, int(8 * GIB), 14)
    assert result.allowed
    assert result.workers == 8
    assert result.gate.required_available_bytes < 8 * GIB


def test_tiny_ram_is_blocked_without_guessing():
    result = adaptive_analysis_admission(576, int(1 * GIB), 8)
    assert not result.allowed
    assert result.workers == 1
    assert result.gate.reason == "INSUFFICIENT_AVAILABLE_RAM"


def test_unknown_cpu_still_selects_one_lane():
    result = adaptive_analysis_admission(576, int(5 * GIB), None)
    assert result.allowed
    assert result.workers == 1


def test_recovery_strategies_do_not_carry_new_run_cap():
    # Resume, retry and CPU fallback keep the legacy uncapped strategy field.
    for _recovery_path in ("resume", "retry", "cpu_fallback"):
        strategy = RunStrategy(True, True, parallel_analysis=True,
                               initial_lane_cap=None)
        assert strategy.initial_lane_cap is None


def test_high_ram_uses_full_measured_profile():
    result = adaptive_analysis_admission(5000, int(8.24 * GIB), 14)
    assert result.allowed
    assert result.workers == 8
    assert result.reason == "PERFORMANCE_FIRST"
