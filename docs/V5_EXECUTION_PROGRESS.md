# OTIS V5 Revision 2 — execution ledger

Plan: docs/superpowers/plans/2026-11-27-otis-v5-exec/00-README.md (owner approved 2026-11-27).
Source: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; base 360ae67; branch v5/update.
Campaign reserved (not created until 0.2 GREEN): %USERPROFILE%/Desktop/mcp-workspace/OTIS_QA_V5/[private-id].
Live EXE SHA256: [private-digest].

## Task 0.1 — IN PROGRESS
- [x] Read 00–07, patch README, V5 spec; no patch applied.
- [x] Original HEAD/branch and only untracked docs confirmed; git switch -c v5/update successful. Sole source retained; no extra worktree per plan.
- [x] Python 3.12.10 AMD64, Windows 10 build 19045, 28 logical CPUs, RAM 17081245696 bytes, C: free 56256966656 bytes. pip check: no broken requirements; every pinned version matches (LOCK_DIFF []).
- [x] 844 JPG count; three named exceptions exist; eight sidecar models + bundled face assets present. No model inference run.
- [ ] Hash manifest and init CAMPAIGN.json / RUNS.md after 0.2 GREEN.
- [ ] Task 0.2 wrapper RED/GREEN and review. No tests PASS yet.
- Ruling: use the approved sole source path and new branch; no separate worktree. No independent model reviewer tool identified; per 00, static self-review + local tests, never claim independent review.
- Dependency preflight: 0.2 campaign/receipt/profile -> 0.3 baseline and 0.4 run_folder; 0.4 raw evidence -> 1.1–1.8 -> 4.1 cache -> 5.2; 1.6 decision authority -> 2.1 merge; 2.x/3.x workers -> 4.2–4.4 ownership -> 5.x. No conflict observed yet.
- No full album inference, no cache reuse, no push, no EXE overwrite.

## Task 0.2 — wrapper implementation, GREEN; campaign init pending
- [x] RED bootstrap-red: exit 2, expected missing qa_v5.py; no product changes.
- [x] GREEN bootstrap-green2: 9 passed in 8.53s, exit 0. First green attempt lost DC session before log creation; not counted.
- [x] Static self-review (no independent model reviewer): child PASS receipt before final validation, untrusted synthetic manifest, missing explicit profile, missing photo result; RED bootstrap-review-red: 4 failed, 9 passed, exit 1. Fixed with separate child receipt, strict CLI manifest check, explicit profile/campaign and result gate. No old test altered.
- [x] Fresh regression bootstrap-review-green: 13 passed in 10.47s, exit 0. Actual subprocess fail/normal/timeout+child tree, path and clone integrity, inventory, and guards. Logs/JUnit/exit under OTIS_QA_V5/bootstrap-[private-id]-{red,green2,review-red,review-green}.
- [ ] Init reserved production campaign, then verify wrapper itself with fresh collect-only and focused test. G0.3 inventory and external scope exclusions still pending.
- Remaining integration: run_folder output/actual catalog/model health verification and cold/warm coverage in 0.4/1.1/4.1. No claim that native lifecycle or product tests pass yet.
- Next: initialize campaign and collect node IDs; no baseline full photo inference.

## Checkpoint: 0.1 complete; 0.2 initial implementation committed; 0.3 inventory
- [x] Campaign initialized; manifest sha256 [private-id], 844 + 3 photos, 13 model/assets entries. No inference.
- [x] Wrapper code + tests committed 482abb9. Actual production campaign collect-only PASS exit 0, 1018 nodes (not executed).
- [x] OUT_OF_SCOPE.json: 11 exact node IDs for external real images/RAW. Synthetic native-worker tests remain eligible.
- [ ] Fresh QA selfcheck and baseline execution with actual exit and receipts.

## Task 0.3 / 0.5 parallel checkpoint (baseline in progress)
- [x] qa-selfcheck on production campaign: PASS exit 0, actual wrapper receipt.
- [!] baseline attempt 1: INCOMPLETE, no exit/JUnit/final receipt. Desktop Commander returned process 19000 at 15s, then read_process_output No session found; heartbeat froze at 10.297s, log 4 tests, all recorded QA PIDs absent at 22:35. Not attributed to Qt crash. All partial artifacts preserved.
- [x] Transport hypothesis tested: synchronous 22s shell completed; detached 25s Start-Process synthetic probe survived session return, stdout probe-finished, PID absent afterward. No policy change or bypass; actual QA wrapper still owns deadline/process tree. baseline-retry1 launched at 22:36:50 by Start-Process; PID 22248. Follow its exact receipt and never treat launcher exit as test pass. No product source edits during run.
- [x] Task 0.5: eval/dot4-1.json sha256 [private-digest], 844 unique exact resolved paths, KEEP 404, REJECT 389, REVIEW 51, 1559.6989018999957 s. LIMITED historical provenance (no model/commit/settings or per-photo digests). BASELINE_844.md created in campaign; no repeat inference.
- [x] labels.csv generated with 151 blank label rows; pairs/controls/pictured/real_faces CSV templates created. Ground truth, owner review, role/ROI/preset and subset selection pending; NOT VERIFIED, not inferred from old verdicts. Balanced remains as specified.
- [ ] Baseline completion and 0.4 tools. 0.5 labeling can continue independently.

## Task 0.3 - baseline execution finished, NOT PASS
# Windows baseline - NOT PASS

Product base 360ae67, test harness HEAD 8ad8355, fresh campaign [private-id].
Inventory 1018; eligible 1007; OUT_OF_SCOPE 11. Canonical disjoint receipts: 37. PASS nodes 1001; FAIL 2; SKIP 4; missing 0; duplicate 0. See BASELINE_REPORT.json for exact IDs and receipt paths (runs/<name>/receipt.json).
- First full run INCOMPLETE due lost DC session (baseline/heartbeat.json, no receipt).
- Full retry baseline-retry1 actual exit 3221225477 (0xC0000005) after 201.422s; Qt6Widgets.dll v6.9.3.0; ShellState.eventFilter line 612 during source_scan_diagnostics_retry. Fresh single node PASS, file-order repro CRASH on sixth node, same stack. Event Viewer offsets 0x113c4/0x58be7.
- Batch20 actual CRASH in detail_dialog.py:653 eventFilter during test_empty_lane_and_photo_open_keep_live_phase_and_counts_advancing. Exact test alone and 8-node file PASS. All 88 missing recovered through disjoint split receipts (24,19,21,16 plus 8). Native crash history remains unresolved.
- Batch29 settings catalog transaction: QMenu.addAction unexpectedly yielded QStandardItem; alone PASS. Source confirmation history rescan expected second catalog run, got one; alone FAIL (baseline-fail-source-alone). Relevant lifecycle/review/history tasks must fix or block release. No app source edits during baseline.
- Skipped nodes not counted PASS; read JUnit and report for reasons. 11 external-photo fixture nodes excluded by exact ID only.
- No photo inference on approved 844 album. No claim baseline green.

- Task 0.5: 151 blank gold labels, AI proposals 19 SAME / 9 DIFFERENT, 20 controls, 4 framed portrait examples; exact subset selections saved labels/ai_proposals/SUBSET_SELECTIONS.json. Owner labels and full-body printed case not verified. Balanced retained.
- Task 0.4 RED: tests/v5/test_g00_run_folder.py, 9 failed as expected (missing contract APIs), receipt g00-run-folder-red. Next implement only QA tooling.

## Task 0.4 - QA evaluator implemented; synthetic contract verified
- [x] RED: g00-run-folder-red 9 failed exit 1, missing API.
- [x] GREEN: g00-run-folder-green1 collection error (indentation fixed, preserved); g00-run-folder-green2 10 passed exit 0.
- [x] Static review: wrapper checked only COMPLETE, no independent count/identity/clean-close verification; added review RED (1 failed, 10 passed), then independent payload validation and measurement counters. g00-run-folder-regression: 25 passed in 12.58s, actual exit 0; no old assertions changed.
- [x] Exact full folder membership hash-only 844. Explicit subset manifests copied with original bytes/mtime: g2_picture 24, g21_three 3, g21_controls 20, g41_pairs 41. AI labels not owner-confirmed. No inference.
- [x] Cold/clone guards, dispatch, refilter does not start cold on failure, actual exit receipts. Real app/native model verification not yet run; adapter boundary counters not native kernel counts. Model health/schema and force_cold/cache improvements belong to 1.1 and 4.1; native lifecycle still unresolved until relevant tasks.
- [ ] 1.1 required model health and raw evidence schema (next). Do not rerun 844 baseline.

## Task 1.1 - G1 model health and evidence
- [x] RED g01-health-red exit 2 missing modules; GREEN g01-health-green1 26 PASS.
- [x] Real Windows synthetic 128x128 probe g01-real-probe and g01-real-probe-final actual exit 0. Face/YuNet/Blink/DINO/PCA/Pose/Hand loaded/inferred; optional parser also loaded/inferred; CLIP hash-only disabled by pinned dino group mode. Final receipt contains 9 model entries/actual digests/providers/probe results and no owned children remaining.
- [x] Review RED g01-health-review-red: 2 FAIL 7 PASS (missing receipt/identity guards); fixed and ran g01-health-final-tests 54 PASS exit 0, g01-final-engine-regression 29 PASS exit 0, g01-worker-lifecycle-regression 16 PASS exit 0 (before final receipt/embedding diagnostic additions). No prior tests altered except permitted empty-model preflight injection.
- [x] Required preflight executes as first phase of existing AnalysisWorker QThread, before checkpoint/scanning. No separate QThread to avoid ownership/generation races. No model load in UI thread; cancel checked between probes; runtime model failures and post-run hash change block final completion; explicit existing CPU fallback uses bundled face and does not pretend Blink is required in fallback. QA always pins real Standard DINO. Reclassify uses verified saved model identity. Inference counters distinguish synthetic preflight from image adapter calls.
- [x] Raw evidence v5 schema carries VALID/UNKNOWN/NOT_APPLICABLE/FAILED; no manual decision authority changes. Actual album quality not validated, no full album inference.
- [!] Baseline native Qt eventFilter and source history rescan gate remain unresolved. Preflight native calls themselves cannot be interrupted inside a synchronous native call; bounded QA watchdog and later lifecycle work remain essential.
- Next 1.2 subject roles and printed detection.

## Task 1.2 - Role evidence implementation complete; G2 print/actual exit NOT VERIFIED
- [x] RED g02-roles-red: actual exit 1, 8 failures for missing roles/pose orientation/global fallback. GREEN g02-roles-green2 78 PASS exit 0. Old auto_roles tests changed only the two obsolete expectations that small/soft or stationary faces must become background; new tests independently preserve participant roles regardless of blur and require role corroboration.
- [x] Geometry/row/face-body/manual evidence, explicit UNKNOWN; no inference that stationary=no body=picture or no face=back. Bounded crop + one global fallback, dedup, manual role precedence, raw regions retained. Static self-review tightened ambiguous head links; explicit exclusion/object quality tests. g02-roles-regression2 159 PASS actual exit 0. Earlier regression invocation exit4 due nonexistent test path, preserved (not counted).
- [!] Native subset g02-picture-subset (24 allowed photos, fresh profile): result count24 COMPLETE, 48.955s analysis, 63 adapter calls, clean_close true, no runtime model problems. BUT actual process hung after writing result; watchdog TIMEOUT at 300.219s exit15, owned children cleaned. Last Python process 6332 single thread waiting UserRequest, no debugger available. Do not accept result for release or warm reuse. Further lifecycle diagnosis at 4.4; actual-image gates remain blocked until real process exit.
- [x] QA-only pictured_face_spike.py ran diagnostic extraction on exact same 24 images/result (no additional neural inference); command receipt PASS exit0 means tool ran, not detector PASS. g02-picture-spike.json status NOT_VERIFIED. ROI montage g02-picture-roi.jpg: sample_001 printed portrait identified as face-0 with no body; sample_002 no face (glare); sample_009/93 only real participant detected, print not detected. No enclosing quadrilateral candidates around 24 detected faces. 4 AI-proposed print frames, 20 real controls; no verified full-body print or stationary-real labels. No reliable independent planar/print evidence, so no production PICTURED classifier/heuristic; owner approval/new capability needed for full G2 gate. Explicit PICTURED/BACKGROUND are excluded by subject selection when present.
- [ ] G2 actual/native gate after lifecycle repair; no repeated full album or cache reuse. Next independent 1.3 edge evidence.

## Task 1.3 - G2.1 typed edge evidence
- [x] RED g021-edge-red exit2 missing module, GREEN g021-edge-green1 91 PASS exit0. Typed normalized/clipped ROI body/face/hand, explicit outside-role and independent intrusion evidence, area/contact gates, actual out-of-frame pose landmarks, selected/manual/merge protection, no hand-only confirm or duplicate overlapping body/face/hand counting.
- [x] Review found stored outsider_group could be stale; strengthened review RED g021-edge-review-red2 actual fail, recompute group from current geometry and verify confirmed entry against raw evidence. UNKNOWN partial pose retains suspect regions but cannot confirm body. g021-edge-regression 157 PASS actual exit0. No policy authority changed yet (1.6).
- [ ] Actual sample_010/17 verdict/ROI still NOT VERIFIED until 1.6. No mask production branch; 1.4 diagnostic spike next. Native process exit blocker from 1.2 persists.

