# OTIS V6 ? Pair recovery follow-up (owner approved 2026-11-29)

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

Goal: transfer the successful in-memory simulation into the existing v6/update source.
Baseline: 0ff54e39dc2638df67ce3594c6982d322abe6b21.
One repo, one agent, three isolated commits, one final candidate. No reset/rebase/force/main.
Preserve 86a3d0e, 9a15473, 9a64c4d, 0ff54e3 and owner changes.
No model rerun, pytest/full suite, Qt/GUI smoke, dependency changes or photo/DB writes.
Read saved measurements using SessionCatalog.load_run_snapshot_readonly; only mutate copies.
Targeted Python replay is authorized by owner request to validate the proposed algorithm.

## Evidence and expected outcome

Run [private-id] (845 photos; refilter 15:26).
Case 2: scene S-[private-id], 9 photos. Baseline four keeps.
All six direct pairs among sample_060/sample_061/sample_062/sample_063 passed the virtual method.
sample_063 relative focus against sample_060: global .3831, local .5701, 11 supporting regions.
Expected no-override replay: keep only sample_060, reject sample_063 BLUR; preserve all existing motion rejects.
Actual override=true on sample_063 must survive; expected keep sample_060 plus manual sample_063, with BLUR evidence.
Case 3: sample_064/sample_065, body 2 vs 1; expected one representative, sample_065 on saved metrics.
Control case 4: sample_066/sample_067 retain both. Case 5: sample_068/sample_069 retain sample_069; sample_070 stays independent.
Case 1: sample_071?sample_072 in run [private-id]; check if snapshot accessible, do not force pass or broaden 0/1 recovery.
Do not hardcode image names, IDs or paths in production.

## Task 1 ? Verified framing fallback (burst.py)

- [x] Preserve old ORB and RANSAC thresholds and existing thumbnail path.
- [x] When a comparison thumbnail is absent, read verified source preview; generate equivalent bounded 450px gray input only in memory. Reject stale/conflicting/unsafe/RAW-family fallback. Never depend on UI thumbnail load order for these eligible pairs.
- [x] Check syntax/diff, replay sample_060/sample_061 with missing thumbnails. Keep cancellation/source integrity.
- [x] Commit fix(v6): verify source framing when comparison thumbnails are absent.

## Task 2 ? Static pair recovery (static_pair.py, scenes.py)

- [x] Preserve old static verification path; allow fallback after old comparison has failed, including within ten seconds when normal path fails. Do not widen burst or scene discovery.
- [x] Narrow additional registration to static eligible pairs only; min overlap .82 with >=100 inliers and >=.90 inlier ratio. Preserve angle/scale/keep-wide-and-close checks. No weak/invalid transform.
- [x] After affine registration, verify corresponding valid local regions in both directions at sigma 1.7/radius 6 and sigma 3/radius 8 on 32px tiles. At least 16 detailed tiles spanning >=3 quadrants, no unverified textured tile; median correlation >=.98. Fine minimum .85, residual p95 <=42, coherent residual <=54; coarse minimum .93, residual <=28, coherent residual <=40. Preserve local exposure/color and subject ROI guard; no matching padding. Verify the sole weak body ROI on low-pass content, not just detector count. No broad person bypass.
- [x] Keep original relative blur cutoffs .55/.60 and 3 regions. Measure aligned local details at equal sampling scale, compensate contrast, publish source-bound evidence before ranking. Keep manual lock protection.
- [x] In eligible static scenes with multiple usable photos and already defective members, prioritize usable references by sharpness before defective families. Preserve complete-link, manual conflict guard, ranker and scene IDs. No second grouping algorithm. Preserve existing motion reason when both relative blur and motion apply if feasible without altering policy outside this patch.
- [x] Bound candidate count and cancellation; no all-gallery quadratic comparison. Replay full nine-photo scene with/without override on copies and negative static checks. Commit only after target achieved.
- [x] Commit fix(v6): recover static detail matches across capture groups.

## Task 3 ? Body dedup and expression verification (body_dedup.py, moments.py)

