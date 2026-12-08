# 01 - Source Impact Map (v11.7 pool optimization)

Verified live on branch `v9/update` @ `7a44fcc`, 2026-12-07.

## EDIT

| File | Change | Symbols |
| --- | --- | --- |
| `src/otis_culling/performance/analysis_pool.py` | EDIT: `score_batch` wave-sync -> async dispatch (shared queue + bounded in-order reorder buffer); dispatcher lien tuc xuyen batch; lane-shrink hysteresis; spawn cac lane con lai song song sau witness wave. `_serve` (worker entry) KHONG doi. | `OrderedAnalysisPool`, `score_batch`, `_Lane`, `_start`, `_target`, `Result` |
| `src/otis_culling/workflows/stream_analysis.py` | EDIT: cho pool an lien tuc xuyen batch; chay finalize cho scene dong trong luc scoring (hook moi, hinh dang chinh xac o G2); final manifest pass + `finalize_groups` o cuoi giu nguyen. | `analyze_stream`, `score` (hop dong in-order giu nguyen) |
| `src/otis_culling/culling/scenes.py` | EDIT (scoped): entry moi chay incremental cho scene dong, tai su dung `_CandidateIndex`, `_evidence`, `scene_candidate`, `analyze_scene_subjects`, `protect_complementary_sources`, `refresh_scene_variants`; `apply_scenes` hien tai giu nguyen lam final pass cho scene chua dong + anh khong timestamp. | entry moi (ten dinh o G2), `apply_scenes` (giu) |
| `tests/test_analysis_pool_logic.py` (new) | ADD: non-Qt tests - in-order yield khi lane xong lech thu tu (fake lane); khong con wave barrier (lane ranh keo viec ngay); hysteresis (khong pop khi target dip 1 lan); witness-first; lane loi -> fallback yield None; buffer co gioi han. | - |
| `tests/test_scene_streaming_logic.py` (new, ten dinh o G2) | ADD: non-Qt tests - dieu kien dong scene (max_time+10s); anh khong timestamp bi giu; scene id/membership giong het whole-run `apply_scenes` tren fixture (ke ca fixture anh lech thu tu / khong timestamp). | - |

## CONDITIONAL (chi sua khi G2 chung minh can, cap nhat map truoc)

| File | Condition | Symbols |
| --- | --- | --- |
| `src/otis_culling/culling/groups.py` | Chi khi final `apply_groups` can bo qua scene da dong (co che skip/reuse). Neu final pass lam lai toan bo ma van cho ket qua giong het thi khong sua - nhung streaming khi do vo nghia, phai ghi ro. | `apply_groups` |
| `src/otis_culling/engine.py` | Chi khi `finalize_groups` can pass-through cho trang thai scene da stream. | `finalize_groups` |
| `src/otis_culling/performance/perf_planner.py` | Chi khi hysteresis can ho tro tu planner; uu tien giu READ_ONLY (hysteresis trong pool). | `plan_analysis` |

## READ_ONLY (verified, not edited)

| File | Why it matters |
| --- | --- |
| `culling/decision_policy.py` | Rules/thresholds unchanged (PD-07). |
| `culling/delivery_context.py`, `culling/lean_selector_v10.py` | Delivery selection toan cuc + atomic, giu o cuoi (PD-06). |
| `culling/review_quota.py` | Quota toan cuc (10% run), giu o cuoi (PD-06). |
| `culling/table_coverage.py` | Chay o cuoi, re; streaming no la optional, KHONG trong scope. |
| `sources/scanner.py` | `batch_size=8` giu nguyen; PD-02 lam lien tuc phia pool, khong doi scanner. |
| `workflows/adaptive_prefetch.py` | Duong serial cold-prep (`ordered_prepared`) khong doi. |
| `models/*`, `core.py` (`policy_disposition`) | Model, measurement, disposition wrapper khong doi. |
| `desktop/otis_actions.py`, `desktop/offscreen_automation.py` | Caller `start_analysis` khong doi; pool van chi sau `fresh=True` (PD-08). |
| `storage/*` | Snapshot/catalog khong doi. |

## Protected invariants

- Disposition bit-identical: 0 flip vs [private-id] (418/146/12) tren luot fresh 576; bat ky flip nao = FAIL.
- Scene/group/delivery outcome identical: cung scene id, cung membership, cung delivery drops, cung table markers.
- First asset = calibration witness; khong mo rong lane khi chua co peak calibration (khong admission khi chua calibrate).
- In-order delivery cho coordinator giu nguyen (hop dong ORDER_MISMATCH).
- Lane loi -> fallback ve serial (`disabled` + yield None), khong mat anh nao.
- Memory admission qua `plan_analysis` giu nguyen; reorder buffer co gioi han + backpressure, khong vo han.
- Cancel giu nguyen (`should_cancel` o dispatch + receive).
- Manual override / history / checkpoint khong doi; EX-02 backup truoc luot fresh.

## Regression risks (from 07 matrix - Performance row)

- Async dispatch doi thu tu noi bo (buffered) -> giam bang reorder buffer + test thu tu + acceptance 0-flip.
- Scene-closure race: anh den muon join scene da dong -> giam bang luat +10s + giu anh khong timestamp + final-pass reconciliation (final `apply_scenes` phai kiem tra khong scene dong nao co them member; neu co, chay lai scene do - dinh nghia o G2). Hard negative: fixture anh lech thu tu / khong timestamp phai cho scene giong het.
- Coordinator thanh nut that moi: cong viec serial moi anh (checkpoint put + deepcopy publish) co the khong kip 6 lane -> giam bang timing mark PD-09 + bao cao o EX-01; neu do duoc thi can PD rieng, khong sua voi trong ban nay.
- Hysteresis giu lane lau hon khi target dip -> gioi han: chi ap dung dip nho / co dinh thoi gian, khong bao gio vuot cap cua `plan_analysis` hien hanh; ap luc bo nho that su van duoc pop ngay.
