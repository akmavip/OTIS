# Performance Phase 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reduce refilter and Try latency by reusing verified cached evidence while preserving the existing decision output and source-safety contracts.

**Architecture:** Start with PERF-01. Measure the current `CachedReclassifier` path on a small synthetic session, identify repeated thumbnail/evidence work, then add a narrow cache reuse guard. The guard must fall back to the current verified path whenever source identity, settings dependency or evidence version differs.

**Tech Stack:** Python, pytest, SQLite-backed preview/identity caches, existing `CachedReclassifier` and `reclassification_evidence` contracts.

**Spec:** `docs/OTIS_V9_BACKLOG.md` section “Hiệu năng đợt 2” and `docs/superpowers/plans/2026-12-30-otis-smooth-ui-review-copy/PROGRESS.md`.

## Global Constraints

- Do not change model, threshold, grouping, pairing, manual decision or source verification semantics.
- Reuse only evidence bound to the same source fingerprint, model signature and settings dependency.
- Fail closed to the existing path when cache evidence is missing or stale.
- Use small fixtures for development. Full-album reruns remain out of scope for this phase unless a later plan explicitly adds them.
- Keep GUI, EXE and real-album timing separate from focused logic timing.

## Review Focus

- Same settings and valid evidence should avoid redundant thumbnail work.
- A changed source fingerprint must force the existing verified path.
- A changed quality/model dependency must not reuse a stale decision.
- Try and refilter must produce identical signatures to the current path.
- Cancellation and missing cache evidence must remain fail-closed.

---

### Task 1: Baseline and cache reuse witness

**Files:**
- Create: `tests/performance/test_phase2_refilter_perf.py`
- Modify: `docs/superpowers/plans/2026-12-31-otis-performance-phase2.md`

- [x] Add a small fixture that records warm Fit feature calls and output parity.
- [x] Run it against the current implementation. Warm Fit returns a cache hit without invoking the feature encoder.
- [x] Keep source identity and settings guards unchanged. No new production cache is added by this baseline step.

### Task 2: Narrow PERF-01 optimization

**Files:**
- Modify: `src/otis_culling/workflows/reclassify.py` only where the baseline identifies duplicate work.
- Test: `tests/performance/test_phase2_refilter_perf.py`

- [x] Profile repeated copying in real refilter and Try.
- [x] Optimize copying of measured evidence only.
- [x] Verify the warm Fit result against the full path, plus the existing reclassification, fit and quantity suites.

## 2026-12-31 baseline and first change

- The warm Fit witness reuses the verified pre-fit evidence and calls no feature encoder after the cache is bound. Its result matches a full `keep_budget` run by asset ID and disposition.
- Focused verification passed 14 tests across the new witness, cached reclassification, early Fit and quantity preview paths.
- Withdraw the earlier 12-record timing. The timed loop did not assert a cache hit and a replication returned incomplete_features. The single-worker parity test remains valid.
- A tentative `ThumbnailService` facade-reuse microchange was discarded after a 10,000-call fake-service probe measured 62.433 ms before and 63.777 ms after. It reduced object count but did not show a time gain.
- GUI, EXE and real 576-photo album timing are `NOT_TESTED` in this phase. The next step is to instrument a small refilter/Thử gu session with real cache evidence and compare full, warm and stale-cache paths before making another code change.

## Owner extension · PERF-01
Run the 576 RAW album through ReclassificationWorker with matching identity DB, verification off, disposable thumbnail copies and no publication. Compare a new preview cache against verified warm Try and refilter at identical target settings. Reject incomplete evidence, order or decision differences. Profile repeated work and test a narrow optimization before retaining it. The old isolated snapshot without identity data missed 298 comparisons and cannot be a baseline.

### Copy overhead
On 576 saved records deepcopy took 2.65 and 2.77 s vs 1.69 and 1.67 s in a prototype. Try spent 5.24 s including only 0.36 s in budgeting. Test a shared helper for reclassify, scene snapshots and recent drafts. Require independent mutable data, alias preservation, identical per-ID decisions vs full recomputation and lower isolated copy cost. Keep verification intact.

### PERF-01 results · 576 RAW · 2026-12-31

The following measurements supersede the earlier real-album NOT_TESTED entry and the withdrawn synthetic timing. Used the saved 576 RAW_ONLY session with image verification off, current evidence and source scope validation on, read-only catalog and disposable copies of identity DB and analysis PNGs. Only test drafts enabled the keep budget. Timings include worker construction and run, exclude loading the catalog, staging, GUI and Apply. A fresh preview cache still uses saved RAW measurements.

| Worker scenario | Before (s) | After (s) | Ordered differences |
| --- | ---: | ---: | ---: |
| First Try 25–30%, empty preview cache | 70.975 | 68.050 | 0/576 |
| Warm Try 20–25% | 5.242 | 4.044 | 0/576 |
| Warm refilter following Try 20–25% | 5.051 | 4.855 | 0/576 |
| Refilter with new preview cache 20–25% | 68.053 | 62.802 | 0/576 |

One pair each, indicative only. Some tests overlapped the optimized first Try. Warm Try and refilter also matched recomputation at 20–25% for both versions. Compared ordered IDs, decision snapshots including reasons, grouping and flags, sharpness, face evidence, policy result, companions and disposition. Counts keep/review/reject/reserve were 172/47/95/262 at 25–30% and 144/47/95/290 at 20–25%.

With one thumbnail removed in the sandbox, Try 20–25% took 66.292 s with 575 hits, one decode and 0/576 differences. Repeated warm Try 25–30% after clearing recent drafts each time and alternating only the quantity preview copy method in ABBAAB order. Deepcopy took 5.164, 5.139, 5.089 s and optimized copy took 3.849, 4.093, 3.850 s. Median fell 25.07% with 0/576 differences each run. Retain isolated copies with shared memo for face and quality data. No change to rules, verification or cache eligibility.

Focused suite passed 32 tests. Wider suite passed 99/107. The same eight failures reproduced with the three production modules loaded from HEAD (four preview_roots fixtures, three stale message expectations, one invalid burst_gap_s). GUI, EXE, Apply, COPY and fresh first-pass RAW analysis remain NOT_TESTED. Private measurements are kept outside git in OTIS_QC_20261231/perf2-{a,b,miss}.jsonl.

Next candidate is DINO at 17.600 s within 22.417 s of budgeting in the 62.802 s run. Measure repeated identical inputs first. Require identical model, preprocessing, input and outputs, invalidate stale evidence and repeat parity checks before enabling reuse. No DINO change in this step.

### PERF-01 DINO scheduling experiment
Baseline 17.600 s in DINO on a fresh preview budget. Check repeated crops and unused prefetch on the same 576 RAW worker. Small series can leave workers idle between groups. Trial bounded lookahead across series only if warranted. Require exact vector hashes, ordered decision parity, unchanged serial/cancellation behavior and lower measured time. Use disposable copies as above.

### DINO outcome · retained
All 260 RGB and crop combinations were distinct. No extra cache layer. Of 227 series, 174 were singletons and 40 had just two or three rows. Let parallel workers prefetch the current row and eight ahead across series, skipping singletons. Preserve serial operation, coordinator ordering, cache checks, model, crop and thresholds.

