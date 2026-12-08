# OTIS v11.7 - Pool optimization: async dispatch + streamed scene finalization

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07; `AGENTS.md` preflight applies. Rules are cited, not repeated.
**PLAN_CONTRACT_ACK=v1.1**
**Applicable decisions:** D001 (single checkout), D002/D003 (DEV candidate, shared models, no root-EXE overwrite), D004 (owner GUI acceptance 100%), D005 (owner real run; exception EX-01 below), D006 (data read-only; exception EX-02 below), D007 (no measurement/policy/model change - PD-07), D008 (no HANDOFF unless explicitly requested), D009 (pinned toolchain/models), D010 (exact impact map, no unrelated refactor), D011 (one agent, targeted non-Qt checks only), D012 (manual/merge/ledger protections intact), D013 (single checkpoint = PROGRESS.md), D014 (one issue budget: initial + up to 2 attempts), D015 (local commits, exact scope, no push), D016 (contract read before work).

**Owner scope: AUTO-APPROVED 2026-12-08 ~06:57 +07 - chu tu dong duyet toan bo phuong an (PD-01..PD-09 + EX-01 + EX-02) vi la optimize hieu nang, khong anh huong tinh nang; thuc thi theo plan.** Chu yeu cau lap plan toi uu pool (7/12 23:28 +07) sau luot kiem chung pool. Baseline re-verified 2026-12-08 ~07:00 +07: van HEAD 7a44fcc, tree sach.
1. Async lane dispatch thay wave barrier trong OrderedAnalysisPool (PD-01) + pool chay lien tuc xuyen batch (PD-02).
2. Chong lan finalize theo scene: scene nao dong thi finalize ngay trong luc scoring (PD-05); delivery selection + final manifest pass + review quota + commit van o cuoi (PD-06).
3. Ramp-up nhanh hon (PD-04) va chong churn lane (PD-03) - muc nho, khong phai chinh.

**Baseline:** branch `v9/update`, HEAD `7a44fcc` (verified live 2026-12-07 23:28 +07, working tree clean). Historical hashes are references only.
**Build mode:** DEV_CANDIDATE (shared `repo/models`, new candidate folder, root EXE untouched). No HANDOFF (not requested).
**GUI/real-run:** owner accepts GUI; AI analyzes the fresh run's logs/DB after completion.
**Known blockers:** none open; PC offline night 7/12, back 8/12 ~06:53 +07 (DC_ALIVE OK); DEV packager fixed at 6b5f7b6, actual new build still unverified until G4.

## G1 findings (doc code + trace luot pool [private-id], 2026-12-07)

Trace: `diagnostics/v9-[private-id].jsonl` (31,479 dong, span 1734.3s). Luot pool: 1734.6s, 418/146/12, 0 flip vs tuan tu [private-id] (2658.7s).

