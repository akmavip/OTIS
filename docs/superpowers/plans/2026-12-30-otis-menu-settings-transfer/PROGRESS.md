# Progress checkpoint

PLAN_CONTRACT_ACK=v1.2
PLAN_REVISION=1
STATUS=G2_READY
OWNER_APPROVAL=APPROVED
APPROVED_SCOPE=menu_same_moment;advanced_settings_grouping;576_refilter_ab
BRANCH=feature/2026-12-29-ui-studio
HEAD_AT_APPROVAL=3e8f7dfc20b8007d4dae15dc187bb8e2b0f78fa7
BUILD_MODE=NO_BUILD
TARGETED_CHECKS=NOT_RUN
GUI_OWNER=GUI_PENDING_OWNER
REAL_RUN_EFFECTIVENESS=NOT_VERIFIED
PERFORMANCE_EVIDENCE=NOT_RUN

Owner decisions are recorded in 00-README.md. Unrelated dirty files remain untouched.

## G2 update

- Menu same-moment mask implemented in review_filters, photo_grid, otis_shell and MainWindow dispatch.
- Targeted logic: `tests/unit/test_gallery_selection.py` 2 passed with `PYTHONPATH=src`.
- AST/compile: changed Python files compile successfully.
- GUI_OWNER: GUI_PENDING_OWNER. Native menu not automated.
- Advanced settings: scope approved, implementation not yet complete.
- 576 A/B refilter: NOT_RUN. Existing PHASE-8 evidence is historical and does not prove verification ON/OFF on the same snapshot.

Scope revision: owner explicitly narrowed Tắt cùng khoảnh khắc to KEEP only. ALL retains Tắt biến thể khác only.

Scope revision 2: owner removed both exclusion actions from ALL. ALL now exposes only keep/reject; KEEP exposes variants/moments.

## G2 continuation

- Added a checkable `Thiết lập nâng cao` control in `SettingsDialog`. Technical controls are hidden by default and revealed without changing serialized settings. The main controls remain the user-facing presets and output choices.
- Static compile passed. UI remains `GUI_PENDING_OWNER` because native Qt layout was not automated.
- Read-only local evidence found 576-photo refilter parity runs with both `verify_images=false` and `verify_images=true`. The parity reports prove 576 records and hashed result identities, but their `metrics` field is null and no linked elapsed stage receipt is present for the true/false pair. Existing PHASE-8 timing remains historical, so performance conclusion is `NOT_VERIFIED`.

## Measurement follow-up

- Concrete refilter timing observed for a 576-photo `verify_images=false` run: 62,360 ms to notification. Stage metrics: validation 2,709.33 ms, compute 53,651.24 ms, grouping/budget 50,803.42 ms, write 2,391 ms.
- No equivalent linked refilter timing exists for a `verify_images=true` 576 run. Existing `verify_images=true` files are parity/fresh-analysis receipts, not refilter wall-clock receipts. A/B result remains `NOT_VERIFIED`, not inferred from fresh analysis.
- Advanced settings now hide both controls and their form-row labels, then restore them when expanded. Static compile passed.
