# 05 — V5–V9 planning drift audit (evidence as of 2026-11-30)

> Historical audit only. This record predates the history rewrite. Original references and build observations are preserved as written. For current rules see [00](00-START-HERE.md) and [state](../../CURRENT_STATE.md).

**Scope:** compare written execution plans, existing Git code history and actual V9 candidate layout. This is a process audit, not a claim that every V7–V9 algorithm change is wrong.

| Version | Evidence read | What was strong | What weakened or should NOT be inherited |
| --- | --- | --- | --- |
| V5 Rev2 | Archived `OTIS_CULLING_V5_REV2_HANDOFF_20261128-d54b121-r2/references/docs/superpowers/plans/2026-11-27-otis-v5-exec/00-README.md` and `07-REVIEW-GATES.md` | Detailed impact/decisions, isolation, receipts/PIDs, failure classification, model provenance, frozen build/handoff | Expensive full Windows regression, 844 cold/reclassify/warm, native UI E2E, multiple long attempts; unsuitable as default |
| V6 Rev4 (reference standard) | `docs/superpowers/plans/2026-11-29-otis-v6-exec/00-README.md`, `01-SOURCE-IMPACT-MAP.md`, `06-QA-VA-BAN-GIAO.md` | Master + detailed briefs + one QA manifest/checkpoint; bounded retries; exact affected symbol constraints; GUI owner 100%; honest CODE/DATA/BUILD/UI status | Six headless Qt cases and automatic full handoff package still heavier than owner now wants |
| V7 R1 | `2026-11-29-otis-v7-exec/00-README.md` + `06-QA-VA-BAN-GIAO.md` | Kept explicit gates, 0 Qt and bounded non-Qt replay, source/caches protected, receipts/branch provenance | Still assumed candidate/handoff on every plan; shared model-layout and optional handoff were not established as cross-version global rules |
| V8 | `2026-11-30-otis-v8-exec/00-README.md` (21 lines) | Lean scope and no automatic GUI testing | Strong V6 master/impact/QA manifest collapsed to 3 broad groups; no explicit build modes, model reuse check, runtime log contract or formal independent handoff trigger |
| V9 Phase 1 / Phase 2 | `2026-11-30-otis-v9-exec/00-README.md` and `2026-11-30-otis-v9-phase2-exec/00-README.md` + `06-QA-VA-BAN-GIAO.md` | Technical details and impact maps partly restored, non-Qt scope respected | "Build candidate" again implicitly meant portable layout, handoff without explicit trigger; Phase 2 G5 explicitly asks portable model assets, no separate shared-model dev build gate |
| V9 A/B hotfix | `2026-11-30-otis-v9-ab-patch/00-README.md` (10 lines), `01-SOURCE-IMPACT-MAP.md` (6 lines), `02-DECISION-CONTRACT.md` (9 lines) and `06-QA-VA-BAN-GIAO.md` (2 lines) | Scope and no GUI/performance tests clearly limited; compact impact/decision notes still exist | Over-compression of QA acceptance and package ownership: the 2-line QA note inherited a portable packager and automatic handoff without rechecking shared models |

## Confirmed model-layout regression — exact cause

- V6 commit `caa3177` ("fix(v6): reuse checkout sidecar models for dist builds") changed `src/otis_culling/models/installed.py` to resolve models from checkout root for EXEs under its `dist` and support a portable handoff separately.
- V6 `01-SOURCE-IMPACT-MAP.md`, mục mở rộng sau G6, còn ghi rõ yêu cầu của owner: EXE chạy dưới `dist` phải dùng lại `repo/models` thay vì tạo model cạnh binary. Đây là quyết định đã có bằng văn bản, không chỉ là hành vi ngầm của một commit.
- V9 Phase 2 commit `f976c8c` ("pin portable runtime package") added `tools/package_windows.py::verify_runtime_assets` and unconditional `copy_runtime_assets` to output a `models` folder on each candidate build; `installed.py` also prioritizes that folder when its runtime manifest exists.
- At the initial audit, `dist/v9-ab-hotfix-79c3ac30f572/models` had 13 files (~192.8 MiB) next to EXE; `dist/.../build-report.json` says PACKAGE_CONTENTS_VERIFIED. The package can be internally consistent **and still violate the desired development layout**.
- The error is structural: repeated plan-specific build instructions did not inherit the V6 shared-model decision; candidate for owner test was conflated with a self-contained portable handoff. The A/B hotfix re-used the already changed packager; its own 10-line plan was not necessarily the first code change responsible.
- This audit **does not change** those existing binaries, old handoffs or V9 code. At that time it recorded `BUILD_BLOCKED_CONTRACT` pending a code fix. The resolution below supersedes that historical blocker; documentation alone is not enforcement.

## Root causes and corrections

1. **No durable rule entrypoint:** rules lived inside each plan; later version authors did not reliably read inherited contracts. Correction: repository-root `AGENTS.md` plus versioned mandatory `docs/engineering-contract/`, linked from all plan entrypoints.
2. **LEAN became "short plan" rather than "few tests":** V6's impact map, failure conditions, provenance and gates were dropped along with expensive QA. Correction: retain V6-style master/impact/manifest/checkpoint while trimming redundant Qt/full-album tests.
3. **Development vs release not separated:** one packager path always emitted a portable model folder. Correction: DEV_CANDIDATE / HANDOFF_PORTABLE / NO_BUILD formally distinct and checked against actual folder contents.
4. **No log-first product acceptance:** unit QA and build receipts were used as proxy for actual filtering/effectiveness and performance. Correction: owner tests GUI/real workload; AI analyzes linked saved run/timing evidence; no claimed product quality from a synthetic PASS.
5. **Absence of hard blocker on conflict:** a valid PyInstaller build could hide a model layout regression. Correction: preflight/governance check and BUILD_BLOCKED_CONTRACT if current tooling violates owner layout; the subsequent approved code patch added the programmatic build-layout gate (6b5f7b6).

## Resolution and durable V5 lessons (contract v1.1)

- 6b5f7b6 restored checkout-first model resolution, removed unconditional sidecar copy, verified embedded EXE lookup and pinned shared model hashes, and migrated four byte-identical legacy V9 sidecars with receipts. Earlier focused checks passed; no new build was executed. See 2026-11-30-otis-v9-shared-models/PROGRESS.md for exact evidence, preserved V6 junction and older V5/release exceptions.
- V5 Task 5.5 and 07 review gates supply source freeze, no root EXE overwrite, pinned environment, decision registry, exact scope, hard negatives, failure classification, bounded retry and provenance. Carry the rules forward, not V5 full regression/native E2E/album workloads. See 06-DECISION-REGISTRY and 07-REVIEW-GATES.
- This process hardening makes build.cmd DEV-only, guards the legacy V3 full QA entrypoint, and synchronizes active README/SPEC guidance. Historical results remain unchanged.

## Explicitly deferred, not silently fixed

- Portable exporter/workflow remains conditional on a later explicit HANDOFF request. DEV packager is already implemented at 6b5f7b6.
- Any further changes to analysis algorithm, model evidence/caches, Qt UI, old candidate folders or existing binaries.
- Automated CI enforcement of AGENTS/policy is not present; this document is normative and repeated at plan entrypoints. Claims of fully automated enforcement would be inaccurate.
