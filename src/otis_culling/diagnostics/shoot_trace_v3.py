"""Bounded R3 pair and decision trace. No pixel data, paths or embeddings."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import time

DETAIL_CAP=32*1024*1024
SUMMARY_RESERVE=64*1024
EVENT_FIELDS={
    "EPISODE_SUMMARY": {"episode_id","member_ids","excluded","singleton","size"},
    "BACKGROUND_PAIR_EVIDENCE": {"episode_id","pair_id","state","reason","route","measurements","elapsed_ms"},
    "ROSTER_PAIR_EVIDENCE": {"episode_id","pair_id","state","reason","matched_count","observed_count","physical_route","count_state","elapsed_ms"},
    "CONTEXT_TRANSITION": {"episode_id","context_id","group_id","anchor_ids","candidate_id","lookahead_ids","state","reason"},
    "CONTEXT_SUMMARY": {"episode_id","context_id","group_id","member_ids","confirmed_ids","pending_ids","anchor_ids","reason"},
    "CONTENT_EVIDENCE": {"episode_id","pair_id","state","reason","route","measurements","elapsed_ms"},
    "SELECTION_DECISION": {"episode_id","context_id","group_id","content_unit_id","base_action","final_action","reason","target_id","witness_ids","spare_ids","cap","status"},
}
# Only scalar geometry values or fixed nested structures are emitted.
_METRICS={"matches","inliers","ratio","scale","angle","rms","directions","overlap",
          "point_spread","agreement","median","p12","color","tiles","spread","conflict","unexplained",
          "action","hand","crop","focus","unsupported_tiles"}


def _safe_metric(value):
    if isinstance(value,dict):
        return {k:_safe_metric(v) for k,v in value.items() if k in _METRICS}
    if isinstance(value,(list,tuple)):
        return [_safe_metric(v) for v in value[:16]]
    if type(value) in (bool,int,float) or value is None:
        return value
    return None


class RunTraceV3:
    """Coordinator-owned append-only run trace; never commits catalog state."""
    def __init__(self,trace_id,generation,log_path,*,cap=DETAIL_CAP):
        self.trace_id=trace_id
        self.generation=generation
        self.path=Path(log_path) if log_path else None
        self.cap=max(0,cap)
        self.used=0
        self.seen={}
        self.counts=Counter()
        self.omitted=Counter()
        self.errors=0
        self.closed=False

    def _append(self,event,fields,*,summary=False):
        if self.path is None:
            self.omitted[event]+=1
            return False
        try:
            line=json.dumps(dict(t=time(),event=event,trace_version=3,
                                 trace_id=self.trace_id,generation=self.generation,**fields),
                            ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n"
            data=line.encode("utf-8")
            limit=self.cap if summary else max(0,self.cap-min(SUMMARY_RESERVE,self.cap//4))
            if self.used+len(data)>limit:
                self.omitted[event]+=1
                return False
            with self.path.open("ab") as handle:
                handle.write(data)
            self.used+=len(data)
            self.counts[event]+=1
            return True
        except (OSError,ValueError,TypeError,OverflowError):
            self.errors+=1
            self.omitted[event]+=1
            return False

    def emit(self,event,asset_ids=(),**fields):
        if self.closed or event not in EVENT_FIELDS:
            return False
        allowed={k:v for k,v in fields.items() if k in EVENT_FIELDS[event]}
        if "measurements" in allowed:
            allowed["measurements"]=_safe_metric(allowed["measurements"])
        return self._append(event,dict(asset_ids=list(asset_ids),**allowed))

    def pair_once(self,stage,asset_ids,*,directional=False,**fields):
        ids=tuple(asset_ids) if directional else tuple(sorted(asset_ids))
        episode=fields.get("episode_id","")
        pair_id=sha256("\0".join((episode,*ids)).encode()).hexdigest()[:24]
        key=(stage,pair_id)
        outcome=(fields.get("state"),fields.get("reason"))
        previous=self.seen.get(key)
        if previous is not None:
            if previous==outcome or previous[1] not in {"ORB_BUDGET","PAIR_BUDGET"}:
                self.counts["PAIR_TRACE_CACHE_HIT"]+=1
                return False
            self.counts["PAIR_TRACE_RESOLVED_UPDATE"]+=1
        self.seen[key]=outcome
        return self.emit(stage,ids,pair_id=pair_id,**fields)

    def summary(self):
        if self.closed:
            return
        self.closed=True
        self._append("R3_TRACE_SUMMARY",dict(counts=dict(self.counts),omitted=dict(self.omitted),
                    errors=self.errors,detail_bytes=self.used,
                    status="TRACE_NOT_VERIFIED" if self.omitted or self.errors or self.path is None
                    else "TRACE_WRITTEN"),summary=True)