Four separate 576 RAW refilter workers at 20–25%, verification off, saved evidence, fresh preview budget, 576 thumbnail hits each. All instrumented with input and vector hashing. A1 used original code. A2 forced the per-series window. B shared the window.

| Run | DINO wait s | Budget s | Worker s |
| --- | ---: | ---: | ---: |
| A1 | 17.547 | 22.314 | 64.964 |
| B1 | 15.852 | 20.594 | 63.839 |
| B2 | 15.832 | 20.609 | 63.767 |
| A2 | 17.614 | 22.444 | 64.170 |

Mean coordinator wait fell 9.89%, worker time 1.18% (0.764 s). Only two pairs, one machine. All four sorted sets of 260 input/crop/vector hashes matched exactly, and all four ordered decision checks matched the prior baseline on 576/576. In B2 and A2, 241 unique requests reached resolution. The 19 remaining computations can benefit subsequent previews. No pruning. 171 related tests passed including cross-series order, singleton, serial, cached layout and cancellation coverage. GUI, EXE and new RAW analysis NOT_TESTED. Next profile scene and V10 image decoding before sharing any pixels. Private evidence in perf2-d0 through d3 and calls-d0 through d3 outside git.

### PERF-01 scene and V10
Baseline scene ~15.3 s, V10 ~14.7 s. Profile redundant work in 576 RAW fresh-budget refilter with the same saved evidence and verification off. Require identical per-ID ordered decision hashes, unchanged input validation and fallback, bounded memory and lower stage timings on unprofiled runs.

Measured 15.484 s scenes and 15.004 s V10 on sa. Profile found 1825 subject views including duplicate summary/blur reconstruction and repeated mask extrema inside tile loops. Test reusing the same summary view, copying only selected measurements and computing mask bounds once. Check sparse and empty masks, subject changes and exact old/new metrics.

### Scene and V10 results · 576 RAW
Retained both optimizations. Reuse the current subject view only within one summary, deep-copy selected measurements and bulk-copy integer histograms with isolated containers. No face or ROI excluded from analysis. Calculate inclusive mask bounds once using OpenCV, reject degenerate supports and skip tile variance only where the mask already disqualifies the tile. No shared pixel cache or changes to scoring.

| Run | Scene s | V10 s | Worker s |
| --- | ---: | ---: | ---: |
| sa baseline | 15.484 | 15.004 | 63.664 |
| sc optimized | 14.173 | 13.735 | 61.134 |
| sd optimized with legacy region guard | 13.497 | 13.159 | 59.939 |
| se baseline, three original modules loaded from HEAD | 15.404 | 14.778 | 63.103 |

Same 20–25% refilter setup, fresh preview budget each time, verification off, 576 PNG hits. Excluded profiler and intermediate sb. A focused test caught an undefined midpoint in the first draft and restored the one-line mask rejection before sc. The legacy guard in sd skips the bulk-copy shortcut for missing or non-dict regions. Mean scene 15.444 to 13.835 s (-10.42%), V10 14.891 to 13.447 s (-9.69%), worker 63.384 to 60.536 s (-4.49%). Two pairs on one machine only.

All four runs matched 576 ordered decision hashes each. All 576 non-null subject quality views matched sd versus se. 120 exact old/new geometry comparisons on synthetic masks and images passed. Related suite 274 passed. No publication. Fresh RAW analysis, GUI and EXE remain NOT_TESTED. Private evidence perf2-sa/sc/sd/se and subjects-sd/se outside git.

### PERF-01 cache reads and pair comparisons
On sd, 576 sequential analysis thumbnail hits cost 6.356 s and V10 took 13.159 s. Test bounded concurrent cache reads and independent directional background measurements separately. Keep original order, source verification, cancellation, serial fallback and SQLite ownership. Compare 576 RAW fresh-budget refilter times, ordered decisions, subject views and all direct geometry proofs. Retain only measured improvements.

### PERF-01 results · bounded cache reads and parallel feature extraction
Retained both paths. Default analysis cache reads use four threads and batches of eight, yielding in input order. Injected services and fewer than four reads stay serial. Existing canonical/direct priority, PNG verification, verified source fallback and publication stay intact. For cached V10 pairs with two feature misses, extract one ORB feature in a helper thread while the caller extracts the other. SQLite, cache mutation, geometry and selection stay on the caller. No speculative pairs or threshold changes. Worker diagnostic context propagation was added after a failing test and was active in the final missing-thumbnail run.

| 576 RAW refilter, 20–25%, verification off | Thumbnail s | V10 s | Worker s |
| --- | ---: | ---: | ---: |
| ta prior code | 6.238 | 13.427 | 60.614 |
| tb parallel | 2.564 | 12.499 | 55.397 |
| tc parallel | 2.593 | 13.111 | 56.594 |
| td both paths forced serial | 5.859 | 13.415 | 59.555 |
| tm parallel, one PNG absent | 3.113 | 12.049 | 55.640 |

Mean of two complete-cache pairs fell 57.37% for hydration, 4.59% for V10 and 6.81% for the worker (60.085 to 55.996 s). Both improvements tested together. Double-miss extraction took 2.033 s for 130 pairs in tc vs 3.219 s for 128 in td. The automatic feature cache budget varies with free RAM. One machine and album only. The separate tm run reused 575 PNGs and decoded one verified source. All five runs matched all 576 ordered decisions, 576 subject views and 764 ordered direct geometry proof hashes. 285 related tests passed. No publication. GUI, EXE and first-pass RAW filtering remain NOT_TESTED. Private perf2-t*, subjects-t* and proofs-t* evidence outside git.

### PERF-02 / PERF-03 fresh RAW
Owner extension. Time two independent production AnalysisWorker runs on 576 RAW with verification off and the saved policy, current Boost, separate empty local profiles, fresh token and no resume. Inspect decode and phase costs, test focused changes, require exact ordered ID, decision, group membership, measured subject and face evidence parity plus a faster fresh run. No source writes, publication, changes to thresholds or face selection.

At 139 assets the worker recorded 79.03 aggregate seconds for preview decoding and 12.73 for sensor decoding. Six sampled 7008x4672 embedded JPEGs spent 80–202 ms copying or rotating at full size. Blind 2x reduction before orientation changed a 4608x3072 JPEG. Reject unconditional reduction. Test moving only the existing exact Pillow 2x2 reduction ahead of the EXIF transform on even RGB images when both possible rounded output sizes imply that factor. Keep fallback otherwise, check all orientations, odd sizes, scale boundaries and PNG bytes.

### Fresh RAW results · 2026-12-31
Retained the embedded JPEG optimization in analysis.load_rgb. For even RGB images only, prove the Pillow thumbnail reducing_gap=2 step is exactly 2x2 for both possible rounded short edges. Reduce complete integer blocks before EXIF orientation, then apply the same upright Lanczos pass. Other sizes and sensor paths use existing behavior. No model, selection, face detail, source validation or concurrency policy change. PERF-03 scheduling was not changed.

