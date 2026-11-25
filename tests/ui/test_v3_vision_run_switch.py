from pathlib import Path
from threading import Event
from types import SimpleNamespace

from PySide6.QtCore import QObject

from otis_culling.core import PhotoAsset, PhotoDecision
from otis_culling.engine import PhotoAnalysis
from otis_culling.desktop.vision_review import ReviewRunner
from otis_culling.culling import vision_review as vision


def test_new_conflicts_survive_delayed_reply_from_old_album(qtbot,monkeypatch):
    entered,release=Event(),Event()
    commits=[]
    frames={k:PhotoAnalysis(PhotoAsset(k,Path(k),Path("."),k),PhotoDecision(k)) for k in "ABCD"}
    class Window(QObject):
        _active_catalog_run_id="old"
        _close_pending=False
        session_catalog=None
        model=SimpleNamespace(find=frames.get)
    class Backend:
        def ready(self):
            return "digest"
        def infer(self,packet,images):
            if packet=="first":
                entered.set()
                assert release.wait(5)
            return {}
    def finish(catalog,run,*args):
        commits.append(run)
        return 1,[]
    monkeypatch.setattr(vision,"context_for",lambda rows,scene,*a,**k:(scene,[]))
    monkeypatch.setattr(vision,"adjudicate",lambda *a:"REVIEW")
    monkeypatch.setattr(vision,"commit_reply",finish)
    win=Window()
    runner=ReviewRunner(win)
    runner.client=Backend
    try:
        runner.schedule([("old","first",("A","B"),"AUTO","",[])])
        qtbot.waitUntil(entered.is_set)
        win._active_catalog_run_id="new"
        runner.schedule([("new","second",("C","D"),"AUTO","",[])])
        runner.poll()  # Old HTTP response is still outstanding at this tick.
        assert len(runner.tasks)==1
        release.set()
        qtbot.waitUntil(lambda:commits==["new"],timeout=5000)
    finally:
        release.set()
