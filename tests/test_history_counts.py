"""Pure display checks. Persisted rejects include reserve photos."""
from types import SimpleNamespace

from otis_culling.desktop.review_filters import history_card_summary
from otis_culling.storage.notification_snapshot import snapshot_lines


def test_history_card_counts_are_unmasked_and_split_only_when_known():
    entry = SimpleNamespace(total=576, kept=172, review_count=66, rejected=338)
    assert history_card_summary(entry) == "576 ảnh · Đạt 172 · Duyệt 66\nBỏ + dự phòng 338"
    index = SimpleNamespace(counts={k: {"ANY": n} for k, n in
                                   (("KEEP", 172), ("REJECT", 98), ("REVIEW", 66), ("RESERVE", 240))})
    assert history_card_summary(entry, index) == "576 ảnh · Đạt 172 · Duyệt 66\nBỏ 98 · Dự phòng 240"
    index.counts["KEEP"]["ANY"] += 1
    index.counts["RESERVE"]["ANY"] -= 1
    assert history_card_summary(entry, index) == "576 ảnh · Đạt 173 · Duyệt 66\nBỏ 98 · Dự phòng 239"
    assert entry.kept == 172 and entry.rejected == 338


def test_notification_names_the_combined_count():
    event = dict(kind="analysis", status="COMMITTED", result=dict(total=576, kept=172, review=66, rejected=338))
    assert "Bỏ + dự phòng 338" in snapshot_lines(event)[1]


def test_transfer_names_both_groups_only_when_included():
    from otis_culling.desktop.review_filters import transfer_group_name

    assert transfer_group_name(True, True) == transfer_group_name(True, False) == "ảnh đạt"
    assert transfer_group_name(False, False) == "ảnh bỏ"
    assert transfer_group_name(False, True) == "ảnh bỏ và dự phòng"