### 1.4 ? segmentation feasibility spike (complete; production integration NOT VERIFIED)
- RED g021-segment-red exit 2 (missing module); GREEN g021-segment-green 20 PASS; review added low-confidence/nonfinite schema tests; g021-segment-regression 82 PASS, exit 0.
- QA-only tools/eval/edge_segment_spike.py verified existing 6-class NHWC float32 parser, upright RGB, bounded one full-frame call, actual component pixel fraction, independent subject overlap, class coverage and mask overlays. No semantic mask grants a verdict; no extra production inference.
- Fresh isolated g021-segment-spike receipt exit 0, 52.578s, 23 images exactly (3 cameraman + 20 pre-labelled proposed controls), no residual owned process. Actual median per-image segmentation 182.35ms. Report edge-segment-spike.json and 23 mask overlays in run folder. Control labels are AI visual proposals, not owner-confirmed.
- sample_011: largest component 10.3485% but 100% clothes, ambiguous association, distance .sample_017 (not touching), no independent role/obstruction. Other components <2%. No qualifying separated human component >=5%; NOT VERIFIED, no production integration and no forced REVIEW/REJECT by filename. sample_010/17 singleton scene diagnostics also show subject-association failure: only edge face selected, no edge_regions. Must debug at early G5 gate; no claim these meet final disposition. Zero proposed control masks met candidate thresholds; not evidence of true negatives/owner label confirmation.
- Next: 1.5 per-selected-subject quality, 1.6 policy and early real gate. Independent tasks remain allowed; additional model approval required for unresolved segmentation/printed-person quality.

## Task 1.5 - Selected-subject quality (implementation checkpoint)
- [x] RED g03-subject-red exit2 missing module; GREEN g03-subject-green2 78 PASS. Raw per-face/eye/mouth/nose/body exposure, focus/eyes validity and semantic occlusion retained; no face resolution or unavailable evidence => UNKNOWN, genuine no-person object remains independently measurable. Exact normalized ROI uses floor/ceil with floating-point boundary tolerance. Replay selection uses stored evidence only.
- [x] RED g03-issue-red exit1 (secondary BLUR and primary BLUR masked by an unmeasured peer). Implement measured selected PRIMARY/SECONDARY BLUR before policy, exact affected face box, SECONDARY review instead of rejection, corroborated PRIMARY retains existing rejection thresholds. Legacy unmeasured suppression tested explicitly with version0; the changed test was moved to its legacy scope rather than weakening modern assertions. New primary-with-unmeasured-peer regression expects reject. Earlier wrong test path and failing intermediate receipts preserved, not counted.
- [x] Final focused regression g03-quality-final 116 PASS actual exit0; static self-review checked exact ROI, role/source separation, no inference from selection changes, raw evidence separate from policy results, Workflow2/version0 behavioral preservation. Independent reviewer unavailable.
- [x] Fresh headless diagnostic g03-actual-roi-probe exit0, exact 20 controls from 844, 40 selected entries, all 20 singleton decisions keep, no affected policy ROI in these samples; selected face IDs/boxes matched detector observations. This does NOT validate defective ROI or owner-confirmed quality, nor native app/scene/quota behavior. Report subject-quality-probe.json. No full album or prior cache used.
- [!] G3 remains NOT VERIFIED for actual defective ROI, local exposure/motion/occlusion disposition coverage and end-to-end native lifecycle. Raw per-region exposure/occlusion and frame motion evidence available; no new unapproved local thresholds. Do not report full G3 PASS.
- [ ] Next 1.6 new version/modes, confirmed edge precedence, eligibility and hard quota, then mandatory actual G5 gate. Existing diagnostic g021-segment-spike shows 4616 actual central face VALID [0.49400685,0.39383562,0.02796804,0.04837329] plus right edge UNKNOWN detection-only [0.94599855,0.36928256,0.05369305,0.12122011], but context wrongly selects edge. 4617 central VALID face plus edge detection-only face and body [0.83395,0.42164,0.14756,0.42249], no retained beyond-border landmark, context wrongly selects edge; both edge_regions empty. These are diagnostic root-cause clues, not early G5 acceptance. Native exit blocker remains; print recognition and 4607 optional mask NOT VERIFIED.

## Task 1.6 - Policy/quota implementation checkpoint; early G5 BLOCKED (4617)
- Base d8aa84c, sole v5/update source. Resume verified clean tracked tree, unchanged live EXE. No new dependency/model, no push, no full album inference.
- [x] RED receipts g05-mode-red, g05-edge-policy-red, g05-hard-quota-red, g05-rep-red, g05-track-red. New independent policy_version marker (not profile edit revision), legacy stored overrides preserve old factory defaults, Standard hard floor(n_OK/10), personal Automatic/Less Review soft, new Cautious none, edge area .01..1. UI exposes Cautious and .01 edge-area control. Version0 precedence and old technical/manual behavior retained in explicit regression cases. Updated approved changed default assertions in test_profiles_two_modes and parameterized test_named_policy_outcomes for legacy and new authority. No test deleted.
- [x] Confirmed edge validated from actual typed evidence, +30 review priority not reject risk, technical/source first, confirmed reject before weak review, protected merge/manual, clean representative eligibility; hard cap weak reviews only, retained original reasons, protected overflow reports QUOTA_CONFLICT. Synthetic 844/10 rows yield 84/1 reviews (not a real album run). Static self-review caught unsafe technical representative and suppressed second manual keep; RED and fixed. Track-role repair uses high-confidence matching of central participant across frames plus separated transient detection-only side geometry; explicit manual/row/all/crop/merge protection retained, no filename rule or changed D8 thresholds.
- [x] Final fresh regression g05-regression-final 199 PASS exit0 (9.547s); g05-profile-ui 5 PASS exit0 (4.563s). No owned children remaining. Earlier RED/FAIL receipts preserved. Static self-review; no independent agent reviewer available. Source and old native crash gate remain unresolved.
- [!] Early actual Standard headless engine diagnostic tools/eval/early_g5_probe.py, strict model preflight, exact fresh 3+20 allowlist. g05-early-real exit1 47.937s: 4616 KEEP REPRESENTATIVE_MOMENT, 4617 REJECT EYES_CLOSED, no edge evidence. Root cause: same central valid face tracked 2/2 HIGH, peripheral detection-only face selected by prominence. Diagnostic in-memory central selection yields 4616 face CONFIRMED and 4617 body SUSPECT (no independent intrusion/cut signal). Added RED tracking test, bounded role/context repair. g05-early-real-track exit1 49.234s, all 23 analyzed, no owned children remaining: 4616 REJECT EDGE_INTRUDER / FACE CONFIRMED (area .00650868, edge gap .0003084), 4617 REJECT EYES_CLOSED / BODY SUSPECT (area .06234262, gap .sample_018, separate role but intrusion corroboration empty), 4607 KEEP NO_ISSUE (conditional segmentation not verified). Controls 0 confirmed edge, 2 review/20, no quota conflict; labels are AI proposals and not owner-confirmed. Native app E2E remains NOT VERIFIED.
- BLOCKED G5 actual 4617: detector retained body box but zero qualified out-of-frame landmarks and no independent obstruction/overlap. Never turn mere edge area/contact or absent face into CONFIRMED. The approved 4607 segmentation spike failed; cannot silently integrate new segmentation/model or relax D8. Further dependent quality/variant/release gates held; independent UI/lifecycle work may proceed safely. Need owner decision only for expansion of model/measurement scope if required. No full 844 rerun or build.
- Next: diagnostic/owner resolution of 4617 before dependent G4/G11/full 844. Independent UI/history/COPY/lifecycle tasks in plan may proceed with explicit dependency checks. Keep balanced and all pre-existing source docs unchanged.

## Task 1.6 continuation - detector diagnostics and decision authority
- Resume 87ea308; prior g05-early-real-track supersedes 00:20 g05-early-real. 4616 already confirmed. No committed task replay.
- Diagnosis A: g05-pose-crop-diagnostic (receipt exit0, 5.406s, no children); fresh pinned Pose inference on exact 3, original + one geometry-derived edge crop. 4617 original right .98151, qualified out-of-frame landmarks 0; knee 25 y=1.01579 visibility .7236/presence .4574, knee 26 y=1.03180 visibility .1003/presence .6241. Source crop mapped hip 23 x=.99886, both knee predictions still below approved .55 joint confidence, 0 qualified cut landmarks. No threshold adjustment, no production crop change.
- Diagnosis B: g05-peer-geometry-diagnostic (exit0, 2.532s, no children); exact approved 3 subset, local detection-only face crops from previous fresh evidence, existing ORB/RANSAC framing thresholds, 4617/4616 1/4 keypoints, 1 match, 0 inliers. Cannot assert reliable peer identity/intrusion from time or position. Diagnostics are not acceptance, no new model or production segmentation. Scripts and JSON retained under QA campaign, not product.
- Actual cause: missing independent body truncation/occlusion/verified peer signal. Two diagnostic hypotheses for remaining BODY failed. Do not tune or guess further on real photos. G5 BLOCKED; no claim 4617 fixed. Previous headless 4616 success remains historical, native E2E NOT VERIFIED.
- Authority regression: constructed valid BODY CONFIRMED + independently sufficient EYES_CLOSED, actual evaluate and quota preserve EDGE_INTRUDER final REJECT. Initial g05-resume-authority-red included incomplete eye fixture and corrupted Vietnamese reason; fixed test fixture to supply actual measured visibility (not relaxing assertion); g05-resume-repro showed authority PASS and UTF-8 reason FAIL. Corrected only the two corrupt label strings in edge_evidence.py; no change to evidence thresholds or inference. g05-resume-authority-green 80 PASS exit0, no children, static self-review. Prior G5 outcome and all receipts preserved. This is a checkpoint, not Task 1.6 acceptance.
- Ruling: hold 1.7/1.8 and any dependent full-quality/release gate; follow 00/07 permission to continue independent rendering/filter/history tasks. 2.1 review/merge reranking depends on finalized core authority; no claim complete. No push, no full 844.

## Task 2.1b - G8 rendering/progress (independent implementation checkpoint)
- RED g08-render-red 4 FAIL missing toggle/deferred interfaces; GREEN g08-render-green 5 PASS. Render-only checkbox defaults OFF in V5 startup/new analysis/history reopen, legacy v2 starts ON; selection/actions and stored decisions unchanged. Neutral group caption retains group navigation; no full-resolution decode in incoming lane events. V5 clocks coalesce progress 2s and stats 5s, terminal/pause/error/cancel force flush, generation reset discards pending events. Small lane 160x120; explicit hover retains existing bounded asynchronous thumbnail route.
- Self-review caught deferred lane eviction with late thumbnail (KeyError); g08-deferred-review-red 1 FAIL/2 PASS, guarded stale callbacks; g08-deferred-review-green 16 PASS. Additional actual catalog reopen test passes and preserves one saved run/manual decision. Independent reviewer unavailable.
- Final disjoint receipts: g08-final-new 9 PASS; g08-final-summary 4 PASS; g08-final-live 8 PASS; lane subset in g08-deferred-review-green 8 PASS (29 distinct nodes total). Actual exits 0. Full combined g08-render-regression-b CRASH 0xC0000005 at baseline detail_dialog.py eventFilter; g08-final-core CRASH at baseline ShellState.eventFilter. Earlier direct DC runs lost sessions, no receipts, not counted. Native lifecycle gate NOT VERIFIED; no full G8/release acceptance. Existing preview-size assertion changed only for approved D13. No other legacy tests changed. G5 remains BLOCKED.

## Task 2.2 - G8 filter choice order (D19)
- g08-order-red 2 FAIL: static alphabetical order and imported reason appended to wrong section. g08-order-green 2 PASS. Sort independently by descending category count and label tie-break, preserve ANY and disabled section headings, imported reason/tag placement and selected key; update index positions, no selection activation. Static self-review against task contract.
- g08-order-regression 12 PASS exit0, all named regression files, no owned children. No policy/model changes; G5/native lifecycle gate held.

## Task 2.3 - G8 precise defect region rendering (D20)
- RED g08-regions-red exit2 missing helpers. GREEN g08-regions-green 2 PASS. Policy snapshots draw only measured affected face ROIs for current issue; missing/invalid new-policy ROIs do not trigger all-face fallback. Legacy snapshots preserve original face regions. Edge boxes require EDGE_INTRUDER and finite numeric positive-size geometry, dashed orange clipped to actual image target. OFF hides all overlays. No classifier, threshold, decision or inference changes.
- Static self-review validated finite/type guards and preserved letterbox mapping. g08-regions-regression 19 PASS exit0 including specified UI files and render toggle tests, no owned children. Actual 4617 remains BODY SUSPECT; this is display-only, not G5 acceptance. Independent reviewer unavailable.

