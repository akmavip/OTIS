# OTIS v11.6 — Per-photo table rescue, stability guest check, group edge demotion

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07; `AGENTS.md` preflight applies. Rules are cited, not repeated.
**PLAN_CONTRACT_ACK=v1.1**
**Applicable decisions:** D001 (single checkout), D002/D003 (DEV candidate, shared models, no root-EXE overwrite), D004 (owner GUI acceptance 100%), D005 (owner real run; exception EX-01 below), D006 (data read-only; exception EX-02 below), D007 (feature-scoped semantic change, owner-approved scope), D009 (pinned toolchain/models), D010 (exact impact map, no unrelated refactor), D011 (one agent, targeted non-Qt checks only), D012 (manual/merge/ledger protections intact), D013 (single checkpoint = PROGRESS.md), D015 (local commits, exact scope, no push), D016 (contract read before work).

**Owner scope (approved 2026-12-07 16:44 +07, option A, auto-approved as a new feature):**
1. Per-photo rescue for banquet table photos: a table photo whose base action is reject and whose sufficient reject rules are all rescuable {EYES_CLOSED, BLUR, EDGE_INTRUDER} with no MOTION_BLUR goes to REVIEW — regardless of whether a cluster sibling kept. The v11.5 "all-rejected cluster" gate is removed. Reason: no available signal can verify that a sibling keep covers the same table (see calibration negatives below), so trusting the sibling keep is the error that lost sample_204.
2. Guest confirmation for the frame edge in table photos: SFace vector match (existing v11.5 path, when vectors exist) OR stability match — the edge face appears at the same corner in >= 2 sibling cluster photos (|dcx| <= 0.12, |dcy| <= 0.15, |dw| <= 0.03, calibrated). Confirmed guest + sole sufficient EDGE_INTRUDER -> KEEP with reason TABLE_COVERAGE_GUEST_EDGE. Unconfirmed -> falls through to (1) -> REVIEW.
3. Group photos (not table photos, >= 3 faces): base reject whose sole sufficient rule is EDGE_INTRUDER -> REVIEW with reason GROUP_EDGE_REVIEW. Photos with < 3 faces (e.g. sample_232, 2 faces) and portraits/couples are unchanged.

**Calibration negatives (G1, run [private-id] payloads + identity cache, 2026-12-07):**
- CAL-1 geometry: face-layout distance cannot separate same-table from different-table. Known-different pair sample_204/sample_211: direct 0.081 / mirrored 0.077; true-cluster pairs: direct 0.053-0.113, mirrored 0.057-0.124. Largest-face side flips inside true clusters. No threshold separates. Mirror-split NOT implemented.
- CAL-2 identity: 0 cached SFace vectors for all 26 table photos checked (2332 vectors exist elsewhere in the cache). Identity verification and vector guest exemption are impossible on this data. SFace stays as an optional signal only.
- CAL-3 interleave: no non-table photo sits between any two consecutive cluster members in all 10 clusters — no signal.
- CAL-4 stability (item 2): sample_205 edge face (cx 0.95, cy 0.72, w 0.096) vs sample_233 biggest face (0.92, 0.73, 0.095): dcx 0.03, dcy 0.01, dw 0.001; vs sample_234 (0.96, 0.82, 0.076): dcx 0.01, dcy 0.10, dw 0.020. Thresholds above confirmed with margin.
- CAL-5 cost of (1): 7 additional table REVIEWs on the 576 set (sample_204, sample_233, sample_235, sample_234, sample_236, sample_203, sample_202 — all single-defect EYES_CLOSED/BLUR rejects with a keep sibling). Owner accepted this cost 2026-12-07 16:44.

**Exceptions recorded (contract rule: stricter rule wins unless owner explicitly approves):**
- EX-01 (D005/D004): the fresh 576 evaluation run is executed by AI through the real `MainWindow` code path with the real data dir (same protocol as v11.5 run `[private-id]`, owner-ordered 2026-12-06 and again 2026-12-07). Owner still performs GUI acceptance (G5) on the candidate.
- EX-02 (D006): before the fresh run, `sessions-v3.db` and `analysis-checkpoints.db` are copied to a new dated backup folder `backup-20261207-v116`, then reset so every model method runs fully. Backup preserves history/checkpoints for rollback and for the before/after diff; no source photo is touched.

**Baseline:** branch `v9/update`, HEAD `e4b55a1` (verified live 2026-12-07 16:04 +07, working tree clean). Historical hashes are references only.
**Build mode:** DEV_CANDIDATE (shared `repo/models`, new candidate folder, root EXE untouched). No HANDOFF (not requested).
**GUI/real-run:** owner accepts GUI; AI analyzes the fresh run's logs/DB after completion.

