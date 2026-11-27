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
