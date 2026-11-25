"""CM06 run-scoped progress events."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class RunPhase(StrEnum):
    SCANNING = "SCANNING"
    ANALYZING = "ANALYZING"
    GROUPING = "GROUPING"


@dataclass(frozen=True)
class AppEvent:
    run_id: str
    generation: int
    revision: int
    phase: RunPhase
    completed: int
    total: int
    payload: dict[str, Any] = field(default_factory=dict)
