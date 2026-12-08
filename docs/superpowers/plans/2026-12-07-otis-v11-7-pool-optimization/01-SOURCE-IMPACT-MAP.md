# 01 - Source Impact Map (v11.7 pool optimization)

Verified live on branch `v9/update` @ `7a44fcc`, 2026-12-07.

## EDIT

| File | Change | Symbols |
| --- | --- | --- |
| `src/otis_culling/performance/analysis_pool.py` | EDIT: `score_batch` wave-sync -> async dispatch (shared queue + bounded in-order reorder buffer); dispatcher lien tuc xuyen batch; lane-shrink hysteresis; spawn cac lane con lai song song sau witness wave. `_serve` (worker entry) KHONG doi. | `OrderedAnalysisPool`, `score_batch`, `_Lane`, `_start`, `_target`, `Result` |
| `src/otis_culling/workflows/stream_analysis.py` | EDIT: cho pool an lien tuc xuyen batch; chay finalize cho scene dong trong luc scoring (hook moi, hinh dang chinh xac o G2); final manifest pass + `finalize_groups` o cuoi giu nguyen. | `analyze_stream`, `score` (hop dong in-order giu nguyen) |
| `src/otis_culling/culling/scenes.py` | EDIT (scoped, G2-1/G2-3): `SceneStream` incremental (union-find + `_CandidateIndex` chen tang dan, `finalize_ready`, `closed_snapshot`); `finalize_scene_members` tach tu khoi per-scene cua `apply_scenes` (ca hai cung goi); `apply_scenes(..., streamed_scenes=None)` skip scene khop + `_restore` doi xuong sau phase 1. | `SceneStream`, `finalize_scene_members`, `apply_scenes` |
| `tests/test_analysis_pool_logic.py` (new) | ADD: non-Qt tests - in-order yield khi lane xong lech thu tu (fake lane); khong con wave barrier (lane ranh keo viec ngay); hysteresis (khong pop khi target dip 1 lan); witness-first; lane loi -> fallback yield None; buffer co gioi han. | - |
| `tests/test_scene_streaming_logic.py` (new, ten dinh o G2) | ADD: non-Qt tests - dieu kien dong scene (max_time+10s); anh khong timestamp bi giu; scene id/membership giong het whole-run `apply_scenes` tren fixture (ke ca fixture anh lech thu tu / khong timestamp). | - |
| `src/otis_culling/culling/groups.py` | EDIT (G2-1, CONDITIONAL -> EDIT): `apply_groups(..., streamed_scenes=None)` pass-through sang `apply_scenes`; khi streamed thi goi `refresh_display_names(records)` sau `apply_scenes` de fix display/peer/representative name tu full record set. | `apply_groups` |
| `src/otis_culling/engine.py` | EDIT (G2-1, CONDITIONAL -> EDIT): `finalize_groups(..., streamed_scenes=None)` pass-through sang `DuplicateService(...).apply_groups`. Khong doi logic nao khac. | `finalize_groups` |

## CONDITIONAL (G2 da chung minh: chi con perf_planner; groups.py + engine.py da chuyen sang EDIT o tren)

| File | Condition | Symbols |
| --- | --- | --- |
| `src/otis_culling/performance/perf_planner.py` | G2 ket luan KHONG can sua: hysteresis song hoan toan trong pool; tin hieu ap luc bo nho that (`SERIAL_MEMORY`) da co san tu `plan_analysis`, chi can `_target` tra them `reason`. Giu READ_ONLY. | `plan_analysis` |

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

## G2 definitions (locked 2026-12-08, truoc khi code)