Separate AnalysisWorker runs in empty local profiles with new checkpoint tokens, force_cold, no resume, Boost enabled, verification disabled, RAW_ONLY, saved V10 policy and keep budget disabled. All 576 initial assets reported INFERENCE and OK in each run. Timed worker start through completion, including preflight and an identical 100 ms event-loop drain. Excludes GUI, final user catalog publication and COPY.

| Metric | Before | After |
| --- | ---: | ---: |
| Worker elapsed | 573.135 s | 538.608 s |
| Median initial preview decode | 550.32 ms | 436.85 ms |
| Aggregate initial preview decode | 309.724 s | 253.622 s |
| Aggregate sensor decode | 346.741 s | 348.535 s |
| Aggregate SFace preview decode | 24.347 s | 19.245 s |
| Final verification | 22.739 s | 22.981 s |
| Final grouping and checks | 47.912 s | 42.690 s |
| Sampled peak summed process RSS | 2.40 GiB | 2.50 GiB |

Elapsed saving 34.527 s (6.02%) is one observed pair. Adaptive scheduling recorded four lanes 64 times after vs three times before. Both usually ran three lanes. OS cache and available memory uncontrolled. RSS sampled every two seconds includes shared pages. Do not sum overlapping stage times. Separate alternating serial test on 16 evenly spaced real files matched RGB bytes exactly with median load_rgb 443.60 to 350.90 ms.

All ordered IDs, decision snapshots including group membership and reasons, sharpness, subject quality and policy results matched 576/576. Both kept 434, rejected 95 and sent 47 to review. All 576 analysis PNGs matched byte for byte. Identical sets of 247 sensor decodes on 247 IDs, 329 with no sensor decode, 52 additional SFace JPEG preview reads. No repeated sensor decode found. Raw final face dictionary hashes differ across workers. Full checkpoint payload comparison matched after excluding worker_pid (576), provider_health.parser (2, OK vs NOT_APPLICABLE), parser_status (1, READY vs absent). These reflect per-process lazy initialization in face.py. No measured face observation differences at checkpoint. Final post-group face dictionaries were hashed only, so equality after stripping diagnostics is verified at checkpoint only.

149 related tests passed, including all eight EXIF orientations and boundary sizes. Updated missing fast_roots on test doubles after reproducing the original failure with HEAD analysis.py. No assertion changes. Private rawperf-a/b profiles and receipts outside git. Native GUI, EXE, other camera albums and verification-on performance NOT_TESTED.

### Historical timing correction
Use ANALYSIS_START through ANALYSIS_END consistently. The earlier 6.02% is local to the last pair, not cumulative. All rows below are cold RAW_ONLY V10, Boost max, metadata verification, same 576 asset IDs and same 247 sensor IDs. Available RAM is at first planner sample. Lane counts are the most frequent active pool size sampled.

| Local log prefix | Policy hash prefix | Available GiB | Typical lanes | Before verification s | Verification s | Remaining s | Total s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 6828af8 | 2cc8024e | 5.63 | 7 | 359.79 | 22.86 | 48.28 | 430.93 |
| 3afe3bc | 14b57170 | 4.71 | 5 | 414.31 | 22.80 | 50.75 | 487.86 |
| d41c2bc | 14b57170 | 3.17 | 3 | 471.91 | 22.98 | 43.58 | 538.47 |

Latest planner reported RAM as limiting in 570/570 samples. The gap occurred before verification. Available memory and pool size are plausible contributors. Builds, policy and machine load were not controlled. Neither an overall speedup nor a code regression is established. Recheck with matched memory, policy, execution mode and lane counts.

### Historical regression investigation and stop conditions
Same 576 RAW, saved policy 14b57170, fresh AnalysisWorker with Boost and verification off. Compare 8824112 source to current with process-local OTIS_LANE_CAP=3 and all memory safeguards intact. Inspect real planner limits, time-weighted occupancy, CPU samples, retries and settings. Explore caps 3–8 with planner replay first. Never force workers beyond measured safe admission. Stop escalation when memory limits bind or throughput fails to improve. Reject changed ordered decisions, evidence or thumbnails. If comparing different settings, unsafe memory, material lane mix differences or slower time, investigate before another optimization or promotion. No production change without controlled evidence. Historical target 430.93 s, same-policy reference 487.86 s.

### Lane regression audit · 2026-12-31
The suspected idle-lane bug was not reproduced. In the latest 3-lane fresh RAW run, workers were busy 99.22% of lane time, with zero retries, stale results and CPU trims. Planner records showed RAM as the limiting resource in 570/570 plan events. Actual lane time was 428.56 s at 3 lanes, 27.17 s at 4, 1.94 s at 5 and 2.62 s at 6. The one run spent 3.109 s spawning and popping lanes. Current free RAM at audit was 3.57 GiB, while the earlier 7-lane reference began with 5.63 GiB available. The old source archive replay did not produce a valid completion receipt, so it is discarded as a comparison.

No lane-count or RAM admission change was promoted. For future runs, `lane_guard` now records PASS or INVESTIGATE using occupancy, retries/stale work and lane churn. It does not alter admission or filtering. A run is evidence for optimization only when occupancy is at least 85%, no retry/stale result exists and lane churn is at most 5%. 25 planner and adaptive tests passed. Eight broader legacy tests remain unrelated failures from existing fixture/API drift and are not claimed as passing. The safe conclusion is that the 9-minute result was caused primarily by lower available RAM and fewer admitted lanes on the dev machine, not idle allocated lanes.

### 8-lane versus 6-lane controlled run · 2026-12-31
Preflight passed at 8.34 GiB available RAM, above the 5.63 GiB historical reference. Same current code, RAW_ONLY 576, Boost on, verification off, policy hash 14b57170, fresh checkpoint and no resume. `OTIS_LANE_CAP` was the only difference. Both runs produced 434 keep, 95 reject and 47 review.

| Cap | Elapsed | Peak sampled RSS | Min planner RAM | Actual lane time | Guard |
| ---: | ---: | ---: | --- | --- | --- |
| 8 | 386.524 s | 4.96 GiB | 4.22 GiB | 6 lanes 190.19s, 8 lanes 117.02s | INVESTIGATE, churn 5.31% |
| 6 | 386.652 s | 4.04 GiB | 5.19 GiB | 6 lanes 242.34s | PASS, churn 2.53% |

The 8-lane run was only 0.128 s faster, 0.03%, within run noise. The planner used 8 lanes for 169/513 events and 6 for 331, with 351 throughput-driven shrink suggestions. The 6-lane run used 6 lanes for 429/547 events and had lower spawn/pop cost. Both had zero retries and stale results. Checkpoint payloads matched after removing per-worker PID and lazy parser diagnostics. All 576 decisions, subject-quality data, thumbnails, groups and policy results matched.

Decision. Eight is not proven optimal for the current build. Six is the safer effective cap on this 14-core dev machine because it is tied on time, uses 0.92 GiB less sampled RSS and avoids the lane-churn warning. Do not globally hard-cap other machines from this one album. Leave adaptive admission in place and use the new lane guard to stop treating an 8-lane run with churn as a successful optimization. No filter or lane-cap production behavior was changed in this step.

