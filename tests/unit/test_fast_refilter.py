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


def test_source_cards_debounce_only_on_viewport_change(monkeypatch):
    from types import SimpleNamespace
    from otis_culling import app

    offsets, starts = [0], []
    bar = SimpleNamespace(value=lambda: offsets[0])
    grid = SimpleNamespace(verticalScrollBar=lambda: bar, horizontalScrollBar=lambda: bar,
                           viewport=lambda: SimpleNamespace(size=lambda: (640, 480)))
    host = SimpleNamespace(_close_pending=False, _history_loading=False, _history_active=False,
                           _live_generation=2, _card_generation=2, _preview_worker=SimpleNamespace(thumbnails=None),
                           _source_card_finished=None, grid=grid)
    worker = SimpleNamespace(finished=SimpleNamespace(connect=lambda *args: None), deleteLater=None)
    monkeypatch.setattr(app, "SourceCardWorker", lambda *args: worker)
    monkeypatch.setattr(app, "start_worker", lambda w, kind, latest: starts.append(latest))
    for y in (0, 0, 0, 30, 30):
        offsets[0] = y
        host._card_worker = None
        app.MainWindow._request_source_card(host, object())
    assert starts == ["viewport", None, None, "viewport", None]