## Task 2.4 - G9 history path presentation
- g09-history-red 2 FAIL (full path in row / missing copy action); g09-history-green 2 PASS. Basename first, full source path tooltip, elided single-line history, clipboard action; no selection leaves clipboard unchanged. Preserved missing-source warning and current reopen/relink/forget behavior. Static self-review.
- g09-history-regression 8 PASS actual exit0, no owned children, all named regression files. No old tests modified. Next independent 2.5 pinned folder navigation; core 1.6 acceptance and dependent 1.7/1.8/2.1 held by G5. Native Qt lifecycle remains unresolved. No push, no build, no new model or threshold changes, no full album run.

## Task 2.5 - G9 pinned folder navigation
- Base 2c61c5f. RED g09-pins-red 3 FAIL: click selected source and missing lazy expansion API; GREEN g09-pins-green 3 PASS. One-level scandir, deterministic children order, 200-row pages, nested expand/collapse, access errors and reparse exclusion, explicit open. No recursive photo scan. Review found offscreen QShortcut Enter did not dispatch; isolated RED g09-pin-key-isolated, replaced with FolderResults.keyPressEvent matching the existing source tree; suppress repeats. Actual Windows junction cycle fixture excluded. No changes to unpinned selection behavior.
- Final g09-pins-final2 16 PASS exit0, all nodes covered, no remaining owned children. Earlier direct g09-pins-final lost session/receipt, not counted. Static self-review. Next 2.6 history actions; G5 and native lifecycle gates still blocked.

## Task 2.6 - G9 history actions
- Base 97cf4a8. RED g09-actions-red 3 FAIL: old open label, relink/empty action gating, stale latest history captured before refresh. GREEN g09-actions-green 3 PASS. Retained existing explicit missing-source warning (old test contract); relink enabled only for missing source, all selection-dependent actions disabled with no selection. History card reads freshly refreshed entry. Cancel/confirm forget preserves original bytes. No change to persisted decisions or scan behavior. Static self-review.
- g09-actions-regression 26 PASS actual exit0, no owned children; all named regression files plus adjacent history/card tests. Next 2.7. Existing history rescan baseline discrepancy remains separate from reopen; inspect with cache/reclassification in 4.1 rather than change semantics here. G5/native lifecycle gates held.

## Task 2.7 - G8 stable justified grid
- Base 2e6c454. RED g08-grid-red 1 FAIL/2 PASS missing stable-width resize coalescing. GREEN g08-grid-green 3 PASS. Reserve scrollbar width in GRID, use committed viewport width and single-shot 100ms resize burst, fixed resize policy, preserve selection and cached geometry on same aspect thumbnail updates. LIST/LARGE keep old resize policy. No source IO or inference changes. Static self-review.
- g08-grid-regression 26 PASS actual exit0, no children, named 10k and adjacent controls tests. Measured 10k filter dispatch 114.056ms (target <100ms NOT VERIFIED), build/bind .3106s, scroll .7835s (includes test wait/layout); report actual, not a pass on latency. Follow-up 4.4 profiling. Next 3.1 background COPY; no G5/full/native acceptance.

## Task 3.1 - G10 background COPY ownership
- Base d453ea3. RED g10-tasks-red missing module; GREEN 5 PASS. Immutable confirmed plan snapshot, component-aware normalized path and tx/child locks, read/read allowed, recovery writes reserved, GUI queued finished only, persistent notifications. Review RED partial verified count and read conflict, GREEN g10-tasks-review-green 8 PASS exit0 including actual synthetic verified COPY and persistence; partial count derived from durable ITEM_VERIFIED entries, not unverified published paths. Failed notification does not change transaction outcome. No changes to transfers service; MOVE remains blocked. Static self-review.
- Next 3.2 integration of dialog, notifications and shutdown. Gate G5 unresolved. No full 844 inference, no push.

## Task 3.2 - G10 COPY integration, notification bell/toast and shutdown
- Base cfb8d4a. RED g10-copy-ui-red had a test-owned QThread setup leak; fixed fixture cleanup, then g10-copy-ui-red-clean 5 FAIL for missing features. GREEN g10-copy-ui-green 5 PASS. V5 confirmed COPY hands exact plan to TaskManager and closes dialog immediately; conflict leaves preview intact. Legacy workflow2 retains original transfer. Recovery reserves roots until queued worker finish; copied destination and run notification route use saved snapshot. GUI close stops accepting tasks, waits COPY/recovery/native readers without terminating them, DB closes after job receipt. Analysis/refilter notice only after successful persisted run.
- g10-copy-regression: 112 collected, 111 PASS, 1 ENV_BLOCKED (test_native_cross_volume_on_configured_test_volume: No separate test volume configured), actual exit0 after 42.25s, receipt INCOMPLETE by strict policy, no orphan children. No old test removed or changed. Added actual interrupted-copy recovery completion and independent history reopen while COPY running; g10-ui-review2 15 PASS exit0 incl 7 UI + 8 manager tests, no children. Earlier g10-ui-review direct session lost receipt, not counted. Static self-review, no independent reviewer. No changes to transfers implementation, no MOVE.
- 4.1 raw observation cache depends on final 1.7 measurement contract; hold full semantic reuse. 4.2/4.3/4.4 preview/history/lifecycle parts independent and can proceed. G2/G5 and release remain BLOCKED, no full 844.

## Task 4.2 - G7 verified detail prefetch and asynchronous close
- Base 0aeed80. RED g07-prefetch-red 3 FAIL for missing prefetch; GREEN 3 PASS. V5-only prefetch next three and distinct verified peers (max six, RAW skipped), low priority, one worker per dialog, private bounded cache, shared disk identity verified by complete source family before/after. No QPixmap or unbounded full-resolution data on prefetch worker. Foreground demand cancels background and waits for queued finish. Same-size/mtime source modification rejected by actual SHA-256.
- Close/reject cancels and disables panel, background dismissal preserves ownership; workersDrained only after queued delivery of both references, no GUI wait. Removed owner/child event filters before close and replaced repeated viewport lookup with stable identities. Review RED g07-prefetch-drain-red 1 FAIL/4 PASS: native finished before GUI delivery let app close DB too early. Fixed registry includes pending references; GREEN 5 PASS. Final g07-prefetch-final 49 PASS actual exit0, no children incl named lifecycle/compare/history freshness/outside click tests. No claim Qt baseline crash resolved until repeated fresh tests. Actual cached/peer/cold benchmark targets not yet verified; planned 4.4/5.4.
- Next 4.3 independently async history metadata and viewport loading; full raw cache blocked by unfinalized quality contract. No push, no full album.

## Task 4.3 - G7 asynchronous read-only history and visible previews
- Base c1d49c9. Resumed actual dirty task after owner reported delivery timeout, HEAD=origin/v5/update. Owner authorization updated 2026-11-28: normal push only to origin/v5/update after every commit; no force/rebase/main/branch deletion; balanced remains; blocked/NOT VERIFIED and quota conflicts recorded without seeking another owner decision. All original scope/threshold and source safeguards remain.
- RED g07-history-red 3 failures for missing read-only snapshot/async viewport contract; GREEN g07-history-green 3 PASS. Worker opens SQLite mode=ro, snapshot transaction, all metadata on worker, lazy verified bounded thumbnail batches (16), latest generation wins, no GUI thread wait, explicit loading. Preserved workflow2 synchronous compatibility. Adjusted old V3 tests only to await actual paint/ready and show window; assertions unchanged. QA dispatch waits history loading too.
- 01:38 receipt g07-history-source-confirmation FAIL (3 timeouts), different from baseline. Reproduced g07-source-diagnostic terminal error: engine.py unbound rgb on streaming final manifest cached branch. RED g07-source-rgb-red reproduced cached and unreadable paths. Fixed fresh pixels initialized None and never measure unreadable rows from stale pixels; preserve raw ROI evidence on cached replay. g07-source-rgb-green 6 PASS. g07-source-rgb-regression 11 PASS, 1 FAIL identical to baseline-fail-source-alone line 71: second history run expected 2, actual 1. Both initial analysis and history reopen now reach completion; classify PRE_EXISTING rescan semantics (not a pass); do not alter old assertion. No new thresholds or models.
- Review found queued placeholder paint might not prove verified pixels rendered; g07-history-paint-red FAIL; new paint receipts identify actual painted image pixels, g07-history-paint-green 7 PASS. Synthetic 80 first viewport 214.17ms; real 844 target NOT VERIFIED. Final disjoint g07-history-resume-a 17 PASS, -b 2 PASS, -c 29 PASS, actual exit0, no children. Earlier combined g07-history-regression2 CRASH 0xC0000005 ShellState.eventFilter at ACT054, same baseline signature; isolated named files PASS but lifecycle unresolved until 4.4. Static self-review; no independent agent. G7 actual full/lifecycle gates held; 4.1 depends on unresolved core measurement contract. Proceed 4.4 independent bounded decode/lifecycle.

## Task 4.4 - G7 bounded preview decode / lifecycle (partial; actual exit BLOCKED)
- Base ec9ea14. RED g07-memory-red 3 FAIL (full JPEG decode, cache publication after cancellation, shell callbacks after close); GREEN g07-memory-green 3 PASS. JPEG draft for preview only, EXIF/ICC and source hashes preserved, decoder namespace bumped, atomic disk/RAM cache guarded with locks and cancellation; no change to inference pixel contract. No new dependency/model or threshold.
- Baseline native crash reproduced g07-shell-repro (0xC0000005 sixth source-scan node, ShellState.eventFilter). Replaced unsafe native filter with cheap GUI state-signature observation at 40ms and explicit shutdown, no heavy work on unchanged state. Three fresh g07-shell-repair-1/2/3 each 6 PASS exit0. g07-memory-regression-a 19 PASS, b 18 PASS; g07-memory-combined 63 PASS exit0 including prior G7/G8 crash paths. Static self-review only.
- g07-preview-memory-real PASS exit0: 21 allowed JPEGs, largest sample_012.JPG 3265880 bytes (3504x2336), all source SHA unchanged; observed max decoded 8185344 pixels, sampled inter-photo RSS peak 59.12 MB (not continuous full-process peak); preview service cold p50 536.42ms p95 555.94ms target <500 NOT VERIFIED; warm internal cache p50 1.27ms p95 1.36ms, not UI latency. No >64MB real JPEG, NOT VERIFIED, synthetic 8192x4096 tested.
- g07-clean-exit-real 24 complete rows, analysis 47.6157s, GUI close 0.6173s; actual interpreter hangs after result despite no model child. g07-exit-trace-one one allowed image exits 0, diagnostic only; g07-exit-trace-24 completes 49.3s, GC and atexit finish but process hangs; g07-exit-qapp-24 completes 47.8s and explicit QApplication.shutdown and GC finish but native process hangs. No proven native destructor root cause. Actual 3 receipts FAIL exit15 and remaining_owned_pids empty, externally canceled after demonstrated stable one-thread/no-CPU post-completion hang at 639.25/369.125/252.016s respectively, before configured 900s deadline, exact PID/create_time/run output ownership verified; external-cancel.json retains evidence. Not natural TIMEOUT and not PASS. No forced-success exit or live application kill. Lifecycle gate BLOCKED; no 844 inference, no retry to obtain a green receipt.
- G5/1.7/1.8 and dependent raw cache/merge quality held; proceed independent review controls and evaluation tooling/candidate package. Candidate only for testing, release NOT APPROVED. Owner accepted blocked/not verified and balanced preset; do not fabricate results.

## Task 2.1 - independent D9/D11 keyboard and review queue portion (pair D10 still BLOCKED)
- Base 3431249. RED g06-queue-red 5 FAIL, g06-large-queue-red 2 FAIL, g06-repeat-red 1 FAIL. V5 grid uses separate keep-only signal; already KEEP is no-op, legacy and mouse toggle remain unchanged. Detail/large review Space shortcuts scoped to widget children and no autorepeat; explicit same decision idempotent, source scope and busy guards, queue ID snapshot and next unresolved only after positive save; last closes, non-review no forced navigation. General shortcut text reflects workflow. No new merge pair button/persistence or core ranking modifications.
- g06-queue-green 5 PASS; g06-large-queue-green failed offscreen shortcut test before actual active-window focus; corrected fixture to activate window/wait, no assertion relaxation; g06-large-queue-focused 7 PASS. g06-queue-final direct tool session disconnected, incomplete/no receipt; g06-queue-final2 fresh detached wrapper 52 PASS, exit0, zero owned children, including legacy keyboard, detail, inline, merge and undo tests. Static self-review. New explicit pair, persistence, and reranking gate held with G4/G5; no claim full G6 pass.

