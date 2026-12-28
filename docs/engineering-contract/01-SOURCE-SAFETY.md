# 01 — Source, scope and non-regression contract

## Preflight before editing

- Confirm repository canonical path, current branch, HEAD, upstream, and uncommitted/untracked work. Use the user's real current branch, not a hard-coded old version name. If work is already progressing, resume from the single checkpoint without replaying completed tasks.
- No new clone, copied source directory, worktree, shadow repository or handoff copy for development. No reset/stash/rebase/cherry-pick/force-push/merge to main by default. Do not stage unrelated owner work or overwrite the root released EXE.
- Read the active plan's master, impact map, gate/QA manifest and progress checkpoint. READ_ONLY files are not editable; CONDITIONAL edits require an actual call-path/evidence and an impact-map update before implementation.
- Keep one executing agent and one final self-review. No automatic subagent fan-out or redundant code review/test rounds. Owner GUI test can be deferred without blocking code completion.

## Required impact map (minimum columns)

Cite applicable decisions in 06-DECISION-REGISTRY and review the matrix in 07-REVIEW-GATES. Preserve existing caller/return/transaction semantics unless explicitly in scope.

| Field | Required entry |
| --- | --- |
| Exact function/file and caller | Names verified against current source, not copied from old plan |
| Action | EDIT / READ_ONLY / CONDITIONAL; why |
| Protected invariant | Which existing user action, rule, setting, history, and downstream consumer can regress |
| Baseline and expected | What should remain bit-for-bit/semantically unchanged and what is intentionally new |
| State/cache | Existing run snapshots, versions, manual ledger, source fingerprint, cache keys and fallback |
| Minimal verification | Static inspection, targeted non-Qt assertion, or owner GUI/log result |
| Rollback/blocker | How to stop without changing old data or using guesswork |

## Invariants to examine on each risky change

1. **Data/source:** Never delete, rename, move or write original JPG/RAW/XMP or owner output to make tests green. Historical runs, settings, AppData, galleries, catalog, review history, cache and model files are preserved. Use read-only snapshots or isolated QA directories for AI-run checks.
2. **Decisions:** Manual Keep/Reject, overrides/locks, source-stale and technical errors, protected merge pairs, legal RAW+JPG family, representative availability, non-transitive grouping and undo/redo/transaction semantics must not be silently changed. The gallery/review/filter/transfer must read the same final disposition.
3. **Settings/legacy:** A changed default for new Gu/recipe is not permission to mutate saved Gu or old snapshot. Explicit version/migration semantics, fallback and history reopened without reanalysis are required for a change touching profiles.
4. **Core rules/models:** Do not tune detection thresholds, variants, preset modes, scoring, identity rules, libraries, dependencies or models merely to hit an output percentage or pass a test. Changes outside the plan need a new owner decision. New model requires provenance, hash, license, provider/error handling and cache versioning.
5. **Cache/inference:** Any change to observations, model/preprocessing or matching semantics requires a documented cache compatibility decision (preserve, version, bypass or migrate) and an isolated recovery path. Never reuse stale cached conclusions as if freshly measured.
6. **Algorithm retirement:** If owner asks to stop using a legacy algorithm, leave the implementation in place, mark the exact guarded bypass call-site and reason, keep old version/snapshots consistent; don't delete core code without explicit approval.
7. **Performance safety:** Preserve cancellation and bounded candidate/window/memory behavior; prohibit accidental all-pairs search, per-image model reloading and repeated heavy full-resolution decode. No unapproved benchmark/album rerun.
8. **Build model layout:** `models/installed.py` and `tools/package_windows.py` form one runtime contract. Verify actual resulting layout, not the plan's words. Sidecar model copies are forbidden in DEV_CANDIDATE, allowed only for explicit HANDOFF_PORTABLE.

## Execution / verification discipline

- Code logic: minimal failing contract witness where valuable, one bounded targeted GREEN check after fix, related regression only if its changed dependencies warrant it. GUI-only: syntax/diff inspection and owner acceptance; do not invent GUI automation.
- Run `git diff --check` and parse changed Python files without launching Qt. Build only when needed. Existing valid check receipts can be reused with exact symbols/commit/fixtures recorded; documents-only edits do not trigger tests.
- Use each issue's shared retry budget: initial reproduction + up to two meaningful hypotheses/patch attempts. Two timeouts or unresolved after two attempts -> BLOCKED; do not change run name or widen test scope to evade the budget.
- If unable to prove, mark NOT_VERIFIED, not PASS. Finish independent gates and report blockers with evidence. Do not automatically commit or push if the owner or plan has not authorized it.

## Explicit regression boundary

Before closing a change, inspect (at least at source-call level) potentially affected: analysis worker and model lifecycle; scene/set/context grouping; representative and final decision; Gu serialization; saved history and cache; manual/reclassify; source protection; gallery counts and detail reason; copy/transfer; packaging. Only add active tests when a changed path makes them necessary.

## Refactoring boundary

Follow [09](09-PYTHON.md) and [10](10-DELIVERY.md). Capture behavior first. Separate mechanical changes from functional fixes, keep the public interface stable and preserve cache keys, stored data, cancellation and failure handling. A pre-existing defect belongs in [the register](../RISKS.md) unless its repair is explicitly in scope.

## Git and documentation boundary

Apply [D017–D018](08-PRIVACY-GIT.md) to plans, code, fixtures, logs and history. Confirm checkout identity, target branch and remote before publishing. A clean status alone says nothing about upstream parity. The last approved sync sets no precedent for a future main update.
