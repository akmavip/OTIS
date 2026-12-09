# v11.16 Source impact map

Symbols verified against HEAD `afeff17`. Rules: 01-SOURCE-SAFETY, 07 matrix. Anything not listed is READ_ONLY.

| File / symbol (caller) | Action | Protected invariant | Baseline → expected | State / cache | Minimal verification | Rollback |
|---|---|---|---|---|---|---|
| `domain/settings.py` `KEEP_BUDGET_DEFAULTS_V6`, `validate_keep_budget_options` (profiles, editor, `budget_options`) | EDIT | v1–v5 shapes still valid; unknown shapes rejected | adds v6 shape + `moment_scope` enum + bool | Saved Gu unchanged | `test_v6_shape_and_ranges` | Revert; v5 snapshots unaffected |
| `otis_profiles.py` `_factory_keep_budget`, `save_factory_delivery` (factory snapshot, editor save) | EDIT | v1..v5 factory tables never rewritten; custom Gu untouched | factory → `factory_keep_budget_v6` seeded once | New table only | `test_factory_v6_seeds_from_v5_once` | Old tables intact; drop is unnecessary |
| `culling/keep_series.py` new `frame`, `subject_box`, `Pixels`, `SubjectEncoder`, `pose_groups`, `select_pose`, `representative_check`; `collect_looks(source_fallback=False)` | EDIT | v5 `build_series`, `same_series`, `same_moment`, `select_series`, constants unchanged; `collect_looks` default keeps v5 behaviour | v6 adds pose pass | DINO session per run, in-memory cache only; no persisted cache | Task 2/3 tests | v6 off → v5 path untouched |
| `culling/keep_budget.py` `KEY6`, `SUMMARY_KEY6`, `apply_keep_budget` dispatch, `_apply_v6`, `clear_keep_budget`, `is_reserve`, `touched`, `budget_status` (finalize, refilter, `groups.py`, `core.py`, `app.py`) | EDIT | v1–v5 algorithms and markers unchanged; manual/merge protected (D012) | v6 dispatch; markers `keep_budget_v6` | quality_evidence keys only | N1, N2, N4 tests | Revert |
| `core.py` `policy_disposition` (all dispositions) | EDIT (one condition) | Unmarked snapshots unchanged | recognise `keep_budget_v6` | none | `test_v6_detail_text_pose` (disposition) | Revert |
| `desktop/detail_decision.py` reserve text | EDIT | Other reason texts unchanged | adds POSE + reads v6 first | none | `test_v6_detail_text_pose` | Revert |
| `desktop/profile_editor.py` fields, `fill`, `draft`, defaults, `keep_budget_lines` | EDIT | v1–v5 rows and save path unchanged; owner GUI accepts | v6 rows: spin/checkbox/combobox | none | `test_keep_budget_lines_v6` + owner GUI | Revert |
| `diagnostics/timing.py` `mark_committed` (app refilter + analysis commit) | EDIT | Never raises; RUN_COMMITTED unchanged | refilter also writes KEEP_BUDGET_SUMMARY | diagnostics jsonl only | `test_refilter_log_has_summary` | Revert |
| `analysis.load_rgb` | READ_ONLY (called) | read-only decode, EXIF upright | used by v6 fallback | — | — | — |
| `models/pilot_assets.py`, `performance/session_factory.make_session`, `models/` bytes | READ_ONLY (called) | pinned hash (D002/D009) | DINO reused | — | static | — |
| `storage/v10_preview_store.py`, `models/face_identity.py`, `shoot_evidence_v2._thumbnail` | READ_ONLY (called) | read-only | unchanged use | — | — | — |
| `app.py` | READ_ONLY | refilter/analysis flow unchanged | — | — | — | — |
| `tests/test_keep_pose_logic.py` | CREATE | — | new tests | — | — | — |
| `tests/test_keep_series_logic.py::test_factory_v5_seeds_from_v4`, `tests/test_keep_session_logic.py` (factory asserts), `tests/test_keep_budget_logic.py::test_factory_snapshot_v4_has_keep_budget_defaults`, `tests/test_keep_budget_v2_logic.py::test_factory_v2_migrates_targets_from_v1` | CONDITIONAL | only factory-version expectations v5→v6 | expectations follow PD-02 | — | fence run | Revert |

## 07 regression matrix

| Area | Status | Note |
|---|---|---|
| Source / RAW+JPG | READ_ONLY | Source decode is read-only (`load_rgb`) |
| Model / worker lifecycle | EDIT (bounded) | Existing pinned DINO; one CPU session per run; cancellation checked; no GUI-thread inference (finalize/refilter workers) |
| Quality / grouping / variants | EDIT | Only the selection inside v5 series (approved); unknown cues abstain |
| Gu / settings / legacy | EDIT | v6 new version; v5 kept; factory new table |
| Manual / merge / ledger | READ_ONLY | Protected rows fixed, never lose (N2) |
| Gallery / progress / reasons | EDIT | Disposition + detail text + budget status |
| Cache / history | READ_ONLY | No persisted cache change; old runs unchanged until owner refilters |
| COPY / recovery | NOT_APPLICABLE | |
| Performance | EDIT | Subject encoding ~77 ms/photo CPU (lazy); owner measures `subject_ms` |
| Build / models | DEV_CANDIDATE | `build.cmd`, shared `models/` |
