# 03 — Evidence ledger — R1 historical + R2 real run and visual witnesses
Read-only evidence from owner runs and prior investigations in conversation; no AI replay/model inference, no image/vector export or mutation. Source roots under %USERPROFILE%/Desktop/mcp-workspace/Image. H1/H2 facts from OTIS_V9_CDE_Master_Plan_20261130(1).md, H3/H4 directly queried in earlier turns; current baseline rechecked during authoring. Distinguish saved final vs event-time. Times VN unless capture times explicitly EXIF +08. Exact run IDs for re-read, not time-only joins.

## H1/H2/H3 same 844 logical assets (-002/1)
| | H1 pre-A/B | H2 A/B snapshot at R1 | H3 latest fresh 30/11 23:46:31 |
|---|---|---|---|
| run_id | [private-id] | [private-id] | [private-id] |
| Đạt/Duyệt/Bỏ | 451/0/393 | 446/0/398 | 441/0/403 |
| KEEP ratio | 53.44% | 52.84% | 52.25% |
| Phase2 automatic drops | 0 | 4 | 9 (6 SMALL_POSE_VARIANT + 3 DELIVERY_BUDGET) |
| clock | 0 | 844 | 844 MODEL_FOLDER |
| roster UNKNOWN | 429 | 429 | 429 |
| fresh token | absent | absent | 844/844 same isolated namespace |
| timing | absent | absent | worker and .face JSONL |

H1/H2/H3 match 844/844 saved asset IDs and recorded primary fingerprints/family companions; no current-byte rehash claim. H2 live catalog was later 449/0/395; R1 historical 446 retained as event/snapshot-at-reading, no conflation with current state. H3 event baseline 451 → 442 auto KEEP, NO_SAFE_EXTRA; then manual reject sample_115 → 441, summary MANUAL_OR_CONTEXT_EDIT. All 9 auto drops have current kept peer. H3 current settings factory otis/less_review, workflow3, selector V1, Phase2 ON, caps5/3/1 gap30 span180 target25–30, legacy burst_gap2, natural, primary scope, quality rank, blur/eye67, duplicate50, allow posed eyes, no learn preferences. No R2 source exists. H3 source candidate attribution strong via owner and latest build receipt but no cryptographic run/build linkage in JSONL. Keep evidence limitations.

Fresh proof: log ANALYSIS_START force_cold=True, resume_cached=False, fresh=True; 844 ASSET_DONE INFERENCE; 844 RAW_OBSERVATION_STORE success; 844 UNKNOWN-origin final verification passes (not extra inference). Fresh DB 84,660,224 bytes, tables 844 checkpoints, 844 raw observations, 523 group_vectors, 739 face identity vectors. SFace hit reuse within run, not proof of old-cache use. DINO GROUP_VECTOR_LOOKUP 523 hit=False under force cold. No raw lookup hit observed.

## H3 grouping and role bottlenecks
765 singleton contexts + 28 multi; 8 selectable/published contexts all SOLO, 32 published rows, 9 drops all SOLO. 20 multi contexts not selectable. No DUO/GROUP/SCENE auto drops. Kept 198 REPRESENTATIVE_MOMENT, 148 NO_CONFIRMED_DEFECT, 68 NO_ISSUE, 11 LESS_REVIEW_BEST_AVAILABLE, 6 FACE_REGION_UNCERTAIN, other 10. 287 SAME_MOMENT rejects, 81 EYES_CLOSED, 17 BLUR, 5 MOTION_BLUR, 2 DARK, 1 EDGE_INTRUDER, 9 delivery, 1 MANUAL. Do not interpret NO_CONFIRMED_DEFECT as proven good or all redundant.
| Blocked relation calls | H2 | H3 |
|---|---:|---:|
| INVALID_OR_UNKNOWN_ROSTER | 507 | 504 |
| POSE_UNKNOWN | 266 | 266 |
| TIME_BOUNDARY | 105 | 105 |
| VISUAL_UNVERIFIED | 55 | 36 |
| IDENTITY_VECTOR_MISSING | 50 | 50 |
| MISSING_SUBJECT | 49 | 49 |
| ROSTER_COUNT_DIFF | 32 | 31 |
| IDENTITY_NOT_MATCHED | 24 | 24 |
| POSE_ACTION_BOUNDARY | 8 | 9 |
| NO_SELECTABLE_CONTEXT | 23 | 20 |
Counters are repeated relation calls, last row contexts, not unique photos/pairs.

