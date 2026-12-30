# Agent Instructions

Before any implementation task, read:

1. `docs/README.md`
2. `PROJECT_BRIEF.md`
3. `CURRENT_STATE.md`
4. The relevant project specification under `docs/`
5. The relevant execution progress document under `docs/`
6. The active plan under `docs/superpowers/plans/`, when one exists

Use project documents to understand the intended behavior, current status and acceptance context. They are project documentation, not additional rule files. Do not assume a document from another repository applies until its paths and content have been checked against this repository.

For algorithm or pipeline changes, record the baseline, the failure case and the acceptance criterion before editing. Keep relevant specifications, plans, QA notes and progress records in sync. Do not include customer photos, previews, private reports, caches, model binaries or other generated media in commits.

Use this flow for changes:

`plan -> focused test or inspection -> implementation -> focused verification -> relevant suite -> progress update`

Use small fixtures during development. Do not run whole-album reruns, GUI automation or broad benchmarks unless the active plan explicitly requires them.

Keep module boundaries and existing contracts stable. Test the real production path through the current desktop, pipeline, vision and selection modules. Treat historical prototypes as reference material only.

Before changing files, check the active plan, current branch, working-tree status and the files in scope. Record important decisions and evidence in the relevant project plan or progress document. Do not claim completion without fresh command output.

Use the repository's existing Python environment and preserve the current model files and source data. Do not reset, stash, rebase, overwrite unrelated owner changes, create parallel worktrees or generate a separate handoff unless the task explicitly requests it.

Distinguish clearly between code changes, targeted checks, builds, GUI acceptance and real-run effectiveness. A check that was not run is `NOT_TESTED`.


