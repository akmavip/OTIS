# 02 — Lean verification and owner's real-run logs

Goal: **reduce costly synthetic QA** without confusing code correctness with evidence about the product. Owner tests 100% of GUI personally, runs real filters/performance on their machine, and asks AI to inspect logs and saved results. AI does not run owner images, UI automation, benchmark or full 844/845 album unless owner later explicitly authorizes one specific run.

## Four independent acceptance lanes

| Lane | Who | Allowed evidence | Never claim |
| --- | --- | --- | --- |
| STATIC / TARGETED_LOGIC | AI | Changed-file AST, `git diff --check`, tiny deterministic non-Qt unit/contract cases | That GUI or full album has passed |
| GUI_OWNER | Owner | Manual interaction, screenshots/issues, outcome of actual EXE | PASS before owner's report |
| REAL_RUN_EFFECTIVENESS | Owner runs; AI inspects | Real run ID, source/settings identity, result counts/reasons/selected representatives, comparison cases | Accuracy/smile/person recognition proven only by code/ratios |
| PERFORMANCE_EVIDENCE | Owner runs; AI inspects | Timings by stage, per-item trend, cache hit/inference count, RAM/CPU/provider, progress and run duration | Benchmark performance from synthetic-only tests |

A plan chooses exact non-Qt selectors and timeout only for changed logic. No full suite/Qt tests/screenshot/native GUI E2E, no repeating V5/V6 campaigns by default. Test failures: narrow the actual changed path, not broaden the suite to get a green dashboard. No per-assertion TDD ceremony for purely visual/UI layout work.

## Diagnostics in new code

Apply D025 in [09](09-PYTHON.md). Distinguish failure to persist from failure to notify after commit. An optional diagnostic must not rewrite the result. Test only the relevant fault path with synthetic inputs.

## Private evidence and public summaries

Exact identifiers, input fingerprints, timing traces, source paths and screenshots mentioned below stay in a private record outside the repository. Never place a raw receipt in Git, a commit message or a shared summary. Use locally assigned neutral case labels and record only approved non-identifying outcomes. The readable report may contain file names. Even an automatically redacted report requires review. See [08](08-PRIVACY-GIT.md).

## Owner-run workflow — evidence first

For a bug, apply 07-REVIEW-GATES: capture actual failure, trace source, document one scoped hypothesis and hard negative, patch and verify within the shared retry budget. Missing logs are not a reason to invent a result or run the owner album yourself.

1. AI hands owner an EXE development candidate only if build requested and model layout is compliant; describe the specific UI actions/settings that matter. Owner opens app, verifies its own GUI and performs one chosen real analysis.
2. Before the owner runs, record the intended run protocol: app EXE hash/build commit, source folder/asset manifest (count and stable fingerprints without sharing private images), Gu/mode/effective parameters, requested `fresh` vs cached analysis, model SHA/provider and timing capture location. These are observations to be verified, not values to invent.
3. Prefer the app's existing **fresh analysis action** when owner needs a genuinely new analysis. V9 code uses a unique `analysis-fresh-<token>.db` checkpoint file for fresh runs; **this isolates that checkpoint, not necessarily every raw/model/identity cache**. Confirm that the chosen execution actually bypasses old decisions/raw cache if promised; if not, mark FRESH_ISOLATION_NOT_VERIFIED. Do not clear, rename or delete old cache, saved sessions, Gu or output to simulate a clean run.
4. Owner starts analysis and lets the worker finish/save (or report the exact failure). Distinguish selecting a folder, pressing Analyze, worker start, worker completion, persisted run and GUI reopening. A click or empty trace does NOT prove processing started.
5. AI reads only the exact newest run's available logs/DB snapshots; prefers explicit run_id/generation/source fingerprint over timestamp/file names. Never attach previous run data to a new run because it happened around the same clock time.
6. AI explains observed Keep/Review/Reject and their reasons, group/representative/override counts, missing evidence, stage latencies and cache reuse. For individual disputed photos, compare decision chain and real measurements; separate confirmed bug from uncertain output. Propose the smallest scoped patch, then let owner rerun and compare.

## Existing observability found in V9 source (do not assume more)

- `src/otis_culling/diagnostics/timing.py` supports opt-in JSONL timing via `OTIS_CULLING_TIMING_LOG` or per-run `run_log(path)`. Presence of a module does not mean every stage/event was emitted or that timing was enabled.
- `diagnostics/run_trace.py::collect_run_trace` reads bounded, redacted saved-run evidence and linked transfer journals read-only; by default it captures only a limited number of rows. `scope=live_unlinked, run_id=None, analysis=[]` means no linked saved run and no live records in that trace at that instant; it is **NOT** proof that a new worker completed or even started.
- `diagnostics/reports.py` redacts paths/secrets and writes JSON/CSV exports; a report or UI status without run linkage is insufficient evidence for numeric effectiveness.
- `diagnostics/delivery_patch.py::fresh_cache_path` implements a fresh checkpoint namespace; check all other caches and model calls separately before claiming 100% new inference.

## Minimum log contract for future instrumentation

For every actual app run, collect where available, or mark missing: run_id and generation; start/end UTC and elapsed monotonic; source count/fingerprint; app build commit/hash; effective Gu and policy version/snapshot; fresh-token and cache hit/miss categories; model/provider/load failure; per-stage wall-time (scan/decode/inference/grouping/policy/save), processed/failed counts, queue/concurrency and phase transitions; saved snapshot ID; final Keep/Review/Reject counts + decision reasons/replacements/overrides; error codes, cancellation/close/commit status.

For slowdown late in a large album, report throughput as bounded time windows (e.g. first/middle/last), per-stage time and queue/cache/memory growth. Elapsed clock versus sum of parallel worker time must be distinguished. Logs alone cannot conclusively attribute a slowdown to RAM, GC, model reload, quadratic grouping, disk or UI repaint without the corresponding measurements; say which witness is missing.

If required fields are absent, first inspect existing sources read-only; then propose a **minimal, privacy-safe diagnostic-only code change** under a new scoped plan, not a broad debugging framework. Don't log raw photos, crops, face vectors, private paths or tokens. Preserve old owner sessions. Avoid logging every image at high volume unless selected/aggregated/bounded.

## Evidence validity and report format

Record EXACT run linkage privately outside Git; logs/source and saved catalog must agree. For one discrepancy, include: Expected; observed value; run ID / asset reference; effective settings; reason/evidence; confidence (CONFIRMED / NOT_VERIFIED); minimal patch or next observation. If a run has no saved ID, state LIVE_UNLINKED and which phase can be independently proven.

End reports with separate statuses:
- CODE_COMPLETE / CODE_BLOCKED
- TARGETED_LOGIC_PASS / FAIL / NOT_TESTED
- BUILD_PASS / BUILD_BLOCKED / NOT_REQUESTED
- GUI_PENDING_OWNER / GUI_OWNER_PASS / GUI_OWNER_FAIL
- REAL_RUN_OBSERVED / EFFECTIVENESS_NOT_TESTED / NOT_VERIFIED
- PERFORMANCE_OBSERVED / PERFORMANCE_NOT_TESTED / NOT_VERIFIED

Use bounded retries, reuse valid receipts, and do not convert old logs to fresh verification or infer that 25–30% output target has been reached without actual selected-run counts.
