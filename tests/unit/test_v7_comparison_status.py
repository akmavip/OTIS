from dataclasses import replace

from otis_culling.culling.decision_policy import evaluate
from otis_culling.culling.scenes import KEY, resolve_set
from otis_culling.desktop import issue_presentation
from v3_records import face, photo, settings


def test_peer_status_follows_effective_decision_and_provenance(tmp_path):
    status = getattr(issue_presentation, "comparison_status_text", None)
    assert callable(status), "The comparison caption needs the effective status and its source"

    row = photo(tmp_path)
    config = settings("automatic")
    evaluate(row, config)
    assert status(row) == "ĐẠT · Máy chọn"

    row.decision.set_manual(False)
    assert status(row) == "BỎ · Bạn đã bỏ"
    row.decision.set_manual(True)
    assert status(row) == "ĐẠT · Bạn đã giữ"

    row.quality_evidence["raw_evidence_v5"] = {"state": "FAILED"}
    evaluate(row, config)
    assert status(row) == "CHƯA ĐO ĐƯỢC"
    del row.quality_evidence["raw_evidence_v5"]
    row.quality_evidence["source_requires_reanalysis"] = True
    assert status(row) == "VẤN ĐỀ NGUỒN"
    del row.quality_evidence["source_requires_reanalysis"]
    row.asset = replace(row.asset, pair_conflict=True)
    assert status(row) == "VẤN ĐỀ NGUỒN"
    row.asset = replace(row.asset, pair_conflict=False)
    row.status = "PENDING"
    assert status(row) == "CHỜ PHÂN TÍCH"
    row.status = "UNREADABLE"
    assert status(row) == "CHƯA ĐO ĐƯỢC"
    row.status = "OK"
    row.decision = replace(row.decision, override=None)
    evaluate(row, config)
    row.quality_evidence["merge_protected"] = True
    assert status(row) == "DUYỆT · Chưa chốt"

    # Historical clean spares can have an override hidden by the group result.
    legacy = photo(tmp_path, "legacy.jpg")
    legacy.decision.set_manual(True)
    legacy.quality_evidence[KEY] = {"single_clean_pick": True, "representative_id": "other"}
    assert status(legacy) == "BỎ · Máy loại"

    less = settings("less_review")
    group = [photo(tmp_path, f"peer-{index}.jpg", issues={"EYES_CLOSED"}) for index in range(2)]
    for rank, peer in enumerate(group, 1):
        peer.decision.machine_rank = rank
        peer.face_evidence["face_observations"] = [face(
            eye_status="CLOSED", scene_person_id="shared", match_confidence="HIGH",
            left_ear=.06, right_ear=.06, left_blink_score=.9, right_blink_score=.9,
            eye_blink_left=.9, eye_blink_right=.9)]
        peer.quality_evidence["subject_context"] = {"face_ids": ["face-0"]}
        peer.quality_evidence[KEY] = {
            "state": "MOMENT", "set_id": "M-unit", "display_name": peer.asset.path.name,
            "original_auto_keep": True, "representative_eligible": False,
        }
        evaluate(peer, less)
    resolve_set(group)
    assert [status(peer) for peer in group] == ["ĐẠT · Máy chọn · Có cảnh báo", "BỎ · Máy loại"]
    group[0].decision.set_manual(True)
    assert status(group[0]) == "ĐẠT · Bạn đã giữ"

