# Appendix: preserve RAW quality freeze when saving Gu for the open session (owner approved 2026-12-25)

Contract: docs/engineering-contract v1.1 (00,01,02,03,06,07).
PLAN_CONTRACT_ACK=v1.1; D001,D002,D003,D005,D006,D007,D010,D011,D012,D013,D014,D015,D016.
Build mode: DEV_CANDIDATE. Baseline: v9/update @ 52b4ee7, clean tree.
Branch: fix/gu-raw-quality-freeze; merge fast-forward to v9/update only after tests pass. Main untouched.
GUI: owner acceptance 100%; isolated-copy refilter acceptance authorized separately by owner.

## Proven root cause

Session policy has decision_policy.raw_quality_version=4. The Gu dialog draft comes from the
profile-store snapshot, which has no freeze key. Applying that draft to the open session
(snapshot_settings via configure_run/preview/commit) replaces the session policy and drops
the key. sample_193 then revives as candidate 412/series 213, reserve 239 -> 240; target off
gives 367 keeps instead of 366. Removing only the key via API reproduced the GUI numbers.

## Impact map

| File/symbol | Action | Invariant |
|---|---|---|
| otis_profiles.py snapshot_settings | EDIT: carry a valid raw_quality_version from current settings into the applied snapshot only when id/mode/delivery selector match | Gu edits still apply; different profile/mode/selector does not inherit freeze; input snapshot/store payload is not mutated |
| desktop/profile_editor.py draft/persist | READ_ONLY | Saving Gu for future scans/profile store must not store the freeze |
| app.py _commit_settings/refilter_saved_run | READ_ONLY if snapshot_settings covers configure/preview/commit paths | Catalog run settings keep freeze for the open session |
| tests/unit/test_v11_20_raw_speed.py | EDIT: red tests for preserve/no-preserve/store-not-mutated | Non-Qt targeted |

## Gates

- G3: new tests + profile/reclassify targeted non-Qt; git diff --check.
- Real acceptance on isolated backup-after-ui-run copy: simulated Gu-save commit path then
  refilter unchanged diff 0 per photo (172/391/13, reserve 239, candidates 411, series 212);
  target off 366, target on back to base; sample_193 stays MOTION_BLUR reject.
- G4: new DEV candidate, shared models, root EXE untouched, PACKAGE_CONTENTS_VERIFIED.
- Merge ff to v9/update and push only after pass; verify remote and clean tree.
