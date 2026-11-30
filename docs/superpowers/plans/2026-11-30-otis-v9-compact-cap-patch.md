# OTIS V9 Patch 1 — Adjustable compact shoot cap

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

> Execute inline, one agent; Superpowers executing-plans; targeted non-Qt TDD only.

**Goal:** in Thiết lập Gu, enable "Thu gọn cùng lượt chụp" and select exactly 1 or 2 images per verified episode; default 2, legacy OFF unchanged.

**Baseline:** v9/update 5934be766f1a50b5920e943369bee6ce893b930c, same repo; compare origin and working tree before editing.

**Spec:** owner-approved preceding chat: choose 1/2, preserve P1/P2, set_id/scene_id, source guards, manual choices, old Gu and history. No new no-cache button in this patch.

## Impact map
- otis_profiles.py: optional top-level compact_shoot_cap (integer 1/2), absent means 2; cap 1 persisted even when recipe OFF, cap 2 canonical default. ProfileStore save/copy/reopen; no DB migration.
- domain/settings.py: reject bool, string, float, 0, 3 and other invalid caps.
- culling/compact_shoot.py: use cap from run snapshot, persist same cap per verified episode in burst_v3 metadata; resolve manual edits from stored episode cap (old missing = 2). Invalid/inconsistent episode cap abstains; clear metadata when recomputing. Keep existing graph, rank, source guards and P1/P2 untouched.
- culling/decision_policy.py: expose applied cap in evaluated profile for audit.
- desktop/profile_editor.py: toggle + 1/2 combo, disabled combo when OFF; save/reset/copy/history/diff show selected cap.
- desktop/issue_presentation.py: actual cap in reject explanation via existing compact_reason; retain prior default explanation.
- tests/unit/test_v9_phase1.py: focused regression tests.

## G1 — code and QA
- [x] RED: fixture cap1 must retain exactly the existing first quality winner; cap2 retains 2; same scene/set/episode IDs, replacement points to retained anchor; OFF restores original result.
- [x] RED: cap1 persists through save/copy/archive, old missing remains 2, OFF retains prior choice, invalid type/value rejected.
- [x] RED: manual Keep exceeds cap; Reject/Undo and persisted metadata restore correct cap without current Gu; missing cap metadata defaults to 2; malformed/inconsistent group cap abstains.
- [x] GREEN: minimal changes listed in impact map. UI uses native combo; no separate settings dialog.
- [x] Targeted tests test_v9_phase1.py, test_burst_rule.py, test_v3_scene_duplicates.py, test_decision_profiles032.py, test_transfer_plan_preflight.py; AST and git diff --check; no full suite, Qt automation or re-inference. Do not rerun known baseline editorial failures.
- [x] Read-only replay saved V8/real source clusters sample_019/sample_022, sample_027/37/38, sample_021/09/11/13 at cap1/2/OFF. No forced merge and no album-wide count claim.
- [x] Commit scoped patch + plan, normal push origin/v9/update.

## G2 — build and handoff
- [x] Clean build commit; reuse V9/V8 Python3.12.10 bootstrap and tools/package_windows.py (600s supervised bound); new dist/v9-candidate-<commit12> only, no overwrites.
- [x] Verify receipt, report, PE32+ AMD64, SHA-256, included V9 modules, previous candidate hash unchanged.
- [x] README, REPORT, MANUAL_REVIEW, SHA256SUMS; update patch checkpoint and normal push docs-only commit.
- [x] CODE/DATA/BUILD status and UI_PENDING_OWNER; no PRODUCT_PASS or full-album claims. Owner GUI test.

All real AppData and images read-only. Never clone/worktree/reset/stash/rebase/force-push/main. Do not change global thresholds, models, dependency versions, or original EXEs. Stop only on real blocker; report honestly.
