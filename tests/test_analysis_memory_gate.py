"""Focused admission tests for the 5,000-photo fastest-profile gate."""

from otis_culling.performance.perf_planner import (
    ANALYSIS_GATE_PHOTOS,
    GIB,
    analysis_memory_gate,
)


def test_gate_uses_five_thousand_photo_floor_and_measured_profile():
    gate = analysis_memory_gate(576, 8 * GIB)

    assert gate.photo_count == ANALYSIS_GATE_PHOTOS
    assert gate.lanes == 8
    assert gate.worker_bytes > 4 * GIB
    assert gate.catalog_bytes > 500 * 1024**2
    assert gate.allowed


def test_gate_blocks_below_required_available_ram():
    gate = analysis_memory_gate(5000, 7 * GIB)

    assert not gate.allowed
    assert gate.reason == "INSUFFICIENT_AVAILABLE_RAM"
    assert 7 * GIB < gate.required_available_bytes < 8 * GIB


def test_gate_passes_at_the_measured_threshold():
    required = analysis_memory_gate(5000, 8 * GIB).required_available_bytes

    assert analysis_memory_gate(5000, required - 1).allowed is False
    assert analysis_memory_gate(5000, required).allowed is True


def test_gate_rejects_unknown_resources_without_guessing():
    gate = analysis_memory_gate(5000, None)

    assert gate.allowed is False
    assert gate.reason == "UNKNOWN_RESOURCES"
