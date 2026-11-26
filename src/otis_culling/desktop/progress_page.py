"""CM12: measured three-phase progress without fabricated completion."""
from __future__ import annotations

from time import monotonic

from ..workflows.events import RunPhase


class LiveProgressController:
    def __init__(self):
        self.current_phase=RunPhase.SCANNING
        self.analyzed=0
        self.total=0
        self.percent=0
        self.selected_lane="ANY"
        self._started=monotonic()
        self.speed_per_second:float|None=None
        self.eta_seconds:float|None=None
        self.grouped=0
        self.group_total=0

    @property
    def label(self)->str:
        if self.current_phase==RunPhase.SCANNING:
            return "Quét thư mục"
        if self.current_phase==RunPhase.ANALYZING:
            return f"Chấm ảnh {self.analyzed}/{self.total}"
        if self.current_phase==RunPhase.GROUPING:
            if self.group_total:
                return f"Dựng kết quả {self.grouped}/{self.group_total} cảnh"
            return "Dựng kết quả"
        return "Đang xử lý"

    def phase(self,phase:RunPhase,*,total:int=0):
        self.current_phase=RunPhase(phase)
        self._started=monotonic()
        if phase==RunPhase.SCANNING:
            self.percent=0
        elif phase==RunPhase.ANALYZING:
            self.analyzed=0
            self.total=max(0,total)
            self.percent=5
        elif phase==RunPhase.GROUPING:
            self.percent=85
            self.grouped=0
            self.group_total=0

    def advance(self,completed:int,total:int):
        if self.current_phase!=RunPhase.ANALYZING:
            return
        if total<0 or completed<0 or completed>total:
            raise ValueError("INVALID_PROGRESS")
        self.analyzed=completed
        self.total=total
        self.percent=5+int(80*completed/total) if total else 5
        elapsed=max(1e-3,monotonic()-self._started)
        self.speed_per_second=completed/elapsed
        self.eta_seconds=(total-completed)/self.speed_per_second if self.speed_per_second>0 else None

    def group_advance(self,done:int,total:int):
        self.grouped=done
        self.group_total=total
        self.percent=85+int(14*done/total) if total else 85

    def complete(self):
        self.percent=100
        self.eta_seconds=0.0

    def select_lane(self,issue_code:str):
        if issue_code not in (
            "ANY","BLUR","EYES_CLOSED","DUPLICATE","HEAD_DOWN_EYE","SAME_MOMENT"
        ):
            raise ValueError("INVALID_ISSUE_LANE")
        self.selected_lane=issue_code
