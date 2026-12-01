"""R3 bounded contexts. A pending member never becomes an anchor or replacement."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256

from .shoot_background_v3 import SAME, DIFFERENT
from .shoot_evidence_v2 import _check


def _id(row):
    return row.asset.asset_id


def _context_id(prefix, parent, rows):
    return prefix+"-"+sha256("\0".join((parent,*map(_id,rows))).encode()).hexdigest()[:24]


@dataclass(frozen=True)
class BackgroundContext:
    context_id: str
    member_ids: tuple
    confirmed_ids: tuple
    pending_ids: tuple
    anchor_ids: tuple
    boundary_reasons: tuple


@dataclass(frozen=True)
class SubjectGroup:
    group_id: str
    background_id: str
    confirmed_ids: tuple
    pending_ids: tuple
    anchor_ids: tuple
    cap_key: str


def build_background_contexts(episode,evidence,options=None,cancel=None):
    """Partition the unchanged episode using fixed, directly linked anchors."""
    episode=list(episode)
    parent=_context_id("episode","r3",episode)
    cursor=0
    while cursor<len(episode):
        _check(cancel)
        root=episode[cursor]
        confirmed=[root]
        pending=[]
        anchors=[root]
        members=[root]
        reasons=[]
        cursor+=1

        def probe(candidate):
            proofs=[evidence.background_pair(a,candidate) for a in anchors]
            if any(p.state==DIFFERENT for p in proofs):
                return DIFFERENT,proofs
            if any(p.state==SAME for p in proofs):
                return SAME,proofs
            return "UNKNOWN",proofs

        while cursor<len(episode):
            _check(cancel)
            row=episode[cursor]
            state,proofs=probe(row)
            if state==DIFFERENT:
                reasons.append("DIRECT_DIFFERENT")
                break
            if state==SAME:
                confirmed.append(row)
                members.append(row)
                if len(anchors)<3 and proofs[0].state==SAME:
                    anchors.append(row)
                cursor+=1
                continue
            # Only a later direct anchor confirmation can bridge unknown rows.
            found=None
            for j in range(cursor+1,min(cursor+3,len(episode))):
                _check(cancel)
                result, later=probe(episode[j])
                if result==DIFFERENT:
                    break
                if result==SAME:
                    found=(j,later)
                    break
            if found is None:
                reasons.append("UNRESOLVED_BOUNDARY")
                break
            j,later=found
            pending.extend(episode[cursor:j])
            members.extend(episode[cursor:j+1])
            confirmed.append(episode[j])
            if len(anchors)<3 and later[0].state==SAME:
                anchors.append(episode[j])
            reasons.append("LOOKAHEAD_PENDING")
            cursor=j+1
        yield BackgroundContext(_context_id("background",parent,members),
                                tuple(map(_id,members)),tuple(map(_id,confirmed)),
                                tuple(map(_id,pending)),tuple(map(_id,anchors)),tuple(reasons))


_COMPLETE={"COMPLETE_OBSERVED","COMPLETE_VERIFIED"}


def build_subject_groups(background,rows,evidence,cancel=None):
    """Separate rosters inside a background; direct comparison only."""
    by_id={_id(r):r for r in rows}
    groups=[]
    for aid in background.member_ids:
        _check(cancel)
        row=by_id[aid]
        if aid in background.pending_ids:
            groups.append(dict(confirmed=[],pending=[row],anchors=[],cap=""))
            continue
        view=evidence.subject_view(row)
        if not view.complete:
            # Partial membership is deliberately non-authoritative.
            groups.append(dict(confirmed=[],pending=[row],anchors=[],cap=""))
            continue
        chosen=None
        # Active group first, at most three older group probes.
        for group in reversed([g for g in groups if g["anchors"]][-4:]):
            results=[evidence.subject_pair(anchor,row) for anchor in group["anchors"]]
            if any(p.state=="DIFFERENT" for p in results):
                continue
            if any(p.state in _COMPLETE for p in results):
                chosen=group
                group["confirmed"].append(row)
                if len(group["anchors"])<3 and results[0].state in _COMPLETE:
                    group["anchors"].append(row)
                break
        if chosen is None:
            count=len(view.intended_ids)
            cap="solo_cap" if count==1 else "duo_cap" if count==2 else "group_cap"
            groups.append(dict(confirmed=[row],pending=[],anchors=[row],cap=cap))
    for group in groups:
        members=group["confirmed"]+group["pending"]
        yield SubjectGroup(_context_id("subject",background.context_id,members),
                           background.context_id,tuple(map(_id,group["confirmed"])),
                           tuple(map(_id,group["pending"])),tuple(map(_id,group["anchors"])),group["cap"])
