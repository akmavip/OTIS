from pathlib import Path


def test_unread_notification_card_uses_a_full_champagne_background():
    source = (Path(__file__).parents[1] / "src" / "otis_culling" / "desktop" / "background_tasks.py").read_text(encoding="utf-8")
    marker = 'QFrame#otisNoticeCard[unread="true"]'
    start = source.index(marker)
    rule = source[start:source.index("}", start) + 1]
    assert "background:" in rule
    assert "border-left" not in rule
    assert "#4A3A23" in rule
