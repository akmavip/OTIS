# QA Manifest - v11.7 pool optimization

Per `docs/engineering-contract/02-LEAN-QA-LOGS.md` and `04-PLAN-TEMPLATE.md`. Targeted non-Qt checks only; no full suite, no Qt/GUI automation, no benchmark.

| Selector / evidence | Trigger | Budget | Status | Why |
| --- | --- | --- | --- | --- |
| G1 evidence: trace `v9-[private-id].jsonl` + code reads (analysis_pool, perf_planner, stream_analysis, scenes, groups, lean_selector_v10, review_quota) | Before design | one-off | DONE 2026-12-07 | PD-01/02/05 phai theo nguyen nhan that (wave barrier + batch 8 + first-lanes-first; tail tach duoc); ramp-up va delivery da duoc bac bo/bien gioi |
| `py_compile` on changed Python files | Each implementation batch | bounded | DONE 2026-12-08 (exit 0, 7 files) | Syntax only |
| `git diff --check` | Each implementation batch | bounded | DONE 2026-12-08 (exit 0) | Whitespace/CRLF discipline (new lines LF) |
| `pytest tests/test_analysis_pool_logic.py` (new, non-Qt) | After implementation | <= 120 s | DONE 2026-12-08 (exit 0, 7 passed; 12 passed in 3.37s together with scene tests) | In-order yield voi fake lane lech thu tu; lane ranh keo viec ngay (het wave barrier); hysteresis khong pop khi dip 1 lan; witness-first; lane loi -> yield None; buffer co gioi han |
| `pytest tests/test_scene_streaming_logic.py` (new, non-Qt) | After implementation | <= 120 s | DONE 2026-12-08 (exit 0, 5 passed; 12 passed in 3.37s together with pool tests) | Dieu kien dong scene; anh khong timestamp bi giu; scene id/membership giong het whole-run `apply_scenes` (ke ca fixture lech thu tu / khong timestamp) |
| `pytest tests/test_scene_streaming_logic.py::test_zoom_seen_initialized_and_dedupes` (regression test) | After _zoom_seen fix | <= 120 s | DONE 2026-12-08 (exit 0, 1 passed; FAILS without fix, PASSES with fix) | G5 attempt-1 defect: SceneStream.__init__ never created _zoom_seen; test forces zoom gate open (monkeypatched v9_source.enabled) + stubs zoom_scene |
| Existing tests touching `analysis_pool` / `stream_analysis` / `scenes`, IF present | After implementation | <= 180 s | DONE 2026-12-08 (exit 0, 95 passed in 8.84s; 7 files, no Qt imports) | Regression fence cho duong da sua; chi chay neu ton tai - kiem tra o G3, khong mo rong suite |
| DEV build (`build.cmd`, detached) + build-report readback | After G3 PASS | bounded | DONE 2026-12-08 (candidate dac5626d5efe-1235-29718, 170,323,201 bytes, SHA256 [private-id]...; CONTAINS the _zoom_seen bug - rebuild required after fix) | D002/D003: shared models, new candidate folder, hashes |
| Fresh 576 run via real MainWindow path (EX-01/EX-02) + before/after diff vs backup of run `[private-id]` | After G4 | owner-ordered run | ATTEMPT 1 FAIL 2026-12-08 (99/576, _zoom_seen); attempt 2 pending after fix + rebuild | Effectiveness + performance evidence: 0 flips (418/146/12), thoi gian do that, coordinator stall (PD-09 mark) |
| Owner GUI checklist | After candidate + fresh run | OWNER | UI_PENDING_OWNER | See below |

## Owner GUI checklist (G5)

1. Open the DEV candidate; open the newest 576 history entry (the fresh run).
2. Confirm totals KEEP 418 / REJECT 146 / REVIEW 12 - giong het luot tuan tu [private-id].
3. Confirm the 12 review photos unchanged (sample_227, sample_204, sample_229, sample_235, sample_233, sample_205, sample_234, sample_236, sample_203, sample_202, sample_237, sample_238) with the same reasons.
4. Spot-check non-table photos (portraits, couple, scenery): outcomes unchanged vs the previous run.
5. Confirm no crash, no hang on close; report any slowdown felt in the UI; AI reads the run's timing marks afterwards (incl. the new coordinator-stall mark).

## Evidence recording

Every executed check records command, exit code and receipt location in PROGRESS.md. A check not run is NOT_RUN / NOT_VERIFIED, never PASS.
