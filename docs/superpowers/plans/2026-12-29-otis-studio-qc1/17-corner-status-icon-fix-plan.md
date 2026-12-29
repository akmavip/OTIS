# Corner Status Icon and Selection Fix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Make the four result states permanently recognizable in the Studio grid while preserving v9 filtering and making selected-image checkmarks persist after pointer exit.

**Architecture:** Keep decision and filter data untouched. Store the approved corner badge vectors as standalone SVG assets, mirror the same vectors in the frozen Python renderer, and paint one 36 Ã— 36 px result badge at the image's upper-right corner. Keep the selection control independent at the upper-left and render it whenever an item is selected, hovered or focused.

**Tech Stack:** Python 3, PySide6 `QPainter` and `QSvgRenderer`, inline SVG assets, bounded non-Qt contract checks, Windows DEV_CANDIDATE packaging.

**Spec:** `docs/superpowers/plans/2026-12-29-otis-studio-qc1/02-OWNER.md`, `docs/superpowers/plans/2026-12-29-otis-v9-ui-studio/03-OWNER-DECISIONS.md`, and the approved icon demo `docs/superpowers/plans/2026-12-29-otis-studio-qc1/16-corner-status-icons-refined-demo.html`.

## Global Constraints

- `PLAN_CONTRACT_ACK=v1.2` and applicable decisions are D001â€“D018.
- Build mode is `DEV_CANDIDATE`. Use the shared checkout `models/` resolver and do not create a local `models/` directory beside the EXE.
- Allowed source files are `src/otis_culling/desktop/result_icons.py`, `src/otis_culling/photo_grid.py`, `assets/icons/corner-status/*.svg`, the focused contract test and this plan/checkpoint documentation.
- Preserve v9 filtering, decision, worker, queue, history, COPY, IDs, manual overrides and source files.
- â€œHiá»‡n káº¿t quáº£ lá»câ€ controls reason tags and diagnostic overlays only. It must not control the result badge.
- The result badge is a 36 Ã— 36 px SVG badge in the image upper-right corner. The selection control remains separate at the image upper-left.
- GUI acceptance belongs to the project owner. Missing native GUI evidence remains `GUI_PENDING_OWNER` or `NOT_TESTED`.

## Review Focus

- A completed card with results hidden still shows the correct result badge. Test the pure state contract and inspect the compact paint path.
- A selected card keeps its checkmark after the pointer leaves. Test selected, hovered, focused and unselected combinations without changing the decision.
- The reject mark is centered and symmetric at 100%, 125% and 150% display scale. Validate the SVG geometry and leave DPI acceptance to the owner GUI run.
- A badge never replaces or mutates a reason tag. Test that `badge_layout` remains controlled by `show_results` while result state does not use that flag.
- Pending or unresolved records do not receive a guessed final-state badge. Test the state helper's `None` branch.

## Impact Map

| File | Action | Protected invariant | Minimal verification |
| --- | --- | --- | --- |
| `assets/icons/corner-status/*.svg` | EDITABLE | Locked v9 colors and four state meanings | XML parse and exact color/path assertions |
| `src/otis_culling/desktop/result_icons.py` | EDITABLE | Frozen builds remain self-contained | Import contract and SVG byte assertions |
| `src/otis_culling/photo_grid.py` | EDITABLE | Selection, filter and tag semantics remain unchanged | AST/text inspection and pure state test |
| `tests/test_studio_corner_icon_contract.py` | EDITABLE | New presentation contract is executable without Qt | Focused Python test |
| `docs/.../17-corner-status-icon-fix-plan.md` | EDITABLE | Plan receipt and scope survive compaction | `git diff --check` |

## Tasks

### Task 1: Lock the SVG asset and state contract

**Files:**
- Create or verify `assets/icons/corner-status/KEEP.svg`, `REVIEW.svg`, `REJECT.svg`, `RESERVE.svg`
- Modify `src/otis_culling/desktop/result_icons.py`
- Create `tests/test_studio_corner_icon_contract.py`

- [ ] Write a focused non-Qt test that parses all four assets, checks the locked colors, checks `CORNER_RESULT_ICON_SIZE == 36` while preserving the 20px toolbar `RESULT_ICON_SIZE`, checks the four renderer states, and checks the reject SVG has two centered diagonal paths rather than a text glyph.
- [ ] Run the focused test and observe the current renderer contract fail before the implementation update.
- [ ] Update `RESULT_SVG` to embed the same four 36px vectors used by the saved assets and keep the source self-contained for packaged builds.
- [ ] Run the focused test again and record the passing result.

### Task 2: Paint the badge independently from filter details

**Files:**
- Modify `src/otis_culling/photo_grid.py`

- [ ] Add a pure `corner_result_state` helper with the precedence `RESERVE`, `REVIEW`, `KEEP/REJECT`, then `None` when no final state exists.
- [ ] Add `_paint_corner_result` using the existing `QSvgRenderer` map and a 36px upper-right image rectangle.
- [ ] Call the corner badge for compact gallery cards regardless of `grid.show_results`.
- [ ] Remove the old result icon from the caption while preserving the v9 caption, filename, and tag geometry.
- [ ] Render the selection control for compact cards whenever selected or focused, with hover behavior unchanged for unselected cards.
- [ ] Run the focused state test and a static AST/diff check. Do not run Qt automation or the owner album.

### Task 3: Package a DEV candidate for owner GUI verification

**Files:**
- Modify `docs/superpowers/plans/2026-12-29-otis-studio-qc1/PROGRESS.md` with the checkpoint and evidence status only.
- Generate `dist/dev-candidate-<sha>-corner-icons/` using the existing packaging tool. Do not commit the generated candidate.

- [ ] Run `git diff --check`, the focused contract test, and Python AST parsing for changed Python files.
- [ ] Run `python -B tools/check_staged_privacy.py` after staging only the approved source, assets, test and plan files.
- [ ] Run `tools/package_windows.py` in `DEV_CANDIDATE` mode and record package verification, EXE size and SHA256 outside Git.
- [ ] Launch the candidate visibly for the owner to test. Do not automate GUI actions or claim GUI PASS.
