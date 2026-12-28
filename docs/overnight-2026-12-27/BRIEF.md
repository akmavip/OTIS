# Hồ sơ lịch sử · Overnight 27/12/2026 · Đã kết thúc

> Chỉ dùng để tra cứu bối cảnh. Quyền tự chủ, hạn mức, lịch làm việc và lệnh thực thi bên dưới đã hết hiệu lực. Đọc [brief hiện hành](../../PROJECT_BRIEF.md) và [trạng thái](../../CURRENT_STATE.md) trước khi lập kế hoạch mới.

---

# OTIS overnight 2026-12-27 — quality + performance, evidence-first

Owner approved this brief at 2026-12-27 02:31 +07 and delegated full approval
authority to Muse (coordinator / strict QC-QA) and Codex (implementer) within
the boundaries below. Owner sleeps; report at 08:00 +07 in the originating chat.
Do not stop for routine approvals. Stop early only if every Codex account is out
of quota, or two consecutive iterations are negligible (<1% runtime change, no
quality decision flips, no new defects) with evidence logged.

## Boundaries
- Branch: `overnight/2026-12-27-quality-perf` from `v9/update` (private OTIS repo).
- Commit small, push this branch at every milestone. Never merge to main or
  v9/update, never touch public OTIS-Culling, never overwrite the root EXE.
- Candidate build only in dist/dev-candidate-* if gates pass.
- Never delete or modify source photos. Isolated data dirs for benchmark runs;
  back up any session DB before reset.
- No spending, no new paid services. New models only from official sources,
  record license + size + hash; A/B on the same photo set before keeping.
- Read AGENTS.md and docs/engineering-contract/ (Decision Registry, Review
  Gates) before plan/code work. LF line endings for .py files.
- Every claim needs evidence: command, log file, counts, per-photo diffs,
  timings on the same set/machine, screenshots/crops for image judgements.
  Append to EVIDENCE-LOG.md in this folder at every milestone.

## Owner's quality concerns (primary)
1. Kept set: duplicates / near-identical moments kept too many? Defective keeps?
   Inspect suspicious photos directly (original + crops) and fix the cause.
2. Rejected set: rejections worth it? Lost moments / lost people / lost table
   coverage? Inspect stratified samples by reject reason with neighbouring
   series frames; decide keep / reserve / review / reject with evidence.
3. Over-rejection: eyes closed intentionally or while laughing vs accidental
   blink error; blur from focus / shallow depth vs shake/motion blur. Context
   must matter; uncertain defects go to Review or Reserve, not straight Reject,
   especially when the photo is the only record of a moment/table/person.
4. Default "It duyet" (low-review) profile: check whether it causes the
   over-rejection; propose/fix routing so uncertain cases surface for review
   without flooding Review.
5. Keep target: when 25-30% target is enabled, KEEP hard-fits the range;
   rescued uncertain photos go to Reserve/Review so the KEEP quota is intact.
   Table-visit coverage >= 90%, every distinct background/moment keeps a
   non-defective photo, best photo of each moment preferred.

## Performance
- Baseline first: fresh 576 RAW run on this branch, isolated data, record
  wall time, img/s, lanes/workers, CPU/RAM, counts, per-photo decisions.
- Profile before optimising. Try/remove analysis models only with A/B evidence
  (quality flips + runtime). Remove/disable ineffective models from the
  default path in separate, revertible commits.
- Paired comparisons on the same set; decision diffs must be explained photo
  by photo (quality changes) or zero (pure speed changes).

## Phases
0. Preflight: permissions self-check (git push, branch, dataset paths, tests,
   benchmark command, disk/RAM, internet for models, GUI isolation), list any
   question for the owner, then proceed without waiting unless truly blocked.
1. Baseline audit: fresh 576 run + kept-duplicate audit + rejected audit.
2. Plan: Codex posts plan with evidence; Muse QC critiques; iterate in-thread.
3. Implement quality fixes, then performance work, each with tests + A/B.
4. Strict QC/QA sweep (Muse leads, Codex fixes): UI flows and Vietnamese
   labels, logo/icon/assets, settings persistence, cancel/resume, error
   handling, installer/candidate contents, clean code (dead code, duplication,
   naming), targeted tests, edge cases. Log every defect found and its fix.
5. Wrap up by 07:30: final fresh 576 run, counts, diffs vs baseline, commits
   pushed, candidate if gates pass, honest remaining-risks list for 08:00 report.

## Anti-block protocol
- Cockpit auto-switch is ON (thresholds 10/5, 5 TEAM accounts, refresh 2m,
  switch-while-running OFF). If a Codex run is interrupted by quota, Muse
  checks git/log/thread state first, waits for/confirms account switch, then
  sends one checked continue prompt (verify state, do not redo finished work).
- If Muse is blocked, Codex continues from this brief + EVIDENCE-LOG.md.
- If Codex is blocked on a decision inside this brief's scope, Muse decides
  and records the decision; only money, data deletion, merge to main, or
  public release wait for the owner.
