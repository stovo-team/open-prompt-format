# Repository Instructions

## repo-brief Protocol

Before planning or editing, run `repo-brief index .` when the index is absent, then read `.brief-map/lobby.md` if present (Decisions / Recent failures). Use live search (grep/glob) for exact symbols. Read curated `.brief-map/decisions/` and boundaries before repeating known mistakes. Failed `validate`/`gate` may auto-write `.brief-map/decisions/auto-*.md` (opt out with `REPO_BRIEF_DISABLE_AUTO_LESSONS`). Git hooks are opt-in via `repo-brief init --with-hooks` or `REPO_BRIEF_INSTALL_HOOKS=1`. If `.brief-map-index/run-context.md` exists, read it as the context prepared by `repo-brief run`, and refresh it when stale. After you change curated brief-map content or boundaries, run `repo-brief update . --changed-files <paths>`. Before completion, run `repo-brief validate .` when `.brief-map/` was modified. Preserve curated content outside generated blocks.
