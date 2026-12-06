# 01 — Source Impact Map (v11.5 table coverage rescue)

Verified live on branch `v9/update` @ `6ea72e8`, 2026-12-06.

## EDIT / CREATE

| File | Change | Symbols |
| --- | --- | --- |
| `src/otis_culling/culling/table_coverage.py` | CREATE: detector, clustering, rescue assessment, marker writer | `is_table_photo`, `apply_table_coverage`, `TABLE_COVERAGE`, `TABLE_COVERAGE_REVIEW`, `TABLE_COVERAGE_GUEST_EDGE` |
| `src/otis_culling/core.py` | Rename existing `policy_disposition` body to `_policy_disposition_base`; add wrapper `policy_disposition` + `_table_coverage_disposition` helper | `policy_disposition` (signature unchanged) |
| `src/otis_culling/culling/groups.py` | One call at the end of the v3 branch of `DuplicateService.apply_groups`, after delivery contexts | `apply_groups` (append-only) |
| `tests/test_table_coverage_logic.py` | CREATE: non-Qt synthetic-record tests for detector/cluster/rescue/wrapper invariants | — |

## READ_ONLY (verified, not edited)

| File | Why it matters |
| --- | --- |
| `culling/decision_policy.py` | Writes `quality["policy_result"]` then calls `policy_disposition` (line 353-359). Rules/thresholds unchanged (PD-01). |
| `culling/table_toast.py` | Reuse `enabled_for_profile`, `_lined_up`, `_RESCUABLE` semantics; owner-confirmed toast flow untouched. |
| `culling/delivery_context.py`, `culling/compact_shoot.py`, `culling/scenes.py` | Album stages that run before the new pass inside `apply_groups`. |
| `engine.py` | `finalize_groups` constructs `DuplicateService(identity_run=...)`; no edit needed. |
| `workflows/reclassify.py` | Reaches the same `apply_groups` with a cached-only `IdentityRun`; no edit needed. |
| `storage/session_catalog.py` | Persist path recomputes `policy_disposition` from quality evidence (lines 497-498), so markers are honoured in stored snapshots and on reopen. |
| `models/face_identity.py`, `models/delivery_roster.py` | `IdentityRun.collect` and `match_faces` reused as-is for person matching. |
| `sources/capture_timeline.py` | `chronological_runs` reused for clustering. |
| `desktop/*` | No UI change; `disposition()`/`record_outcome()` read through `policy_disposition`, so rescued photos surface as review automatically. |

## Callers of `policy_disposition` (wrapper must stay transparent without a marker)

`core.disposition`, `core.review_outcome`, `decision_policy.evaluate`, `compact_shoot`, `delivery_context`, `scenes`, `desktop/detail_decision`, `desktop/issue_presentation`, `desktop/review_filters`, `desktop/table_toast_dialog`, `storage/session_catalog`.

## Protected invariants

- No marker -> wrapper returns base result byte-identical (regression fence).
- `decision.override is not None` -> marker never applies (D012 manual protection).
- Actions `keep`/`review`/`technical` are never downgraded by this feature; the only transitions are reject->review (`rescued`) and reject->keep (`guest_edge`, sole-reason EDGE_INTRUDER with vector-confirmed guest).
- Marker is stripped and recomputed on every `apply_groups` pass (idempotent; no stale rescue survives a reclassify).
- Feature gate identical to table-toast: profile `otis`/`less_review`/`delivery_selector_version` 4 + workflow v3; all other profiles see zero behaviour change.
- Measurement layer untouched: no detector/model/threshold changes; checkpoints remain valid (D009).

## Regression risks (from 07 matrix — Quality/grouping row)

- False table detection on standing groups -> mitigated by `_lined_up` exclusion + G1 calibration hard negatives.
- False person match -> exemption/rescue misfire -> mitigated by PD-07 abstention and REVIEW (not KEEP) rescue target.
- Wrapper regression on unrelated dispositions -> mitigated by no-marker transparency + existing core/table_toast tests at G3.
