# Impact map

| File/symbol | Action | Protected invariant | Minimal verification |
|---|---|---|---|
| `src/otis_culling/desktop/review_filters.py` `BATCH_ACTIONS`, mask helpers | EDIT | mask session, per-asset scope, COPY exclusion, undo/redo | deterministic non-Qt mask tests |
| `src/otis_culling/photo_grid.py` `_batch_menu` | EDIT | menu only in ALL/KEEP, disabled invalid selection, Vietnamese labels | AST/diff + menu contract inspection |
| `src/otis_culling/desktop/otis_shell.py` batch apply/commit | EDIT | one mask history entry, selection validation, refilter stability | targeted filter logic |
| `src/otis_culling/app.py` transfer scope | READ_ONLY unless evidence demands | expected COPY IDs, stale guard, no source mutation | source-call inspection |
| `src/otis_culling/desktop/profile_editor.py` and settings controls | CONDITIONAL | saved profile keys, old snapshots, mode compatibility | settings serialization test if edited |
| transfer/refilter timing paths | CONDITIONAL | SHA safety, journals, cancellation, snapshot identity | bounded timing receipt on requested 576 history |

Unlisted files remain READ_ONLY until this map is updated and owner approves the extension.