H3 raw state 418 VALID,397 UNKNOWN,29 N/A; eyes419 VALID,396 UNKNOWN,29 N/A; 2793 faces (2409 VALID,384 UNKNOWN), SOURCE_CROP1302, preview/unspecified1146, DETECTION_ONLY345. 844 CPU review-only, 237 missing eye landmark diagnostic, 152 no-auto-reject review-only diagnostic. 1056 body observations, 886 linked face_index non-null (H1 historical audit 873, method/version differ); 515 images body<face_count. Missing wrist542, missing upper516, union607; only 8 missing bodies have any missing-joint out-of-frame evidence, ZERO fully explained missing points by edge_landmarks. R1 strict partial-pose proof would offer little on this data. 93 roster missing (56 KEEP); 356 unresolved face rows,37 unresolved bodies,425 unlinked faces; 429 UNKNOWN, 237 of 441 KEEP. 185 KEEP have selected roster faces less than detected. KEEP face counts: 120 one,72 two,229 >=3,20 no face; counts not actual guests. 92 KEEP reason legacy “Số chủ thể ở hai tấm khác nhau”,18 changed wrist/hand position,7 unlinked body,6 eye open/closed difference,5 body/hand difference. 844 effective_scene_intent=NATURAL, not verified editorial intent.

Static: 34 no-face (20 KEEP), 29 roster SCENE (15 KEEP), static_role UNKNOWN 844/844; face significance SUBJECT1845/UNKNOWN861/BACKGROUND76/POSSIBLE_OUTSIDER11/PICTURED0. Only two rows with verified_static_duplicate basis: sample_121 reject BLUR, sample_122 keep CONFIRMED_DUPLICATE; one static_relative_blur. Source static_pair._static_regions requires face_count=0 and NO_FACE, so printed/statue faces can block branch. No whole-album labelled static count or accuracy established.

## H3 time-first evidence
441 KEEP, 287 scene_id values, 211 set_id values (null included). 324 adjacent KEEP pairs gap<=30s, 215 either roster UNKNOWN, 128 different detected face count, 152 same legacy scene, 172 different; 36 orientation flips, only 4 same scene. Adjacent pairs <=1/2/5/10/30s = 32/66/122/195/324.
| Gap with span180 (KEEP-only exploratory) | candidate windows | rows in multi |
|---|---:|---:|
| 2s | 375 | 123 |
| 5s | 319 | 207 |
| 10s | 246 | 303 |
| 30s | 118 | 408 |
NOT a selector simulation: window can contain new group/ritual/object. 246/844=29.15% if incorrectly forced one/window; do NOT implement that. Use ALL valid source rows to establish actual timeline continuity, not just KEEP.

