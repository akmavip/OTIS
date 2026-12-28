# 06 — Permanent decision registry (owner contract v2.1)

Status: owner-approved process decisions, not a new algorithm specification. IDs are stable across versions. Every plan cites the relevant IDs; a conflict is a blocker unless the owner explicitly approves a scoped exception. Do not silently change or recycle an ID. Version 1.2 adds D017 and D018 under the owner-approved 2026-12-28 documentation and privacy update. Version 2.0 retains D001–D018 and adds D019–D032 per the owner request on 2026-12-28. Version 2.1 adds D033–D035 for agent work on 2026-12-28. No earlier decision is superseded. Add decisions only when approved; record date, source, exact changed scope and superseded decision.

| ID | Decision / invariant | Evidence or origin | Exception condition |
| --- | --- | --- | --- |
| D001 | One authoritative checkout OTIS_CULLING; do not clone, create shadow worktrees, reset/rebase/force-push or merge main | V5/V6 and owner correction | Explicit owner request for exact operation |
| D002 | DEV candidates resolve repo/models; no copied folder, model symlink/junction, download or hidden duplicate | V6 b965822; owner correction V9; fcc9c3a | Only explicit portable handoff may copy required approved assets outside checkout |
| D003 | New candidate per build; never replace root EXE or delete older candidates implicitly | V5 Task 5.5; owner 2026-11-30 | Separate explicit release/cleanup approval, verified scope |
| D004 | Owner accepts GUI 100%; no AI Qt/native GUI or automated screenshot tests by default | V6/V7 and owner request | Explicit bounded test request |
| D005 | Owner runs app for real filtering/performance; AI diagnoses exact linked logs, not surrogate benchmarks | Owner 2026-11-30 | Specific authorized real run; record protocol |
| D006 | Source images, cache, history, catalog, review state and owner output are read-only for AI checks | V5/V6, owner cache requirement | Separately authorized migration with compatibility/rollback |
| D007 | No changes to threshold, policy semantics, grouping, Gu defaults, existing decisions or public interface beyond approved plan | V5 D1–D21, V6 and owner | Approved feature-specific scope; evidence and regression boundary |
| D008 | HANDOFF_PORTABLE only when explicitly requested; no source clone/ZIP or full evidence archive by default | Owner 2026-11-30 | Exact requested deliverable |
| D009 | Reuse pinned interpreter, dependencies and model bytes; no automatic setup/upgrade/reinstall | V5 Task 5.5 and owner | Explicit setup/dependency/model approval; provenance |
| D010 | No unrelated refactor; exact file/symbol/caller map with conditional edits documented first | V5/V6 | Update impact map with concrete evidence; broader semantics require approval |
| D011 | One main agent, one final scoped self-review, targeted non-Qt only; no default full suite | V7, owner lean QA | Explicit authorized expanded QA |
| D012 | Manual/source/technical/merge protection and decision transaction/history consistency remain intact | V5/V6 | Approved semantic change only |
| D013 | One checkpoint per plan, actual receipt, commit/build/model provenance, clear pending/blocked states | V5/V6 | Never invent evidence |
| D014 | One issue budget: initial witness, up to two reasoned attempts; stop after two timeouts or unresolved attempts | V6/V7 | Explicit bounded extension justified by new evidence |
| D015 | Commit/push only exact approved scope on approved branch; preserve concurrent changes | V6/V7, owner | Explicit separate authorization |
| D016 | Future plan/prompt reads current contract and registry before work; old plans are historical | Owner 2026-11-30 | Explicit owner exception, recorded; do not falsify ACK |
| D017 | Keep real photo evidence, identifiers and private metadata outside Git. Review staged content, paths and commit metadata per [08](08-PRIVACY-GIT.md) | Owner privacy and documentation request, 2026-12-28 | Only non-identifying synthetic data or reviewed summaries. Never publish secrets |
| D018 | Keep brief, SPEC, status and active checkpoint aligned with changed behavior. Verify branch and remote scope before publishing | Owner documentation sync, 2026-12-28 | Record why a document is unaffected. No standing main or rewrite permission |
| D019 | Python style follows PEP 8 and repository Ruff configuration | Owner 2026-12-28 · [09](09-PYTHON.md) | Preserve stable APIs or generated formats with explanation |
| D020 | Use domain names and consistent identifiers | Owner 2026-12-28 · [09](09-PYTHON.md) | Retain serialized names and legacy public symbols |
| D021 | Type public boundaries and document contracts per PEP 257 | Owner 2026-12-28 · [09](09-PYTHON.md) | Gradual typing for untouched legacy APIs |
| D022 | Keep presentation, workflow, decisions and storage responsibilities separate | Owner 2026-12-28 · [09](09-PYTHON.md) | Existing exceptions recorded in the risk register |
| D023 | Review oversized and complex code before splitting | Owner 2026-12-28 · [09](09-PYTHON.md) | Metrics trigger review, not forced rewrites |
| D024 | Separate quality tooling from runtime and pinned builds | Owner 2026-12-28 · [09](09-PYTHON.md) | Dependency change requires explicit approval under D009 |
| D025 | Classify failures and redact logs, preserve committed results | Owner 2026-12-28 · [09](09-PYTHON.md) | Legacy diagnostics remain subject to D017 |
| D026 | Maintain existing behavior, schemas and supported data | Owner 2026-12-28 · [09](09-PYTHON.md) | Only scoped, approved change with migration and rollback |
| D027 | Isolate refactors and prove behavior before and after | Owner 2026-12-28 · [09](09-PYTHON.md) | Do not claim parity when evidence is missing |
| D028 | Write for the reader and link to one canonical description | Owner 2026-12-28 · [10](10-DELIVERY.md) | Archive earlier specifications as historical |
| D029 | Record architectural choices, alternatives and consequences in ADRs | Owner 2026-12-28 · [10](10-DELIVERY.md) | Routine local details need no ADR |
| D030 | Run scoped quality checks with synthetic evidence | Owner 2026-12-28 · [10](10-DELIVERY.md) | Document unavailable tools and unverified scope |
| D031 | Consolidate deferred issues in docs/RISKS.md | Owner 2026-12-28 · [10](10-DELIVERY.md) | Keep confidential details outside Git |
| D032 | Report completion against evidence, acceptance and outstanding work separately | Owner 2026-12-28 · [10](10-DELIVERY.md) | No inherited PASS or implicit publication |
| D033 | Trace user action to the live caller, version, authority and consumers. Exclude a misleading path. | Owner 2026-12-28 · [AI](../architecture/AI-DEVELOPMENT.md) | For docs, trace the referenced behavior or rule |
| D034 | Name identity, scope, units, validity, commit point and behavior on failure, cancellation or concurrent change. Treat external data as untrusted input. | Owner 2026-12-28 · v2.1 | Mark irrelevant dimensions with a reason |
| D035 | Show a discriminating negative and a valid control at the consumer. Resume from actual Git and one checkpoint with pending evidence. | Owner 2026-12-28 · v2.1 | D004/D011 limit execution. Record owner checks separately |

Feature-level defaults are recorded in the relevant approved plan/checkpoint, not invented or silently promoted to permanent policy. Retain a feature decision's ID, applicability (mode/version), source, value and rollback/compatibility rule when carrying it forward. If unsure what changed, inspect actual source and Git; do not use an old spec as permission to reset current behavior.
