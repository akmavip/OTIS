from otis_culling.desktop.live_lanes import PREVIEW_SIZE, LiveLanePanel


def test_preview_is_large(qtbot):
    panel = LiveLanePanel()
    qtbot.addWidget(panel)
    assert PREVIEW_SIZE == (480, 360)
    assert (panel.preview_label.width(), panel.preview_label.height()) == PREVIEW_SIZE
