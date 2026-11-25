"""Scene tools available from the main gallery and saved v3 sessions."""
from .merge_review import open_merge_review


def add_scene_actions(menu, window):
    from .issue_presentation import open_glossary
    glossary = menu.addAction("Ý nghĩa các nhãn…")
    glossary.triggered.connect(lambda: open_glossary(window))
    actions = []
    for key, label, callback in (
        ("retouch", "Nhóm để ghép mặt…", open_merge_review),
    ):
        action = menu.addAction(label)
        action.setObjectName("otis-studio-" + key)
        action.triggered.connect(lambda checked=False, slot=callback: slot(window))
        actions.append(action)

    def update():
        for action in actions:
            action.setVisible(window.settings.workflow_version >= 3)
            action.setEnabled(window.analysis_finished and bool(window._active_catalog_run_id))

    menu.aboutToShow.connect(update)
    update()