## PA1 - Lọc lại trong cùng phiên, sau checkpoint e157718

- Base e157718c3e7a1d2fc81aa34536c2a98f972302f7; origin/v5/update verified on GitHub before implementation. Source changes and this entry share one commit.
- Ruling: giữ run_id khi phép đo còn hợp lệ. Manual override, donor pin, RAW companion, revision và kết quả mới được kiểm tra qua catalog. Các đường cài đặt thông thường giữ hành vi invalidation của chúng. Lọc nhanh chỉ nhận phép đo khớp cả family và model bắt buộc (kiểm tra tệp, probe=False). Cache lỗi đi qua luồng phân tích mới có guard hiện hữu; cancel, xung đột và lỗi ghi dừng tác vụ. Không inference album 844.
- RED pa1-refilter-red: 1 PASS / 1 FAIL, exit 1; fast path nhận sidecar thay đổi. GREEN pa1-refilter-green: 2 PASS, exit 0. pa1-refilter-regression: 52 PASS, exit 0.
- Review độc lập phát hiện cancel/rollback đi nhầm nhánh phân tích lại và thiếu kiểm tra model ngoài face. pa1-refilter-review-red: 3 FAIL, exit 1. pa1-refilter-review-green: 66 PASS exit 0, 20.750s, không còn PID con. JUnit, inventory và receipt trong campaign runs/ cùng tên. Bao phủ source confirmation, fast dispatch, cached/raw/evidence/snapshot replay, transaction/freshness, queue và retouch workflow hiện hữu. Hồi quy nguồn ghép trong PA1 xác minh donor pin độc lập; cặp chính xác mới và retouch đầy đủ qua refilter vẫn thuộc Task 2.1.
- Kiểm tra Git diff với cr-at-eol cho hai file CRLF hiện hữu. SHA256 EXE đang dùng 156C4890A9B63FBFB0FB5477D80033DC1D97CA6A1985AB56C34A6A3BB3DF9326. pip check sạch.
- Next: phần độc lập Task 1.7, lifecycle diagnostic Task 4.4, Task 5.5 candidate. G5 sample_013 BODY CONFIRMED vẫn BLOCKED, giữ balanced; không mở full 844.

## Task 1.7 - Ngưỡng G4 và primitive hình học kiểm chứng độc lập

- Bảng strict/balanced/compact và tỉ lệ near đúng spec. Bằng chứng affine ảnh upright: ORB trước, tối đa một SIFT fallback, bounded keypoints, RANSAC, inlier/reprojection, overlap hai chiều, framing protection và cancel. Chưa nối vào membership hoặc quyết định ảnh.
- RED rev2-independent-red (26 FAIL tổng, trong đó 10 G4). GREEN rev2-independent-green (97 PASS, gồm 10 G4 và hồi quy burst/moment/rank/G5). Review độc lập và kiểm tra OpenCV pinned trên fixture ảnh tổng hợp.
- BLOCKED: đối sánh chủ thể/ROI đã căn chỉnh, policy hợp nhất, audit đối xứng, complete-link mới và preset thực tế còn thiếu. sample_013 thiếu BODY CONFIRMED. Balanced giữ như đã duyệt. Task 1.8 và freeze chất lượng chưa đạt.

## Task 2.1 - Tra cứu đối tác nguồn ghép theo kế hoạch đã lưu

- Kế hoạch retouch xác định đúng thành viên nguồn ghép; ảnh cùng cảnh hoặc pin độc lập không bị đưa vào thao tác review theo nhóm. Đổi fixture legacy thành kế hoạch có assignment thật, thêm ca không có assignment.
- RED rev2-independent-red (2 FAIL G6). GREEN rev2-independent-green (97 PASS tổng); rev2-merge-scope-regression (29 PASS exit 0, 13.219s) gồm retouch, undo/bulk, detail comparison và review queue.
- BLOCKED: tạo cặp thủ công mới, UI, persistence hai chiều và undo/redo của thao tác Giữ cả 2 vẫn chưa nghiệm thu. Không coi ledger này là G6 PASS.

## Task 5.2 - Công cụ so sánh có xác minh receipt

- So sánh theo membership và source family, receipt actual exit/hash/identity, canonical grouping/representative, manual/merge, n_OK, quota, churn, cache và độ phủ nhãn. Baseline lịch sử LIMITED; không suy ra timing có thể so sánh khi thiếu provenance.
- RED rev2-independent-red (14 FAIL vì thiếu công cụ). GREEN rev2-independent-green (97 PASS tổng, gồm 14 ca comparator và 10 ca evaluator/wrapper liên quan theo inventory). Trace `runs/<name>/receipt.json` và JUnit của campaign gốc.
- Full 844 chưa được phép theo prerequisite freeze; không có std-cold, cautious-reclassify, std-warm mới. Tiếp tục Task 4.1 độc lập và candidate G12 chỉ để kiểm thử.

## Task 4.1 - Khóa raw observation theo nội dung

- Khóa yêu cầu đầy đủ ảnh chính và companion được xác định trước, SHA-256 hợp lệ, schema/provider/model/preprocess/settings. Đổi đường dẫn hay thứ tự companion không đổi key; đổi bytes cùng size/mtime hoặc đổi thành phần family làm miss. Chưa lưu payload hoặc đọc cache trong production.
- RED rev2-observation-key-red: 19 FAIL exit 1, module chưa có. GREEN rev2-observation-key-green: 50 PASS actual exit 0, 3.796s, không PID con. Inventory có key, checkpoint, raw/cache reclassify, evidence, persistence, phash và streaming.
- BLOCKED: namespace SQLite/LRU/checksum, payload allowlist/restore, force_cold và parity chờ hợp đồng raw 1.7. Không dùng raw cache mới cho các ảnh thật.

## Task 4.4 - Chẩn đoán thoát tiến trình bằng ảnh tổng hợp

- Hai lượt độc lập 24 JPEG tổng hợp, offscreen, profile mới, snapshot [private-id]: stub exit tự nhiên 0/17.375s và model pin exit tự nhiên 0/35.375s, nguồn giữ SHA, không PID con. Native comparator 56 adapter calls, chỉ 1 face/parser row, không pose/group. So sánh hạn chế vì khác data, SHA và nhánh evaluator; kết quả chưa giải thích treo ở ảnh thật.
- Receipts ở %USERPROFILE%/Documents/ChatGPT/Culling-Project/lifecycle-probe/runs/{stub-24,native-24}/receipt.json. Gate g07-clean-exit-real vẫn BLOCKED.

## Task 5.1 / 5.5 - Inventory và nguyên nhân build lần đầu

- rev2-inventory-pa1: collect-only 1176 node IDs exit 0. Chưa phải full candidate verdict.
- build-candidate-pa1: PyInstaller tạo EXE và archive payload hợp lệ, wrapper FAIL exit 1 tại Authenticode. Tái hiện Windows PowerShell 5 autoload Microsoft.PowerShell.Security của PowerShell 7 theo PSModulePath kế thừa. Bỏ PSModulePath ở process launcher cho path mặc định tái hiện NotSigned exit 0. Không đổi policy hoặc package source. Retry ở dist mới.
- Next: build riêng từ HEAD chứa các phần đã qua test; G5/G7/D10 và freeze 844 chưa đạt.

## Task 5.1, 5.5–5.7 - Candidate xác minh và bàn giao

- Source EXE d83cc5f79eed682bc48c6e0d3527c3f6552c8056. build-candidate-rev2 PASS exit 0, 132.953s, 0 PID con. Candidate SHA-256 92af6ac51a4609b5d7842b625b3a854bb2dfb622dc3535912d37a4d882ea6072, 163405516 byte, Authenticode NotSigned. candidate-provenance.json xác minh 8 sidecar, 5 asset bundled, dependency lock và bản relocated. EXE gốc khớp [private-digest].
- rev2-source-full: 1209 test đã chạy, 1198 PASS, 7 FAIL, 4 SKIP, thêm 11 exact OUT_OF_SCOPE từ 1220 node. Exit 1/278.031s, không còn PID. rev2-failure-checkpoint-e157 tái hiện toàn bộ 7 FAIL trên snapshot [private-id]. Full suite vẫn FAIL, không sửa các assertion legacy. Task 5.1 quality freeze chưa đạt.
- PA1 pa1-persisted-result-delta PASS exit 0, 2.937s. Xác nhận thực sự thay đổi DARK_IMAGE giữa hai snapshot giữ nguyên run_id. Commit bàn giao chỉ sửa test và ledger sau source build.
- Native idle startup + clean close PASS exit 0 cho native-rev2-startup-close (9.625s) và native-rev2-startup-close-125 (9.063s, Qt scale yêu cầu 1.25), đúng EXE, UIA thấy Duyệt thư mục…, cả bootloader và renderer exit 0. One-JPEG native FAIL ở hộp chọn thư mục với UIA, cả hai lượt thoát sạch và giữ SHA fixture. Full native E2E và lifecycle ảnh thật chưa đủ evidence.
- Báo cáo campaign REPORT.md. handoff-rev2 lưu spec/plan/ledger và receipt tham chiếu. Candidate RELEASE NOT APPROVED. Next: G5/sample_013, G4/D10/raw cache, lifecycle ảnh thật, freeze và ba lượt 844 trong giới hạn.

## Task 1.6 tiếp theo - sample_013 BODY CONFIRMED có bằng chứng độc lập

- Base e05d8cc, GitHub xác minh khớp trước khi sửa. Truy dấu: pose bbox [0.83395,0.42164,0.14756,0.42249], area 0.06234262, cách mép phải 0.01849, vai trò SEPARATED_PERIPHERAL_PERSON. Landmark vượt biên cũ không đạt visibility/presence. g05-torso-association xác nhận thành phần da/quần áo chứa tâm vai (249,135), 349 pixel da, 1211 pixel quần áo, 48 pixel sát mép phải.
- Ruling: dùng parser đã pin tối đa một lần trên ảnh có pose đo được sát mép ngang và thiếu bằng chứng pose cut. Thành phần liên thông xác nhận tiếp xúc thật ở các hàng trong ROI thân, gắn duy nhất với một tâm pose và tách các anchor được chọn. Dùng ngưỡng sinh học 5% từ spike cũ. Mask là dấu hiệu độc lập cho BODY pose, không trở thành SEGMENT verdict. Giữ .02/.03/.005, role, manual, merge, quota và reason theo plan. Runtime dùng đúng bytes parser đã kiểm hash, hủy trước lượt bổ sung, invalidate schema/parser/checkpoint khi replay.
- RED g05-body-mask-red 11 FAIL, review RED optional 1, boundary 2, provider 2. Review độc lập bắt được đường nối chạm biên ngoài dải pose và nguy cơ hash→load. g05-body-mask-final gặp test spy thiếu tham số; sửa fixture. g05-body-mask-final-verified 98 PASS exit 0. Inventory bao gồm edge/segment/policy/quota, reclassify, checkpoint, PA1 và người được ghim.
- g05-early-real-body-mask: chạy mới đúng 3 ca + 20 đối chứng, 47.890 giây, exit 0 tự nhiên, không PID con. sample_013 BODY CONFIRMED → REJECT EDGE_INTRUDER. sample_010 FACE CONFIRMED → REJECT EDGE_INTRUDER. sample_011 KEEP. Không có CONFIRMED trong 20 đối chứng đề xuất. JSON chất lượng lưu NOT_VERIFIED vì nhãn gold chưa xác nhận. Sau siết rào chắn, g05-body-mask-boundary-replay2 PASS exit 0, xác thực lại SHA 23 source family, chỉ đo lại parser trên một ảnh đủ điều kiện. Lượt replay trước giữ FAIL do fixture tái dựng thiếu trường eye_status/face_count. Không chạy 844.
- Next: G4 policy/complete-link và D10, 4.1 storage/codec, 4.4 lifecycle và freeze. G5 hai ca mục tiêu đã xác minh. Chưa có quality freeze hoặc release acceptance.

## Task 1.7 - Policy có phiên bản, complete-link và đối chiếu 41 ảnh

