import io
import json
import multiprocessing as mp
import sqlite3
from dataclasses import replace
from queue import Queue
from types import SimpleNamespace
from unittest.mock import Mock

from otis_culling.app import SessionStore
from otis_culling.core import CullingSettings
from otis_culling.workflows.folder_run import prepare_settings


def test_legacy_preference_migrates_once_and_new_jobs_ignore_history(tmp_path):
    store = SessionStore(tmp_path)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE ui_settings(id INTEGER PRIMARY KEY, payload TEXT)")
    db.execute("INSERT INTO ui_settings VALUES(1,?)",
               (json.dumps({"use_gpu": False, "eye_sensitivity": 33}),))
    db.commit()
    store.bind_settings(db)
    prefs = store.load_settings()
    assert prefs.use_gpu and prefs.eye_sensitivity == 33
    old = replace(prefs, use_gpu=False)
    def prepare(source, saved, resume=False):
        return prepare_settings(source, saved, configure=lambda s:s, studio=lambda s:s,
                                fresh=False, resume_cached=resume)
    assert prepare(old, prefs).use_gpu
    assert not prepare(old, prefs, resume=True).use_gpu
    assert store.save_settings(old)
    db.commit()
    store.bind_settings(db)
    assert not store.load_settings().use_gpu
    assert not prepare(CullingSettings(), store.load_settings()).use_gpu
    db.close()


def test_general_switch_roundtrip_after_legacy_json_import(tmp_path):
    from otis_culling.app import MainWindow
    from otis_culling.desktop.general_settings import GeneralSettingsDialog
    legacy = tmp_path / "settings.json"
    raw = '{"use_gpu":false,"learn_preferences":false}'
    legacy.write_text(raw)
    db = sqlite3.connect(":memory:")
    store = SessionStore(tmp_path)
    store.bind_settings(db)
    window = SimpleNamespace(session_catalog=SimpleNamespace(connection=db), session_store=store)
    window.save_destination_root = lambda path, **kw: MainWindow.save_destination_root(window, path, **kw)
    dialog = Mock(review=window, destination_root=None)
    dialog._store.return_value = True
    dialog.verification_enabled.return_value = dialog.verify_images.isChecked.return_value = True
    dialog.performance_boost.return_value = dialog.boost_performance.isChecked.return_value = True
    for expected in (False, True):
        GeneralSettingsDialog.show_settings(dialog)
        dialog.prefer_gpu.setChecked.assert_called_with(not expected)
        dialog.prefer_gpu.isChecked.return_value = expected
        GeneralSettingsDialog.save_destination(dialog)
        store.bind_settings(db)
        assert store.load_settings().use_gpu is expected
        assert not store.load_settings().learn_preferences
    assert legacy.read_text() == raw
    db.close()


def test_activity_tracks_real_calls_and_reports_fallback():
    from otis_culling.diagnostics.parser_activity import ParserActivity
    from otis_culling.diagnostics.readable_log import write_report
    ctx = mp.get_context("spawn")
    activity = ParserActivity(True)
    lane = activity.new_counters(ctx)
    other = activity.new_counters(ctx)
    peak = ctx.RawValue("q", -1)
    activity.ready("Test adapter", peak)
    assert "DirectML" not in activity.label()
    lane[0] = 2
    assert "Test adapter" in activity.label() and "DirectML" in activity.label()
    peak.value = 123 * 2**20
    other[1] = other[2] = 3
    assert "CPU" in activity.label()
    row = activity.snapshot()
    assert (row["gpu_calls"], row["cpu_calls"], row["fallback_calls"]) == (2, 3, 3)
    assert row["peak_vram_bytes"] == peak.value
    output = io.StringIO()
    write_report([json.dumps(dict(row, event="PARSER_SUMMARY", t=1000))], output)
    assert all(s in output.getvalue() for s in ("GPU 2", "CPU 3", "123", "Test adapter"))
    assert ParserActivity(False).snapshot()["peak_vram_bytes"] is None


def test_startup_failure_and_idle_run_are_distinct():
    from otis_culling.diagnostics.parser_activity import ParserActivity
    activity = ParserActivity(True)
    lane = activity.new_counters(mp.get_context("spawn"))
    assert activity.snapshot()["status"] == "IDLE"
    activity.failure = "STARTUP"
    lane[1] = 4
    assert activity.snapshot()["fallback_calls"] == 4
    assert "CPU" in activity.label()


def test_timeout_disables_reused_slot_and_counts_successful_retries():
    import numpy as np
    from otis_culling.diagnostics.parser_activity import ParserActivity
    from otis_culling.models.face_parsing import FaceParser
    from otis_culling.performance.gpu_queue import GpuParserQueueClient
    ctx = mp.get_context("spawn")
    activity = ParserActivity(True)
    failed = ctx.RawValue("b", False)
    requests, replies = Queue(), Queue()
    inputs = {"input_29": np.zeros((1, 256, 256, 3), dtype=np.float32)}
    expected = np.ones((1, 256, 256, 6), dtype=np.float32)
    for i in range(2):
        client = GpuParserQueueClient(requests, replies, 0, timeout=.01, failed=failed)
        parser = FaceParser(gpu_client=client)
        parser.counters = activity.new_counters(ctx)
        parser.session = Mock()
        parser.session.run.return_value = [expected]
        assert parser._run(inputs)[0] is expected
        assert parser.session.run.call_args.args[1] is inputs
        if i == 0:
            replies.put(("ok", (expected * 0).tobytes()))
    assert requests.qsize() == 1 and replies.qsize() == 1
    assert activity.snapshot()["fallback_calls"] == 2
    assert activity.snapshot()["gpu_calls"] == 0


def test_queue_progress_scoped_to_active_job_and_summary_resets():
    from threading import Lock
    from otis_culling.desktop.folder_queue_controller import FolderQueueController
    from otis_culling.desktop.live_lanes import LiveLanePanel
    from otis_culling.diagnostics.parser_activity import ParserActivity
    activity = ParserActivity(True)
    attempt = SimpleNamespace(ticket=SimpleNamespace(job_id="job"), parser_activity=activity,
                              live_progress=SimpleNamespace(speed_per_second=2, sample_origin="INFERENCE"))
    controller = SimpleNamespace(_lock=Lock(), _active_attempt=attempt)
    view = SimpleNamespace(parser_label=Mock())
    lane = activity.new_counters(mp.get_context("spawn"))
    activity.ready("test GPU", None)
    lane[0] = 1
    snapshot = FolderQueueController.progress_snapshot(controller)
    assert snapshot["job_id"] == "job" and "DirectML" in snapshot["parser"]
    LiveLanePanel.show_parser_status(view, activity)
    assert snapshot["parser"] in view.parser_label.setText.call_args.args[0]
    controller._active_attempt = None
    assert FolderQueueController.progress_snapshot(controller) is None
    LiveLanePanel.show_parser_status(view, None)
    assert "DirectML" not in view.parser_label.setText.call_args.args[0]