### 2026-12-31 preflight RAM gate for 5,000 photos

**Baseline.** The current 8-lane RAW_ONLY run used p90 per-worker estimates of 576,165,666 bytes typical and 729,833,472 bytes at a transient spike. The observed checkpoint payload was 91,701 bytes at p90 per photo. The streaming path keeps worker admission bounded, so album size adds catalog/result memory rather than 5,000 simultaneous workers.

**Failure case.** The analysis button can start while available RAM is too low for the fastest 8-lane profile. The adaptive pool then shrinks lanes during the run. The 576-photo audit showed the 8-lane cap tied the 6-lane run in time while using 0.92 GiB more sampled RSS, and the low-memory historical run fell to 3 lanes and 538.47 seconds.

**Acceptance criterion.** Before a new analysis worker is created, the UI must reject a run when available RAM is below the conservative requirement for at least 5,000 photos and show the required/current values. The calculation must be deterministic, use the measured p90 profile plus explicit reserve and safety margin, never change selection semantics, and pass focused tests. Runs at or above the gate must continue to the existing adaptive path.

**Implementation decision.** Use 8 lanes as the fastest target, four concurrent transient spikes, 1 GiB OS/app reserve, 1.5x p90 result-memory allowance and 10% safety margin. The gate uses available RAM, not installed RAM, because that is the resource the planner can actually admit. 

### Shadow triage 576 RAW · 31/12/2026
Owner requested an isolated evaluation, allowing changed selections for better output. Baseline 9d0424a, 396.102 s worker, 247 sensor decodes, 172 keeps, 46 reviews. Expensive measurements precede selection, including on redundant shots.
1. Simulate from a read-only copy of the prior run. Only use early fields (time, source, pHash, sharpness, preview size) for routing. Replaced face observations and final dispositions are evaluation only.
2. Measure cold AnalysisWorker A and experimental B on all 576 RAW in separate private profiles. Use Boost, verification off, 25–30%, current adaptive lanes, RAM gate, identical settings. Instrument real preview triggers, RAW, pose, timings and failures. Test a cheaper detail source for eligible frames if warranted. Repeat with a focused alternative if results warrant it.
3. Compare ordered IDs, decisions, groups, reserve, review, selected coverage and safety. Inspect changed images locally. Stop for unsafe resources, cache contamination or invalid comparisons. Keep as a review candidate only for >=10% lower elapsed, valid completion, no clear quality or coverage loss and defensible changes. Confirm a promising gain with a repeat before recommending. No deployment, source writes, catalog publication, production edits, GUI or 1B revival.

#### Decision on shadow triage · 31/12/2026

**Reject both shortcuts for this release.** The initial simulation used a read-only cache copy after fingerprint validation. Analysis keys and all 576 decision snapshots were checked against A once it finished. Risk labels and wider stress tests used A. Within stream and dimensions, a five-second window with pairwise pHash distance at most 80/256 and two sharpest shots protected leaves just 4/576 outside the deep queue (two reserves, two rejects). One protected shot instead exposes 3 keeps and 6 reviews. Darkness and global blur flags isolate zero. The bottom 5% by global sharpness includes seven keeps. Reject image skipping at simulation, including deferral of pose and hands on this basis.

One sequential pair of isolated, cold AnalysisWorker runs with the same diagnostic hooks, Boost, 25–30% budget and verification off. Fresh OTIS profiles, no OS cache flush. The trial retained the upright 3504-pixel embedded JPEG intermediate for eligible face crops instead of re-decoding the sensor. It checked dimensions, orientation and correlation and kept the original sensor fallback. Both ran face and pose/hand stacks on 576, requested detail on the same 247 IDs and produced identical thumbnails. Both passed RAM admission and lane guard, with zero stale or retried tasks.

| Measurement | Current A | Trial B |
|---|---:|---:|
| Available RAM before start (GiB) | 8.349 | 8.446 |
| Worker harness elapsed (s) | 407.628 | 369.555 |
| Sensor / embedded detail calls | 247 / 0 | 22 / 225 |
| Face detail incl. sensor, summed worker seconds | 596.067 | 216.499 |
| Keep / reserve / review / other reject | 172 / 263 / 46 / 95 | 172 / 263 / 47 / 94 |
| Represented scenes on fixed A membership | 165 | 164 |
| Represented series on fixed A membership (220) | 170 | 167 |
| Represented series on fixed B membership (225) | 170 | 171 |

The single measured saving was 38.074 s (9.34%), below the predeclared 10% floor. Only 163 keeps overlapped. Of 33 four-way status changes, 30 changed the three-way action. All 33 and the nearest retained alternatives for the nine displaced keeps were inspected locally. A ritual and a guest interaction lacked a comparable nearby replacement. Scene assignments matched, but series membership changed for 132 IDs, so the direction of the series count depends on the partition. All 9 previously represented table clusters remained represented. This is insufficient evidence of better output. No repeat or promotion. The existing production flow stays unchanged. No GUI, EXE, 5,000 RAW or independent quality labels were tested. Private per-ID evidence stays outside the repository.

### Exact-output follow-up · 31/12/2026

Baseline 9d0424a with prior documentation only. A1 took 407.628 s on 576 RAW with Boost, verification off, budget 25–30%, including 55.426 s after verification. Initial face stack and preview decode took 539.586 and 342.860 cumulative worker seconds. Full-tile softmax computes unused pixels, large previews incur RGB conversion and allocation, and grouping reopens 52 previews (18.78 s summed) and serially examines 434 thumbnails.

1. Check localized semantic measurements against the full six-channel calculation, including invalid inputs and threshold boundaries. Keep full-frame validity checks.
2. Measure lossless preview decode candidates on small samples. Reject any pixel difference, weakened file validation or absent gain.
3. Inspect redundant grouping work. Test bounded concurrency only for independent operations, with ordered consumption, unchanged cancellation, cache ownership and fallback.
4. Require focused comparisons, relevant tests, then fresh AnalysisWorker on all 576 in isolated profiles matching A1. Confirm any promising combined gain with a second measurement and a current control if needed. Stop on safety, parity failure or no useful repeatable benefit. Compare all ordered IDs, decisions, thumbnails, face observations, subject evidence and group membership. No change to thresholds, models, verification, selection or lane policy. No UI, COPY or publication.

#### Results for unchanged output · 31/12/2026

Retain the four local optimizations. The face parser checks the complete tensor before normalizing only the sampled pixels over all classes. Preserve JPEG decoding, orientation and Lanczos, release the large RGB frame after reduction and avoid a copy for upright single JPEG previews. Reject the slower OpenCV experiment (4.39 vs 4.26 s over 13 samples) and larger decoder blocks. Compute thumbnail looks in ordered batches of eight with four workers and serial fallback. Preserve fast-key SFace restrictions. The hard range trim reuses fixed warning and ranking fields, decrementing counts on each removal.

