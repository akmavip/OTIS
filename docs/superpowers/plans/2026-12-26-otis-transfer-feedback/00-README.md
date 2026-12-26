[Contract](../../../engineering-contract/00-START-HERE.md) v1.1 + 01-04,06,07. PLAN_CONTRACT_ACK=v1.1 D001-D016.
G0 clean v9/update 1296b1e ahead 8 origin/v9/update. Independent owner request for immediate transfer feedback. NO_BUILD. No blocker. Shared checkout models via installed.py/package_windows.py unchanged.
G1 impact and QA in this master. G2 single agent. G3 static only. G4/G6 skip build, commit and delivery. G5 owner GUI and linked logs only.
## Impact
EDIT src/otis_culling/desktop/otis_actions.py GalleryActions.transfer (transfer_button.clicked) paint preparation before open_transfer, remove duplicate can_transfer, restore via refresh. READ_ONLY app.py open_transfer retains authoritative gate, stale checks and modal dialog.
EDIT src/otis_culling/desktop/transfer_dialog.py TransferPlanDialog.preview_plan (preview_button.clicked) paint checking before selection/plan and restore on failure. Preserve bool, no auto-copy.
All other matrix rows READ_ONLY including worker, Gu, decisions, history, source, cache, journal, hashes and COPY confirmation. No state migration. Risk stuck buttons or bypassed validation. Roll back only these UI hunks if needed.
## QA manifest
G3 changed AST and git diff --check within 30s plus scoped review, D014. No decision logic or persistence change. G5 owner checks immediate feedback, cancel, stale block, invalid destination retry and preview before confirmation. If slow capture exact step/run and timing logs. No real run supplied.

Owner revision: replace inline labels with centered modal feedback. EDIT GalleryActions.transfer remove inline text. EDIT app.py open_transfer / _prepare_transfer_dialog to show TransferBusyDialog until setup is ready. EDIT transfer_dialog.py TransferBusyDialog, PreviewWorker, TransferPlanDialog.preview_plan, closeEvent/reject to keep file checks off GUI thread and guard premature close. Preserve selection on GUI, existing plan builder, validation and confirmation. Risk worker lifetime and stale preview. G3 AST/diff plus isolated non-Qt stub worker success/error, 30s. Owner checks dialog, Escape, retry and confirmation. Same NO_BUILD, rollback scoped hunks only.
EDIT MainWindow.closeEvent: guard preview before shutdown because _active_workers only tracks copy_worker. No cancellation changes.
G4 revision supersedes NO_BUILD. Owner approves local commit of 3 UI files and both plan files, DEV_CANDIDATE build.cmd (1200s), verify PE, hash, shared models and report. No push. G5 owner tests dialog, G6 skipped.
