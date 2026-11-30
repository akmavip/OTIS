# OTIS V9 — A/B patch execution plan

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.
> Use superpowers:executing-plans inline. One repository, one agent, same v9/update. No GUI or performance tests.
Baseline: 92cd9fb51065225aff87771f25b2d80dfaf5aca4. Owner approved groups A/B only.
Goal: observability, explicit isolated fresh analysis, trusted EXIF fallback, evidence completeness without changing legacy quality thresholds or selection rules.
- [x] G0 commit scope/contract and initial focused tests.
- [x] G1 A01/A02/A03/A05/A06: safe stage timing, aggregate reason counters, explanation, status and lazy candidate identity; no quality threshold changes.
- [x] G2 B01/B02/B03/B04/B05: source-clock fallback scoped to folder/camera model with precision and timezone; linked-body focus coverage view, roster evidence, bounded high-resolution SFace fallback, read-only existing visual evidence. Verify deterministic guards.
- [x] G3 A04: explicit new analysis menu action, private checkpoint namespace, bypass prior review/learning; retain old history, preserve resume and refilter semantics. No GUI launch.
- [x] G4 focused non-Qt regression checks, AST, diff, self-review, build from committed source in new dist path, normal push and handoff.
No full suite, album inference, benchmark, GUI/Qt tests, destructive cache writes or source edits. Only focused synthetic non-Qt tests and read-only cache/header analysis if needed. No new model/dependency. Existing caps/thresholds unchanged. No forced target or accuracy claims.
