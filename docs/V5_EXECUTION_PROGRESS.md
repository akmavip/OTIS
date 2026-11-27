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