**G1-1 - Nguyen nhan lech lane (DA CHUNG MINH, khong phai ramp-up):** `analysis_pool.py:175-221` `score_batch` la wave-sync, KHONG phai shared queue: gui 1 anh/lane (`:192-195`), doi TAT CA lane xong moi gui wave tiep (`:199-213`), tra ket qua dung thu tu (`:206-207` ORDER_MISMATCH). `scanner.py:82` `batch_size=8` nen moi batch 8 anh -> wave (6,2): 145 wave co phan bo {6:67, 2:66, 5:5, 3:5, 1:2}, tong dung 576 anh (67x6+66x2+5x5+5x3+2x1). `:190` `lanes=self.lanes[:min(...)]` luon lay lane DAU TIEN -> lane 20916 (145 anh) va 23248 (143) lam moi wave ke ca wave 2-anh, 4 lane kia chi lam wave du (65-77 anh). Tong thoi gian lane 5131.5s / cua so ket qua 1472.5s = trung binh ~3.5/6 lane ban. Cua so ly tuong 6 lane: 5131.5/6 = 855s.
**G1-2 - 2 lane 1-anh (DA CHUNG MINH):** target dao dong 6->5 roi lai 6. V11_ANALYSIS_PLAN: workers 6 (t+12.2) -> 5 (t+25.6) -> 5 (t+88.2) -> 6 (t+123.2, t+146.2). `:188` `while len(self.lanes)>target: self.lanes.pop().close()` pop lane MOI NHAT truoc (LIFO), khong hysteresis: lane 20612 (mo t+22.1) bi pop sau 1 anh o t+25.6; lane 7120 (mo ~t+65-88) bi pop sau 1 anh o t+88.2; lane 21368 mo t+146.2 thi song den cuoi (65 anh). Nguyen nhan dao dong: `perf_planner.py:21` count=min(16, cores-2=12, budget//cost); budget va cost chay theo bo nho kha dung va peak RSS cua lane (peak_MB 539->1124, reservation 914->1499 MB trong luot chay).

**G1-3 - Ramp-up NHO, khong phai nut that (DIEU CHINH DE XUAT GOC):** wave 1 chi 1 lane (`:183`, `:186` `_target` chi goi khi `self.peak` da co; `:166` `if not self.peak or not largest: return 1` - wave 1 la calibration witness, BAT BUOC de uoc luong peak truoc khi mo nhieu lane). Wave 1 t+10.0 -> ket qua dau t+12.2; wave 2 (6 lane) t+22.1 -> 5 lane mo TUAN TU (`:189` `_start()` doi "ready" toi 45s moi lane, `:152`) ton ~10s. Tong ramp-up ~10-22s. De xuat goc "(A) dat du lane ngay tu dau" la SAI muc do: khong the bo witness wave neu khong doi co che calibration; tiet kiem toi da ~7-10s. Nut that that la G1-1 + G1-4.

**G1-4 - Duoi tuan tu 249.5s, tach duoc (DA CHUNG MINH):** ket qua lane cuoi t+1484.7 -> FINALIZE_START t+1580.9 = 96.2s (final manifest pass: 576x `score(final=True)`, `stream_analysis.py:274-277`, tuan tu theo thiet ke) -> FINALIZE_END t+1731.6 = 150.7s (`finalize_groups`) -> het trace t+1734.3 = 2.7s (commit). Trong 150.7s: delivery selection 86.8s (DELIVERY_SELECTION_SUMMARY, toan bo `apply_shoot_selector_v10`) + ~64s `apply_scenes` + policy eval + review quota + table coverage (khong co mark rieng tung phan - gioi han do luong, ghi nhan).

**G1-5 - Cai gi trong finalize chong lan duoc (DA CHUNG MINH):**
- `apply_scenes` (`scenes.py:498-595`): Phase 1 union-find tren `_CandidateIndex` TOAN CUC (`:521`, `:536-566`; cua so thoi gian +-10s, phash band, zoom +-5s) + verify tung cap (CandidateVerifier/DINO). Phase 2 theo tung scene (`:587-592` `analyze_scene_subjects` / `protect_complementary_sources` / `refresh_scene_variants`) - doc lap theo scene NEU membership da chot. Dieu kien dong scene: khong anh nao den sau co the join - anh co timestamp chi join trong +-10s (`groups.py:67-69`); anh KHONG timestamp la wildcard (join qua phash band bat ky luc nao, `groups.py:70`). Thu tu discovery la ten file (`scanner.py:218`), voi bo DSC thi gan nhu theo thoi gian nhung khong dam bao.
- `decision_policy.evaluate` theo tung record sau scene (`groups.py:154-158`) - chong lan duoc theo scene.
- `apply_review_quota` (`review_quota.py:161-196`): TOAN CUC - capacity = 10% toan bo record OK (`:184`), xep hang xuyen run. O lai cuoi (re, khong dang ke).
- Delivery selection (`lean_selector_v10.py:162-301`): TOAN CUC + publish nguyen tu (`:278` "No mutation until validation..."), `retrieve()` tren toan bo record (1194 cap), xep hang tren do thi cap toan cuc, summary denominator=len(records). KHONG the chong lan theo scene. SFace/identity trong duoi nam trong 86.8s nay (`scenes.py` khong dung identity).
- Final manifest pass 96.2s: co y de lai den khi manifest day du ("A changed primary invalidates visual evidence", `stream_analysis.py:128-129`). KHONG chong lan trong v11.7 - doi no la thay doi ngu nghia xac minh, can quyet dinh rieng.

## Design summary

- `performance/analysis_pool.py`: `score_batch` doi tu wave-sync sang async dispatch - lane nao xong thi keo anh tiep theo tu shared queue ngay, khong doi wave; ket qua duoc dem vao reorder buffer co gioi han va tra ve cho coordinator DUNG thu tu discovery (hop dong ORDER_MISMATCH giu nguyen). Pool giu 1 dispatcher xuyen cac `score_batch` (batch 8 anh khong lam can lane nua). Witness wave 1-lane giu nguyen; cac lane con lai mo SONG SONG (khong tuan tu) ngay sau khi witness xong.
- `workflows/stream_analysis.py`: cho pool an lien tuc xuyen batch; khi 1 scene dong (dieu kien PD-05) thi chay ngay phase 1+2 cua scene do trong luc lane van scoring; `decision_policy.evaluate` chay theo tung record cua scene vua dong. Final manifest pass + `finalize_groups` (delivery, quota, table) van o cuoi; final pass chi xu ly nhung scene chua dong + anh khong timestamp, khong lam lai scene da dong (co che tai G2, impact map cap nhat truoc khi code).
- Khong doi: thu tu giao ket qua, calibration witness, memory admission (`plan_analysis`), fallback ve serial khi lane loi, cancel, checkpoint put, publish.

## Proposed decisions (cho chu duyet - kem khuyen nghi rieng)

- PD-01: Async dispatch (shared queue + reorder buffer co gioi han) thay wave barrier. Coordinator van nhan dung thu tu; lane pull viec khi ranh. **Khuyen nghi: DUYET - day la sua chinh, G1-1 chung minh nguyen nhan.**
- PD-02: Pool chay lien tuc xuyen batch 8-anh (dispatcher giu rolling window, khong drain ve batch remainder moi batch). **Khuyen nghi: DUYET CUNG PD-01 - khong co PD-02, PD-01 chi thu duoc phan tran wave trong batch; co PD-02 moi thu duoc ~250s cua so scoring.**
- PD-03: Hysteresis khi thu lane: chi pop lane sau K wave lien tuc target thap hon (K dinh o G2, vd 3) hoac khi bo nho that su cang; khong pop lane vua mo. **Khuyen nghi: DUYET - nho, an toan, het churn 1-anh (G1-2).**
- PD-04: Ramp-up: giu witness wave 1-lane (bat buoc de calibration), mo cac lane con lai SONG SONG thay vi tuan tu. **Khuyen nghi: DUYET voi ky vong thap - chi tiet kiem ~7-10s, khong phai nut that (G1-3).**
- PD-05: Stream scene finalization: scene dong khi discovery da qua scene_max_time + 10s VA khong con anh khong timestamp nao cho xu ly co the join qua phash band; anh khong timestamp giu den cuoi roi moi join. Phase 1+2 + policy eval cua scene chay ngay khi dong. **Khuyen nghi: DUYET - thu duoc phan lon ~64s scene phase (G1-4/G1-5).**
- PD-06: Delivery selection (86.8s), final manifest pass (96.2s), review quota, commit GIU NGUYEN o cuoi, khong stream/khong song song trong v11.7. **Khuyen nghi: DUYET lam ranh gioi - chu can biet tran tren: duoi con lai ~186s theo thiet ke.**
- PD-07: Khong doi do luong/chinh sach/model: `decision_policy.py` READ_ONLY; khong early-exit, khong preview decode, khong doi threshold/model. Disposition phai giong het nhau (0 flip vs [private-id], 418/146/12); bat ky flip nao = FAIL, dieu tra, khong ep xanh. **Khuyen nghi: DUYET - day la hang rao chong hoi quy cua ca ban.**
- PD-08: Nut Analyze thuong KHONG bat pool trong v11.7 (thay doi san pham, quyet dinh rieng). Pool van chi sau `fresh=True` o driver. **Khuyen nghi: DUYET lam ranh gioi.**
- PD-09: Gioi han reorder buffer + do luong coordinator: them timing mark cho thoi gian coordinator xu ly moi anh (checkpoint put + deepcopy publish); neu coordinator khong kip, lane se doi o buffer - do la nut that moi can thay o EX-01. **Khuyen nghi: DUYET - kiem soat rui ro lon nhat cua thiet ke async.**

## Exceptions recorded (de xuat, cho chu duyet)

- EX-01 (D005/D004): luot fresh 576 danh gia do AI chay qua real `MainWindow` (fresh=True) + diff tung anh vs [private-id] tu backup, nhu v11.5/v11.6. Chu van nghiem thu GUI (G5) tren candidate.
- EX-02 (D006): truoc luot fresh, copy `sessions-v3.db` + `analysis-checkpoints.db` sang backup moi `backup-20261207-v117`, roi reset de moi model method chay day du. Khong dong vao anh goc.

## Expected saving (uoc tinh, KHONG phai cam ket)

- Cua so scoring: 1472.5s -> ~870s (PD-01+02, gan ly tuong) / ~1120s (chi PD-01). Duoi: 249.5s -> ~186-200s (PD-05 thu ~50-64s). Ramp: -~7-10s.
- Tong du kien: ~1070-1330s (so voi 1734.6s luot pool) -> nhanh hon ~25-38% so voi pool, ~2.0-2.3x so voi tuan tu 2658.7s; con so quy hoach than trong: ~1200s (~30% nhanh hon pool). Do khong chac: thong luong coordinator chua do (PD-09), phan duoi straggler cuoi luot chua do, phan du scene-streaming chua biet den khi lam. EX-01 se do that, khong ep so.
- Tran tren theo thiet ke: duoi con lai ~186s (final pass 96.2s + delivery 86.8s + commit 2.7s) - muon pha tran nay can quyet dinh rieng (PD-06).

## Out of scope

Early-exit stage; doi RAW decode sang preview; moi thay doi tang do luong; moi thay doi `decision_policy.py`; identity/person-graph; song song hoa ben trong delivery selector; nut Analyze thuong bat pool; UI; push; HANDOFF_PORTABLE.

## Gates

- G0 Preflight: contract + AGENTS read; baseline verified (above). Status: DONE at plan creation.
- G1 Impact: impact map (01) verified against live source; G1-1..G1-5 above. Stop if implementation cannot preserve in-order delivery or witness calibration.
- G2 Implementation: only files in the impact map; co che tai-su-dung scene da dong (khong lam lai o final pass) phai duoc dinh nghia + cap nhat impact map truoc khi code.
- G3 Lean verification: py_compile, `git diff --check`, non-Qt tests in QA-MANIFEST. No Qt/GUI tests, no full suite.
- G4 Build: DEV_CANDIDATE per 03-BUILD-HANDOFF; verify build-report (PACKAGE_CONTENTS_VERIFIED, SHARED_CHECKOUT, no models beside EXE).
- G5 Owner acceptance + effectiveness: owner GUI checklist (QA-MANIFEST); AI fresh 576 run per EX-01/EX-02 with before/after diff report.
- G6 Delivery: local commits only; no push, no handoff.
