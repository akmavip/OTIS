# QA-MANIFEST — V9 UI & Export Hotfix

Contract: [02-LEAN-QA-LOGS](../../../engineering-contract/02-LEAN-QA-LOGS.md), [03-BUILD-HANDOFF](../../../engineering-contract/03-BUILD-HANDOFF.md), [07-REVIEW-GATES](../../../engineering-contract/07-REVIEW-GATES.md). D004–D006, D009, D011–D014 apply. One manifest, one PROGRESS.md. All below NOT_RUN until owner authorizes execution; this is planning only.

## Allowed AI checks

| Selector/evidence | Trigger | Deadline | Status | Why |
|---|---|---:|---|---|---|
| git read-only branch/HEAD/upstream/status; build.cmd --check | G0 | 60s total | NOT_RUN (execution) | Confirm pinned env and actual build entrypoint; no build/setup |
| Changed Python AST + git diff --check (incl staged/explicit untracked paths) | Each changed batch | 60s | NOT_RUN | Syntax, whitespace and scope only, no imports of UI |
| tests/unit/test_v9_ui_export_hotfix.py::test_default_ui_profile_migration_once_and_preserves_snapshots | A1 | 60s per invocation | NOT_RUN | UI default and migration, legacy guards |
| tests/unit/test_v9_ui_export_hotfix.py::test_notification_snapshot_migration_and_same_run_history | B | 60s per invocation | NOT_RUN | Additive SQLite metadata, immutable history, COPY compatibility |
| tests/unit/test_v9_ui_export_hotfix.py::test_tag_exclusion_export_exact_ids_and_revalidation | C | 90s per invocation | NOT_RUN | Same keys and logical IDs, overlap, reject/no-mask/revalidation |
| Final source-impact self-review (one) | G3 | bounded to changed callers | NOT_RUN | Static regression matrix, no full QA |
| cmd.exe /d /c build.cmd | G4, after committed/frozen source | 1200s per build attempt | NOT_RUN / DEV_CANDIDATE | One requested build; actual report/embedded resolver verification |
| EXE PE/header, report fields, SHA256, model layout/root EXE/old candidates | G4 | 120s after exit | NOT_RUN | Validate real package evidence, not native smoke |
| Owner manual GUI and real functional/COPY run | G5 | OWNER | GUI_PENDING_OWNER / EFFECTIVENESS_NOT_TESTED | Actual UI and output |
| Owner workload and linked timing logs | G5 | OWNER | PERFORMANCE_NOT_TESTED | Real measured behavior only |

### Test contracts (exact new nodes; no Qt objects, no model inference)

Use existing pinned interpreter; if venv launcher returns 103, use existing build/eta-python/cpython-3.12.10-windows-x86_64-none/python.exe and existing .venv-build/Lib/site-packages, PYTHONPATH including repo/src. Verify availability; do not install/upgrade. Run from repo, PYTHONDONTWRITEBYTECODE=1, isolated temp/SQLite; no actual AppData or source photos. tests/conftest.py existing model isolation is preserved. Example command (after resolving pinned $py and $env:PYTHONPATH):
    & $py -B -m pytest -q tests/unit/test_v9_ui_export_hotfix.py::test_default_ui_profile_migration_once_and_preserves_snapshots
For B/C substitute the exact listed node. One RED then GREEN where valuable, not repeated by default. No pytest collection across other files, Qt, GUI launches, benchmark, full album, legacy release or broad replay. Missing test environment -> BLOCKED_ENV; do not bypass failure.

A1 test_default_ui_profile_migration_once_and_preserves_snapshots:
- Use real ProfileStore + sqlite3 fixture. Assert app opt-in fresh uncustomized factory default == (FACTORY, "less_review"); default legacy API without opt-in still automatic.
- Existing factory automatic migrates once; custom mode, cautious, standard (legacy valid), already less_review unchanged. User subsequently sets FACTORY+automatic and reopen stays automatic; marker once.
- Compare profile payload, factory_delivery_options and representative old saved snapshot bytes/values before-after (only default row/marker may change); no changes to parameters of any three modes or factory_snapshot() default. Inject marker insert failure on isolated DB: atomic rollback prevents partially migrated default. Old version flags preserved.

