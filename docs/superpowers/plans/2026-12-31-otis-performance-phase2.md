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