## Design summary

- `culling/table_coverage.py`: rescue loop changed from cluster-gated (least-defective member of an all-rejected cluster) to per-photo (every rescuable table reject -> REVIEW). Guest check gains `_edge_stable` (box-geometry stability over siblings) as an alternative to `_guest_confirmed` vector matching. New `apply_group_edge_review` pass in the same module for item (3), writing marker `group_edge_review = {"version": 1, "role": "review"}`. Cluster computation, detector, `_split_large`, ranking helper `_compensated` are removed where no longer needed (ranking) or kept (clusters still supply stability siblings + marker cluster ids). `TABLE_COVERAGE_REVIEW` / `TABLE_COVERAGE_GUEST_EDGE` reasons unchanged; new reason `GROUP_EDGE_REVIEW`.
- `core.policy_disposition` wrapper: extended to apply the group-edge marker (reject -> review) alongside the existing table-coverage marker. Signature unchanged; no-marker transparency preserved; manual override always wins.
- `culling/groups.py`: NO edit — the existing v3-branch hook already calls `apply_table_coverage`, which now also runs the group pass.
- `tests/test_table_coverage_logic.py`: extended with focused non-Qt tests for the three new behaviours + the preserved invariants.

## Proposed decisions (owner auto-approved for this feature, 2026-12-07)

- PD-01: Per-photo rescue (item 1) with unchanged PD-05 guards from v11.5 (all sufficient rules rescuable, no MOTION_BLUR). Cluster gate removed; cluster ids still recorded on markers for traceability.
- PD-02: Guest confirmation = vector match OR stability match (>= 2 siblings, thresholds in CAL-4). Either confirms; neither confirms -> REVIEW via (1), never reject, never silent KEEP.
- PD-03: Group edge demotion (item 3): >= 3 faces, non-table photo, sole sufficient EDGE_INTRUDER -> REVIEW, reason GROUP_EDGE_REVIEW. < 3 faces unchanged.
- PD-04: `decision_policy.py` READ_ONLY; no rule/threshold/model/measurement change; no new model; cache keys untouched.
- PD-05: Rescue target stays REVIEW, never KEEP (owner-confirmed 2026-12-07). Only a confirmed guest edge -> KEEP.
- PD-06: Effectiveness is judged by a per-photo diff on the 576 set (previous run `[private-id]` from the EX-02 backup vs the fresh run). Expected exactly 10 flips: sample_204 BLUR -> review; sample_233 EYES_CLOSED -> review; sample_235 EYES_CLOSED -> review; sample_234 BLUR -> review; sample_236 EYES_CLOSED -> review; sample_203 EYES_CLOSED -> review; sample_202 EYES_CLOSED -> review; sample_205 EDGE_INTRUDER -> keep (guest, stability); sample_237 EDGE_INTRUDER -> review (group); sample_238 EDGE_INTRUDER -> review (group). Expected totals KEEP 419 / REJECT 146 / REVIEW 11. sample_228 stays reject (BLUR + SAME_MOMENT, outside rescuable set). sample_232 stays reject (2 faces). 0 other flips.
- PD-07: NO geometry/identity cluster verification (CAL-1/CAL-2 negatives). No mirror-split, no identity bridge for verification. The existing 120-240 s identity bridge for clustering gaps is left unchanged (abstains when vectors are absent).
- PD-08: sample_232 (2 faces) and all portraits/couples keep current behaviour.

## Out of scope

Cluster verification via geometry or identity; blur-subject change (largest-face subject stays); any `decision_policy.py` rule/threshold change; global person graph; identity-based grouping/dedup; small-face vector expansion; cache re-keying; UI changes; push; HANDOFF_PORTABLE.

## Gates

- G0 Preflight: contract + AGENTS read; baseline verified (above). Status: DONE at plan creation.
- G1 Impact + calibration: impact map (01) verified against live source; calibration CAL-1..CAL-5 done at plan creation (above). Stop if implementation cannot reproduce the calibrated behaviours in tests.
- G2 Implementation: only files in the impact map.
- G3 Lean verification: py_compile, `git diff --check`, extended non-Qt logic tests, directly related existing tests only. No Qt/GUI tests, no full suite.
- G4 Build: DEV_CANDIDATE per 03-BUILD-HANDOFF; verify build-report (PACKAGE_CONTENTS_VERIFIED, SHARED_CHECKOUT, no models beside EXE).
- G5 Owner acceptance + effectiveness: owner GUI checklist (QA-MANIFEST); AI fresh 576 run per EX-01/EX-02 with before/after diff report.
- G6 Delivery: local commits only; no push, no handoff.