### G2-1 Scene reuse (a) - final pass khong lam lai scene da stream
- `SceneStream.closed`: dict `frozenset(member_ids) -> tuple[DuplicateGroup, ...]` (ket qua cua `finalize_scene_members`), lay qua `closed_snapshot()`, truyen `finalize_groups(..., streamed_scenes=...)` -> `apply_groups(..., streamed_scenes=...)` -> `apply_scenes(..., streamed_scenes=...)`. Ghi chu sua G2 (luc implement): ban dau dinh value la `scene_id`, nhung giu tuple groups de khong doi hop dong tra ve cua `apply_scenes` (caller production bo qua return, test dung no); `scene_id` suy ra duoc qua `_id('S', ids).
- Final `apply_scenes` chay phase 1 TOAN RUN nhu cu (membership cuoi la chuan). Voi moi final scene: neu tap member-id bang dung mot key trong `streamed_scenes` (va khong provisional) -> BO QUA `_restore` + phase 2 cho cac member do, giu nguyen ket qua da stream. Moi scene khac (them/bot member, merge, split, undated join, join muon lech thu tu) -> `_restore` + phase 2 day du nhu cu. Scene da stream nhung khong con xuat hien o final partition thi bi drop (member cua no duoc `_restore` + phase 2 qua final scene cua chung).
- `_restore` doi tu dau `apply_scenes` xuong SAU khi phase 1 phan hoach xong, ap cho moi record TRU member cua scene khop streamed. An toan vi input phase 1 (phash, color_signature, captured_at/timestamp_confidence, source_fingerprints qua `family_digest`) khong bi `_restore` dong vao (`_restore` chi pop KEY burst_v3 + reset decision fields + clear relative-blur key) - da kiem chung `variants.family_digest` + `static_pair.clear_relative_blur`.
- Phase 2 la ham thuan cua (members, settings, service) khi membership da chot (`analyze_scene_subjects`, `protect_complementary_sources`, `refresh_scene_variants` ke ca `evaluate` tung record chi doc/ghi member cua scene do) nen scene khop membership cho ket qua giong het whole-run. Rui ro con lai: thu tu danh gia cap verify (stream danh gia cap khi member den sau duoc insert, doi so dao so voi whole-run) co the lam edge khac nhau NEU verifier khong doi xung -> khi do membership khac nhau -> reconciliation chay lai scene do. Dung theo thiet ke, khong can verifier doi xung.
- Display name: phase 2 khi stream dung label tam tu record da thay; final pass goi `refresh_display_names(records)` trong `apply_groups` khi `streamed_scenes` khac None (chi viet lai display/representative name tu full record set, idempotent). Ghi chu sua G2 (luc implement): KHONG set `peer_name` - whole-run khong bao gio viet key nay (grep toan `src` chi co helper nay viet `peer_name`); set no se them key thua vao evidence so voi whole-run.
- `provisional=True` (live-groups) bo qua `streamed_scenes` hoan toan.

### G2-2 Hook shape (b) - stream_analysis.py
- Scene streaming CHI khi pool active (nhanh pool); nhanh serial/cold-prep khong doi. Pool disable giua chung -> cac batch sau di nhanh cold-prep, khong feed scene nua; final pass xu ly phan con lai.
- Tao ngay sau khi tao pool: `DuplicateService(verifier, should_cancel, on_progress=None)` voi verifier = `CandidateVerifier.configured(store=checkpoint_store, should_cancel=should_cancel, read_vectors=not force_cold)` khi `duplicate_sensitivity > 0` (mirror `engine.finalize_groups`, lazy); `SceneStream(settings, service)`.
- Feed trong nhanh pool, sau vong score + pop RAW cua moi family: `scene_stream.add(records[aid])` cho moi asset trong `report.assets` con trong `records`; `scene_stream.discard(member.asset_id)` cho moi RAW non-primary bi pop. Chi canonical primary vao tracker.
- Sau moi batch (het vong families): `scene_stream.finalize_ready(records)` - chay phase 2 cho scene moi dong; khong bao `on_progress` khi stream (group progress van chi o final pass nhu cu).
- Final call: `finalize_groups(..., streamed_scenes=scene_stream.closed_snapshot() if scene_stream is not None else None)`.

### G2-3 SceneStream (scenes.py) - API + luat dong
- API: `SceneStream(settings, service)`; `add(record)`, `discard(asset_id)`, `finalize_ready(all_records)`, `closed_snapshot() -> dict[frozenset, tuple[DuplicateGroup, ...]]`, `pending_count()`. Index chia se dict evidence voi stream (`_CandidateIndex(self.evidence)`) de `for_asset()` thay duoc record vua insert.
- `add`: record KHONG timestamp tin cậy -> chi ghi phash bands + family digest vao tap chan (held, khong vao union-find); record co timestamp -> chen tang dan vao `_CandidateIndex` (giu sorted bang insort tren `timed`/`timestamps`/band lists) + union-find (digest join truoc, roi neighbor verify y het vong lap phase 1 cua `apply_scenes`: `index.for_asset` + band window +-8, `scene_candidate` voi cung `verify`/`zoom_neighbors` logic, `zoom_seen` rieng cua stream).
- Dong scene khi: watermark (max trusted timestamp da thay) > `scene_max_time + 10s` VA khong con anh khong timestamp nao da thay co the join (khong share phash band voi member nao, va family digest khong trung member nao) VA component khong chua member da `discard`.
- Component da finalize ma sau do co them member (join muon/out-of-order, undated join o final) -> danh dirty: xoa khoi `closed`, khong bao gio stream-finalize lai; final pass chay lai.
- `finalize_scene_members(members, settings, service, *, labels, compact=False, provisional=False)`: tach khoi per-scene cuoi `apply_scenes` thanh ham chung, ca `apply_scenes` va `SceneStream` cung goi (khong duplicate logic). Thu tu: `_restore` tung member (stream: defensive, no-op tren record fresh) -> set KEY dict + group_id -> `analyze_scene_subjects` -> `protect_complementary_sources` (len>1) -> `refresh_scene_variants(compact=compact)`. Streaming goi voi `compact=False` (khop `apply_groups` -> `apply_scenes(compact=False)`).
- Anh khong timestamp: khong bao gio stream-finalize; join o final pass. Anh RAW non-primary bi pop: `discard` - component chua no khong bao gio dong.

### G2-4 Pool constants (PD-01..PD-04, PD-09)
- `REORDER_CAP = 24` outstanding (dispatched - yielded). Dispatcher ngung SEND khi cham cap, van RECEIVE binh thuong -> khong deadlock. Mark `V11_REORDER_BACKPRESSURE` khi vao trang thai cap (moi lan vao mot mark).
- `SHRINK_STREAK_K = 3`: `_update_lanes(target, reason)` - target > lanes: spawn song song toi target, streak=0; target < lanes: streak+=1, chi pop ve target khi streak>=3; target==lanes: streak=0. Pop ngay khong can streak chi khi `reason == "SERIAL_MEMORY"` (plan het budget - tin hieu ap luc bo nho that duy nhat planner phat ra). Khong bao gio spawn vuot target (cap cua `plan_analysis`). Spawn reset streak nen lane vua mo song it nhat 3 lan danh gia thap nua. `_pop_lanes` chi pop lane IDLE (`pending is None`); lane dang busy duoc thu lai o lan danh gia sau (pop lane busy se lam mat asset dang chay).
- `_target` tra `(workers, reason)` thay vi chi workers (noi bo).
- Witness: asset dau tien toan run di mot minh tren 1 lane; sau khi co peak, cac lane con lai spawn SONG SONG (thread moi `_start`, ready <=45s). Dispatcher thread duy nhat so huu lane I/O; `score_batch` generator chi lay ket qua theo dung seq (hop dong ORDER_MISMATCH giu nguyen ca hai dau: dispatcher kiem `seq == lane.pending` + `row.asset.asset_id`; caller kiem `current is asset`).
- `_Lane.receive` giu cho ready-wait; dispatcher poll non-blocking (`conn.poll(0)` + `recv`) voi deadline 120s/lane ke tu luc dispatch; timeout/loi lane -> `V11_ANALYSIS_FALLBACK` + `disabled` + yield None phan con lai (serial fallback trong `score()`).
- PD-02: dispatcher song xuyen `score_batch` (khong drain/close per batch); generator `close()` chi abandon seq chua yield cua batch do (luong thuong la rong). Hang doi feed chi nhan toi da 1 batch (8) moi lan tu caller - rolling window = queue + in-flight + buffer.

### G2-7 Phase-2 re-run safety (xac minh luc implement, 2026-12-08)
- Scene dirty (them member sau khi da stream-finalize) duoc final pass chay lai phase 2 day du: KHONG can mo rong `_restore`. Da kiem chung bang code: `_subject_warnings` xoa `SCENE_CODES` + `FACE_CODES` khoi `issues` truoc khi add lai, reset `review_regions`/`edge_regions`/`unlocated_faces`/`outsider_group`/`turned_away_note`, ghi de `subject_context`/`subject_roles_v5`/`effective_scene_intent`/`delivery_roster_v9`; `assign_auto_roles` ghi de `significance` cho MOI face; `_track_faces` bao phu moi face nen `posed_closed`/`comparison_asset_id` duoc reset cho moi face. `refresh_scene_variants` reset KEY evidence o dau. Phase 2 chay lai cho ket qua giong het chay 1 lan.
- Ghi chu: `refresh_scene_variants` set state trung gian `SCENE`; trang thai cuoi cua scene da confirm la `CONFIRMED` (whole-run cung vay) - test closes-after-max_time assert `CONFIRMED`.

### G2-5 PD-09 mark
- `stream_analysis.score()`: khi pool active, do checkpoint-put + deepcopy-publish moi anh, mark `V11_COORDINATOR_ASSET` (asset_id, elapsed_ms). `timing.mark` la no-op khi khong co trace/log nen khong doi overhead khi tat.

### G2-6 Test file thu hai (c)
- Ten chot: `tests/test_scene_streaming_logic.py` (dung nhu impact map da ghi).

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