- [x] Keep 2/1 gate, all existing same-face/head/upper-body/overlap guards, and 0/1 recovery untouched. Permit only cropped lower-leg/foot landmarks below frame if retained detection preserves all edge evidence and no edge mask or independent intrusion exists. Hip 23/24 tolerance .30 only inside same-frame duplicate detection; other lower joints .26, upper .15 unchanged.
- [x] Preserve all existing smile gates and 5% tolerance. Keep 640 and 1600 preview path; when genuinely insufficient, read bounded native source crops with fingerprint verification before/after. Cache only scalar native comparisons, never full-resolution arrays. No synthetic pixel evidence or new model.
- [x] Narrow weak unselected face mouth-only discrepancy recovery to confirmed 2/1 duplicate-body pair with same identity, valid stable high-confidence face match, LOW/UNKNOWN role, uncertain eye/mouth/nose, no body link, no manual/merge/edge conflict. Check native face and mouth pixels (face corr >=.95/tail <=12; mouth corr >=.90/tail <=24/bright delta <.035). Keep all other face/body findings and original frame checks. Do not exclude face globally or modify raw observations.
- [x] Run sample_064/sample_065 and existing controls. Validate that retained detections preserve evidence, genuine face changes and different scenes are not merged. Commit fix(v6): recover verified body and expression evidence from source.

## Handoff gate

- [x] Compile modified Python source, git diff --check, targeted replay on real snapshots without monkeypatches, record evidence. No test suite/Qt/whole gallery.
- [x] Only successful groups are committed; normal push origin/v6/update if authorized by existing V6 execution contract (no force). Do not revert other work.
- [x] Build once with existing Python 3.12.10 and installed build packages, tools/package_windows.py --dist-dir dist/v6-candidate-<HEAD12>. No overwrite running EXE; no runtime launch. Report build hash, path, status and owner GUI_PENDING. If blocked report precisely.
- [ ] Acceptance on full app and new analysis still owner responsibility; sample evidence does not prove every photo unaffected.

Task 2 evidence: all 12 directed comparisons PASS; nine-photo replay one automatic keep, two with existing manual override; source/conflict/disabled-rule guards PASS. Chromatic check at fine scale; coarse checks structure and luminance. Fallback direction fixed by capture time and asset ID, not score. Existing .55/.60 thresholds unchanged.

Task 1 evidence: source framing fallback restored sample_060/sample_061 grouping on empty thumbnails; stale-source guard passed.
Task 3 evidence: both directed sample_064/sample_065 comparisons verified native smile, duplicate body, and uncertain unselected mouth ROI. Both return verified_body_deduplication. Scene keeps sample_065, rejects sample_064. Independent edge, altered expression, selected face, manual override, changed scene, stale-source guards passed. Existing sample_066/sample_067 retain both, sample_068/sample_069 retain sample_069, sample_070 remains separate.
Native crop decoding bounds: <=40 million original pixels and <=4 million total ROI pixels per source, <=3 regions, 512 scalar cache entries. Below-frame feet bounded at y<=1.15 with all original edge observations retained. Chronological fallback direction is fixed, not selected by best residual. No existing smile/motion/quality thresholds changed.
Case 1: read-only snapshot found all four target images. Four-image subset replay retains sample_071 and rejects sample_073/sample_074/sample_072 in existing set M-[private-id]. Full 52-image scene not replayed; full GUI/album acceptance remains owner responsibility.
Compile five modified modules PASS; diff check uses core.whitespace=cr-at-eol to respect the repository's existing CRLF files.

## Final candidate handoff

- Built and verified source commit `dd434b017c75cb7b3212fb09554a2ae1abbfd43f` on `v6/update`.
- Candidate `dist/v6-candidate-dd434b017c75/OTIS_CULLING.exe`. The sibling `build-report.json` reports `PACKAGE_CONTENTS_VERIFIED` and matches the inspected file.
- Verified SHA-256 `c43a062a531e2286fd91d4528f1dfe558de783d91e3679cba6312aaa9b3a0b8b` and size 169983964 bytes.
- The build completed in 135.05 seconds under a 600-second deadline. The watchdog receipt is in `OTIS_QA_V6/pair-recovery-final-handoff/runs/build-dd434b017c75/receipt.json`.
- `GUI_PENDING` for owner acceptance. The build report records `native_gui_smoke=NOT_RUN`. Prior targeted replay evidence is recorded above.