| Seconds | Current A1 | Optimized E1 | Optimized E2 | Current A2 |
|---|---:|---:|---:|---:|
| AnalysisWorker harness | 407.628 | 397.003 | 394.252 | 394.809 |
| After verification | 55.426 | 53.626 | 52.630 | 55.696 |
| Budget | 13.851 | 11.889 | 11.808 | 13.812 |
| Thumbnail looks | 3.088 | 1.313 | 1.328 | 3.053 |
| Range fit | 0.346 | 0.123 | 0.105 | 0.332 |

A1 reused the pre-triage control. A2 loaded the four original modules from 9d0424a. Both pairs used the same isolated cold-worker harness, Boost and 25–30% budget. Verification off. 576 ordered decisions, group membership, thumbnails, observed faces, sharpness, subject quality, policy and budget matched. Process IDs and optional parser initialization metadata differed. Same 247 sensor IDs, no stale rows or retries. Mean 401.219 to 395.627 s (1.39%). The second pair differed by only 0.557 s and the older 396.102 s run is near the optimized mean. Total savings are within machine variation. Mean grouping improved by 2.433 s. No claim of general speedup.

Focused checks against the original code matched 120 region comparisons and 120 synthetic range cases. An isolated 5,000-row synthetic trim took 17.248 vs 2.889 s with identical markers. This does not measure a real album. 303 tests passed, 7 missing camera fixtures skipped. Fresh reviewer found no blockers. Cancellation can wait for one batch of submitted thumbnail tasks. No EXE, GUI, 5,000 RAW, COPY or publication tested. Private QA measurements stay outside Git.

### GPU parser trial · 576 RAW · 2026-12-31

**Baseline.** A cold CPU `AnalysisWorker` run used the saved 576-asset session,
Boost, `RAW_ONLY`, verification off, 25–30% keep budget and a private profile.
It completed 576/576 in 395.180 s with 172 keep, 263 reserve, 46 review and
95 reject. The internal reject action includes the 263 reserves.

**Trial.** A separate private run changed only `FaceParser` session creation to
DirectML on adapter 0. All other models, decode, pose/hand, grouping, policy and
budget code used the current path. No production source or EXE was changed.

**Acceptance.** Require complete 576/576 execution and exact parity for ordered
IDs, decisions, reasons, grouping, face observations, thumbnails, subject
quality, policy result and budget markers. Reject the trial on any such change.

**Evidence.** GPU completed in 334.962 s, saving 60.218 s (15.24%) in this pair.
Peak sampled RSS was 5.79 GiB versus 4.64 GiB on CPU. All parity fields matched
576/576. Parser health metadata differed on three rows and `parser_status`
on one. No action or selection evidence changed. Focused parser and body-edge checks
passed 20 tests with one model-fixture skip.

**Decision.** Retain the GPU parser path as a candidate only. Do not enable it in
the application yet. The next gate is a controlled queue-limited trial with VRAM
telemetry and CPU fallback. Full details and private artifacts are outside Git in
`OTIS_QC_20261231/gpu-check/BAO_CAO_GPU_576.md`.

### Bounded DirectML follow-up · 2026-12-31

Owner requested full 576 RAW queue, VRAM and CPU recovery trials. Reference CPU
395.180 s, unbounded parser 334.962 s. Discard the first directory-lock trials. Both
recorded V11_ANALYSIS_FALLBACK, the error injection missed the retry handler and
coordinator memory missed child allocations. Use an isolated DirectML process with
eight waiting positions, one session per consumer and same-input CPU recovery.
Exercise 1, 2 and 4 consumers on separate cold profiles and force a mid-run failure
in a separate run. Record process-local DXGI usage, queue occupancy, provider counts
and timing including startup. Require all 576 ordered CPU snapshots, reserves,
thumbnails, measured evidence, source fingerprints and policy markers, complete
parser work, no pool fallback and an observed successful CPU retry after injection.
Keep private evidence outside Git. No production or catalog changes.

**Crash recovery check.** With four consumers the GPU process exited in the AMD driver.
Reject this configuration. Do not trigger another driver crash. If the QC teardown
guard prevents writing the final receipt, compare the original selection trace
and saved checkpoints directly and replay only a private copy of the checkpoints
through the CPU resume path. Require 576 cache hits and zero fresh parser calls
for the replay. Report this separately from a complete cold measurement.

The cache replay preserved all four output lists but changed three decision
and budget digests. Use one CPU-only cache control on a copy of the original
CPU database to separate a resume-path difference from the GPU process exit.
Compare ordered records, require 576 cache hits and no new parser inference.

**Result.** Keep the single-session, eight-waiting-slot design for further QC
only. One cold run completed all 1,471 parser calls in 341.422 s end to end,
saving 53.758 s (13.60%) against CPU. Sampled process-local DXGI usage peaked
at 149.89 MiB. At most four requests were observed waiting, P95 21.05 ms.
Injecting a fault at call 600 yielded 599 DML and 872 CPU completions in
372.347 s. With two sessions, DirectML returned 80004005 at call 129, yielding
128 DML and 1,343 CPU completions in 391.858 s (297.02 MiB). Both retries
matched the failing input hash. All three runs matched all ten checked fields
on 576 ordered records. Neither fallback released GPU allocations early.

Four sessions reached 590.30 MiB before a native amdxc64.dll process crash.
The workers finished with 82 DML and 1,389 CPU completions. The original 576
selection events, budget counters, observations and checkpoint evidence matched,
but the QC shutdown assertion prevented a full receipt. Reject this configuration.
No whole-pool fallback occurred. Before integration, share the disabled state,
release GPU resources after draining, and preserve receipts on service failure.

**Separate cache finding.** Both CPU-only replays had 576 cache hits, zero new
parser calls, and identical records to each other. Compared with cold CPU,
the same three reserves had changed decision and budget digests. Face and
subject digests differed on 28 and 482 records respectively. Output membership
and order stayed unchanged. Strict cold-to-resume parity remains open.
Focused tests 49 passed. Expanded suite 74 passed, one missing-fixture skip and
three failures on existing reclassification message wording. No product source
or EXE changes. GUI, build and 5,000 RAW are NOT_TESTED. Evidence remains private.

### CPU follow-up · RAW and finalization

Owner requested stages 1 and 2 with unchanged filter output. Baseline is the
current CPU worker on 576 ARW, Boost, 25–30%, verification off, 395.180 s.
SFace reopens 52 previews for 19.009 s. The final pass takes 20.74 s including
7.06 s in observation writes. Pending SQLite rows have no access index.

1. Avoid redundant RAW preview decoding at grouping using exact bounded crops
   from the original verified preview. Never send full frames, persist crops,
   relax source checks or replace the sensor detail path. Fall back on any miss.
2. Reduce final SQLite scans without changing batch durability, LRU order or
   cancellation. Measure on synthetic entries before cold validation.
3. Run focused tests, then the real AnalysisWorker on 576 RAW with private fresh
   profiles, comparing to the saved CPU run. Repeat with a contemporary control
   if timing is ambiguous. Require unchanged ordered snapshots, measurements,
   thumbnails, reserve flags, policy, budget, raw observations and sensor IDs.
   Reject any selection drift. No GUI, build, GPU, publication or commits.

#### CPU results · 576 RAW

