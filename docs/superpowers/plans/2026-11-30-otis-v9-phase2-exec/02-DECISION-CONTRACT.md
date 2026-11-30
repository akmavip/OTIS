# 02 — Decision contract (authoritative functional behavior)

## A. Profile and inputs

Factory otis / less_review is the target. New runs use resolved editable defaults:
- delivery_context_version=1; enabled=true (new default). OFF invokes available existing path, not a parity guarantee.
- solo_cap=5; duo_cap=3; group_scene_cap=1. Positive integral caps; suggested 1..10, solo strictly greater than duo (thus solo min 2 when duo=1). Actual count may be 0/1 independent of cap.
- context_gap_s=30, context_max_span_s=180. Suggested ranges 5..90 and 30..600, span>=gap. Distinct from burst_gap_s (existing default 2). Not a guarantee that photos near in time match.
- target_min_percent=25, target_max_percent=30. Integer 1..100, min<=max. Target soft. Resolve against distinct logical assets scanned, RAW+JPG paired once; record denominator and final count. Technical/unreadable remain reported, not eligible. Do not silently drop input records.
- Existing eye/blur/posed-closed/fallback parameters preserved. Existing Gu settings UI may store only new fields directly on factory Less Review; use single persisted configuration/snapshot, no duplicate source of truth. Keep existing Gu name and selected mode.
- Internal matching constants may be centralized for later adjustment; do not expose dozens of model thresholds in GUI. The K4 SFace cosine 0.64, DINO mean .84/min tile .65, ORB inliers>=11/fraction>=.24 are initial research reference values, not calibrated product thresholds. A high SFace score alone is insufficient; use one-to-one matching, ambiguity margin, selected roles, time/context and independent evidence. Existing scene/duplicate thresholds unchanged. No target-driven threshold fitting or new actual-image experiments.

## B. Order of execution

1. Discover logical assets, validate source family, capture chronology; reuse existing raw observations and valid embeddings, compute missing identity evidence locally. Keep all available trustworthy observations, not just KEEP frames, for episode boundaries.
2. Infer/refresh subject roles and roster evidence before definitive quality selection, leveraging scene-local evidence first and bounded timeline neighborhood when appropriate; preserve legacy source/set grouping. If two-pass orchestration needed, re-evaluate affected derived decisions with roles, not raw model rerun.
3. Legacy confirmed duplicate/same-moment sets: one automatic eligible representative (manual exceptions retained). Keep all distinct sets and reason provenance, P1/P2 available. Phase 2 does not run legacy compact cap.
4. Build bounded chronological contexts across legacy scenes; then partition deliverable representatives by small pose/framing variation. Compute context from all observations to avoid jumping across intervening new guests/actions. If exact duplicate belongs to a prior set, do not reintroduce it as second rep. Avoid global clustering; separate time streams/unknown gaps.
5. Rank within verified pose group, then within context; cap by actual roster type. Preserve technical/source/merge protections and explicit override. Apply optional budget only to extra photos within contexts. Sync final decisions and reason metadata.
6. Persist current snapshot and final statuses; expose via existing UI/transfer. No write to original source. All transformations on derived data reversible.

## C. Roster and boundary matrix

| Observations | Expected relation |
|---|---|
| Same verified 1/2 real subjects; modest pose/wrist/smile changes | Same context and same pose group when independent evidence supports minor variation |
| Same person(s), large pose change or wide/full to close portrait | Same context if continuous; different pose candidates only if meaningful |
| Same roster, rotated/landscape/portrait framing | Not automatically new context; consider composition for diversity |
| A+B, then A+B+C with genuinely new participant | Separate contexts, protect both |
| A+B, A alone (missing B), A+C | Do not bridge A+B to A+C; check missing-vs-new independently |
| 5 people -> 4 visible -> 5, overlapping bodies or face occlusion | Same context only with stable before/after anchors and corroborating evidence, group cap remains group |
| Passerby or distant background guests | Reuse existing verified roles; exclude from actual roster only when evidence supports; real new guest must split |
| Same bride/groom plus different guest, same backdrop | Split despite DINO similarity |
| Same guest at reception and farewell, long time gap | New context |
| Same people, exchange rings vs toast vs gift/cake | Separate meaningful events; pose/action evidence and strong changes; uncertain action => do not auto merge |
| Changed clothing/scene with no continuity | New context; no identity enrollment |
| No person, repeated same object/scene | Context by temporal+image content evidence; one cap, no automatic face-based classification |
| Different objects nearby in time (rings vs flowers vs hall) | Split |
| Printed face/portrait/painting/statue in background | Exclude from live roster/eye-blur evaluation only with independent positive evidence; unknown stays conservative |
| Print/statue is primary photographic subject | Object quality, no human blink assessment |
| People at near table clear, distant faces defocused | Do not penalize confirmed background, do not demote actual blurry participant merely because blurry |
| Unclear roster or action | Abstain from grouping/rejection, retain distinct eligible content; no new mass review for matching ambiguity |

