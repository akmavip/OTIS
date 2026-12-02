"""Pure resource admission. A plan is a cap, never a promise of throughput."""
from __future__ import annotations
from dataclasses import dataclass
import math
GIB=1024**3

@dataclass(frozen=True)
class AnalysisPlan:
    workers: int
    reserve_bytes: int
    budget_bytes: int
    per_worker_bytes: int
    reason: str


def plan_analysis(total,available,cores,peak_worker,extra_bytes=0):
    if not all(type(v) is int and v>0 for v in (total,available,cores,peak_worker)) or available>total:
        return AnalysisPlan(1,0,0,0,"UNKNOWN_RESOURCES")
    reserve=max(int(2.5*GIB),math.ceil(.15*total))
    budget=max(0,available-reserve-max(0,extra_bytes))
    count=min(16,max(1,cores-2),budget//peak_worker)
    return AnalysisPlan(max(1,count),reserve,budget,peak_worker,
                        "ADAPTIVE" if count>0 else "SERIAL_MEMORY")


def batch_limit(available,measured_bytes,supported_batches):
    allowed=[b for b in supported_batches if type(b) is int and 1<=b<=64]
    if not allowed or type(available) is not int or type(measured_bytes) is not int or measured_bytes<=0:
        return 1
    limit=max(1,int(max(0,available)*.6)//measured_bytes)
    return max([1]+[b for b in allowed if b<=limit])
