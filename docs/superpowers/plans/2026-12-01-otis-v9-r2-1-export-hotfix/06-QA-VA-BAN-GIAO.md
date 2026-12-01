# 06 — Sole QA manifest R2.1
Contract [02](../../../engineering-contract/02-LEAN-QA-LOGS.md), [03](../../../engineering-contract/03-BUILD-HANDOFF.md), [07](../../../engineering-contract/07-REVIEW-GATES.md); D004–D006/D009/D011–D014. One agent; no Qt, native models, actual source images, full suite, album/benchmark/COPY. Use pinned interpreter existing site packages, isolated AppData/TEMP, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, -B, -p no:cacheprovider -o addopts= --basetemp owned new temp. Existing tools/qa_v5.py::run_child helper only, receipt/exit/source identity/PID/deadline. Initial RED + bounded GREEN; D014 retry budget. Do not repeat unrelated tests.
| Check | Trigger | Deadline | Initial |
|---|---|---|---|
| Git/read-only + build.cmd --check | G0 | 60s | PASS preflight |
| Q21 tests/unit/test_v9_shoot_r21.py::test_natural_real_adapter_and_export | P0–P3/P6 RED/GREEN | 120s | NOT_RUN |
| Q22 tests/unit/test_v9_shoot_r21.py::test_partial_membership_and_cheap_budget | P1–P5 RED/GREEN | 90s | NOT_RUN |
| R2 Q3 tests/unit/test_v9_shoot_r2.py::test_background_context_and_content_boundaries | actual changed geometry/context dependency | 90s | NOT_RUN |
| R2 Q4 tests/unit/test_v9_shoot_r2.py::test_editorial_rank_cap_and_safe_replacement | selector witness/closure | 120s | NOT_RUN |
| R2 Q5 tests/unit/test_v9_shoot_r2.py::test_pair_cache_trace_and_export_contract | changed pair/budget + export regression | 120s | NOT_RUN |
| changed-file AST + git diff --check incl new files, one scoped review | G3 | 60s | NOT_RUN |
| build.cmd, clean approved source; report/PE/SHA/embedded resolver/root/old candidate check | G4 | 1200s + 120s | DEV_CANDIDATE conditional on freeze |
| Owner GUI/COPY/real album/performance | G5 | OWNER | PENDING |

Q21: actual production evidence, generated textured thumbnail; controlled synthetic measured face/pose/raw frame data, tiny fixture fingerprint, stub SFace vectors only (native inference boundary). NATURAL stationary pair independently witnessed live by other same-episode row(s); check positive direct replacement and final kept peer, all actual witness IDs, no promotion of rejected witness. Hard negatives missing crop coverage, hand/action change, manual reject target, changed intent/guest, no verified live proof. Verify exact export mask IDs, reason and saved metadata suspension on witness/peer edits. No fabricated observed album counts.
Q22: real pair cache and context builder; geometry unknown / mismatched face counts/intent cannot spend SFace, partial observed same participant but unknown physical types gets no cap, no identity chain or cache-only decode; bounded preprobe + ORB cap; compare generated crop/overlap result, same content vs missing coverage guard. Stub slow boundary only as needed. Check counters and timing source-call wiring; no performance claim.
Legacy Q3/4/5: existing nodes unchanged; rerun only changed dependencies; Q1/Q2 unaffected settings/role interface receipts not replayed. Q4 fixture provider lacks prepare; optional hook compatible. If a planned witness cannot be executed, mark NOT_VERIFIED and state exact missing branch. No Q4b/Q6/model work.

G5 owner checklist: open candidate, default Gu and 1/2/1/1 caps, active/pending display, black/yellow tabs, history double click/Enter and Xóa only, tag mask count and copy selection; no actual COPY by AI. Run fresh -002/1 matching H5 and collect RUN_COMMITTED build receipt SHA/commit/run_id/generation, source fingerprint manifest/count, fresh token/provider, results/reasons and K4 + nine pairs; compare H3 manual difference separately. Stage timing: overall/pre/finalize/selector, ORB attempts/budget, observed vs verified contexts, source validation and SFace preview/full decode/hits, first/middle/last. If 25–30% not achieved or old 9 not restored, report evidence and HOLD; no forced drops. Quality and runtime owner acceptance independent of G3/G4.

## Execution receipts
See PROGRESS (single checkpoint): Q21/Q22 RED expected assertion failures; GREEN Q21/Q22/Q3/Q4/Q5 PASS. Final Q21/Q22/Q3 PASS after scoped review; Q4/Q5 receipts reused only for unchanged exercised behavior. Native SFace stage timing wiring static-only, not runtime measured. G4 BUILD_PASS after owner delegation (receipt in PROGRESS); G5 owner pending, no handoff.
