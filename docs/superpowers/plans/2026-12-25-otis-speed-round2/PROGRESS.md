# Progress

- 2026-12-25 21:55 preflight verified; branch perf/v9-speed-round2 created, baseline patch snapshotted to otis-codex/dot1/.
- Đợt1: implementing.

## 2026-12-26 overnight final
- Dot1 D -9.594s/1.92% env-only, C base. Dot2 2A+2B kept, 2C dropped, JSONL write lock. Dot3 lane/thread/spin variants all slower, CPU_TARGET=70. Dot4 integration 4x576: C median 569.063s vs C+2A+2B 556.484s (-12.579s), F -12.900s, diff 0/576. Gate 25s FAIL, JPG NOT_TESTED, merge/build BLOCKED, no commit/push/build, root EXE untouched. Codex final review concurs. Owner decision: accept 2A+2B gate exception + finish QA, or architecture round for 2.00 img/s.
