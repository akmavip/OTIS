# Progress checkpoint — smooth UI, review quota, COPY and packaging

PLAN_CONTRACT_ACK=v1.2
PLAN_REVISION=1
STATUS=G2_READY
OWNER_APPROVAL=APPROVED
APPROVED_SCOPE=ui_corner_grid;profile_tabs_typography;review_quota;notifications;copy_evidence;archive_resource_verifier
BRANCH=feature/2026-12-29-ui-studio
HEAD_AT_PREFLIGHT=6d3622c6134f6fa98869a3db0dad6ff2e23b60fe
HEAD_AT_APPROVAL=6d3622c6134f6fa98869a3db0dad6ff2e23b60fe
UPSTREAM=origin/feature/2026-12-29-ui-studio
BUILD_MODE=NO_BUILD
TARGETED_CHECKS=NOT_RUN
GUI_OWNER=GUI_PENDING_OWNER
REAL_RUN_EFFECTIVENESS=NOT_TESTED
PERFORMANCE_EVIDENCE=NOT_TESTED

## G0 receipt

- Read AGENTS, engineering contract 00/01/02/03/04/06/07/08, PROJECT_BRIEF, CURRENT_STATE, relevant SPEC, QC01–QC13 and ST01–ST08.
- Verified canonical checkout, branch, HEAD, upstream, remote and clean status before creating this plan.
- Owner explicitly selected the current `feature/2026-12-29-ui-studio` checkout for this plan.
- Inspected current callers for grid paint/spacing, ProfileEditor tabs, review quota, NotificationBell, transfer planning and PyInstaller archive checks.
- No source code, model, cache, catalog, image or EXE changed. Only this new plan folder is intentionally untracked/modified.

## G1 blockers and decisions

- Owner approved Revision 1 for Task 1-2 UI and typography, Task 3 quota, and Task 4-6 COPY/EXE scope on 2026-12-30.
- Approved decisions are icon only in ALL GRID, 12px GRID gap, advanced-settings tab with `Ngưỡng phát hiện` removed, 5-10% quota with default 8% and `min(80, ceil(percent * valid / 100))`, full unread-card highlight, evidence-gated duplicate read/hash removal, safe COPY checks retained, and archive resource verification.
- Font use is approved only after a valid Nunito Sans Variable asset and license are available. Until then, font implementation remains fallback-only and the asset/license item is BLOCKED.
- Nunito Sans asset/license is a proposed dependency and is not present in the repository yet.
- Current packaging checkpoint reports a locked dependency environment problem on this machine. A build remains blocked until the pinned environment is available.
- COPY optimization is conditional on stage evidence and must retain final safety verification.

## G2 approval receipt

- Owner approval 1: `Duyệt Plan Revision 1 · UI và typography · phạm vi Task 1–2`.
- Owner approval 2: `Duyệt Plan Revision 1 · Hạn mức Duyệt · phạm vi Task 3`.
- Owner approval 3: `Duyệt Plan Revision 1 · COPY và EXE · phạm vi Task 4–6`.
- Scope is fixed to the approved items above. No EXE build is authorized in this revision.

## Resume rule

After owner approval, re-read this checkpoint, the approved scope in `00-README.md`, the impact map and QA manifest. Do not implement any task outside the approved files or silently resolve the protected-review overflow differently from the approved decision.
