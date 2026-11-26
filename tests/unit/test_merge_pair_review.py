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
    assert policy_disposition(base.status, base.decision, base.quality_evidence) == ("review", "MERGE_SOURCE")
    assert merge_partners([base, donor, other], base) == [donor]
    base.decision.set_manual(True)
    assert disposition(base) == "keep" and "MERGE_SOURCE" in tags(base)
