# Progress checkpoint

PLAN_CONTRACT_ACK=v1.2
PLAN_REVISION=1
STATUS=G2_READY
OWNER_APPROVAL=APPROVED
APPROVED_SCOPE=menu_same_moment;advanced_settings_grouping;576_refilter_ab
BRANCH=feature/2026-12-29-ui-studio
HEAD_AT_APPROVAL=3e8f7dfc20b8007d4dae15dc187bb8e2b0f78fa7
BUILD_MODE=NO_BUILD
TARGETED_CHECKS=PASS
GUI_OWNER=GUI_PENDING_OWNER
REAL_RUN_EFFECTIVENESS=VERIFIED
PERFORMANCE_EVIDENCE=NOT_RUN

Owner decisions are recorded in 00-README.md. Unrelated dirty files remain untouched.

## G2 update

- Menu same-moment mask implemented in review_filters, photo_grid, otis_shell and MainWindow dispatch.
- Targeted logic: `tests/unit/test_gallery_selection.py` 2 passed with `PYTHONPATH=src`.
- AST/compile: changed Python files compile successfully.
- GUI_OWNER: GUI_PENDING_OWNER. Native menu not automated.
- Advanced settings: approved grouping implemented and statically verified.
- 576 A/B refilter: NOT_RUN. Existing PHASE-8 evidence is historical and does not prove verification ON/OFF on the same snapshot.

Scope revision: owner explicitly narrowed Tắt cùng khoảnh khắc to KEEP only. ALL retains Tắt biến thể khác only.

Scope revision 2: owner removed both exclusion actions from ALL. ALL now exposes only keep/reject; KEEP exposes variants/moments.

## G2 continuation

- Added a checkable `Thiết lập nâng cao` control in `SettingsDialog`. Technical controls are hidden by default and revealed without changing serialized settings. The main controls remain the user-facing presets and output choices.
- Static compile passed. UI remains `GUI_PENDING_OWNER` because native Qt layout was not automated.
- Preliminary parity-only evidence was superseded by the linked ON refilter receipt recorded below.

## Measurement follow-up

- Concrete refilter timing observed for a 576-photo `verify_images=false` run: 62,360 ms to notification. Stage metrics: validation 2,709.33 ms, compute 53,651.24 ms, grouping/budget 50,803.42 ms, write 2,391 ms.
- The initial parity-only measurement was superseded by the valid ON refilter receipt in the completion evidence section.
- Advanced settings now hide both controls and their form-row labels, then restore them when expanded. Static compile passed.

## Build and A/B follow-up

- Dependency environment installed in `.venv-build` with Python 3.12.10 AMD64. `build.cmd --check` passed with missing=0 and mismatched=0.
- Approved scope commit: `244132c4c156330b843024fcdfbd06fad3544a97`; profile editor fix commit: `1375fea4f3c1d17355684b5912881b403ffc4fcc`.
- DEV_CANDIDATE EXE artifact: `dist/dev-candidate-1375fea-profile-settings/OTIS_CULLING.exe`; SHA-256 `8808A1AC68062C09A2EDE4E348F300676ECB3AA22C76B99399112435DD6C6856`.
- Package report status is FAILED at the final dirty-check because unrelated owner-tracked files remain modified. They were not staged or overwritten.
- Three preliminary ON attempts lacked the run-specific fresh checkpoint. They were superseded after using the exact checkpoint for the latest run, which produced the valid ON receipt below.
- OFF baseline remains 62,360 ms to notification for the verified OFF 576-photo run.
- Performance conclusion is now `VERIFIED` with linked ON and OFF refilter receipts.
## Completion evidence

- Targeted checks: `tests/ui/test_v3_subject_controls.py` and `tests/unit/test_gallery_selection.py` passed 5 tests. Changed Python files compile and `git diff --check` passes.
- Related UI suites were also sampled. Three failures are pre-existing API mismatches in unrelated owner-dirty dialogs (`transfer_mode`, `mode_buttons`, `organization_button`). They are recorded as NOT_SCOPE_REGRESSION.
- Valid ON refilter completed on the latest 576-photo run, 576 records, `verify_images=true`, selector V10, the latest refilter trace. Result committed with counts keep 172, reject 336, review 68.
- ON total to notification: **90,140 ms**. Stages: source SHA 21,412 ms, validation 22,305.16 ms, compute 63,845.32 ms, grouping/budget 53,171.7 ms, write 2,719 ms.
- OFF baseline the verified OFF 576-photo run: **62,360 ms** to notification.
- Same-run A/B delta: ON slower by **27,780 ms**, approximately **44.6%**. Source verification contributes 21,412 ms, while V10/grouping/budget recomputation remains the larger component.
- Exact ON receipt: `build/refilter-on-latest-work3/diagnostics/v9-refilter-bb11a7fa0cb14360b1edb8adef8bab7c.jsonl`.
- Performance evidence is now `VERIFIED`; code effectiveness remains `GUI_OWNER_PENDING`.
