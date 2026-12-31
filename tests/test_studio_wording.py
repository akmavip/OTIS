import json
import sqlite3
from types import SimpleNamespace

from otis_culling.desktop.detail_decision import detail_summary
from otis_culling.desktop.general_settings import report_choices
from otis_culling.desktop.error_messages import profile_message
from otis_culling.desktop.review_filters import completed_footer
from test_keep_pose_logic import rec


def test_pose_follows_live_anchor():
    a, b = rec("A", 0), rec("B", 8)
    for row in (a, b):
        row.quality_evidence["policy_result"]["profile"]["cautious_review_version"] = 1
    b.quality_evidence["keep_budget_v6"] = dict(version=9, role="reserve", cause="POSE", anchor_id="A")
    def prompt():
        return detail_summary(b, None, {"A": a}.get)
    assert "Đã giữ" in prompt()
    a.quality_evidence["keep_budget_v6"] = dict(version=9, role="reserve", cause="RANGE")
    assert "Dự phòng" in prompt()
    a.decision.set_manual(False)
    assert "đã bị bỏ" in prompt()
    a.decision.set_manual(True)
    assert "Đã giữ" in prompt()
    assert "Đã giữ" not in detail_summary(b, None)


def test_log_choices(tmp_path):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE session_catalog(run_id, source_root, raw_root)")
    db.execute("INSERT INTO session_catalog VALUES ('r', 'C:/private/Đám cưới', NULL)")
    paths = [tmp_path / f"v9-{i}.jsonl" for i in range(3)]
    for p in paths[:2]:
        p.write_text(json.dumps(dict(event="RUN_COMMITTED", run_id="r")), encoding="utf8")
    paths[2].write_text("truncated", encoding="utf8")
    choices = report_choices([(1000, p) for p in paths], db)
    assert list(choices.values()) == paths
    assert sum("Đám cưới" in key for key in choices) == 2
    assert all("private" not in key and "v9-" not in key for key in choices)


def test_compact_footer():
    row = SimpleNamespace(quality_evidence={"keep_budget_summary_v6": dict(
        fit_mode="range", target_min=25, target_max=30, denominator=1000)})
    assert completed_footer("Đã lọc", 1000, 300, [row]) == "Đã lọc 1.000 ảnh · Tỷ lệ Đạt 30% · Mục tiêu 25–30%"
    assert "Vượt mục tiêu 50 ảnh" in completed_footer("Đã mở lại", 1000, 350, [row])
    assert completed_footer("Đã lọc", 0, 0, []) == "Đã lọc 0 ảnh"


def test_gu_errors():
    assert "phân loại" in profile_message("Không thể kiểm tra dữ liệu: V10_AUTOMATIC_REVIEW:xyz")
    assert "Gu lọc" in profile_message("INVALID_SETTING:delivery_selector_version")
    assert profile_message("Hãy chọn lại.") == "Hãy chọn lại."


def test_cautious_pose_after_real_range_limit(monkeypatch):
    from otis_culling.culling import keep_series
    from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9
    from test_keep_pose_logic import FakeEncoder, run, kept

    monkeypatch.setattr(keep_series, "SubjectEncoder", FakeEncoder)
    rows = [rec(name, t, sharp=75-i/2, portrait=i >= 2, people=1+i//2,
                vec=[1, 0] if i < 2 else [0, 1])
            for i, (name, t) in enumerate(zip("ABCD", (0, 8, 3600, 3608)))]
    for row in rows:
        row.quality_evidence["policy_result"]["profile"]["cautious_review_version"] = 1
    run(rows, KEEP_BUDGET_DEFAULTS_V9, pose_cap=1)
    lookup = {r.asset.asset_id: r for r in rows}.get
    assert kept(rows) == ["A"]
    assert "Đã giữ" in detail_summary(rows[1], None, lookup)
    assert "Dự phòng" in detail_summary(rows[3], rows[0], lookup)
    assert kept(rows) == ["A"]


def test_refilter_log_uses_saved_roots_not_trace_token(tmp_path):
    from otis_culling.diagnostics import timing
    from test_keep_pose_logic import settings

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE session_catalog(run_id, source_root, raw_root)")
    db.execute("INSERT INTO session_catalog VALUES ('run', 'D:/private/JPG', 'E:/other/RAW')")
    path = tmp_path / "v9-refilter-secrettoken.jsonl"
    timing.mark_committed(path, kind="refilter", run_id="run", generation=1, trace_id="secrettoken",
                          records=[rec("A", 0)], settings=settings())
    with path.open("ab") as trace:
        trace.write(b" " * 70000)
    label, = report_choices([(1000, path)], db)
    assert label.startswith("JPG + RAW · Lọc lại · ")
    assert "secrettoken" not in label


def test_live_footer_with_history_and_progress():
    from unittest.mock import MagicMock
    from otis_culling.app import MainWindow

    window = MagicMock()
    window.launch_workflow_version = 3
    window.model.analyses = [rec("a", 0), rec("b", 1)]
    counts = {key: {"ANY": n} for key, n in zip(("KEEP", "REVIEW", "REJECT", "RESERVE"), (1, 0, 1, 0))}
    counts["ALL"] = {"SAME_MOMENT": 0}
    window.model.filter_index.counts = counts
    window._scan_diagnostics = []
    window._history_active = True
    window.analysis_finished = True
    window.status_label.text.return_value = "Đã mở lại 2 ảnh"
    MainWindow._refresh_counters(window)
    window.status_label.setText.assert_called_once_with("Đã mở lại 2 ảnh · Tỷ lệ Đạt 50%")
    window.status_label.setText.reset_mock()
    window.status_label.text.return_value = "Đang lưu"
    MainWindow._refresh_counters(window)
    window.status_label.setText.assert_not_called()


def test_pose_review_and_missing_reference():
    from otis_culling.desktop.issue_presentation import policy_explanation

    a, b = rec("A", 0), rec("B", 8)
    for row in (a, b):
        row.quality_evidence["policy_result"]["profile"].update(cautious_review_version=1, version=10)
        row.quality_evidence["keep_budget_v6"] = dict(version=9, role="reserve", cause="POSE", anchor_id="A")
    assert "chờ duyệt" in detail_summary(b, None, {"A": a}.get)
    assert "khác khoảnh khắc" in detail_summary(b, None, {}.get)
    explanation = " ".join(policy_explanation(b))
    assert "CAUTIOUS_POSE_REVIEW" not in explanation and "v10" not in explanation


def test_footer_without_percentage_target():
    row = SimpleNamespace(quality_evidence={})
    assert completed_footer("Đã lọc", 3, 1, [row]) == "Đã lọc 3 ảnh · Tỷ lệ Đạt 33,3%"
    row.quality_evidence["keep_budget_summary_v6"] = dict(fit_mode="absolute", fit_target=2)
    assert completed_footer("Đã lọc", 3, 1, [row]).endswith("Mục tiêu 2 ảnh")


def test_raw_log_and_unlinked_history(tmp_path):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE session_catalog(run_id, source_root, raw_root)")
    db.execute("INSERT INTO session_catalog VALUES ('run', NULL, 'E:/other/RAW')")
    path = tmp_path / "v9-internal.jsonl"
    path.write_text(json.dumps(dict(event="RUN_COMMITTED", run_id="run")), encoding="utf8")
    label, = report_choices([(1000, path)], db)
    assert label.startswith("RAW · Phân tích · ")
    db.execute("DELETE FROM session_catalog")
    label, = report_choices([(1000, path)], db)
    assert label.startswith("Chưa rõ thư mục · Phân tích · ")
