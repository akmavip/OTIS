from types import SimpleNamespace

from otis_culling.desktop.gallery_action_policy import run_refilter


def _session(calls, result):
    return SimpleNamespace(
        analysis_finished=True, _active_catalog_run_id="run", _live_generation=1,
        _history_generation=1, settings=SimpleNamespace(source_mode="RAW_ONLY"),
        _selected_source_roots=lambda: (None, "album"), _has_selected_sources=lambda: True,
        _selected_source_matches_run=lambda: True, _preview_assets=[1, 2],
        model=SimpleNamespace(analyses=[SimpleNamespace(quality_evidence={}) for _ in range(2)]),
        refilter_saved_run=lambda: calls.append("saved") or result,
        start_analysis=lambda **kw: calls.append(("full", kw["fresh"])),
    )


def test_refilter_uses_saved_measurements_when_nothing_changed():
    calls = []
    for result in (True, None):  # success or cancellation, never escalate
        run_refilter(_session(calls, result), idle=lambda: True, wait=lambda: True,
                     confirm=lambda: calls.append("ask"))
    assert calls == ["saved", "saved"]


def test_full_analysis_requires_confirmation():
    for can_reuse in (True, False):
        for consent in (True, False):
            calls = []
            window = _session(calls, False)
            if not can_reuse:
                window._preview_assets.append(3)
            run_refilter(window, idle=lambda: True, wait=lambda: True,
                         confirm=lambda: calls.append("ask") or consent)
            expected = ["saved", "ask"] if can_reuse else ["ask"]
            assert calls == expected + ([("full", False)] if consent else [])


def test_pending_refilter_rechecks_scope():
    calls = []
    window = _session(calls, False)

    def change_session():
        window._history_generation += 1
        return True

    def change_source():
        window._selected_source_roots = lambda: (None, "other")
        return True

    for wait, idle in ((lambda: False, True), (lambda: True, False), (change_session, True)):
        assert not run_refilter(window, idle=lambda: idle, wait=wait, confirm=lambda: True)
    assert calls == []
    assert not run_refilter(window, idle=lambda: True, wait=lambda: True, confirm=change_source)
    assert calls == ["saved"]