B test_notification_snapshot_migration_and_same_run_history:
- Use actual new storage helper, initialize exact old otis_notifications schema with old unread and COPY rows; migrate twice (one nullable result_json column), preserve old IDs, timestamps, read and original fields.
- Insert two committed analysis/refilter events sharing same run_id with different snapshots (e.g. 844 total, 451/0/393 Automatic vs 446/0/398 Less Review), then read: both retain own counts/mode despite later result. Legacy missing policy mode shows unknown/not invented, legacy rows without metadata still readable. Mutating original dict/settings after insertion cannot change saved snapshot.
- COPY and FAILED have no misleading result metadata, same old text/fields; malformed optional metadata handled per-row without losing notification list. No updates to unrelated fixture saved_runs. Assert actual insert/read path, not a mock copy of SQL.

C test_tag_exclusion_export_exact_ids_and_revalidation:
- Build fabricated PhotoAnalysis/IndexedPhoto fixtures via production review_filters helpers, no model calls. Index same membership keys as displayed count (including canonical BLUR aliases, quick DUPLICATE membership, why/tag distinction). 466 logical KEEP with exactly three matching Mờ/rung => 463 eligible; count remains 466. Include manual KEEP with/without excluded tag; no decision/revision mutation. Include unrelated REJECT/REVIEW/technical records; no new eligible outcomes.
- Two disabled keys overlap: eligible IDs == all KEEP IDs minus union; removing mask restores exactly original set; unknown key with no membership does not drop any; all excluded => 0; no mask => original selection/order. Tag viewing navigation does not feed export (pure helper accepts only exclusions, no issue_filter/visible argument).
- Compare exact IDs from eligible_keep_ids(ReviewFilterIndex, keys) and select_export_records(saved_records, keep=True, excluded_keys=keys, expected_keep_ids=ids). For REJECT, mask ignored. For changed saved KEEP/outcome/tag membership producing different set with same run_id => ValueError, fail closed. Same membership with decision revision change still uses existing bind_decisions check in dialog (static). Family fixture logical asset one ID with JPG/RAW paths, selected logical record unchanged; actual existing COPY preflight/transaction reviewed, no files copied in AI test.
- Ensure no actual DB/cache/decision writes or hidden data mutations. One test node can use parametrized or multiple small assertions; avoid slow setup and redundant legacy cases.

### Static + provenance

AST parse changed Python via pinned python -B and ast.parse/read_text(encoding="utf-8-sig") without importing UI; list exact files. git diff --check and git diff --cached --check, verify new file whitespace by explicit read/check or staged scoped diff. Compare final diff to impact map, protected symbols and baseline. If U05 makes old UI test expectations stale, record this as owner-approved UI change; do not edit/run those tests here. Scope unchanged except exact new tests/docs and declared code.

For every actual command record in PROGRESS.md or referenced receipt: selector/command, source commit or diff identity, data identity, exit, duration, stdout/stderr or receipt path, PID/creation time for long processes. Long commands use existing bounded supervisor if available or equivalent owned deadline and kill only owned descendants on timeout. D014: initial witness + max two reasoned hypotheses/attempts, two timeouts or unresolved -> BLOCKED. No silent timeout extensions, forced green, replay after resume, or unrelated fixes. GUI-only layout has static/owner evidence, no synthetic Qt test.

## DEV build gate (only after approval, no handoff)

- G0 read-only verify build.cmd, tools/package_windows.py::verify_build_inputs/verify_runtime_assets/inspect_archive/verify_shared_model_layout/main and models/installed.py::model_directory. Run build.cmd --check once; expected pinned 3.12.10 AMD64 and existing PyInstaller, proposed non-existing dist path. A check-only receipt is not a build PASS.
- Before actual build: record baseline root EXE SHA256/size/time and existing candidate directory names+EXE metadata (verify no changes; do not hash entire old model folders unnecessarily); verify shared model paths and input lock; git source commit frozen, tracked status clean. Stage only approved exact paths (including plan/checkpoint), normal commit/push v9/update after owner execution approval. Record build source commit separately.
- Execute one bounded cmd.exe /d /c build.cmd, output path generated by wrapper dist/dev-candidate-<commit12>-<unique>. No changing tracked inputs while running. No automatic dependency setup, copies, symlinks/junctions or model download. If layout/inputs incompatible, BUILD_BLOCKED_CONTRACT/BLOCKED_ENV as applicable; no hidden fallback or old packager.
- Require exit 0, new OTIS_CULLING.exe, valid PE signature and nonzero size, build-report.json status PACKAGE_CONTENTS_VERIFIED, build_mode DEV_CANDIDATE, source_git_commit exact frozen HEAD, runtime_model_layout SHARED_CHECKOUT, runtime_model_relative_path resolves repo/models, verified runtime_model_sha256/model_asset_sha256 and lock/provenance from actual packager. Actual embedded resolver verification via inspect_archive, no launch. Confirm candidate/models absent including junction/symlink, root EXE original hash unchanged, previous candidate paths/EXEs unchanged. Independently recompute EXE SHA256 and compare report, store optional lightweight SHA256SUMS.txt only in new candidate if useful; not portable handoff.
- If build fails, record exact error/exit/owned PID. Do not call a failed candidate valid, delete it automatically or rebuild merely for docs. A substantive in-scope failure gets D014 only; another build needs a genuine corrected input, not additional QA. Final docs-only receipt may commit/push if authorized; no build for docs. No HANDOFF_PORTABLE.

