# 03 — Build, shared models and formal handoff contract

Quality tools under D024/D030 are development-only. Do not add them to the packaged app or modify the build lock for a style change. [Delivery gates](10-DELIVERY.md) complement the build checks below.

## Definitions — two modes that MUST NOT be conflated

**DEV_CANDIDATE (default when user says build EXE / test V-next):** a development EXE to run inside the existing repository. It **uses the existing repository models folder**, not a new sibling models directory. No autonomous release/handoff, no source archive, no second project folder. A DEV_CANDIDATE is not promised portable outside the checkout.

**HANDOFF_PORTABLE (only on explicit request such as "handoff", "đóng gói bàn giao", or "xuất bản để mang sang máy khác"):** one standalone folder containing an EXE plus the verified models and minimum provenance/docs so it can run without the source checkout. The owner explicitly asks for this deliverable; routine "build", "test", "giao EXE để tôi chạy" or "CODE_COMPLETE" does not trigger HANDOFF_PORTABLE.

**NO_BUILD:** documentation/planning, diagnostic-only or owner already has a suitable candidate; do not build gratuitously.

Every plan/checkpoint specifies exactly one mode. Switching from DEV to HANDOFF needs a new explicit owner request or approval.

## DEV_CANDIDATE: acceptance contract

Repository:
`%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`

Required conceptual layout:

~~~text
OTIS_CULLING/
  models/                           # single shared model store
  dist/
    vNext-candidate-<build-commit>/
      OTIS_CULLING.exe
      build-report.json
      SHA256SUMS.txt                 # optional lightweight receipt
      # NO models/ here
~~~

- Output to a **new** subdirectory under repo `dist/`; do not overwrite root `OTIS_CULLING.exe`, previous candidates or owner files.
- Load model assets from `<repo>/models` using resolved runtime lookup in `src/otis_culling/models/installed.py` (or an explicit verified development-only `OTIS_CULLING_MODELS` override). Don't assume only setting an env var makes a candidate portable.
- No `dist/<candidate>/models`, no symlink/junction/copy to fake this contract, no model duplicates under QA/build output. Validate EXE's actual lookup implementation and model hashes/licenses before claiming BUILD_PASS; owner GUI launch remains pending.
- The packager must *support this mode without copying sidecar files*. If it does not, record BUILD_BLOCKED_CONTRACT and scope a separate small packaging patch; never run a known-incompatible build and call it compliant.
- Keep build timeouts bounded and verify actual process exit, PE/hash, PyInstaller payload dependencies, source build commit, model path check and build report. No native GUI smoke by AI.

**Historical V9 violation, resolved in source by fcc9c3a (2026-11-30):** 6d65c22 had copied shared models into each candidate and preferred that manifest. fcc9c3a removed copying, restored checkout-first dist resolution and introduced archive-level shared-model and hash verification. Four verified V9 sidecars were consolidated (808,853,808 duplicate bytes); historical manifests/reports preserved. See the shared-model plan/PROGRESS and 05 audit. That patch recorded six focused checks. See [current build status](../../CURRENT_STATE.md) for later changes. Do not repeat cleanup automatically. The failed V6 candidate junction and older V5/release resolvers are historical exceptions, not templates for new builds.

**Supported entrypoint:** run `build.cmd` with an already configured pinned environment; it creates a new `dist/dev-candidate-<commit12>-<unique-suffix>` and delegates to `tools/package_windows.py`. `build.cmd --check` checks interpreter, PyInstaller availability and proposed path without building. It neither installs packages nor deletes/overwrites candidates or root EXE. Existing pinned portable CPython with existing site-packages is a fallback on the current checkout. Missing/incompatible dependencies: BLOCKED_ENV; setup only when explicitly authorized. Actual packager still requires committed tracked inputs and validates pinned versions/hashes. Do not bypass these checks. AI build commands, when requested, use the existing bounded supervisor or equivalent owned deadline; the wrapper is not a watchdog.

## HANDOFF_PORTABLE: formal deliverable

Preconditions: owner explicitly requested handoff; source has an identified build commit and passed applicable targeted checks; model hashes/licenses verified; handoff folder path is new and owned by this operation. One self-contained folder beside repo (not a source clone/worktree):

~~~text
mcp-workspace/
  OTIS_CULLING/                         # source of truth; unchanged
  OTIS_CULLING_V<version>_HANDOFF_<date>-<commit>/
    candidate/
      OTIS_CULLING.exe
      models/                           # ONE portable copy, includes required licensed assets
      build-report.json
    README.md                            # how to launch, version and scope
    REPORT.md                            # code/logic/build/GUI/run evidence and limitations
    MANUAL_REVIEW.md                     # owner GUI test checklist; defaults NOT_RUN
    MANIFEST.json                        # source/build commit, EXE/model SHA256, layout
    SHA256SUMS.txt                       # file integrity
~~~

- This is the **only permitted time** to copy runtime model assets adjacent to an EXE. Include only the required verified runtime assets and license/provenance; no hidden model download or unverified weights.
- No whole source copy/ZIP, giant QA-run directory, logs containing private photos/embeddings, installer, second handoff or archive unless owner specifically requests it. Link only to sanitized checkpoints. Keep evidence paths private.
- Verify from a fresh new folder that relative model resolution targets its own `candidate/models` and does not depend on the source checkout. A *static layout/hash/path* check is required; only owner runs GUI to confirm runtime.
- Immutable provenance: executable hash, source commit, package commit if different, model hashes, build date and dependency lock. An old candidate copied into a new directory without matching manifest is not a new build.
- Handoff report cannot say PRODUCT_PASS before owner GUI/real-run acceptance; use UI_PENDING_OWNER and EFFECTIVENESS_NOT_TESTED when appropriate.
- Never replace root EXE, source `models/` or owner's settings/cache as part of handoff.

## Current implementation and remaining portable work

- DEV is implemented in `tools/package_windows.py` as of fcc9c3a; no model copy in DEV. Both wrapper and direct packager use this contract.
- PORTABLE is a separate conditional delivery workflow; only use [the setup builder](../../tools/build_setup.py) on explicit request. When requested, copy only the approved model set, manifest and docs outside the checkout, verify actual relocated resolver/hash, and preserve source/build provenance.
- Legacy `tools/verify_v3_windows_release.py` performs full QA/album/GUI and requires explicit `--legacy-full-qa` opt-in plus owner approval. Never use it as a normal build or QA shortcut; other native/smoke/benchmark tools are historical or explicit-only.
- If either mode violates its layout, stop with BUILD_BLOCKED_CONTRACT; no silent fallback, root replacement or unapproved cleanup. A future change to portable packaging needs a tiny scoped non-Qt layout/hash check, not a full suite.

Revalidate each requested build separately. The workflow 3 queue verifies a frozen executable with a matching receipt. DEV requires checkout dist and shared models. The installed handoff requires a separate local receipt, local models, spec and dependency lock. Verify both layouts independently. Never edit old build receipts to match rewritten Git history. This contract does not claim an automatic CI policy gate for every AI action.
