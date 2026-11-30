# V9 shared-model remediation

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** read AGENTS.md and docs/engineering-contract/00–04, 06–07 before further work. Cite D002/D003/D008/D009 and use the current build gate. Historical v1.0 receipt below stays unchanged; this patch was committed as 6b5f7b6. No new DEV build was run.

Contract: docs/engineering-contract/00-START-HERE.md v1.0 and 01/02/03/04/05 read; AGENTS.md read. PLAN_CONTRACT_ACK=v1.0.
Owner scope: fix checkout dist model resolution/packaging, consolidate verified duplicates only; no algorithm/model weights/threshold/cache/history changes, no portable handoff. Existing embedded Face Landmarker layout remains unchanged.
Baseline: v9/update 32ae2311e1b74ca0d68322b9ce5489e6ef3bbb11; concurrent owner documentation edits preserved. Build mode NO_BUILD for this scoped source/layout repair: existing binaries retain checkout fallback after sidecars are removed; new build requires committed tracked inputs and is not explicitly requested. No commit/push of concurrent work. GUI and real album owner only.

G0: audit model SHA, reparse points, Git and active processes.
G1: EDIT installed.py::model_directory and package_windows.py::inspect_archive/main (DEV-only, no sidecar copy, frozen lookup and pinned hashes). EDIT focused unit tests and explicit maintenance tool consolidate_dist_models.py. READ_ONLY all inference, decision, profile, cache, history, source and transfer code. Preserve environment override for development and external standalone handoffs; strict checkout dist precedence. Existing manifest/build receipts preserved as historical evidence; migration receipt explains relocated manifest/model paths.
G2: implement; dry-run legacy migration, inspect actual embedded resolver before deleting identical files; skip running EXEs and unexpected/unknown files. Never recursively delete junction targets. No model downloads or replacement. Owner authorizes duplicate cleanup, not candidate EXE or historical receipt removal.
G3: AST/diff, focused non-Qt path/packaging tests, verify root pinned model hashes; dry-run actual legacy resolver and verify after cleanup. No GUI/benchmark/full album.
G4: NO_BUILD; no portable artifact. Future DEV build must verify embedded resolver, root model hashes and absence of models folder.
G5: owner opens existing candidate after close/migration; real filtering and GUI pending. G6: no handoff.
