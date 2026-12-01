# 02 — Decision record and linked evidence R2.1
Contract [06](../../../engineering-contract/06-DECISION-REGISTRY.md), [02](../../../engineering-contract/02-LEAN-QA-LOGS.md). T IDs local to R2.1, not new permanent D entries.

## Evidence H3 and H5 — confirmed read-only 01/12/2026
Both source [private-album], 844 logical JPG_PLUS_RAW, factory OTIS less_review, fresh force_cold=true, resume_cached=false, cpu_fallback=false, learn_preferences=false, scene_intent natural. 844/844 asset ID, primary/companion fingerprints, face_count/eye/sharpness/pHash/color/capture_clock and legacy scene/set/state/rep, base action/winning identical. No new owner run by AI.
| | H3 V9 V1 | H5 R2 |
|---|---|---|
| run_id | [private-id] | [private-id] |
| log trace | [private-id] | [private-id] |
| start/end VN | 30/11 23:14:46–23:46:31 | 01/12 06:45:45–07:17:22; committed 07:17:25 |
| build | old trace no exact hash | 03c47f69815e00f664c2f28c8795e302a74b7579 / SHA256 5731e38ed97a4b12882297de4179122d0318cfee599dc5dce2b6a416fe90d90b |
| cache fresh token | [private-id] | [private-id] |
| KEEP/REVIEW/REJECT | 441/0/403 (442 auto, sample_115 manual reject) | 451/0/393 |
| before/after selector auto | 451 -> 442 (9 drops, 8 contexts) | 451 -> 451 (0 drops, 0 contexts) |
| effective intent | NATURAL 844 | NATURAL 844 |
| caps | V1 5/3/1 | V2 1/2/1/1, enabled, gap30/span180 |
| wall / finalize / pre-finalize | 1905.348 / 258.672 / 1645.402 s | 1897.257 / 314.737 / 1581.203 s |
| inference avg first/mid/last | 1409.91/1943.44/2141.66 ms | 1356.71/1881.26/2048.30 ms |
| FACE_DETAIL first/mid/last | 132.82/409.54/666.62 ms | 126.87/394.78/636.38 ms |
| SFace calls/new vectors/source fallback | 788 / 739 / 11 | 2102 / 1501 / 221 |
| ORB logged calls / elapsed | 57 / 1.139 s (includes memo) | 278 / 9.744 s |
| DINO inference | 524 | 524 |
Logs at %LOCALAPPDATA%/OTIS_CULLING/diagnostics/v9-<trace>.jsonl and .face.jsonl, catalog sessions-v3.db; all AI access read-only. Fresh DB each 844 raw observations/checkpoints and 523 group_vectors; identity cache 739 vs 1501. H5 summary elapsed_ms 168513.23; episodes110, singleton18, contexts822, unverified821, pair_attempts732, ORB_BUDGET236, ROSTER_UNRESOLVED211, BACKGROUND_CONTENT_UNKNOWN83, BACKGROUND_TRANSFORM_UNKNOWN80, ROLE_OR_ROSTER_HOLD57, BACKGROUND_FEATURES_MISSING39, STATIC_SEMANTIC_HOLD25; source_checks558, identity_requested_faces1965/available1501. No evidence memory leak; nested stage durations not additive.

## Exact regression witnesses (V1 rejected -> R2 KEEP, peers still KEEP)
| Asset | prior reason | direct old peer |
|---|---|---|
| sample_097 | SMALL_POSE_VARIANT | sample_098 |
| sample_077 | SMALL_POSE_VARIANT | sample_099 |
| sample_100 | DELIVERY_BUDGET | sample_099 |
| sample_101 | SMALL_POSE_VARIANT | sample_102 |
| sample_014 | SMALL_POSE_VARIANT | sample_103 |
| sample_078 | SMALL_POSE_VARIANT | sample_104 |
| sample_105 | DELIVERY_BUDGET | sample_106 |
| sample_107 | DELIVERY_BUDGET | sample_108 |
| sample_109 | SMALL_POSE_VARIANT | sample_110 |
sample_115 excluded from algorithm regression (H3 manual reject only). These are observed old decisions, not confirmed aesthetic ground truth; no hardcoded rescue. K4 (21 assets sample_076..sample_116, 7 KEEP in both: sample_053,sample_114 fallback,sample_117,sample_015,sample_118,sample_119,sample_120). 144.244s span, max all-photo gap24.007s; old scenes 7. Need owner verify actual content and keep 1–2 only if safe.
Actual payload sample: sample_098/1331 both SIDE, role PRIMARY/HIGH BODY_HEAD_LINK, same scene_person_id; sample_053/1245 head_direction UNKNOWN, role PRIMARY/HIGH, one missing elbow in sample_053. Thus simply enabling NATURAL not sufficient; proof remains gated.

## T21–T28 — technical decisions
| ID | Status / decision / alternative |
|---|---|
| T21 | IN_SCOPE_APPROVED direction P0: strict NATURAL path using existing minor pose bounds and measured independent whole-frame agreement; no global threshold relax. Reject option blindly adding NATURAL to GROUP/PORTRAIT; REPORTAGE still HOLD. Exact code conservative trial, owner validates real result. |
| T22 | IN_SCOPE P1: direct observed membership PARTIAL with route OBSERVED, no cap if physical proof unresolved; no chain; no dropping solely same scene/time/face count. Alternative fully merge unknown -> rejected. |
| T23 | IN_SCOPE P2: reuse live proof only for same row/fid, direct nonrigid/blink witness from other pair, all actual witness IDs in final signed closure. No cross-row identity propagation, no classifier assumptions. New role/confidence/head-direction criteria are HOLD. |
| T24 | IN_SCOPE P3: keep geometric overlap separate from content proof; common ROI supports membership, exact same-coordinate uncovered pixels can corroborate coverage only for same shape + whole-frame agreement. Real crop/unique content HOLD. No new threshold. |
| T25 | IN_SCOPE P4: O(N) adjacent+skip-one preprobe, prioritize visual/KEEP, at most half existing 6 ORB before context, remaining for selection; cheap count/intent/valid IDs gate, geometry first. Technical scheduling choice proposed by AI; not an increased budget or a quality relaxation. |
| T26 | IN_SCOPE P5: retain full SHA verification, reorder to avoid useless I/O and reuse row cache/miss; instrument separately source hash/decode/full fallback only V2; no changes to raw cache or model preprocess/provider. Additional fingerprint skipping, parser/FaceDetail optimization HOLD pending logs. |
| T27 | PENDING_OWNER: if strict proof still blocks, design region coverage/directional replacement (wide/close), alternative background spatial distribution, stationary/side face live evidence and missing body/occluded face proof. Need labeled owner examples, hard negatives and separate threshold/ROI/model approval; do not activate. |
| T28 | IN_SCOPE P6 regression witness + Export guard, no V1 global budget. PENDING_OWNER: any legacy compatibility floor that removes despite unknown R2 physical/content proof, output quota, quality promotion, persistent proof cache and new model. Require owner ground truth/new decision, not auto fallback. |

Compatibility: same V2 schema/selector_version=2; R2.1 is algorithm bugfix on future fresh/explicit refilter, existing history not rewritten; additive diagnostic selector_revision="R2.1"; source commit distinguishes. Old saved proofs retain interpretation. V1 and other modes unaffected. AI choices T21–26 are implementation details within seven approved directions; owner can review/reject before publishing. Do not treat these as permission to widen actual product semantics. PENDING_OWNER gates cannot be silently promoted.