Retained both changes. A lane may send lossless SFace tiles from the original
preview, capped at 384 KiB uncompressed per photo. The run keeps an estimated
96 MiB at most and stops requesting tiles near the limit. No full frames or
persistent crops. The same source checks bracket inference. Misses follow the
original decode path. A covering index on the temporary observation table
removes repeated payload scans for access order and size. For 384 synthetic
rows the two serial controls took 2.503 and 2.375 s, indexed 0.128 and 0.124 s
with identical ordered keys, payload digests and access values.

| Worker measurement | Prior CPU | Trial 1 | Final revision |
|---|---:|---:|---:|
| Total seconds | 395.180 | 376.833 | 370.196 |
| Before final verification | 320.725 | 323.742 | 317.607 |
| Final verification | 20.741 | 15.286 | 15.208 |
| Observation writes within verification | 7.061 | 1.584 | 1.570 |
| Finalization | 52.574 | 36.617 | 36.259 |
| SFace preview reopens | 52 | 8 | 8 |
| Peak sampled summed RSS GiB | 4.642 | 4.766 | 4.624 |

One prior CPU reference and two independent fresh profiles on one machine.
OS caches, load and adaptive lane mix varied. The final revision includes a
small-frame guard and explicit cleanup. Both runs matched all ten fields on
576 ordered records, 247 sensor IDs, 99 SFace vectors, 345 grouping vectors,
396 stored preview digests and the selection trace. No stale work or retries.
Raw observation byte matches were 576 then 574. The only two differences were
lazy parser health OK versus NOT_APPLICABLE. Checkpoints also differ by PID.

Review caught a small preview whose expanded box covered the entire frame.
Added a rejection test, positive off-center vector and cache comparison,
multi-face limit and cleanup checks. Updated two stale coordinator test doubles.
Expanded tests 296 passed, 2 failed, 4 subtests passed. Replacing the five
changed production modules in memory with 9d0424a reproduced both failures.
The same-size, same-mtime replacement case in test_stream_checkpoint_writes
retains an old digest. test_tail_stat_verify_logic expects a named public
parameter passed through `**kwargs` today. Leave the existing verification
policy unchanged. Full-album verification-on, 5,000 RAW, GUI, packaging and
other machines remain NOT_TESTED. Private receipts outside Git.

### Phase 3 · Adaptive CPU/RAM admission · 31/12/2026

Baseline and failure case. `start_analysis` always reserved the conservative 5,000-photo, 8-lane memory profile even for small albums. A 576-photo run therefore used the same admission shape as a 5,000-photo run. The existing selection and scoring path was left unchanged.

Acceptance. Choose a safe initial lane cap from album size, available RAM and physical CPU count. Keep the legacy 5,000-photo gate for callers that use it. The pool may still shrink after live RSS and throughput feedback. Ordered decisions, observations, thumbnails, sensor IDs and policy output must remain identical on the 576 RAW fixture.

Implementation. Added `adaptive_analysis_admission`, a `RunStrategy.initial_lane_cap`, and pool enforcement of that cap. Resume, retry and CPU-fallback paths keep their existing behavior. New streaming runs retain the proven 5,000-photo floor until a manifest exists, avoiding under-admission before discovery. On the dev machine, 8.24 GiB available RAM and 14 physical cores admitted 8 lanes for 576 photos. Example simulated caps are 2 lanes at 3 GiB, 5 lanes at 5 GiB and a blocked admission at 1 GiB.

Verification. The focused planner/pool/admission suite passed 55 tests. `py_compile` passed for the four changed production modules. A fresh 576 RAW run completed 576/576 with no errors in 368.642 s versus 370.196 s for the phase 1-2 final run. The run used 8 admitted lanes and peak sampled summed RSS was 5,230,317,568 bytes. The saved receipt contains 576 ordered records with those ten fields and the comparator reported zero differences. Raw observation payloads, sensor IDs and source fingerprints were not included in this phase receipt and remain NOT_VERIFIED here. Counts remained 172 keep, 263 reserve, 46 review and 95 reject. Full-suite execution was started but produced many unrelated pre-existing failures in the dirty worktree and was interrupted, so it is not an acceptance result. No commit or push was made.



### Owner steering · performance-first admission · 31/12/2026

New priority. Daily production albums are 3,000–5,000 RAW files on machines around 32 GiB RAM and 12 GiB VRAM. Speed and analysis quality take priority across supported machines. Keep the preflight gate as a hard stop for a machine that cannot sustain the measured high-performance profile. Do not silently convert an unsupported machine into a slower low-lane production mode.

Acceptance for the next adjustment. A machine that passes admission receives the maximum safe lane count for its physical CPU profile, capped at the empirically fastest 8 lanes. A machine that cannot sustain that profile is blocked with a clear RAM message. Selection rules, model inputs and output ordering remain unchanged.

### Performance-first admission result · 31/12/2026

Changed `adaptive_analysis_admission` to require the maximum safe lane profile for the detected physical CPU count, capped at the measured fastest 8 lanes. It no longer admits a machine at a lower lane count when that profile fails the RAM gate. The app keeps the existing hard stop and the streaming 5,000-photo floor before manifest discovery.

A 14-physical-core machine with 8.24 GiB available RAM still passes 8 lanes. A 5 GiB machine for the same RAW profile is now blocked instead of being admitted at 5 lanes. This follows the owner priority for speed and quality on production-class machines around 32 GiB RAM and 12 GiB VRAM. The GPU provider remains a separate candidate because prior DirectML stress runs showed instability and VRAM retention.

Focused planner/pool/admission checks passed 56 tests after this change. The earlier 576 RAW parity run remains representative because its admission was already 8 lanes. A fresh full-album rerun after this policy-only change is NOT_TESTED.

### DirectML dev-runtime repair and single-session queue result · 31/12/2026

The dev environment was missing the DirectML runtime. Before repair, `onnxruntime.get_available_providers()` returned only `AzureExecutionProvider` and `CPUExecutionProvider`, and a DirectML session failed with `PROVIDER_UNAVAILABLE`. Installed `onnxruntime-directml==1.24.4` and restored the pinned build dependencies (`numpy==2.2.6`, `flatbuffers==25.12.19`, `packaging==26.3`, `protobuf==7.36.2`, `sympy==1.14.0`). `pip check` is clean and the environment now reports `DmlExecutionProvider` plus `CPUExecutionProvider`.

A current exact-environment run used one DirectML session with eight waiting positions on the 576 RAW fixture. It completed 576/576 in 334.462 s versus the current CPU receipt at 368.642 s, a 34.180 s (9.28%) saving on this pair. All 1,471 parser inferences ran on DirectML with zero inference errors and zero CPU fallbacks. Peak process RSS was 5.17 GiB. Process-local DXGI usage peaked at 149.9 MiB. Median parser inference was 25.59 ms and P95 was 30.18 ms. Actions remained 172 keep, 358 reject (263 reserve), and 46 review. All ten receipt fields matched the CPU baseline at 576/576.

The two-session run remains rejected. It hit native DirectML `80004005` after 72 successful GPU inferences and latched to CPU for the remainder. It still preserved output parity but finished slower than CPU. Four sessions remain rejected because the AMD driver process crashed. The retained GPU shape for future integration is therefore one DirectML session with a bounded queue and CPU fallback. The product default remains CPU until that queue is integrated into the production worker rather than creating one GPU session per analysis lane.

