# QA manifest — smooth UI, review quota, COPY and packaging

| Selector / evidence | Trigger | Time budget | Status | Why it is needed |
|---|---|---:|---|---|
| Changed Python AST + `git diff --check` | Every code batch | 30s | PASS_WITH_CRLF_NOTE | Syntax and whitespace checked. CRLF files need `core.whitespace=cr-at-eol` for a clean diff check. |
| `tests/test_studio_corner_icon_contract.py` plus spacing contract | Icon/grid batch | 60s | PASS | Active filter visibility and fixed GRID gap |
| Profile/font contract and compile checks | Profile/font batch | 120s | PASS | Tab order contract, font registration seam and fallback |
| `tests/unit/test_review_quota.py` plus focused `tests/v5/test_g05_modes_quota.py` nodes | Quota batch | 120s | PASS | 5–10%, 80 cap, protected/manual behavior |
| Notification focused unit/Qt-independent style contract | Notification batch | 60s | PASS | Full unread card presentation without DB semantics drift |
| `tests/unit/test_transfer_plan_preflight.py` and `tests/integration/test_verified_copy_atomic.py` focused nodes | COPY batch | 120s | PASS | Scope, family, metadata, journal, duplicate hash avoidance and atomic COPY |
| `tests/packaging/test_archive_resource_contract.py` plus archive resource verifier | Packaging batch | 120s | PASS | Frozen Qt/font/model resource contract |
| `build.cmd --check` | Only when owner asks build or environment is available | 120s | NOT_REQUESTED | Locked dependency gate |
| Owner GUI checklist | After suitable DEV candidate | OWNER | GUI_PENDING_OWNER | Visual layout, tabs, icons, popup, quota display, COPY dialog |
| Owner fresh real run and timing log | After code/build | OWNER | EFFECTIVENESS_NOT_TESTED | Real output counts and run identity |
| Owner COPY timing log for the 1322-image case | After transfer fix | OWNER | PERFORMANCE_NOT_TESTED | Preview/hash/copy stage evidence |
| Second-machine EXE smoke | After explicit candidate build | OWNER | NOT_VERIFIED | Black-loading/resource behavior |

## Owner GUI checklist

- Open each of Tất cả, Đạt, Duyệt, Bỏ and Dự phòng in GRID. Confirm corner icon appears only in Tất cả, while counts and labels remain correct.
- Compare the 12px proposed grid gap at 100%, 125% and 150% DPI. Scroll, select, drag-select and open detail without losing anchor.
- Open Gu editor. Confirm tab order, no `Ngưỡng phát hiện`, advanced controls in the third tab, smooth font and readable hint sizes. Reopen an old Gu and cancel a dirty draft.
- Run cohorts below 20, around 100 and above 800 images. Confirm auto-review stays within the approved effective quota and protected overflow is explained.
- Create one unread notification and confirm the whole card is champagne-highlighted. Mark read, reopen popup, delete selected and delete all.
- Start COPY for a small KEEP set, confirm plan and destination. Compare preparation timing and verify source files remain unchanged.
- Launch the candidate on a second machine without the development environment. Record whether the UI appears, the first progress frame renders and the first analysis starts.

Exact paths, album names, identifiers, screenshots and raw timing logs stay outside Git under the owner’s private evidence location.

### Follow-up 4

- Check that progress updates keep loading results without adding a panel tooltip. Check the Studio frame, heading and footer on COPY, recovery and the folder picker. The blocking progress frame must have no close action.
- Test both DEV report formats, malformed and mismatched fields, missing resources, altered files and unavailable process monitoring. Check that the actual candidate passes the queue verifier. Separate this evidence from native GUI and real album acceptance.

### Follow-up 5

- Automated checks cover late review limits, protected overflow, verified recovery versus corrupt data, preview and refilter parity, budget notices, history rollback, direct display cache hits and viewport debounce.
- Native acceptance pending. On an existing run, compare Try with Save then refilter at a count target. Check exact counts for Đạt, Duyệt and Dự phòng and whether retaining one photo per series prevented the target. Check Ctrl/Shift selection in temporary history, cancel and delete. Compare icon contrast, yellow guidance, startup grid and reopened history scroll on the same machine.
- Recognition accuracy requires independently labeled table and merge examples. A successful source verification or a retained photo is not an identity accuracy measurement.

### 31/12 · QC-09 and Studio text

- PASS · tests/test_studio_wording.py (10). Four-frame range fixture through keep budget, manual choices and missing anchor, footer and progress, Gu errors, JPG/RAW, duplicate log labels and missing history.
- PASS · 169 tests including the above plus keep pose/session/range/fit/series/decor, budgets v1/v2, context review, Studio QC1, dialog and profile contracts, R3 and Studio preferences. Syntax and menu source inspection passed.
- NOT_TESTED · Native GUI and EXE. Inspect long Gu labels, actual error dialogs, footer, same-pose detail, removed menu actions and correct log selection for duplicate names. No full-album run.

### 31/12 · Display performance phase 1

106 passed in the repository environment (Qt offscreen). Gallery tests cover adaptive memory, history concurrency and cancellation, stale arrivals, navigation, corrupted data, RGB/L/P/RGBA and dimmed pixels, partial viewport readiness and unchanged decisions. Updated older RAW cache fixtures to use PhotoAsset and forward saved fingerprints. Suites include thumbnail LRU, hydration, invalidation, cancellation, QC1, Studio wording, pose, table coverage, table toast, RAW performance and refilter previews. Synthetic A/B asserted cached pixel equality and unchanged decisions. Native scroll, album-wide parity, end-to-end history time, packaged EXE and real hardware acceptance NOT_TESTED.