## K4 — real -002 screenshot episode (H3)
sample_076..sample_116, 21 assets, 7 scene IDs, 7 KEEP/14 reject, duration144.244s; maximum gap among all adjacent rows24.007s. Seven KEEP timestamps relative sample_053: 0,1.552,23.689,49.349,83.083,102.786,123.857 seconds. Gap between KEEP sample_015/sample_118=33.734 but rejected frames bridge time. This is a plausible one candidate episode with default gap30/span180, not certified algorithm context. Screenshot shows bride, same red floral setup/table, different poses; owner wants 1 or 2.
| KEEP | final reason | eye / face focus / smile |
|---|---|---|
| sample_053 | REPRESENTATIVE_MOMENT | UNKNOWN / 1.146 / .010 |
| sample_114 | LESS_REVIEW_BEST_AVAILABLE | CLOSED / 1.140 / .011 |
| sample_117 | REPRESENTATIVE_MOMENT | OPEN / 1.103 / .327 |
| sample_015 | REPRESENTATIVE_MOMENT | OPEN / 1.155 / .277 |
| sample_118 | REPRESENTATIVE_MOMENT | OPEN / .891 / .481 |
| sample_119 | NO_ISSUE, VARIANT eye state | OPEN / .914 / .281 |
| sample_120 | REPRESENTATIVE_MOMENT | OPEN / 1.457 / .021 |
Neighbor pHash 28/122/98/110/98/116; frame means 6.79/28.91/25.84/35.09/30.52/32.22. Some DINO pairs below spatial min .80 mean .90, some unavailable. Body missing joints. sample_015 illustrative manual candidate, sample_117+sample_015 if cap2; not ground-truth final or filename-specific production rule. Fallback sample_114 can be replaced only if all legacy dependencies/content covered. K4 is owner witness name, NOT earlier K4 automated test campaign.

## H4 — -001/1 (different set, 845 assets; NOT H3)
Run [private-id], created 30/11 01:09 VN, 407 KEEP/61 REVIEW/377 reject, factory Automatic, no delivery options; learn_preferences=True; burst2. All specified K1/K2/K3 and 9 extra example filenames are present ONLY in this set among H1–H4. Direct read-only thumbnails visually inspected (15 photos), no inference. Do not claim latest V9 Phase2 results for these cases.
| Case | actual snapshot/evidence | interpretation / owner witness |
|---|---|---|
| K1 sample_019/sample_022 | both KEEP, same S-[private-id], distinct M-[private-id] / M-[private-id]; gap4.621s, h112,color1.721,frame25.126; 2 faces/1 body both | same bride/altar and pictured face, different framing; cross-set cap, not wrong scene ID. sample_019 suggested, exact failed pair not saved; no claim single cause. |
| K2 sample_024/sample_029 | both KEEP, distinct S-[private-id] / S-[private-id]; gap2.169,h124,color30.772,frame36.767; 3 vs2 faces/1 body both; DINO four .8252/.7401/.8262/.9005 min.7401 mean.823 | same live interaction, zoom/crop and framed portrait. DINO fails current spatial gate. Old Automatic did not enable V9 zoom path. R2 same shoot context only if independent proof; changing legacy scene IDs not necessary. |
| K3 sample_025/sample_030 | same S-[private-id]; KEEP both; 7 faces both,2 vs4 bodies; gap1.352,h38,color.635,frame7.125; DINO min.9857 mean.9873; sample_030 VARIANT count diff witness points to sample_130, EDGE_INTRUDER issue | visual six live people and one framed picture; strong same group evidence; body detection discrepancy not proof of new guest. sample_025 illustrative preferred. Do not override genuine edge defect. |
| K5 sample_123/sample_131/sample_132 | 3 KEEP, 2 scenes, same red outfit/altar visually; timestamps span29.998s | owner wants one, not two |
| K6 sample_124/sample_133/sample_134 | 3 KEEP, 3 scenes; same setup, fan/framing differences; span82.716s | one if same content, confirm no action boundary |
| K7 sample_125/sample_135/sample_136 | 3 KEEP, 3 scenes; bridal dress/stage backdrop, span78.579s | one if verified; do not treat wide/crop as mandatory different |
Earlier source/case witnesses: sample_126/54/55/58 all H3 KEEP within ~2s, face counts8/7/9/7, chosen roster3/1/2/5, body selected0/1/2/3, all UNKNOWN. sample_127 six detected clear faces, one body, no neighbor ±30s: preserve independent content. sample_128 posed closed eyes allowed. sample_129/31/32 currently KEEP; sample_137 SAME_MOMENT reject; changed hands may be meaningful or redundant (owner labels). Historical V5–V9 regression witnesses sample_010/17/07 edge, sample_071 missing body, sample_003/592/593/596/597 representative fallback; not necessarily same set, do not rerun by AI.