No actual source-image evaluation is authorized for these cases: use small fabricated records for implementation invariants; descriptive real cases in previous docs are references, not test jobs.

## D. Quality / ranking / closed-eye exception

- Start from current definitive policy_disposition and raw evidence, not raw face_count or auto_keep alone. Keep protected statuses and priorities. Technical/stale/source conflict/merge protections are not converted to automatic KEEP or discarded to target.
- Confirmed quality faults stay rejected under configured rules. If a credible, subject-specific quality suspicion remains and a clean peer exists, rank clean peer first and exclude suspect as a selection candidate. If quality suspicion itself is sufficient under enabled policy, retain existing fault reason. Mere missing evidence, model disagreement, or uncertain identity is not proof of a defect. Avoid mass new REVIEW due to grouping uncertainty; leave independently eligible photos when identity is unknown. Do not override technical/protected review statuses.
- Preserve intentionally closed-eye poses, looking at rings, looking down/up, kissing, natural reportage. Preserve V7 select_best_available / fallback_keep_allowed constraints exactly, including hard defects, source and manual conditions. A valid guarded fallback can be the context representative; don't strip it by checking EYES_CLOSED indiscriminately, do not broaden fallback to blur/other defects. Do not turn a chosen good fallback into a replacement chain without compatible policy evidence.
- Use rank_group and existing preferences; score comparable metrics only, complete visible participants, clear face/eyes according to intent, sharpness, exposure, obstruction/edge, expression, framing. Additional reps should add a significant pose/gaze/framing/composition difference. Existing pose/wrist/head/expression signals are supporting evidence; separate pose thresholds or categories must be explicit and deterministic (e.g. stable standing vs sitting, full vs medium vs close, substantially different body action); small changes in one feature alone don't grant another representative. Missing measurement is UNKNOWN, not equal or changed by default. Group/cảnh rank best representatives only up to cap. No duplicate fill even if total under target.
- If no usable representative under existing policy, no artificial keep. Manual KEEP/REJECT retains priority and may exceed cap; don't choose more automated spares to fill already exceeded quota.

## E. Metadata and budget invariants

Use separate versioned delivery metadata rather than rewriting scene/set IDs. Store per-photo context/pose id, roster type/confidence, cap, snapshot/recipe, ordered candidate IDs or bounded evidence references, reason and final valid replacement ID/name. Persist as ordinary JSON-compatible evidence. No vectors/crops in export/detail/diagnostic logs. Avoid unbounded pair matrices.

Internal reasons SMALL_POSE_VARIANT, CONTEXT_CAP, DELIVERY_BUDGET (names may follow existing conventions), map to existing compact tag/labels; technical defects and legacy duplicate remain distinct. All auto drops due to selection must point to a kept representative in verified same context, directly not chained. If it is no longer eligible, choose valid replacement, retarget with correct reason, or abstain. Don't force replacement across unrelated context.

Budget only trims optional reps after per-pose and per-context caps. Protect at least one valid representative per independent context/action with candidates; manual overrides and protected source may exceed budget. If min/upper not feasible, report achieved rate and reason. No reranking across unrelated subjects on manual edit; manual edits may exceed target. Do not promise 25–30% or GUI behavior until owner real test.

## F. Required consistency invariants

- Final statuses from core.disposition agree with gallery, counts, detail, review filters, transfer plan and persisted history.
- No active old+new cap at the same time. P1/P2 and exact duplicate remain callable. Mark bypass V9_PHASE2, no old code deletion.
- Same evidence/settings/order => same decision; ties use stable asset IDs. Cancellation honored; no unbounded image buffers or all-album N² candidate searches.
- Refilter cache-only: no fresh model inference, missing evidence abstains; preserve fingerprints and raw cache schema. Fresh analysis may compute missing identity evidence. Do not corrupt cache or source on cancellation.
- History uses its saved snapshot; not retroactively recomputed. Manual/undo/redo and subject/merge changes update entire affected dependency closure, not arbitrary partial-scene cap. No deletion of physical files.