- Base c725c78. G4 v1 có một authority: source family trước, identity chủ thể đo được, ORB/SIFT và ROI đã căn chỉnh, chênh lệch theo preset, bảo vệ cử chỉ đã xác minh. Mắt nhắm do lỗi thông thường không tự giữ ảnh dư. Không gộp bằng thời gian hoặc hình học hậu cảnh. Audit hai chiều tối đa 8 cạnh mỗi asset, giữ thứ tự transform, tách khỏi phép quyết định complete-link. Cờ phiên bản rõ ràng kèm cửa sổ 3 s cho preset v1; snapshot cũ và off dùng đường cũ.
- RED g04-authority-red, g04-pair-audit-red, g04-profile-marker-red, g04-preset-manifest-path-red, g04-pair-coverage-red. Primitive ROI review thêm lỗi bounds out-of-frame trong scratch. Regression g04-unified-geometry-final 135 PASS exit 0, 10.000s, không PID con. Receipt chứa inventory G4, burst, moments, rank, profiles, G5, dispatch và queue.
- g04-approved-preset-comparison FAIL ở bước kiểm manifest trước inference vì nhãn có basename còn subset có đường dẫn 1/. Thêm bind duy nhất theo manifest và regression. g04-approved-preset-comparison-verified chạy đúng 41 ảnh một lần, 19 cặp SAME + 9 DIFFERENT đề xuất, 0 nhãn owner. Exit 0 tự nhiên/85.094s, đo 68.442s, replay 0 inference. Legacy 13/19 SAME cùng bộ và một keeper, gộp 1/9 DIFFERENT. Strict/balanced/compact đều 1/19 SAME cùng bộ và một keeper, gộp 0/9 DIFFERENT. Balanced: 15 cặp SAME hình học xác minh nhưng thiếu bằng chứng hành động/ROI đủ mạnh, 2 thiếu correspondence, 2 REPLACEABLE (một ca không có keeper đủ điều kiện). Audit mới ghi rõ thiếu joint/ROI và ngân sách SIFT.
- Ruling: v1 giữ opt-in đánh giá, chưa đổi default pipeline. Mục tiêu giảm ảnh dư chưa đạt, nhãn đề xuất không đủ chốt quality. Không chỉnh ngưỡng hoặc chạy lại 41 chỉ để lấy số mới sau bổ sung telemetry. Task 1.8 quality freeze còn mở. Không chạy 844.

## Task 4.4 - Tái hiện synthetic dày và chuẩn bị đo wait-chain

- Cùng 24 JPEG tổng hợp, có 8 scene x 3 ảnh. Fixture inject mặt/thân/semantic sau adapter giữ 24 bản ghi và thoát tự nhiên 0 ở 32.390s. Lượt có cùng model/pixels nhưng không inject thoát tự nhiên 0 ở 29.828s; không PID con, SHA nguồn khớp, chưa tái hiện mật độ DINO/render của tập ảnh thật. Receipts trong workspace lifecycle-probe/runs/native-dense-injected và native-dense-comparator.
- qa_wait_chain.py đã đo được wait process/PID con trên tiến trình tổng hợp thuộc QA. Lần tiếp theo cần kiểm tra đúng tập 24 đã duyệt để đối chiếu actual exit của Qt dưới tải trên HEAD mới, có giới hạn thời gian. G7 lifecycle ảnh thật chưa được xác minh.

## Task 4.4 - Khắc phục treo tiến trình Windows sau lưu kết quả

- Base c6949db. Tái hiện đúng tập 24 ảnh ở g07-focused-clean-exit-c694. Lưu đủ 24, GUI close true, analysis 47.273s. Process một thread vẫn chờ đến watchdog TIMEOUT 300.219s, exit 15, không còn PID sau dọn QA.
- Bằng chứng đọc wait-chain theo pid/create_time ghi wait-chain-after-result.json. Xét context Windows x64 của chính tiến trình QA ghi qa-owned-native-stack.json. RIP ntdll ZwWaitForSingleObject+20. Các địa chỉ stack khả dĩ có WaitForSingleObjectEx, AMD OpenCL clFinish+161, cv2.pyd. Đây là stack scan, không phải unwind frames. Không đưa dump vào bộ bàn giao.
- Kiểm soát một biến với OPENCV_OPENCL_RUNTIME=disabled chỉ trong process QA. OpenCV 5.1.0 haveOpenCL/useOpenCL từ True/True thành False/False. g07-controlled-no-opencl PASS exit tự nhiên 0/52.500s, 24 kết quả. diagnostic-opencl-parity.json không thấy khác biệt status/outcome/final_reason/set/rep/source family/edge giữa ảnh ra trước treo và ảnh ra CPU. Win default được chọn trước import cv2; giữ override env được đặt rõ ràng.
- RED g07-opencv-runtime-red thất bại đúng mặc định cũ. GREEN g07-opencv-runtime-regression 90 PASS exit 0, gồm fresh interpreter, cooperative model shutdown, preview/detail, history, G5 và ROI. Không đặt env thử nghiệm trong g07-product-cpu-clean-exit: PASS exit tự nhiên 0/50.344s, analysis 45.618s, 24 đủ số, cùng set/reason/representative, không PID còn lại.
- Task 4.4 blocker thoát dưới tải trên tập 24 đã xử lý và xác minh trên source Windows. Bench 844 và native candidate E2E mới vẫn mở. Tiếp tục pending pair D10, raw observation storage/codec và làm rõ coverage G4 qua nhãn/đo kiểm, không chạy 844 trước freeze.

## Task 4.1 - Payload raw observation và replay có xác minh nguồn

- Base d93e749. Codec allowlist giữ số đo raw của ảnh, mặt, pose/tay, semantic và ROI. Khôi phục dùng fresh asset và decision theo SHA-256 của ảnh chính cùng tất cả companion. Từ chối nguồn lỗi/retry, thiếu ROI bắt buộc, payload sai schema và trạng thái chỉnh sửa lẫn vào raw. Không chép khóa tay, nhóm/rank, kết quả policy, merge, vai trò hay eye verdict từ phiên cũ.
- RED g07-raw-observation-codec-red 2 FAIL đúng module chưa có. GREEN g07-raw-observation-codec-green1 24 PASS. Regression g07-raw-observation-codec-regression2 54 PASS exit 0. Lượt regression1 exit 4 do chọn nhầm tên file test.
- g07-raw-observation-24-replay2 PASS actual exit 0. Copy riêng cơ sở dữ liệu checkpoint đã lưu từ g07-product-cpu-clean-exit, xác minh lại SHA 24 source family, round-trip 24/24, 0 inference. So lại replay Standard và Cautious qua cùng reclassifier: 0 khác biệt ở decision, eye status, policy result, burst, subject context và edge evidence. DB/WAL gốc giữ SHA. Replay1 đã dừng trước đọc vì phát hiện WAL; replay2 snapshot cả DB/WAL.
- Đây là codec độc lập. Production scan chưa đọc/ghi namespace mới, chưa có force_cold end-to-end hay phép đo cold/warm trên 844.

## Đối chiếu bằng chứng hiện có của G2 và G3

- g07-product-cpu-clean-exit dùng đúng membership của g02-picture-subset, hoàn tất 24 ảnh rồi thoát tự nhiên. Vẫn thiếu bằng chứng đủ mạnh cho nhãn PICTURED, đặc biệt ảnh in toàn thân và người thật đứng yên được owner xác nhận.
- Snapshot g05-early-real-body-mask có một ROI EYES_CLOSED của face-0 hợp lệ/được chọn trên sample_013, box [0.49486301, 0.39383562, 0.02853881, 0.04794521] khớp box face đã đo. EDGE_INTRUDER giữ quyền quyết định cuối. 24 ảnh G2 và 20 đối chứng G2.1 không có ROI lỗi chủ thể phát sinh trong policy. Đây là đối chiếu ảnh thật đã đo, chưa xác nhận G3 về BLUR, exposure/motion/occlusion hay native overlay.

## Task 2.1 - D10 Giữ cả 2 (Nguồn ghép)

- Nút trong so sánh chi tiết lưu đúng hai ID nguồn ghép trong một giao dịch review, không tạo gán vùng mặt. Worker xác minh SHA của cả hai source family trước lưu và redo. Lúc commit kiểm tra lại phiên/nguồn/generation và revision; ngăn yêu cầu chồng lên cặp/kế hoạch hoặc ghi đè khóa Bỏ. D10 lặp đúng cặp trả 0. ReviewHistory lưu before/after với batch/run, cùng giao dịch ghi override và retouch.
- Undo/redo, refilter và reopen giữ cặp đối xứng; relink dùng đường dẫn mới đã xác minh. Ghép chỉnh tay có thể dùng đúng hai ảnh trong cặp. Giữ/Bỏ có chủ ý trên ảnh thuộc cặp đã lưu vẫn đi qua quy tắc cặp hiện có; Space khi focus nút so sánh chỉ thao tác lên ảnh đang xem theo luồng D9/D11.
- RED g06-pending-pair-red (3 FAIL), g06-pending-pair-ui-red2 (2 FAIL, 4 PASS), g06-pending-pair-boundaries-red (2 FAIL, 7 PASS). g06-pending-pair-final 57 PASS actual exit 0 trong 18.89s, 0 PID tồn dư. Có giao dịch rollback, stale hash, redo/relink, xóa run cascade, focus Space và hồi quy ghép G6. Native candidate/Windows UIA chưa chạy lại sau phần này.

## Task 4.1 - Namespace SQLite cho cache raw

- raw_observations_v1 dùng cùng DB, checksum ràng buộc key + UTF-8 payload và strict canonical JSON. LRU bền qua reopen, tối đa 10.000 hàng hoặc 512 MiB payload; giữ những key caller đang pin. Upsert/eviction cùng giao dịch. Quá giới hạn, hủy và lỗi write rollback. Checkpoint retry và vector cache giữ API cũ.
- g07-observation-store-official-red xác nhận 11 ca store thiếu namespace/API. g07-observation-store-final 69 PASS actual exit 0, gồm cache sang context mới, ghi/đọc qua codec thật, sửa companion, không lưu technical failure, LRU/checksum, UTF-8 và cancellation. Task còn wiring nhánh production/force_cold, metrics và parity end-to-end; chưa chạy 844.

## Task 1.8 - Tích hợp vai trò, ROI, nhóm và quota

- g11-core-integration-verified 157 PASS actual exit 0. Fixture tổng hợp gọi DuplicateService.apply_groups, role/subject/edge và rank/quota thật. Chỉ inject verdict cặp để tạo liên kết A–B/B–C cùng cặp A–C khác. Kiểm tra complete-link, một ảnh đại diện sạch, BODY edge REJECT, PRIMARY BLUR REJECT với ROI đúng, hai nguồn ghép khóa giữ và Standard cấp đúng 1/10 lượt review yếu. Lượt đầu fixture chỉ có mắt không đủ tín hiệu nên không phát sinh ưu tiên; fixture cuối thêm tín hiệu cạnh SUSPECT có ROI và giữ assertion quota.
- Bảy regression từ full suite/baseline vẫn mở. Bốn biến thể representative có lock đúng nhưng fixture thiếu face evidence nên TECHNICAL; một test D19 giữ QPersistentModelIndex qua reorder hiện bỏ/chèn hàng; một test relink bấm nút đã disable trước khi nguồn biến mất; một fake face detector chỉ có hai trả lời trong khi pipeline có pass toàn khung thứ ba. Giữ nguyên các test này và verdict full-suite trước.
- Kết quả tập trung xác minh các ràng buộc policy khi verdict cặp đã đo, còn mục tiêu thực trên 41 ảnh và owner labels ở Task 1.7, ảnh in/ROI và native E2E. Task 1.8/5.1 chưa đủ freeze.

## Task 4.1 - Nối raw cache vào luồng phân tích và force_cold

- Worker dùng SHA-256 của đủ ảnh chính và tệp đi kèm, chữ ký provider/model/preprocess đã preflight, và cấu hình ảnh hưởng đến phép đo. Một cache hit dựng lại phân loại và nhóm theo cài đặt hiện tại. Lượt warm tường minh đợi manifest đầy đủ trước khi tra cache. Nếu bằng chứng nạp ở pha tạm có thành viên nguồn mới, luồng phân tích kiểm tra lại theo bộ tệp hoàn chỉnh. Tùy chọn force_cold bỏ qua cache đo thô, checkpoint retry và vector lưu từ lượt trước.
- g07-runtime-warm-red và g07-runtime-stream-family-red tái hiện lỗi thiếu nhánh cache và lookup thêm trên bộ tệp chưa đầy đủ. g07-runtime-late-companion-verified 1 PASS và g07-runtime-cache-regression-verified 124 PASS, cả hai actual exit 0, 0 PID tồn dư và cùng source digest [private-digest].
- Fixture tổng hợp xác minh late companion, cold/warm, đổi ID/đường dẫn, đổi nội dung companion giữ nguyên kích thước/mtime và đổi model digest. Chưa chạy 844; benchmark trên album và kiểm thử Windows native vẫn mở.

## Task 1.7 - Phân biệt nhắm mắt và bằng chứng pose thiếu joint

- Đọc variant-pairs.json g04-approved-preset-comparison-verified: 15/19 cặp SAME đề xuất đã có ORB và correspondence nhưng unresolved; 13/15 không ghi region change. Artifact cũ chưa lưu coverage_gaps hoặc phép đo thô, nên không quy nguyên nhân cho từng cặp ảnh thật.
- Tái hiện tổng hợp hai lỗi. OPEN/CLOSED thông thường bỏ cả EAR và eyeSquint, vẫn đo nụ cười, xoay/ngẩng đầu và nhắm mắt có chủ ý. Joint còn nhìn thấy xác lập cận dưới của chênh lệch; chỉ xác nhận DISTINCT với vùng ảnh đo độc lập, joint thiếu vẫn chặn REPLACEABLE. Giữ nguyên mọi ngưỡng và preset.
- g04-evidence-corrections-red 3 FAIL, 12 PASS. g04-evidence-corrections-verified 91 PASS actual exit 0. Chưa chạy lại 41 ảnh, chưa xác nhận cải thiện thực tế. Mặc định hiện hành và balanced giữ nguyên.