## H1 historic supporting evidence (R1)
Before A/B EXIF all present (Sony ILCE-7M5, no serial/sequence), clock None → singleton; A/B MODEL_FOLDER restored. H1 first-block read-only adjacent <=30s audit: ALL738/KEEP336; roster412/198, pose156/69, missing33/18, visual32/12, count16/11, identity mismatch11/9, cached vectors33/9, action3/3, minor36/6, major6/1. Historical method no ORB and only first blocker, not comparable to H3 repeated calls. H1 DINO523/844, SFace cache coverage816/1858 selected keys (~43.9%), 358/779 rows fully cached keys; different historical audit 357 full/818 collected. Prior H1 quality summary recomputation 501 UNKNOWN→VALID from linked measured face, no new inference. H1 raw/facial evidence coverage identical totals to H3; not proof of accuracy. H1 timing rough observation ~31m12s, not comparable to fresh H3. Refer R1 attachment for original detailed 10 random NO_CONFIRMED_DEFECT cases and historical audit methods.

## Performance H3 (actual owner run, not benchmark)
Logs %LOCALAPPDATA%/OTIS_CULLING/diagnostics/v9-[private-id].jsonl and matching .face.jsonl. Start23:14:46, last inference23:41:24, FINALIZE_START23:42:11, FINALIZE_END23:46:30, ANALYSIS_END23:46:31 success. Worker1905.35s =31m45s,2.26s/logical asset; finalize258.67s, final verification ~47s. DB saved at23:46:31. No direct trace_id-run/build linkage; strong matching summary/count/timestamps/fresh.
| Stage | calls | sum seconds | thirds avg ms where available |
|---|---:|---:|---|
| ASSET_DONE INFERENCE | 844 |1546.24|1409.9 /1943.4 /2141.7|
| ASSET_DONE UNKNOWN |844|46.15|30.1 /55.2 /78.6|
| FACE_STACK|844|438.70|381.2 /606.6 /571.4|
| FACE_DETAIL|844|340.39|132.8 /409.5 /666.6|
| POSE_HAND_STACK|844|211.43|240.7 /271.8 /239.1|
| SELFIE_FACE|3033|439.54|calls523/1138/1372, median143.94ms|
| FACE_LANDMARKER|6762|103.68| |
| BLINKCNN|7395|33.21| |
| YUNET_LOCATOR (.face)|2429|53.51| |
| HAND_LANDMARKER|2595|83.33|633 images high_resolution_attempted|
| POSE_LANDMARKER|844|38.68|42/50/45.5|
| DINO_INFERENCE|524|79.10|523 persisted vectors; one other call not attributed|
| SFACE_VECTOR|788|9.47|562 lookup,1056 candidates,286 hits;388 collect,739 new vectors,11 source fallback attempts|
| DELIVERY_ORB|57|1.14|timing calls include memo hits; actual compute count unknown|

Nested stage totals overlap; do not sum as wall. Late inference mean +52%, FACE_DETAIL ~5x; more face/parser calls later supports workload composition, not proof memory leak/model slowdown. Face detail crops <=6, full source decode and entire analyzer again; hand fallback decode repeated possible. Final verify grows 30→79ms; source SQLite autocommit WAL FULL and _trim_observations COUNT/SUM per write plausible PERF-01, timing attribution missing. Fingerprint/decode/cache and finalize substage costs unmeasured; no automatic speed promise. D01/05/06 still needed, but D02/04/07 and PERF-01 higher investigation priority. See 05.

## Evidence protocol
Read actual DB in URI mode=ro, PRAGMA query_only=ON, exact run_id; session_catalog/run_photo_snapshots.payload_json, fresh checkpoint names via saved token internally only; no raw vector exports. Record source/build/settings/trace/cache/model, exact event vs later edit, counts and protected content. Owner labels real photos, AI only read logs/selected visual evidence. No inference/replay/benchmark/threshold sweep by AI. Distinguish historical observations and proposed behavior.