Added the reproducible `vision-gpu` optional dependency and `requirements-windows-gpu.txt`. The GPU trial receipt and telemetry remain outside Git in `OTIS_QC_20261231/gpu576-q1c.json` and `OTIS_QC_20261231/gpu576-q1c/log-1800.jsonl`. No production selection rule, threshold, model input or output was changed.

### GPU scaling follow-up · 31/12/2026

- q1d used one DirectML session, queue 32 and four intra/inter-op threads. It completed 576/576 with 1,471 GPU inferences, zero fallback and full receipt parity in 332.779 seconds. The observed queue depth peaked at four, so the larger queue did not add GPU work. DXGI usage stayed at 149.9 MiB.
- q2d used two DirectML sessions, one thread per session and spin-wait disabled. The device was suspended with native error `887A0005` at call 53. The run fell back to CPU for 1,420 calls, finished in 392.368 seconds and peaked at 297 MiB DXGI usage. Reject this configuration.
- The parser has a fixed batch-1 input. One bounded session is the current safe maximum. Extra VRAM on the main machine does not justify parallel DirectML sessions until the AMD driver path is stable. Queue scaling and session scaling remain NOT_ACCEPTED.

### Production GPU queue integration and 576 RAW verification · 31/12/2026

Implemented a production opt-in queue. `CullingSettings.use_gpu=True` starts one DirectML parser service from `OrderedAnalysisPool`. Eight bounded requests are allowed, while one DirectML session serializes all parser inference. Startup failure, provider error, output-schema error or transport failure latches the queue and retries through a per-lane CPU parser. Default settings stay CPU.

The real production path ran the 576 RAW fixture with no QC overlay. Receipt `gpu576-q1prod2` completed 576/576 in 328.401 s versus the 368.642 s CPU control, saving 10.92%. Queue telemetry recorded 1,462 DirectML parser calls, zero fallback calls, queue depth four, and `disabled=false`. Actions stayed 172 keep, 263 reserve, 46 review and 95 reject. All ten checked receipt fields matched 576/576.

Focused GPU queue, pool, planner and admission tests passed 59. `py_compile` passed for `core.py`, `gpu_queue.py`, `analysis_pool.py`, `face_parsing.py` and `face.py`. Two-session DirectML remains rejected after native device suspension. Production GPU is therefore opt-in through `use_gpu` and intentionally single-session.

### GPU default decision · 01/01/2027

Baseline. The production queue was validated but both settings dataclasses still
defaulted to CPU, so new runs did not use the validated path unless a caller
explicitly set `use_gpu=True`.

Decision. New settings now default to GPU-first operation. The existing queue
startup gate, one-session DirectML design and per-parser CPU retry remain in
place. An explicit `use_gpu=False` continues to select CPU-only operation, and
saved profiles that already contain `use_gpu=False` are preserved rather than
silently rewritten.

Acceptance. The default value is true in both domain and worker settings,
explicit false remains false, and the focused queue, pool, planner and
admission suite continues to pass. Cross-machine 3,000–5,000 RAW validation on
the target 12 GB VRAM machine remains NOT_TESTED. Production packaging must use
the existing `build.cmd --gpu-runtime` path to include DirectML. A CPU-only
package will remain functionally safe through fallback, but cannot receive the
GPU speedup.

### GPU visibility and legacy settings · 01/01/2027

Baseline d0d97ea. Existing desktop settings still contain use_gpu=false from
before the switch existed. Calibration labels CPU regardless of parser usage.
The prior 576 RAW comparison measured 1,462 GPU calls with unchanged decisions.
A ready queue alone cannot establish actual inference.

Acceptance. Migrate only global legacy preferences once, preserve later CPU
choices and frozen jobs. Show observed face parser activity on single and
queued runs, including idle and failure states. Record per-run counts and
sampled DXGI process memory in JSONL and the Vietnamese report. Keep scoring,
model inputs, cache validation and selection unchanged. Use isolated SQLite,
synthetic parser inputs, failure injection and focused tests. No album rerun.

### 01/01/2027 · GPU preference, progress and per-run diagnostics

Migrate the global SQLite preference once when binding the catalog. A saved
CPU choice made after migration survives restart. Existing jobs and history
retain their inputs. Both single and queued analysis show completed face
parser activity, with per-child counters and sampled DirectML process memory.
A transport error disables the shared queue for subsequent requests so that
a retired lane cannot leave a late reply for its replacement.

149 focused tests passed. The migration changed only use_gpu on an in-memory
copy of the existing preferences. Two isolated source runs on the same three
RAW images matched decision snapshots. The GPU run logged ten successful
DirectML calls, zero fallback and a sampled 149.9 MiB peak. CPU mode logged
ten CPU calls and no GPU calibration. A synthetic transport failure after one
real GPU request produced two CPU results matching the reference across two
clients. These checks cover face crop inference only. Full album, GUI and
target hardware are NOT_TESTED for this change. DEV build evidence belongs
in the generated report. No push.

### 01/01/2027 · Shorten the tail of a fresh RAW run

Baseline 6503002, GUI 354.437 s for 576 RAW with no analysis hits. Initial
queue finished at 296.408 s after worker start, leaving 57.982 s until
DONE_SHOWN. Final verification took 15.814 s, grouping 37.020 s. The selector
spent 5.076 s extracting backgrounds and 5.661 s matching them in sequence.
491 final checkpoint writes rewalked nested evidence. The GUI estimated 3 s
remaining at 04:56. This task addresses elapsed time, not the estimate.

1. Test byte-identical checkpoints without copying nested JSON trees.
2. Test bounded CPU overlap for fresh V10 background measurements. Retain
   canonical admission, legacy dependency priority, source rechecks, LRU,
   cancellation, serial fallback, cache-only replay and model settings.
3. Run focused and related suites. Run the actual Windows desktop from
   launch.py with the verified DirectML overlay on 576 RAW, isolated empty
   profile, same policy and source. Do not overwrite the packaged candidate.
   Compare queue closure to DONE_SHOWN and individual stages. Keep a change
   only with a measured benefit and no regression on the same 576 ordered
   IDs, all ten receipt fields and counts 172/46/95/263. Record packaging
   separately. No commit, push or export.

### GUI tail results

Keep bounded background overlap and shallow checkpoint projection. Four
workers at most, windows of twelve ordered retrieval pairs, fresh parallel
RAW only. Count possible legacy dependencies before launching work. Source
checks, LRU, SQLite, direct witnesses and publication remain serial.
Cancel queued requests, signal geometry workers on exit, and use the
submitted prefix on partial launch failure. Test fixtures set an explicit
cache budget for the parallel case.

Windows desktop, same policy, verification off, Boost on, empty app caches.
The baseline is a packaged DEV run. Both experiments used launch.py with
DirectML. Elapsed times in seconds, with queue completion to DONE_SHOWN
as the tail. Stage times for the selector are inside grouping.

