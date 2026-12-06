# OTIS v11.5 — Banquet table coverage rescue (auto)

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07; `AGENTS.md` preflight applies. Rules are cited, not repeated.
**PLAN_CONTRACT_ACK=v1.1**
**Applicable decisions:** D001 (single checkout), D002/D003 (DEV candidate, shared models, no root-EXE overwrite), D004 (owner GUI acceptance 100%), D005 (owner real run; exception EX-01 below), D006 (data read-only; exception EX-02 below), D007 (feature-scoped semantic change, owner-approved scope), D009 (pinned toolchain/models), D010 (exact impact map, no unrelated refactor), D011 (one agent, targeted non-Qt checks only), D012 (manual/merge/ledger protections intact), D013 (single checkpoint = PROGRESS.md), D015 (local commits, exact scope, no push), D016 (contract read before work).

**Owner scope (approved 2026-12-06, chat):** automatic coverage rescue for banquet table photos only.
1. New banquet-table photo detector (arc/depth geometry), distinct from the standing-group model in `culling/table_toast.py`.
2. Time clustering (gap <= 120 s, >= 3 photos) computed only over photos first identified as table photos.
3. Coverage rescue inside a table cluster only: if every member would be rejected, the least-defective member is raised to at least REVIEW. Rescuable reasons only: EYES_CLOSED, BLUR, EDGE_INTRUDER.
4. EDGE_INTRUDER ignored when the edge person is a guest of the group/table.
5. Within table/group photos, BLUR (largest foreground face) and single-face EYES_CLOSED no longer hard-reject on their own; they are handled through the rescue in (3) instead of a policy rewrite.
6. SFace face vectors are supporting rescue evidence only, inside table clusters (same-person confirmation across variants; cluster bridging). Identity never creates a reject; it abstains when vectors/matches are unavailable.

**Owner auto-approval:** on 2026-12-06 23:35 +07 the owner pre-approved the proposed decisions PD-01..PD-09 for this feature ("Tu dong duyet phuong an lan nay vi no dang la feature moi") and ordered execution, including the fresh 576-photo evaluation run.

**Exceptions recorded (contract rule: stricter rule wins unless owner explicitly approves):**
- EX-01 (D005/D004): the fresh 576 evaluation run is executed by AI through the real `MainWindow` code path with the real data dir (same protocol as run `[private-id]`, owner-ordered 2026-12-06 15:42 and again 23:35). Owner still performs GUI acceptance (G5) on the candidate.
- EX-02 (D006): before the fresh run, `sessions-v3.db` and `analysis-checkpoints.db` are copied to a dated backup folder, then reset so every model method runs fully. Backup preserves history/checkpoints for rollback and for the before/after diff; no source photo is touched.

**Baseline:** branch `v9/update`, HEAD `6ea72e8` (verified live 2026-12-06 23:36 +07, working tree clean). Historical hashes are references only.
**Build mode:** DEV_CANDIDATE (shared `repo/models`, new candidate folder, root EXE untouched). No HANDOFF (not requested).
**GUI/real-run:** owner accepts GUI; AI analyzes the fresh run's logs/DB after completion.

## Design summary

- New pure-logic module `culling/table_coverage.py`: detector + clustering + rescue assessment; writes a per-record marker `quality_evidence["table_coverage"] = {"version": 1, "cluster": <id>, "role": "member"|"rescued"|"guest_edge"}` (same evidence-marker pattern as `table_toast`).
- One album-level call at the end of `DuplicateService.apply_groups` (v3 branch, after delivery contexts): covers fresh finalize and reclassify through a single point. The pass strips stale markers first, computes base dispositions with markers absent, then writes fresh markers and refreshes `policy_result.final_action/final_reason`.
- `core.policy_disposition` becomes a thin wrapper over the existing body (`_policy_disposition_base`): with no marker it returns the base result unchanged; with a marker it applies only the recorded rescue (reject -> review for `rescued`, sole-reason EDGE_INTRUDER reject -> keep for `guest_edge`). Manual override (`decision.override`) always wins; technical/unreadable outcomes are never touched.
- Feature gate: `table_toast.enabled_for_profile` (profile `otis` / `less_review` / `delivery_selector_version` 4) and workflow v3 — identical gate to the existing table-toast feature.

## Proposed decisions (owner auto-approved for this feature, 2026-12-06)

- PD-01: Marker-based design above; no changes to `decision_policy.py` rules or thresholds (READ_ONLY).
- PD-02: Detector initial thresholds (calibrated at G1 on run `[private-id]` payloads; final values recorded in PROGRESS): >= 6 valid faces; face-width ratio max/min >= 1.8; not lined-up per `table_toast._lined_up`; face-center vertical spread >= 0.30; horizontal spread >= 0.50.
- PD-03: Clustering over table photos only via `sources.capture_timeline.chronological_runs`; gap <= 120 s; >= 3 photos per cluster.
- PD-04: Identity bridge: a gap of 120-240 s is bridged only if the two photos share >= 2 matched persons (IdentityRun vectors + `delivery_roster.match_faces`); otherwise the cluster splits.
- PD-05: Rescue fires only when every cluster member's base action is `reject`; candidate's sufficient reject rules must all be in {EYES_CLOSED, BLUR, EDGE_INTRUDER} and the record must not carry MOTION_BLUR (mirrors `table_toast_disposition` guards). Rescue target is REVIEW with reason `TABLE_COVERAGE_REVIEW` — never a silent KEEP.
- PD-06: Candidate ranking is deterministic: fewest sufficient reject rules, then fewest defective subjects, then identity compensation (every closed-eye face matched open-eyed in a sibling ranks first), then earliest capture time.
- PD-07: Guest-edge exemption: base reject whose sole sufficient reason is EDGE_INTRUDER, record belongs to a table cluster, and the edge face vector-matches a face in a sibling cluster photo -> KEEP with reason `TABLE_COVERAGE_GUEST_EDGE`. No vector match -> abstain (no exemption).
- PD-08: Identity is rescue-only evidence: it can confirm, bridge or rank; it can never reject, and any failure/absence of vectors leaves time+geometry behaviour unchanged.
- PD-09: Effectiveness is judged by a before/after diff on the 576 set (previous run from the EX-02 backup vs the fresh run), listing every flipped photo and the mechanism that flipped it — not by counts alone.

## Out of scope

Global/cross-run person graph; identity-based grouping or dedup outside table clusters; small-face vector expansion; cache re-keying; any `decision_policy.py` rule/threshold change; portrait/couple behaviour; UI changes; push; HANDOFF_PORTABLE.

## Gates

- G0 Preflight: contract + AGENTS read; baseline verified (above). Status: DONE at plan creation.
- G1 Impact + calibration: impact map (01) verified against live source; detector thresholds calibrated on run `[private-id]` payloads (table sequences must be detected; standing-group and low-face photos must not). Stop if calibration cannot separate the classes.
- G2 Implementation: only files in the impact map.
- G3 Lean verification: py_compile, `git diff --check`, new non-Qt logic tests, directly related existing tests only. No Qt/GUI tests, no full suite.
- G4 Build: DEV_CANDIDATE per 03-BUILD-HANDOFF; verify build-report (PACKAGE_CONTENTS_VERIFIED, SHARED_CHECKOUT, no models beside EXE).
- G5 Owner acceptance + effectiveness: owner GUI checklist (QA-MANIFEST); AI fresh 576 run per EX-01/EX-02 with before/after diff report.
- G6 Delivery: local commits only; no push, no handoff.
