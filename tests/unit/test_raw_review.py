"""Small deterministic tests, no real photos, Qt, inference or benchmarking."""
import json
from io import StringIO

from otis_culling.diagnostics.readable_log import export_report, write_report
from otis_culling.performance.perf_planner import CpuFeedback, GIB, plan_lanes


def test_boost_budget_and_memory_fallback():
    for cores, logical in [(1, 1), (4, 4), (8, 16), (14, 28), (32, 64)]:
        plan = plan_lanes(64*GIB, 55*GIB, cores, GIB, GIB, mode="max", logical=logical)
        assert 1 <= plan.workers * max(plan.onnx_threads, plan.decode_threads) <= max(1, logical*7//10)
    boost = plan_lanes(16*GIB, 14*GIB, 14, GIB, GIB, mode="max", logical=28)
    assert (boost.workers, boost.onnx_threads, boost.decode_threads) == (8, 2, 2)
    assert plan_lanes(8*GIB, GIB, 14, GIB, GIB, mode="max", logical=28).reason == "SERIAL_MEMORY"
    for mode in ("balanced", None):
        args = (16*GIB, 14*GIB, 14, GIB, GIB)
        assert plan_lanes(*args, mode=mode, logical=2) == plan_lanes(*args, mode=mode)


def test_cpu_load_hysteresis_and_recovery():
    feedback = CpuFeedback()
    def observe(now, load, target=8):
        return feedback.limit(target, 8, now, lambda interval: load)
    assert [observe(t, 90) for t in (0, 1, 2, 4, 6)] == [8, 8, 8, 8, 7]
    assert observe(8, 70) == 7
    assert observe(9, 70, 3) == 3
    assert [observe(t, 40) for t in (10, 12, 14)] == [7, 7, 8]


def test_range_only_affects_variants_and_export(tmp_path):
    from otis_culling.core import PhotoAsset, PhotoDecision
    from otis_culling.desktop.review_filters import (
        VARIANT_KEY, ReviewFilterIndex, eligible_keep_ids, reset_keep_exclusions,
        select_export_records, updated_filter_exclusions, variant_mask,
    )
    from otis_culling.engine import PhotoAnalysis
    from otis_culling.otis_profiles import factory_snapshot
    rows = []
    index = ReviewFilterIndex()
    for aid, state in zip("abcde", ("VARIANT", "REVIEW", "", "VARIANT", "VARIANT")):
        asset = PhotoAsset(aid, tmp_path / (aid + ".arw"), tmp_path, aid + ".arw")
        policy = {"action": "keep", "winning": "NO_ISSUE", "profile": factory_snapshot("less_review")}
        row = PhotoAnalysis(asset, PhotoDecision(aid, set(), True), workflow_version=3,
                            quality_evidence={"policy_result": policy, "burst_v3": {"state": state}})
        rows.append(row)
        index.update(row)
    from otis_culling.desktop.review_filters import filter_counts, scoped_mask
    reason = next(k for k in index.photos["a"].keys if k.startswith("why/"))
    local = scoped_mask((), reason, set("abcde"), "ac", included=False)
    both = variant_mask(local, set("abde"), "ab", included=False)
    assert eligible_keep_ids(index, both) == set("de")
    assert [r.asset.asset_id for r in select_export_records(
        rows, keep=True, excluded_keys=both)] == list("de")
    totals, hidden = filter_counts(index, both, "abc")
    assert totals[reason] == 3 and hidden[reason] == 2
    assert eligible_keep_ids(index, updated_filter_exclusions(both, reason, True)) == set("cde")
    restored = scoped_mask({reason}, reason, set("abcde"), "ac", included=True)
    assert eligible_keep_ids(index, restored) == set("ac")
    variants = set("abde")
    mask = variant_mask((), variants, "bcd", included=False)
    assert eligible_keep_ids(index, mask) == set("ace")
    assert [r.asset.asset_id for r in select_export_records(
        rows, keep=True, excluded_keys=mask, expected_keep_ids=set("ace"))] == list("ace")
    assert reset_keep_exclusions(mask, preserve_variant=True) == mask
    assert not reset_keep_exclusions(mask)
    mask = variant_mask(mask, variants, "cd", included=True)
    assert eligible_keep_ids(index, mask) == set("acde")
    assert not updated_filter_exclusions(mask, VARIANT_KEY, True)
    mask = variant_mask({VARIANT_KEY, "BLUR"}, variants, "bc", included=True)
    assert "BLUR" in mask and eligible_keep_ids(index, mask) == set("bc")
    assert updated_filter_exclusions(mask, VARIANT_KEY, False) == {"BLUR", VARIANT_KEY}


def _line(event, **fields):
    return json.dumps(dict(t=1700000000, event=event, **fields)) + "\n"


def test_report_saved_speed_and_no_paths(tmp_path):
    key = "a" * 64
    data = (_line("ANALYSIS_START", source_mode="RAW_ONLY") +
            _line("ASSET_DONE", asset_id=key, status="OK", elapsed_ms=250) +
            _line("ASSET_DONE", asset_id=key, status="OK", analysis_pass="final_verify") +
            _line("RUN_COMMITTED", counts={"keep": 3, "reject": 1}, kind="analysis") +
            _line("DONE_SHOWN", since_click_ms=2000, photos=4))
    path = tmp_path / "test.jsonl"
    path.write_text(data, encoding="utf-8")
    result = export_report(path, {key: "private/DSC001.ARW"}).read_text(encoding="utf-8-sig")
    assert "2,00 ảnh/giây" in result and "Đã lưu" in result
    assert result.count("DSC001.ARW") == 1 and "private" not in result
    assert all(len(line.split(" - ", 3)) == 4 for line in result.splitlines())
    assert path.read_text(encoding="utf-8") == data


def test_report_damaged_interrupted_and_save_failure():
    for event in ("ANALYSIS_CANCEL_REQUESTED", "SESSION_SAVE_FAILED"):
        out = StringIO()
        write_report(StringIO("broken\n" + _line(event) + _line("ANALYSIS_END", success=False)), out)
        text = out.getvalue()
        assert "1 dòng" in text and "Chưa có xác nhận lưu" in text
        assert ("bị gián đoạn" in text) == (event != "ANALYSIS_CANCEL_REQUESTED")


def test_auto_boost_is_opt_in_and_pool_uses_planned_threads(monkeypatch):
    from types import SimpleNamespace
    import psutil
    from otis_culling.performance.analysis_pool import OrderedAnalysisPool

    monkeypatch.setattr(psutil, "cpu_count", lambda logical=True: 28 if logical else 14)
    monkeypatch.setattr(psutil, "virtual_memory", lambda: SimpleNamespace(available=12*GIB))
    face = SimpleNamespace(landmarker_path="fake.task", blinkcnn_path=None)
    for auto, boost, mode in ((True, True, "max"), (True, False, "balanced"), (False, True, None)):
        strategy = SimpleNamespace(auto=auto, max_resources=boost)
        pool = OrderedAnalysisPool(face, SimpleNamespace(), strategy, lambda: False)
        assert pool.resource_mode == mode
        assert (pool._cpu_feedback is not None) == (mode == "max")
        plan = plan_lanes(16*GIB, 12*GIB, 14, GIB, GIB, mode=mode, logical=28)
        assert (pool._onnx_threads, pool._decode_threads) == (plan.onnx_threads, plan.decode_threads)
        pool.close()


def test_report_model_failure_and_cancel_without_ui_event():
    for fields, fragment in (({"problem": "MODEL_HEALTH_BLOCKED"}, "Không tải được bộ nhận diện"),
                             ({"cancelled": True}, "Đã dừng phân tích")):
        out = StringIO()
        write_report(StringIO(_line("ANALYSIS_END", success=False, **fields)), out)
        assert fragment in out.getvalue()
        assert "Chưa có xác nhận lưu" in out.getvalue()