| Run | GUI | Tail | Final verification | Grouping | V10 selector | Keep budget |
|---|---:|---:|---:|---:|---:|---:|
| 6503002 EXE | 354.437 | 57.982 | 15.814 | 37.020 | 18.761 | 11.968 |
| First source run | 341.531 | 50.405 | 14.766 | 31.216 | 13.236 | 11.933 |
| Source after cancellation and partial submission changes | 328.422 | 50.868 | 14.831 | 31.241 | 13.354 | 11.853 |

The final tail was 7.114 s shorter (12.3%). The rest of the difference
includes startup and scoring variance. No packaged speedup claim.
Both runs matched all ten fields for all 576 ordered assets and all
1,174 retrieval events, 805 background proofs, 48 roster comparisons,
1,610 directional content comparisons and 576 selection events.
1,462 GPU parser calls, zero fallback per run. Checkpoint JSON matched
byte for byte for identical inputs across both encoders. Across runs,
worker IDs differed and two parser health diagnostics changed from OK
to NOT_APPLICABLE. No other checkpoint fields changed.

Isolated replay of 96 pairs and 134 records, three trials per mode in
alternating order. Median geometry path 3.9604 to 2.2421 s, serialization
0.4076 to 0.1807 s with equal proofs and bytes. Related tests 170 passed,
one failure also reproduced on 6503002 at test_stream_checkpoint_writes.py
line 48 (same size and restored mtime). No change to verification policy.
All 11 new tests also passed with OTIS_ORB_CACHE_BYTES=0 in the environment.
New package, target machine, verification-on album and 3,000-5,000 RAW
remain NOT_TESTED. The GUI estimate still excludes finalization.

### Subject measurements and final verification · 01/01/2027

Baseline is the uncommitted GUI tail change on 6503002, not the old EXE.
The second run took 328.422 s overall, 50.868 s after the queue,
14.831 s verifying and 9.799 s waiting for subject measurements. Each
diagnostic event reopens the same log. DINO workers also serialize PNG
decode. Measure these costs separately before changing them.

Use small fixtures and private read-only replay. Preserve model bytes,
input pixels, source checks, timing records, checkpoint format and policy.
Require repeated speed evidence, identical vectors on controlled inputs
and a GUI run on 576 RAW from launch.py using DirectML, independent empty
cache and the same policy. Compare ordered receipts, proofs, summaries,
stage and end-to-end times. Verify related tests. Include the prior
uncommitted tail work in one commit and push v9/update as requested.

Review gate before push. The new shared DINO path returned three missing
vectors after a simulated initialization error and propagated a simulated
thread-start error. Require the previous four-worker path on shared
initialization failure and ordered inline completion under thread pressure.
Repeat the isolated 576 RAW GUI measurement on the final code because
moving initialization to the coordinator changes where the cost is paid.

### Final verification and DINO results

Keep one lazy append handle per run with flush per log entry. Copied
contexts can write through the same lock, late events fall back to opening
the file. Copy cached evidence with the existing isolated copy helper. In
fast mode only, reuse the full family metadata captured under read pins on
exact match, then check again before releasing the pins.

For a fresh V9 RAW budget with identity, use one CPU DINO session with eight
intra-op threads across up to eight jobs in the existing lookahead window.
Require automatic DINO worker selection, at least 12 physical and 24 logical
cores, 4 GiB available and the prior four-worker configuration. Keep PNG
decode locking. Fall back to four worker-local sessions if the shared
session cannot start. Drain accepted work and finish inline if a thread
cannot start. The coordinator now opens the session at first eligible
prefetch, so compare whole budget time as well as subject wait time.

On 60 real crops, alternating three runs per mode after the fallback fix,
the four-worker baseline took 3.4603, 3.1591 and 3.1531 s. The shared
session took 1.7512, 1.8424 and 1.8309 s. All 60 vector hashes matched
in all six trials. An isolated replay of 96 cached rows reduced median
verification time from 1.2775 to 0.8158 s with equal evidence. The log
replay retained the same bytes for 4,526 events.

Both injected failure tests failed before the fix and passed afterwards.
10 focused cases passed. Related suite on the final code had 300 passes
and one failure at test_stream_checkpoint_writes.py line 48, reproduced
on 6503002. With verify_images enabled, changing bytes after discovery
while preserving size and mtime can leave a stale SHA-256 in a checkpoint.
This change keeps the existing final stat policy. The measured RAW runs
use verify_images disabled. The verified-apply tests now use the actual
PhotoAsset type so the source guards run on a complete fixture.

Same GUI procedure and settings as above, with independent empty profiles.
Times in seconds. Budget includes shared model initialization.

| Source GUI | Total | Tail | Verify | Grouping | Budget | Subject wait |
|---|---:|---:|---:|---:|---:|---:|
| After first optimization pass | 328.422 | 50.868 | 14.831 | 31.241 | 11.853 | 9.799 |
| Before DINO fallback fix | 323.937 | 40.681 | 10.317 | 25.755 | 7.925 | 5.955 |
| Final code | 314.969 | 40.107 | 9.943 | 25.669 | 8.002 | 5.716 |

The final tail was 10.761 s shorter than the first pass (21.2%) and
17.875 s shorter than the original EXE run (30.8%). Total elapsed also
includes variable startup and scoring. Both new runs matched all ten
fields across 576 ordered rows against CPU and GPU baselines. Results
were 172 keep, 46 review, 95 reject and 263 reserve. Each run matched the
previous source GUI on all 1,174 retrievals, 805 background proofs, 48
roster and 1,610 content comparisons, 576 selection events and both
selection summaries, excluding times and trace IDs. The final ORB cache
limit adapted to 400,350,617 rather than 402,653,184 bytes. All other
preview counters matched, including 396 stored and zero evictions.
Checkpoints only differed by worker PID across runs. Both encoders gave
identical bytes on every saved row. The GPU parser completed 1,462 calls
without CPU fallback in each run. No threshold or model changes.

New EXE, main workstation, verification-on album and 3,000–5,000 photos
remain NOT_TESTED.

### Clean install regression · 01/01/2027

The owner reports Runtime error (at 11:314), Type Mismatch, after choosing
clean installation and clicking Next on the bc0152e installer. The earlier
portable extraction skipped this interactive branch. Reproduce with Inno
Setup, isolate the failing expression and test the correction before packaging.
Exercise the installer wizard through the confirmation on the actual package
without installing into the owner profile. Use a disposable installer and
synthetic data for the backup, cancellation and update paths. Verify the new
Setup payload against all 71 original hashes including the two-page guide.
No application, model or selection changes.

The Inno runtime probe failed with Type Mismatch for the original timestamp
assignment. Passing one character for each separator fixed it. Five targeted
checks passed including the timestamp, archive resources and queue receipt.
On the rebuilt fix1 wizard, declining returned to the options page and
accepting showed the dated backup path on Ready. Cancelled before writing
to the real profile. A separate installer with the same backup logic and
a disposable root moved both sample files intact for clean install,
left both in place on update and handled a missing data directory.
All 71 extracted files matched the previous SHA-256 list. Full interactive
installation on the target machine is NOT_TESTED.