## Owner-only manual checklist (8 requirements)

| ID | Owner steps | Expected / hard negative |
|---|---|---|
| U01 | Open DEV app; inspect Gu; set another mode as default and reopen if desired | Initially OTIS mặc định · Ít duyệt; owner choice persists, personal Gu untouched |
| U02 | Look at Đạt/Duyệt/Lỗi | Wider spacing, correct labels/counts and active tab; other segments unchanged |
| U03 | Open older Ít duyệt or Tự động history, choose different next Gu; refilter or cancel/fail | Distinct Đang hiện vs Chờ lọc lại, actual old snapshot until success; same-mode changed parameters also pending; snapshot detail works |
| U04 | Complete analysis/refilter then open bell; refilter same run with changed mode; inspect earlier notices | Each new event has own mode/counts; old missing info not invented; time/read/delete/double-click and COPY notice unchanged |
| U05 | Double-click a history row; Mở/Enter; missing source/relink cancel if applicable | Opens correct run, no Xóa button, no history/source deletion |
| U06/U07 | Open tree and traverse drive/profile/Desktop; click folder, Enter/double-click behavior as previously supported | Few levels expanded, dot folders hidden everywhere, valid normal dirs visible, no auto scan or selection |
| U08a | Open completed KEEP tab, note original count K and tag n; untick, tick, overlap two tags, positive click, reset | Gallery hides exact IDs; tab total K unchanged, transfer count K - distinct excluded. Checkbox remains reachable; positive filter does not restrict COPY; no outcome/history change |
| U08b | Open COPY preview into a new owner-chosen destination; compare selected logical IDs, confirm only if correct; inspect RAW+JPG family where applicable | Preview/button/confirmation match same eligible set. File count can differ from asset count; no source removed; excluded files absent; stale/source/technical protection still works; REJECT legacy path unaffected |
| U08c | Switch tabs/Gu pending, manual keep/reject if desired; reopen other run, refilter success | Mask survives within same run as T06; reset on new snapshot/refilter success; hủy/lỗi does not falsely commit. Zero eligible disables transfer |

No owner test is a prerequisite for AI CODE_COMPLETE, but GUI_OWNER_PASS and actual effectiveness require owner's evidence. If owner reports a failure, apply 07 evidence-first; no extra AI GUI.

## Owner run evidence and log protocol (after build only)

Record candidate EXE path, SHA, exact build commit, run ID/generation, source root/count/fingerprint, effective Gu snapshot incl mode/versions, cache/fresh selection, model hash/provider and available timing. V9 worker calls timing.run_log; when checkpoint_path is set and delivery_enabled(settings), app.py creates checkpoint_path.parent/diagnostics/v9-<uuid>.jsonl. OTIS_CULLING_TIMING_LOG opt-in also exists. Default SessionStore.root is %LOCALAPPDATA%/OTIS_CULLING (home fallback); explicit data_dir overrides it. Resolve actual checkpoint/run linkage, not just the default folder. Session catalog is catalog_for_workflow(session_store.root, workflow_version); trace collect_run_trace can be bounded/redacted; fresh_cache_path isolates checkpoint only. Identify exact run, not a previous run by timestamp. Prefer existing UI log/export/diagnostic paths; inspect read-only, no new logging framework. For fresh requested, verify cache paths and evidence before claiming full inference. For cached refilter, verify same run update; event snapshot preserves event-time counts independent of latest run. For COPY verify run-linked journal/plan and selected asset IDs, actual destination result with owner permission; no copying private photos into evidence. Record absent fields NOT_VERIFIED, never manufacture logs.

Report CODE, TARGETED_CHECKS, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE separately; no claim accuracy/output ratio/performance without owner evidence. G6 HANDOFF_PORTABLE = NOT_REQUESTED.
