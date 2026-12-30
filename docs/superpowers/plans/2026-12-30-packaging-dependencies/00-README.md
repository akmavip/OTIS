# R4 - OTIS commit and dependency packaging

Status: G2 APPROVED DEV_CANDIDATE NO_BUILD

## Approved scope

1. After explicit owner approval of a plan and scope, commit and push that approved scope immediately before starting another task.
2. Use the locked dependency manifest to inspect the build machine. Report machine, Python, missing packages and version mismatches. Fail build checks when validation fails.
3. Package the Inter font and required runtime assets in the EXE, verify the archive after build, and keep dependency and hash data in the build report.

## Preserve

- Do not stage, commit or push files outside R4.
- Do not install dependencies inside the packaged application.
- Do not change models, algorithms, thresholds or session data.
- This remains a DEV_CANDIDATE. No portable handoff or release installer is created in this task.

## Allowed files

- AGENTS.md
- OTIS_CULLING.spec
- build.cmd
- src/otis_culling/app.py
- tools/dependency_environment.py
- tools/check_build_environment.py
- tools/package_windows.py
- docs/superpowers/plans/2026-12-30-packaging-dependencies/*

## Acceptance

- The dependency CLI lists missing and mismatched packages with machine information.
- `build.cmd --check` runs the dependency check before allowing a build.
- The PyInstaller spec contains the Inter font.
- The archive verifier checks the font and the build report retains dependency and model hashes.
- Run static checks, `git diff --check` and the privacy scan before commit.
- GUI owner acceptance and fresh-install testing remain separate evidence.

PLAN_CONTRACT_ACK=v1.2; owner approval R4-A/R4-B/R4-C; branch feature/2026-12-29-ui-studio.