## Task 5.6 - Khôi phục luồng mở thư mục trên candidate cũ

- native-rev2-one-jpeg-folder-recovery dùng EXE riêng d83cc5f SHA-256 92af6ac51a4609b5d7842b625b3a854bb2dfb622dc3535912d37a4d882ea6072 với profile QA mới và một JPEG tổng hợp. Chọn đúng source qua SelectionItemPattern, xác nhận qua native IDOK của hộp thoại cùng PID và đọc lại chính xác đường dẫn trước Phân tích.
- PASS actual exit 0 sau 23.703s, bốn PID được theo dõi thoát 0, SQLite có đúng một ảnh OK đúng SHA-256 sau đóng, fixture/EXE giữ hash. Đây là chẩn đoán một JPEG trên build cũ; E2E đầy đủ, candidate build mới và hai scale cho các luồng khác vẫn mở.

## Task 4.1 - Xác minh model provenance lúc chạy và khi lọc lại

- Lượt V5 giữ raw rows mới trong SQLite TEMP của worker và chỉ publish nguyên tử sau khi xác minh lại model/provider/preprocess cuối lượt. Lỗi model hoặc hủy trước publish giữ nguyên cache đã xác minh; không thêm DB thứ hai. Chữ ký cũng tham gia exact checkpoint context nơi có hỗ trợ raw cache, để bản ghi retry cũ không được nhận diện nhầm là phép đo hiện tại.
- Snapshot V5 lưu chữ ký sau postflight. Lọc lại so SHA và cấu hình đã lưu với model hiện tại mà không load/inference; nếu chữ ký lệch thì bỏ bằng chứng pose/ROI/edge cũ và giữ khóa thủ công. Lọc lại nhanh nghiêm ngặt yêu cầu chữ ký với pose V5 có version; lịch sử cũ vẫn mở bình thường.
- g07-saved-model-provenance-red 5 FAIL do chữ ký chưa được kiểm tra, g07-postflight-staging-red 2 FAIL do ghi chưa được giữ chờ và exact context không đổi, g07-strict-refilter-unsigned-red 1 FAIL do pose chưa ký được chấp nhận. g07-model-provenance-final 101 PASS actual exit 0. Review độc lập xác định ghi raw quá sớm, exact retry của pair conflict và thiếu chữ ký trên phiên cũ; đã thêm regression cho các đường này. Không chạy 844.
- Review lần hai tái hiện DB chính bị khóa bởi giao dịch TEMP dùng BEGIN IMMEDIATE, receipt g07-temp-shared-writer-red 1 FAIL với database is locked. Ghi TEMP dùng deferred BEGIN, publish dùng hủy không chờ pause trong giao dịch. g07-model-provenance-post-review 104 PASS actual exit 0, gồm writer độc lập, late companion, cancel, model và ổn định worker.

## Task 5.6 - Trình xác minh receipt native theo từng scale

- tools/eval/verify_v5_smoke.py kiểm wrapper/child exit, identity candidate/đường dẫn và PID dựa trên create time, checksum model/ảnh nằm trong subset, profile cách ly, PNG và các tác vụ UIA cần có, ảnh COPY và SQLite đã đóng. Một receipt quy định đúng một scale 100% hoặc 125%. Các receipt chỉ startup hay một JPEG tổng hợp không đạt hợp đồng full-acceptance.
- g12-native-receipt-contract-red 18 FAIL do thiếu validator. g12-native-receipt-contract-verified 65 PASS actual exit 0. Test tổng hợp kiểm hợp đồng; collector đầy đủ và acceptance native thật vẫn cần thực hiện.

## Task 5.5/5.6 - Candidate 0cfc89d và native một JPEG

- build-candidate-v5-0cfc89d PASS actual exit 0 sau 139.547s. Candidate SHA-256 14254a5a570c96485a10a2e2ab3dd39cc4a2a60a3c282574e0631fe36dfa0bd4, 163471086 byte, Authenticode NotSigned, exact source [private-id]. pip check PASS. Bản relocated kiểm 8 sidecar, 5 asset bundled và dependency lock.
- native-v5-0cfc89d-one-jpeg-100 và -125 PASS actual exit 0, 24.281s/24.203s, 4 PID mỗi lượt thoát 0. UIA chọn đúng source và SQLite giữ một JPEG OK đúng SHA sau close. Hai receipt raw-state-100-verified và raw-state-125-verified xác minh raw cache key, payload checksum và chữ ký model sau đóng. Lượt raw-state-100 đầu FAIL do script kiểm đọc sai nhánh fingerprint trong JSON; không chạy lại analysis.
- Giữ trạng thái RELEASE NOT APPROVED. Native COPY và các luồng E2E đầy đủ chưa đạt. Không thay EXE đang dùng, không chạy 844.

## Task 0.2/5.1 - Windows heartbeat khi có tiến trình đọc

- rev2-source-full-0cfc89d INCOMPLETE sau 121.031s do PermissionError ở lần thay heartbeat JSON. Không JUnit và không coi exit null là lỗi sản phẩm. File heartbeat.json.partial của tick 120s tồn tại còn bản trước ở tick 110s; QA đã thu dọn đúng cây PID.
- g00-atomic-heartbeat-sharing-red tái hiện WinError 5 bằng Win32 handle đọc heartbeat không có FILE_SHARE_DELETE. Ghi JSON vẫn fsync và atomic replace; retry tối đa 0.95s chỉ với Windows access/sharing/lock violation. g00-atomic-heartbeat-sharing-verified 57 PASS actual exit 0. Tiếp tục source suite dùng lại đúng inventory và OUT_OF_SCOPE, giữ riêng receipt thất bại.

## Task 5.4 - Đo lần vẽ và thao tác đầu tiên khi mở lịch sử

- tools/eval/reopen_time.py chỉ dùng clone profile của Standard cold có receipt, identity và SHA khớp. Trong tiến trình Qt mới, đo từ reopen tới đúng run/generation, đợi thumbnail thực sự vẽ, chọn một ảnh đang thấy bằng QTest rồi đo đóng worker/catalog. Xác minh parent profile giữ nguyên và không khởi động analysis. Mục tiêu dưới 3s chỉ đánh giá trên clone của album 844 đã freeze.
- g12-history-reopen-perf-red 2 FAIL/7 ERROR vì thiếu tool. g12-history-reopen-perf-verified 34 PASS actual exit 0, gồm 9 ca tool và hai tiến trình mới cho synthetic viewport/chặn ảnh stale. g12-history-reopen-view-regression 15 PASS actual exit 0. Lượt combined scratch trước đó gặp 0xC0000409, lưu là non-PASS; official chạy thành hai tiến trình QA riêng. Chưa xác minh chỉ tiêu 844.

## Task 5.3 - Đo lại tập G4 sau sửa eyeSquint và joint

- g04-post-correction-focused-41 PASS actual exit 0 trong 85.625s, đúng 41 ảnh đã duyệt, đo một lượt 68.958s và replay ba preset không inference. Báo cáo chất lượng NOT_VERIFIED với 0 nhãn owner. Strict/balanced/compact vẫn 1/19 SAME một keeper và 0/9 DIFFERENT gộp; reference v0 13/19 và 1/9.
- Balanced có 15 SAME AMBIGUOUS đã đo geometry và correspondence, 2 thiếu correspondence, 2 REPLACEABLE. Coverage mới có 13 body gap với ROI pixels đã khớp; thiếu joint 13 ở 12 quan sát và joint 15 ở 7. Trong bốn cặp trọng điểm, chỉ sample_014/76 replaceable và còn một keeper; sample_002/25 thiếu correspondence; sample_015/53 và sample_009/93 thiếu bằng chứng action. Không hạ ngưỡng hoặc đổi mặc định. Không đo lại lần nữa chỉ để lấy số.

## Task 5.1/5.6 - Luồng tích hợp G11 và native COPY đầu tiên

- g11-e2e-synthetic-verified-first 3 PASS. g11-e2e-source-verified 57 PASS actual exit 0. Qt phân tích ba JPEG tổng hợp và XMP khác root với model adapter fixture, ghim đúng A/B, undo/redo, refilter cùng run_id không thêm inference, reopen đã vẽ, thực thi COPY thật qua TaskManager và đối chiếu đúng tệp/byte, đóng worker. Kiểm cả stale XMP và model trước refilter. Scratch sandbox chặn file I/O COPY; Windows QA chính thức chạy được.
- native-v5-0cfc89d-copy-jpeg-100 PASS actual exit 0 trong 27.625s, candidate 0cfc89d. Một JPEG tổng hợp KEEP đã COPY qua UIA, journal COMMITTED, kiểm SHA nguồn/đích sau khi đóng. Đây là một luồng, chưa đủ full-acceptance hoặc thay đổi trạng thái release.

## Task 5.1 - Full suite và sửa lỗi chuyển từ live sang phiên lưu

- rev2-source-full-e5fc897 hoàn tất exit 1 sau 293.282s, 1321 PASS, 11 FAIL, 4 SKIP, 11 OUT_OF_SCOPE theo chính xác inventory cũ. Bảy FAIL trùng rev2-source-full, bốn FAIL mới ở detail live/saved và source-confirmation/refilter. Không có crash/hang hay PID còn lại.
- g11-q2-focus-red tái hiện đúng bốn ca. Single-photo review cho phép giữ thao tác đã nhấn khi cùng analysis generation vừa được cấp run_id; vẫn kiểm tra generation, source và run ID đã có. D10 vẫn chỉ dùng đúng phiên đã lưu. Lọc lại yêu cầu provenance với pose thực sự đã đo hoặc còn dữ liệu chủ thể; snapshot pose UNAVAILABLE không bị xem là chứa pose cũ, nên tiếp tục xác minh model hiện hành/các kiểm tra rollback cũ.
- g11-q2-focus-green 53 PASS actual exit 0, gồm cả bốn lỗi mới, D10, stale model/XMP và phiên lưu. Không sửa test cũ. Full suite trên bản sửa chưa có receipt, source chưa freeze.
- Review độc lập xác định snapshot V5 có pose hoặc people với schema cũ vẫn được downstream đọc. g11-unsigned-legacy-pose-red 2 FAIL/1 PASS; áp chữ ký khi có pose thực sự dù không có version. g11-q2-focus-final 68 PASS actual exit 0 gồm bốn lỗi mới, pose unsigned cũ/partial và checkpoint. Phiên chỉ chứa pose UNAVAILABLE và không còn people vẫn qua kiểm tra model hiện hành.
- Native COPY ở cấu hình 125% trên build 0cfc89d cũng PASS actual exit 0 trong 27.469s. Cả hai scale ghi journal COMMITTED, hash nguồn/đích giống nhau, persisted notification được đối chiếu sau đóng. Candidate chỉ dành cho kiểm thử.

## Task 5.1 - Đối chiếu baseline và xác minh lại ca raw cache

- rev2-source-full-797e906 exit 1 sau 301.656s với 1327 PASS, 7 FAIL, 4 SKIP. Bốn lỗi từ e5fc897 đã qua. Bảy node lỗi giống chính xác baseline rev2-source-full, không còn PID.
- Bảy node gồm bốn tình huống khóa Giữ dùng fixture thiếu phép đo mặt nên policy kỹ thuật có ưu tiên; một kỳ vọng vị trí hàng cố định xung đột D19; một thao tác Relink trên nút chưa được bật; một fixture detector thiếu kết quả cho full-frame fallback đã duyệt và giả định thứ tự crop cũ. g11-baseline-cropped-fallback-verified là thử nghiệm fixture chưa đạt (1 FAIL/33 PASS); thay đổi thử nghiệm đã được bỏ, giữ test cũ nguyên vẹn. Không đổi policy hoặc ngưỡng để làm xanh baseline.
- g07-runtime-late-companion-rerun-797e906 1 PASS và g07-runtime-cache-regression-rerun-797e906 135 PASS trên đúng danh sách file G7 cũ, actual exit 0 và không còn PID. 2f98f16 có trong lịch sử origin/v5/update.

## Task 5.6 - Collector native Windows và ảnh thử trong tập đã duyệt

