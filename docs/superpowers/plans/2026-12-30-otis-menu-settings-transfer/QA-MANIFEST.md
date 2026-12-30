# QA manifest

| Selector | Trigger | Status |
|---|---|---|
| Changed Python AST + `git diff --check` | every code batch | PASS |
| mask/COPY ID contract tests | menu mask change | PASS |
| profile serialization regression | only if settings UI is edited | PASS (5 focused UI/unit tests) |
| 576 history refilter A/B | owner-requested performance check | PASS, ON 90,140 ms / OFF 62,360 ms |
| GUI owner checklist | after approved candidate | GUI_PENDING_OWNER |
| build | only if explicitly requested | DEV_CANDIDATE artifact created from `1375fea`, final dirty-check warning recorded |

576 protocol: use one read-only historical run and two isolated measurement namespaces. Keep source, catalog, models and old run read-only. Run with verification ON and OFF, record run_id/generation, settings identity, source fingerprint mode, stage timings, result counts and exact elapsed time. Do not infer a speedup from prior runs with different worker schedules.

Expected hard negatives: no decision/group/manual/representative changes, no COPY membership drift outside the requested mask, no source writes, no stale run reuse.
