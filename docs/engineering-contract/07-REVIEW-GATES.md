# 07 — Review gates and regression matrix (v2.1)

V5 safety discipline + V6 symbol impact map/checkpoint + V7 lean checks. This is a mandatory review checklist, NOT a test manifest. Plan-specific QA manifest controls actual executions. Use READ_ONLY / EDIT / CONDITIONAL / NOT_APPLICABLE with a reason. Do not run a separate test for every row.

## Mandatory gates

| Gate | Evidence / decision | Stop condition |
| --- | --- | --- |
| G0 contract / Git | Current AGENTS and contract 00–04, 06–10 read; PLAN_CONTRACT_ACK=v2.1; branch, HEAD, status, upstream and owner scope; D IDs | Missing contract, scope conflict, concurrent overlap, wrong branch: PREFLIGHT_BLOCKED |
| G1 impact | Current exact file/symbol/caller, allowed behavior, protected invariants, conditional dependencies, data/cache version, owner decisions | Unapproved semantic or architecture change: stop affected work |
| G2 implementation | Small scoped change; old path preserved where required; no hidden new dependency/model; one checkpoint | Unexpected impact: document and narrow, no opportunistic fixes |
| G3 lean review | Static diff/AST; exact necessary non-Qt checks; valid exit, bounded receipt, one final scoped review | Invalid evidence: FAIL / BLOCKED / NOT_VERIFIED; no forced green |
| G4 build | NO_BUILD or DEV_CANDIDATE or explicit HANDOFF_PORTABLE; exact source commit, pinned toolchain, new folder, hashes, actual frozen lookup/layout | BUILD_BLOCKED_CONTRACT if violation; no root EXE copy or model sidecar in DEV |
| G5 owner run | Manual GUI, exact run ID / settings / source / timing and outcome; AI read-only analysis | GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED until observed |
| D017/D018 before commit | [Privacy check](08-PRIVACY-GIT.md), manual staged review, safe attribution, relevant docs and links aligned | Sensitive or unreviewed material, conflicting state or upstream drift |
| D019–D027 implementation | [Python standards](09-PYTHON.md), responsibility, dependencies, preserved behavior and error paths | Undeclared semantic change, missing compatibility proof |
| D028–D032 closure | [Completion checks](10-DELIVERY.md), relevant docs, decisions, deferred risk IDs, separate acceptance statuses | New unresolved blocker or unsupported claim |
| D033–D035 agent review | [AI guide](../architecture/AI-DEVELOPMENT.md) read, six answers, actual caller, negative and control at consumer, resumable checkpoint | Ambiguous authority, unverified scope or missing evidence for a claimed result |
| G6 delivery | Exact commit/push authorization; portable package only if explicit; preserve reports and old binaries | No automatic release, archive or claims of product PASS |

## Regression matrix (inspect only relevant paths)

| Area | Preserve / ask before changing | Minimum appropriate witness if affected |
| --- | --- | --- |
| Source / RAW+JPG / stale | Stable logical asset, fingerprint, no source mutations | Call-site/read-only evidence; small non-Qt invariant |
| Model / worker lifecycle | Approved model/provider, version/cache keys, cancellation, no heavy inference on GUI thread | Code path and real-run health logs; static hash |
| Quality / grouping / variants | Unknown abstains, no false duplicates, protected representative, no transitive drift, thresholds | Targeted decision witness + hard negative; owner real run |
| Gu / settings / legacy | Snapshot version, factory/custom/mode, defaults, reopen semantics | Targeted persist/resolve contract |
| Manual / merge / ledger | Explicit choice, source guards, exact IDs, atomicity/undo/redo | Relevant transactional witness |
| Gallery / progress / reasons | Single effective disposition, count and reason consistency, bounded progress | Static wiring + owner GUI/logs |
| Cache / history | No old session mutation; fresh namespace and compatibility decision | Read-only linked evidence; test only changed storage contract |
| COPY / recovery | Preserve source bytes, correct final decisions, no silent overwrite | Code review + small fixture if changed |
| Performance | Bounded candidate/window/memory, no repeated model load/decode; stage/queue/cache timing | Owner logs; no default benchmark |
| Build / models / handoff | D002/D003/D008/D009; artifact hash, actual embedded lookup; no accidental release | Read-only wrapper check; non-Qt layout gate; actual build only if requested |

## Evidence-first fixes and bounded execution

1. Record exact owner run ID/generation, observed vs expected, evidence source, effective Gu, model/cache versions and relevant asset IDs (redacted).
2. Trace the actual source call path. Separate confirmed bug, plausible hypothesis and unknown. Preserve old records and first failure; do not overwrite receipts.
3. Identify a minimal change and hard negative; write the impact row before editing. One hypothesis/patch at a time, within D014. Do not fix out-of-scope failures to make unrelated green.
4. AI static/targeted non-Qt verification only. Owner reruns the app when appropriate; compare linked logs/measurements, not just counts. If a claim requires unavailable evidence, state NOT_VERIFIED.
5. Run long child commands through existing bounded supervisor when applicable; record actual exit, timeout, stderr/last phase, PID + creation time and owned descendants. Only terminate owned process tree; never kill all OTIS/Python, forced-exit for green, skip failing assertions or increase timeout just to pass.
6. On worker/native issue, inspect ownership, queue/generation, transaction lifecycle and cancellation. No QThread.terminate, no nested processEvents during mutation, no blocking GUI waits to hide a hang. No Qt automation unless explicitly requested.

## Build freeze and evidence rules

Source commit and build inputs must be clean before build. No code changes while build runs. Record build source commit separately from later docs-only commits; no rebuild just for a report. Check pinned dependency/model/license hashes and actual archive resolver, existing model path and candidate layout. A package report PASS is not owner GUI/runtime acceptance. Preserve previous reports and existing binaries; migration receipts may describe changed layouts without rewriting original reports. For any future explicit release to root EXE, require owner approval distinct from a normal DEV build or portable handoff.