- Starting source [private-id]. Thêm tools/eval/native_v5_smoke.ps1, tools/eval/native_v5_collect.py và tests/v5/test_g12_native_ingress.py. Collector đòi đúng wrapper native, hồ sơ mới, candidate đã relocate, SHA-256 EXE và sidecar, danh sách subset có nguồn khớp và ZIP helper có digest được kiểm. Chỉ sao chép một JPEG tới hồ sơ QA và chỉ xác nhận COPY sau khi kiểm đúng chế độ và đích.
- g12-native-ingress-product-red 13 FAIL do collector chưa có. g12-native-ingress-flow-verified 56 PASS; lượt focused trước đó thiếu import path được ghi FAIL riêng. Review độc lập chỉ ra trạng thái các bước có thể báo PASS khi postflight không khớp PID/SHA; g12-native-ingress-postflight-red ghi 1 FAIL, g12-native-ingress-postflight-verified ghi 57 PASS sau sửa. Test inventory gồm native ingress/receipt, QA wrapper và run-folder contract. PowerShell syntax qua parser.
- Hai lượt PowerShell native trên candidate 797e906 với JPEG duyệt 1/sample_016.JPG hoàn thành actual exit 0. native-v5-797e906-allowed-copy-100 trong 32.438s, -125 trong 32.406s. Mỗi lượt quan sát source picker, catalog đúng một ảnh, COPY COMMITTED, notification lưu sau đóng, source/destination cùng SHA-256 và 4 PID ứng dụng đều exit 0 tự nhiên. Hai lượt -allowed-copy-raw-100/-125 xác minh chỉ đọc cache và mô hình trong DB đã đóng.
- Chỉ năm bước chẩn đoán trên một ảnh được xác minh. Cả 21 tiêu chí native E2E vẫn cần bằng chứng. Không chạy lại ảnh sau sửa cách công bố trạng thái. QA lưu hash, gói helper và source có thể rebuild tại runs/build-candidate-v5-797e906/native-ingress-tooling; không lưu ảnh trong thư mục bàn giao tooling. Root EXE khớp SHA-256 baseline; album 844 chưa chạy. Candidate chưa được nghiệm thu.

## Task 5.1 - Giảm đường đi gây crash Qt khi mở chi tiết live

- rev2-source-full-native-ingress CRASH, Windows exit 3221225477 sau 158.078s, 1352 node đã collect, không JUnit, không còn PID. Baseline batch20 từng crash tại cùng test mở chi tiết live. Stack đi qua DetailOverlay.eventFilter, Windows Event 1000 và dump xác nhận Qt6Widgets.dll+0x113c4 trong QApplication::metaObject, cùng offset đã ghi ở ShellState. Mã src khớp 797e906 khi crash; chưa xác định sự kiện cụ thể nhận ở filter.
- g11-preview-overlay-crash-exact, -file-order, -neighbors lần lượt 1/8/19 PASS. g11-overlay-workspace-filter-red 1 FAIL xác nhận dialog cũ đăng ký filter lên workspace. Giữ lần căn khung đồng bộ khi mở, theo dõi thay đổi bounds trên GUI bằng timer của dialog, dừng timer khi ẩn/bắt đầu đóng. Giữ nguyên xử lý bấm ngoài, pan/zoom, trả focus và chờ worker.
- g11-overlay-workspace-check-1/2/3 đều 16 PASS và g11-overlay-workspace-related ghi 13 PASS, tất cả actual exit 0, không PID tồn dư. Test mới xác minh kích thước, vị trí và dừng timer. Review độc lập không phát hiện vấn đề cần sửa trong thay đổi. Chưa freeze source.
- rev2-source-full-overlay-lifecycle hoàn tất exit 1 sau 297.719s. 1342 PASS, 7 FAIL giống chính xác baseline, 4 SKIP, 11 OUT_OF_SCOPE giữ nguyên. Không mất node, không có FAIL mới và không PID tồn dư. Ca từng crash và 15 node bổ sung đều PASS. Delta lưu cạnh receipt. Bản sửa vòng đời d209049 đã push v5/update. Native E2E đầy đủ và freeze vẫn mở.

## Task 5.1 - Xác minh lại raw cache trên efe2c28

- `g07-runtime-late-companion-rerun-efe2c28` ghi 1 PASS khi XMP xuất hiện muộn. Lượt phân tích nhận ra nhóm tệp đã đổi. Lượt dùng cache đợi đủ nhóm, chỉ tra một bản ghi và không chạy thêm phép đo.
- `g07-runtime-cache-regression-rerun-efe2c28` ghi 135 PASS với đúng danh sách ca hồi quy G7 đã dùng trên 797e906. Cả hai lượt đều exit 0 và không còn PID con. Receipt và JUnit nằm trong thư mục `runs` của campaign QA V5.
- Chưa chạy album 844 ảnh. SHA-256 của EXE đang dùng vẫn là `[private-digest]`.

## Task 4.4/5.4 - Giải mã preview MPO có giới hạn và đo tới lần vẽ thật

- Qt trên Windows mở bản sao hồ sơ Standard đã đóng của 20 ảnh được duyệt. Cả 20 tệp có đuôi JPG và bộ giải mã nhận diện là MPO. QTest đo từ thao tác mở hoặc nhấn nút tới sự kiện vẽ ảnh có pixel. Xác nhận đúng SHA, cache hit/miss thật, cả hai khóa đã prefetch trước khi chuyển cặp, không khởi động phân tích và catalog giữ nguyên.
- `g07-bounded-mpo-preview-red` chứng minh bản cũ giải mã đủ 33.554.432 pixel cho MPO tổng hợp 8192×4096. Preview mới dùng draft trên khung JPEG chính của MPO, đổi riêng khóa cache của MPO đủ lớn sang v3, giữ EXIF/ICC và kết quả phân tích nguồn. Nén PNG mức 3 chỉ cho preview 1600 px. Sáu cặp phép đo nén giữ RGB SHA-256 và tăng kích thước PNG trung vị 3,95%.
- `g07-preview-final-disk-regression` ghi 50 PASS, gồm cache cũ qua đọc lại từ đĩa, ảnh JPEG/MPO, hủy, worker và preview. `g07-runtime-cache-regression-after-preview` ghi 135 PASS. Hai lượt đều exit 0 với cùng source digest và không còn PID.
- `g12-detail-paint-mpo-png-final-100` / `-125` hoàn tất exit 0. Ảnh đơn MPO chưa cache giảm p95 từ 692,5/683,0 ms xuống 407,4/409,6 ms (3 ảnh mỗi mức). Cặp đã prefetch đạt p95 178,2/189,6 ms (6 cặp mỗi mức). Hai nút Vừa khung và Thu phóng đều dưới 100 ms p95 (15 lần mỗi nút ở mỗi mức). Ảnh đơn có cache còn vượt mục tiêu 150 ms, p95 229,7/240,0 ms (15 lần mỗi mức).
- Kết quả là phép đo mã nguồn Qt. Chưa xác minh mốc JPEG thường trên tập này, độ trễ của gói EXE mới hoặc mốc mở lịch sử album 844. EXE đang dùng giữ nguyên.


## Task 5.1 - Tiếp tục checkpoint 403f2b1 và phân loại thumbnail-coalesce

- Checkpoint thực tế: HEAD và origin/v5/update cùng 403f2b1; hai tracked file đang sửa là detail_dialog.py và test_g07_prefetch.py, bốn mục tài liệu untracked giữ nguyên. Source digest [private-digest] khớp run rev2-source-full-gallery-thumbnail-coalesce.
- Full run kết thúc tự nhiên exit 1 trong 304.407s: 1346 PASS, 7 FAIL, 4 SKIP, 11 OUT_OF_SCOPE. Cả bảy node FAIL giống rev2-source-full và rev2-source-full-overlay-lifecycle; không có regression mới hoặc crash/timeout trong run này. Giữ kết luận full-suite FAIL. Bốn fixture representative thiếu face evidence; một assertion persistent row không phù hợp sắp xếp D19; fixture relink bấm nút chưa bật; fake face detector thiếu lượt fallback. Không sửa assertion/fixture cũ để ép xanh.
- Root cause thumbnail riêng: gallery thumbnail đến khi main JPEG preview đang xác minh làm tăng generation và hủy cùng worker không cần thiết. Giữ worker khi source identity không đổi; nếu decode lớn thất bại và thumbnail mới đã đến, xác minh lại đúng fallback mới. Không thay source verification, stale generation, RAW hay quyết định culling.
- RED đã lưu g07-preview-late-gallery-thumbnail-red: hai ca decode thành công/thất bại đều FAIL. GREEN/regression g07-preview-late-gallery-thumbnail-regression: 63 PASS. Lượt tiếp tục mới g07-thumbnail-resume-check-1, -check-2b, -check-3: mỗi lượt 7 PASS; g07-thumbnail-resume-regression-detached: 63 PASS/16.687s, tất cả actual exit 0 cùng source digest. Lượt -check-2 thiếu receipt do session Desktop Commander kết thúc khi lệnh dài còn chạy, giữ INCOMPLETE hạ tầng, không xem là product PASS. Chuyển launcher sang Start-Process có stdout/stderr riêng; wrapper vẫn sở hữu watchdog/heartbeat và PID QA.
- Ruling: không làm lại các task đã commit; khép thay đổi thumbnail bằng bằng chứng RED/GREEN và đối chiếu node IDs, giữ bảy lỗi nền nguyên trạng. Chi phí nếu phân loại sai: full-suite chưa thể là bảo chứng release; các lỗi vẫn được kê trong bàn giao.
- Ruling trước Task 5.2: công cụ warm phải dừng trước inference thật nếu thiếu cache; health probe tổng hợp vẫn chạy và được đếm riêng. Giữ balanced và trạng thái kích hoạt variant hiện hành, ghi version thật trong receipt; không tự đổi default để che G4.1 NOT VERIFIED. Đây là rào chắn QA trước lượt heavy, không thay kế hoạch ba lượt hay ngưỡng nghiệp vụ.


## Task 5.2 - Rào chắn không inference cho hai lượt nhẹ

- Base e950db9. Công cụ run_folder kiểm raw cache theo từng source family trước khi cho phép đường đo ảnh mới. Warm thiếu raw key/signature/row hoặc vector thì dừng NEEDS_INFERENCE; reclassify cũng chặn adapter ảnh thật trước khi chạy. Health probe thật vẫn chạy riêng; không đổi kết quả hoặc policy sản phẩm. Warm yêu cầu đủ tập file raw hit duy nhất và zero inference, không chỉ tổng hit.
- Frozen settings ghi đúng shipping Standard hard 10%, Cautious none, balanced, decision policy v1 và variant v0 hiện hành; không đổi default G4.1 đang NOT VERIFIED. Preflight và snapshot sau chạy được đối chiếu. Giới hạn chờ analysis dùng ngân sách wrapper 3600/1800 giây, dành 120 giây cho đóng/ghi bằng chứng; bỏ mốc nội bộ 2400s khiến một cold run còn tiến triển có thể bị hủy sớm. Có log phase và số lượng đo thật mỗi 10 giây.
- g12-light-no-inference-red bị lỗi import khi collect, không tính RED. Sau sửa bootstrap của test mới, g12-light-no-inference-red2 ghi 8 FAIL, trong đó năm ca đi đến raw/vector boundary chưa chặn. g12-light-no-inference-green 8 PASS. g12-light-no-inference-regression 166 PASS actual exit 0/21.141s, không PID tồn dư; gồm G00/G12, cache/model/edge và reclassify/worker. Không sửa test/assertion cũ.
- Ruling trước cold: review cuối phát hiện compare_runs chưa kiểm raw/pair/edge parity và quota_band đọc sai đường; kiểm soát này đang sửa test-first trước freeze. Review cũng phát hiện fallback một ảnh có thể ưu tiên mặt UNKNOWN sát mép hơn mặt VALID chính; cần RED/GREEN theo spec vai trò và chạy lại đúng nhóm 3+20 G2.1 trước cold. Đưa kiểm G2.1 này lên trước Task 5.2 để tránh tiêu tốn lượt heavy trên role chưa sửa; chất lượng/nhãn cuối vẫn ghi Task 5.3. Không đổi plan hoặc ngưỡng, không thêm full inference.


## Task 5.2 - So sánh evidence cold/warm và quota đúng nguồn

- Base 6e29f7f. Final review chứng minh số lượng, disposition và nhóm giống nhau chưa bảo đảm raw measurements còn nguyên. Comparator dùng các field của raw codec để đối chiếu mặt, pose, subject ROI/role/selection, edge và pair evidence khi cùng source/settings. Chênh lệch báo đúng file, field và digest có thể truy lại result gốc; bỏ thông tin thời gian/render/cache/group ID tạm, giữ source-local IDs. Quota band lấy review_quota.band đang được production ghi; còn fallback cho receipt cũ.
- g12-evidence-parity-red: 9 FAIL/1 PASS actual exit 1. Tám thay đổi evidence độc lập từng bị PASS sai; quota export lấy OUTSIDE cũ thay vì CAPPED thật. g12-evidence-parity-green: 52 PASS actual exit 0, gồm tests mới, comparator cũ, no-inference guard, run-folder contract và perf receipt. Historical comparison vẫn LIMITED; Cautious khác policy không bị ép bằng Standard. Không sửa assertion cũ hoặc sản phẩm.


