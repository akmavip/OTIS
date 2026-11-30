"""V9_AB_PATCH: display-only reasons and safe per-session checkpoint paths."""
from pathlib import Path
import re

_LABELS = {
    "EYE_UNCERTAIN":"mắt chưa chắc chắn", "FACE_REGION_UNCERTAIN":"vùng mặt chưa chắc chắn",
    "POSSIBLE_OUTSIDER":"người ngoài nhóm chưa xác nhận", "EDGE_INTRUDER":"người ở mép chưa xác nhận",
    "SIMILAR_REVIEW":"ảnh tương tự chưa đủ bằng chứng", "AWAY_FROM_CAMERA":"không nhìn máy",
    "BLUR":"độ nét", "EYES_CLOSED":"nhắm mắt", "MOTION_BLUR":"nhòe chuyển động",
    "HEAD_DOWN_EYE":"cúi đầu", "FACE_NOT_VISIBLE":"mặt bị che",
}

def keep_explanation(policy):
    reasons=[]
    for rule in policy.get("rules", ()):
        if not rule.get("enabled",True) or rule.get("action")!="keep":
            continue
        label=_LABELS.get(rule.get("code"))
        if label and (not rule.get("sufficient",True) or not rule.get("applies",True)):
            reasons.append(label + (" (không áp dụng cho bối cảnh)" if not rule.get("applies",True) else ""))
    return "Chưa đủ bằng chứng loại ảnh: " + "; ".join(dict.fromkeys(reasons)) if reasons else "Chưa đủ bằng chứng xác nhận lỗi; không đồng nghĩa ảnh hoàn hảo."

def fresh_cache_path(root, token=None):
    if token is None:
        return Path(root)/"analysis-checkpoints.db"
    if not isinstance(token,str) or re.fullmatch(r"[0-9a-f]{32}",token) is None:
        raise ValueError("INVALID_FRESH_CACHE_TOKEN")
    return Path(root)/("analysis-fresh-"+token+".db")

def delivery_status(records):
    summary=next((r.quality_evidence.get("delivery_summary_v9") for r in records
                  if r.quality_evidence.get("delivery_summary_v9")),None)
    if not summary:
        return ""
    contexts=summary.get("selected_contexts")
    if contexts is None:
        return "Phase 2: đã chạy (phiên cũ)"
    return f"Phase 2: {contexts} cụm xét chọn, giảm {summary.get('automatic_drops',0)} ảnh"
