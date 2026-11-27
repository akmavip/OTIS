from otis_culling.core import disposition, policy_disposition
from otis_culling.culling.decision_policy import evaluate
from otis_culling.culling.merge_review import merge_partners
from otis_culling.desktop.review_filters import tags
from v3_records import photo, settings


def test_merge_sources_go_to_review_as_a_pair(tmp_path):
    base, donor, other = (photo(tmp_path, n) for n in ("base.jpg", "donor.jpg", "x.jpg"))
    for r in (base, donor, other):
        r.quality_evidence["burst_v3"] = {"scene_id": "S-1", "state": "PROTECTED"}
        evaluate(r, settings())
    base.quality_evidence["merge_protected"] = donor.quality_evidence["merge_protected"] = True
    other.quality_evidence["merge_protected"] = True
    base.quality_evidence["merge_plan_v3"] = {
        "base": base.asset.asset_id,
        "assignments": [{"donor": donor.asset.asset_id, "target_face": "L", "donor_face": "R"}],
    }
    assert policy_disposition(base.status, base.decision, base.quality_evidence) == ("review", "MERGE_SOURCE")
    assert merge_partners([base, donor, other], base) == [donor]
    assert merge_partners([other, donor, base], donor) == [base]
    assert merge_partners([base, donor, other], other) == []
    base.decision.set_manual(True)
    assert disposition(base) == "keep" and "MERGE_SOURCE" in tags(base)


def test_unassigned_legacy_protection_never_changes_neighbor_decisions(tmp_path):
    left, right = (photo(tmp_path, name) for name in ("left.jpg", "right.jpg"))
    for row in (left, right):
        row.quality_evidence.update(merge_protected=True, burst_v3={"scene_id": "S"})
    assert merge_partners([left, right], left) == []
