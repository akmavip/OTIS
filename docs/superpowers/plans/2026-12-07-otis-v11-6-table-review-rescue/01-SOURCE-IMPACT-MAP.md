# 01 — Source Impact Map (v11.6 per-photo table rescue)

Verified live on branch `v9/update` @ `e4b55a1`, 2026-12-07.

## EDIT

| File | Change | Symbols |
| --- | --- | --- |
| `src/otis_culling/culling/table_coverage.py` | EDIT: rescue loop cluster-gate -> per-photo; add `_edge_stable` stability guest check; add `apply_group_edge_review` pass + `GROUP_EDGE_REVIEW` reason + `GROUP_EDGE` marker; remove now-unused candidate ranking (`_compensated` only if unused after edit — check at G2, delete only if provably unused) | `apply_table_coverage`, `_guest_confirmed`, `_edge_stable`, `apply_group_edge_review`, `GROUP_EDGE_REVIEW`, `GROUP_EDGE`, `is_table_photo`, `_clusters`, `_mark` |
| `src/otis_culling/core.py` | EDIT: wrapper `policy_disposition` + helper apply the group-edge marker (reject -> review) in addition to the table-coverage marker; signature unchanged | `policy_disposition` (signature unchanged), `_table_coverage_disposition` (extended or renamed only if the helper name is updated consistently) |
| `tests/test_table_coverage_logic.py` | EDIT: add focused non-Qt tests for per-photo rescue, stability guest, group edge demotion, and preserved invariants | — |

## READ_ONLY (verified, not edited)

| File | Why it matters |
| --- | --- |
| `culling/decision_policy.py` | Writes `quality["policy_result"]` then calls `policy_disposition`. Rules/thresholds unchanged (PD-04). |
| `culling/groups.py` | Existing v3-branch hook already calls `apply_table_coverage`; the group pass runs inside it. No edit needed. |
| `culling/table_toast.py` | Reuse `enabled_for_profile` gate; owner-confirmed toast flow untouched. |
| `culling/delivery_context.py`, `culling/compact_shoot.py`, `culling/scenes.py` | Album stages that run before the new pass inside `apply_groups`. |
| `engine.py` | `finalize_groups` constructs `DuplicateService(identity_run=...)`; no edit needed. |
| `workflows/reclassify.py` | Reaches the same `apply_groups` with a cached-only `IdentityRun`; no edit needed. |
| `storage/session_catalog.py` | Persist path recomputes `policy_disposition` from quality evidence, so markers are honoured in stored snapshots and on reopen. |
| `models/face_identity.py`, `models/delivery_roster.py` | `IdentityRun.collect` and `match_faces` reused as-is for the optional vector guest path. |
| `sources/capture_timeline.py` | `chronological_runs` reused for clustering (stability siblings). |

## Callers of `policy_disposition` (wrapper must stay transparent without a marker)

`core.disposition`, `core.review_outcome`, `decision_policy.evaluate`, `compact_shoot`, `delivery_context`, `scenes`, `desktop/detail_decision`, `desktop/issue_presentation`, `desktop/review_filters`, `desktop/table_toast_dialog`, `storage/session_catalog`.

## Protected invariants

- No marker -> wrapper returns base result byte-identical (regression fence).
- `decision.override is not None` -> marker never applies (D012 manual protection).
- Actions `keep`/`review`/`technical` are never downgraded by this feature; the only transitions are reject->review (`rescued` table photos and group-edge reviews) and reject->keep (`guest_edge`, sole-reason EDGE_INTRUDER with confirmed guest).
- Markers are stripped and recomputed on every `apply_groups` pass (idempotent; no stale rescue survives a reclassify).
- Feature gate identical to table-toast: profile `otis`/`less_review`/`delivery_selector_version` 4 + workflow v3; all other profiles see zero behaviour change.
- Measurement layer untouched: no detector/model/threshold changes; checkpoints remain valid (D009).
- Group pass applies only to photos WITHOUT a table marker, with >= 3 faces; table photos never receive a group marker.

## Regression risks (from 07 matrix — Quality/grouping row)

- Per-photo rescue widens REVIEW on table photos (measured: +7 on the 576 set) -> bounded by the rescuable-set guard and MOTION_BLUR block; acceptance diff (PD-06) must show exactly the 10 expected flips.
- Stability guest false positive (a real intruder standing still across photos) -> mitigated by requiring >= 2 siblings at the same corner with tight box tolerances; guest -> KEEP only when EDGE_INTRUDER is the sole sufficient rule.
- Wrapper regression on unrelated dispositions -> mitigated by no-marker transparency + existing core/table_toast tests at G3.