## Final review - G2 fallback trên cảnh một ảnh

- Base dcae037. Hai selector role/context trước đây tính prominence trên mọi mặt khi không có body/manual/row, nên mặt UNKNOWN bị cắt sát mép có thể lấn mặt VALID ở giữa. Dùng chung phép fallback ưu tiên VALID đã đo, vẫn dùng prominence và cutoff .72 cũ, không dựa vào mức mờ. Khi không có mặt đã đo, giữ fallback hình học cũ. Láng giềng chưa đo cùng tỉ lệ/vị trí dùng đúng ngưỡng .67/1.5/2.8/1.15 đã có; all/group, hàng người, ghim thủ công và liên kết body giữ ưu tiên.
- g02-single-frame-fallback-red: 3 FAIL/7 PASS. Cả mặt giữa mờ và nét bị sai PRIMARY; một mặt phụ gần bị bỏ khỏi context. g02-single-frame-fallback-green: 10 PASS. g02-single-frame-fallback-regression: 170 PASS actual exit 0/12.063s, không PID tồn dư, gồm G1/G2/G3/G4/G5/G6/G8 và editorial moments. Không đổi threshold, không gán UNKNOWN thành outsider, không ép EDGE CONFIRMED.
- G2.1 ảnh thật 3+20 cần chạy lại trên source freeze để kiểm ảnh hưởng chọn vai trò; chưa dùng synthetic PASS làm quality PASS. Bốn lỗi Important của final review đang được xử lý một lượt; minor 12 chuỗi giải thích vai trò cũ bị mất dấu được ghi deferred, không thay semantics vì vấn đề văn bản.


## Final review - Family hiện tại trước lọc lại và ghim cặp

- Base 316fa83. Fingerprint cũ chỉ bao gồm các file đã lưu nên không phát hiện companion mới. Strict refilter và merge nay chụp JPG/RAW roots, source mode và recursive setting; worker quét canonical read-only một lần, so primary path/companions/pair_conflict của đúng các record cần chấp nhận, đồng thời giữ kiểm SHA/model cũ. Từ chối thiếu scope, scan I/O thiếu hoặc family đổi; hủy dùng CancelToken và không commit. Khác family ngoài cặp được chọn không cản ghim cặp hợp lệ. Luồng lịch sử/thumbnail thông thường vẫn giữ phép xác minh nhẹ.
- g07-refilter-added-family-red: 4 FAIL/1 PASS (XMP mới, RAW mới, hai RAW xung đột, cặp nguồn đã đổi). g07-refilter-added-family-green: 5 PASS. g07-refilter-added-family-regression: 188 PASS actual exit 0/45.734s, không PID tồn dư. Gồm cancellation/catalog rollback/two-root source confirmation, model provenance, G6 pair/undo/queue, refilter và G11 end-to-end/COPY. Không sửa transfers, ngưỡng hay assertion cũ.
- Cả bốn lỗi Important từ final review đã có RED/GREEN và regression riêng. Source freeze tiếp theo dùng chính commit này, rồi chạy full eligible suite và nhóm G2.1 3+20 mới trước album 844. Full suite hiện vẫn chưa thể gọi PASS; bảy lỗi nền chỉ được kết luận lại sau run cuối. Các worktree thử nghiệm tách biệt không có commit/branch mới; mọi commit sản phẩm được push thường duy nhất lên v5/update.


## Task 0.2 - Khép bootstrap QA sau gián đoạn ngày 28/11

- Base 1278c4a. `prepare_run` cấp PYTHONPATH tường minh theo thứ tự src rồi repo để child từ cwd bất kỳ nhập được tools; vẫn xóa đường dẫn môi trường cũ, PYTHONHOME/OTIS/PYTEST và giữ profile/temp/models cách ly. Không cho pytest override cấu hình.
- Đối chiếu RED `g00-import-bootstrap-red`: 1 FAIL/2 PASS, lỗi thực ModuleNotFoundError: tools trong subprocess -P. GREEN cũ `g00-import-bootstrap-green` và xác minh mới `g00-bootstrap-resume-verified`: 28 PASS, actual exit 0, 14.906s, không PID tồn dư.
- Lượt gộp bị ngắt `g00-g12-bootstrap-history-regression` thực tế đã kết thúc 49 PASS/1 FAIL/exit 1; PhotoGrid.selectionModel trả QStandardItem sai kiểu. Giữ nguyên FAIL. Exact node mới PASS trong 2.656s; hai file lịch sử tách riêng đều 4 PASS, chạy đúng thứ tự chung 8 PASS/6.328s. Đây là xác minh theo process riêng được 07 B1 cho phép, không chứng minh hết lỗi Qt gián đoạn.
- Ruling: tiếp tục hai thay đổi QA độc lập với lỗi binding Qt chưa truy nguyên; không sửa assertion cũ, không nới gate. Chi phí nếu phân loại sai: combined Qt stability vẫn NOT VERIFIED và candidate chưa đủ release. Review độc lập không tìm thấy Critical/Important trong bootstrap/history diff. Commit và push thường đúng v5/update theo ủy quyền owner.


## Task 5.4 - Đo đúng lịch sử có bộ lọc, giữ mục tiêu hiệu năng

- Base 23c1439, tiếp nối thay đổi dở trên 1278c4a. Snapshot lịch sử chứa đủ 844 bản ghi nhưng grid V3 mở mặc định tab KEEP, nên rowCount không phải tổng album. Harness kiểm riêng backing count, category, số lượng và tập asset_id đúng disposition, pixels đã vẽ của viewport và click lựa chọn thật; vẫn kiểm stale source, generation và đóng sạch.
- RED `g12-reopen-filtered-red` 4 FAIL/1 PASS; GREEN cũ 5 PASS. Regression mới `g12-history-perf-resume-verified` 14 PASS/17.157s; history snapshot và freshness tách process 4+4 PASS, exact/file-order đều PASS, actual exit 0 không PID tồn dư. Hợp đủ 50 node của lượt gộp cũ bằng 28+14+4+4 node không trùng/không thiếu; giữ riêng combined FAIL của Qt.
- `g12-reopen-844-corrected-1278c4a`: backing 844/displayed 390, 22 card đã vẽ, selection đúng và đóng sạch; usable 3.2206532s, viewport 3.1863082s. Mốc <3s vẫn FAIL_TARGET, không nới thời gian hoặc gọi rowCount là ready. Sửa harness không thay logic culling hay cache evidence của ba lượt 844.
- Ruling: giữ receipt đo trên source sản phẩm 1278c4a vì hai commit này chỉ đổi công cụ QA và tests; bản build cuối vẫn được tạo sau commit để có HEAD rõ ràng. Full source suite tại 1278c4a vẫn FAIL: 1378 PASS/8 FAIL/4 SKIP/11 OUT_OF_SCOPE; bảy assertion đã có ở checkpoint trước và một lỗi Qt sai wrapper, không gọi tất cả là lỗi trước V5. Phân tích nguyên nhân Qt tiếp tục riêng, không chạy lại inference toàn album.


## Task 4.4/5.1 - Sửa nguyên nhân wrapper Qt sai kiểu, giữ nguyên phiên bản phụ thuộc

- Base fa3e3f7. `qt-wrapper-resume-diagnostic-fa3e3f7` tái hiện sau QComboBox.clear: wrapper QStandardItem còn valid nhưng không sở hữu item đã bị xóa; địa chỉ 0x23af38f4330 được dùng lại cho QItemSelectionModel và binding trả nhầm wrapper. Đường đối chứng QStandardItemModel.clear hoàn tất 64 x 8 cặp probe không nhầm kiểu. Giữ diagnostic FAIL/exit 1 và bản giải thích sửa cách phân loại valid-wrapper của đối chứng; cả hai child thoát tự nhiên, không PID còn lại.
- Sửa đúng nhánh legacy `_refresh_issue_counts` trong app.py sang `picker.model().clear()` để chạy cleanup của binding. Giữ model/picker, populate, sync selection, mọi ngưỡng/policy/measurement, workflow3 và PySide6 6.9.3. Không cast wrapper, không đổi phụ thuộc.
- RED `g07-filter-item-lifetime-red` thất bại ngay vòng 0: hai heading đều (valid=True, owned=False). GREEN mới xác minh 8 vòng refresh giữ heading disabled/nội dung/ANY và trả đúng QAction/QItemSelectionModel. Ba subprocess `g07-filter-item-lifetime-cycle-1/2/3` đều 8 PASS; `g00-g12-bootstrap-history-after-qt-fix` 51 PASS; `g07-filter-item-related-after-qt-fix` 34 PASS; tất cả exit 0 và không PID tồn dư. Review độc lập không có lỗi chặn.
- Full `rev2-source-full-qt-item-lifetime`: 1388 PASS / 7 FAIL / 4 SKIP, giữ 11 OUT_OF_SCOPE, actual exit 1 trong 317.062s, không crash/timeout/PID còn lại. Exact inventory đủ, thêm đúng 9 node mới, không lỗi mới; node settings_complete từng gặp wrapper sai nay PASS. FINAL_SOURCE_VERIFICATION_RESUME.json giữ đầy đủ delta và hash receipts. Bảy assertion checkpoint trước vẫn FAIL, không sửa test/semantics để ép xanh. Chỉ khép đường lỗi wrapper đã tái hiện, không bảo đảm mọi lỗi Qt đã hết.

## Task 5.2/5.3 - Kết quả cuối 844, G4/G4.1 và audit ảnh đổi quyết định

- Ba lượt trên source sản phẩm 1278c4a đều PASS/exit 0/844 OK/không PID: Standard cold 1964.125s, KEEP390/REVIEW54/REJECT400; Cautious reclassify 109.469s, 358/322/164; Standard warm 447s, 390/54/400. Standard cap84, protected review6, không QUOTA_CONFLICT. Hai lượt nhẹ zero image inference; warm844 unique raw hits/zero miss và parity per-file disposition/group/representative/raw-face/pose/role/ROI/edge/pair. Cold có3804 lượt gọi inference ảnh, probe model tính riêng.
- `g04-final-raw-replay-1278c4a` khôi phục41/41 raw observations, zero neural inference, parent unchanged. Reference v0 có12/19 SAME còn một keeper và0/9 DIFFERENT bị gộp; strict/balanced/compact v1 đều1/19 và0/9. Đây là số cuối, không dùng số13/19,1/9 của focused cũ. G4 đã triển khai nhưng v1 còn opt-in; G4.1 mục tiêu giảm dư chưa đạt và gold0 nên NOT VERIFIED, balanced giữ nguyên.
- Audit có đủ72 old KEEP->new REJECT: 23 SUPPORTED_AT_SHEET_SCALE,25 POSSIBLE_REGRESSION,24 NEEDS_FULL_RES_OR_OWNER; cả7 đổi đại diện Cautious có nhận xét. Có khác biệt hành động đáng giữ ở một số cặp; chưa kiểm toàn bộ surviving frames/gold nên không gọi72 ảnh loại đúng, không tự nâng nhãn AI thành gold. Quality gate chưa đạt. Giữ receipt g12-k2r-sheets INCOMPLETE, dùng revalidation riêng thay vì sửa lịch sử.
- `g05-final-1278c4a-23`: sample_010 FACE CONFIRMED/REJECT EDGE_INTRUDER, sample_013 BODY CONFIRMED/REJECT EDGE_INTRUDER;20 controls không confirmed theo nhãn đề xuất. sample_011 segmentation/association vẫn chưa đủ, NOT VERIFIED. G2 picture và G3 defect coverage thiếu gold thực. G6 D9/D10/D11 có code và source receipts57/188 PASS, không bị bỏ; native candidate cuối là gate riêng.
- Ruling: không chạy thêm full inference. Hai sửa QA và một sửa vòng đời dropdown legacy không đổi raw measurement/policy/model của ba lượt844; bảng source promotion và receipt giữ commit đo1278c4a riêng với commit build. Mốc history3.2206532s<3s chưa đạt; cached-single229.7/240.0ms<150ms và grid10k114.056ms<100ms chưa đạt; không nới gate.

## Task 5.5-5.7 - Điểm freeze và đích bàn giao cuối

- Sau commit này build candidate mới từ tracked-clean source, qua QA wrapper và relocate; native100/125 chạy tuần tự cùng EXE/model hash, có audit và supplement bell restart. Không thay root EXE; release không tự được duyệt do source suite/quality/performance còn các gate chưa đạt.
- Kết quả runtime build/native và danh sách mọi artifact sau freeze được ghi ngoài repo tại campaign `FINAL_HANDOFF.json` và thư mục `OTIS_CULLING_V5_REV2_HANDOFF_20261128-<build-short>/REPORT.md`; đây là điểm tra cứu trạng thái cuối mà không thay source sau build. Chỉ normal push v5/update, không force/main/nhánh khác. Source ảnh/profile owner không được sửa; screenshot QA chứa ảnh thật không đưa vào gói bàn giao.
