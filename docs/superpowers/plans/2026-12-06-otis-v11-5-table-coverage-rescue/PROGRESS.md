# PROGRESS — v11.5 table coverage rescue

PLAN_CONTRACT_ACK=v1.1 · Build mode: DEV_CANDIDATE · Baseline: `v9/update` @ `6ea72e8` (clean, verified 2026-12-06 23:36 +07)
Owner decisions PD-01..PD-09: APPROVED (auto-approval for this feature, owner message 2026-12-06 23:35 +07). Exceptions EX-01/EX-02 recorded in 00-README.

## Gates

- G0 Preflight: DONE — AGENTS.md + contract 00/04/06/07 read; live Git verified (branch v9/update, HEAD 6ea72e8, status clean); source paths for the impact map read live (core.policy_disposition, groups.apply_groups, decision_policy.evaluate tail, table_toast, face_identity.IdentityRun, reclassify).
- G1 Impact + calibration: PENDING (calibration script on run [private-id] payloads).
- G2 Implementation: PENDING.
- G3 Lean verification: PENDING.
- G4 DEV build: PENDING.
- G5 Owner acceptance + fresh-run effectiveness: PENDING.
- G6 Delivery: local commits only; no push; no handoff.

## Receipts

- 2026-12-06 23:36 +07 — plan created at docs/superpowers/plans/2026-12-06-otis-v11-5-table-coverage-rescue/ (00-README, 01-SOURCE-IMPACT-MAP, QA-MANIFEST, PROGRESS).
