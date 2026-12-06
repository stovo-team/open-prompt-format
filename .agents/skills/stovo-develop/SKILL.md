---
name: stovo-develop
description: Use when implementing, debugging, reviewing, or documenting changes in a software repository.
---

# Develop

Deliver the requested outcome within the user's scope and the repository's rules. Treat user instructions, project instructions, and host permissions as authoritative. This skill does not authorize publishing, merging, releases, deployments, or messages.

## Orient locally

If the repository has `.brief-map/lobby.md`, read it before planning and use its links to find relevant boundaries and decisions. Search the live source for exact symbols. If repo-brief is installed but the map is absent or stale, use `repo-brief index .` or `repo-brief update .` to refresh local orientation. Preserve curated `.brief-map/` content. Repo-brief is an optional local orientation aid; do not add its knowledge checks, hooks, or commands to CI.

## Work

1. Read applicable instructions, inspect the working tree, and trace the affected code and tests.
2. Define the observable result and important failure cases. Make a short plan for multi-step work.
3. Choose an approach proportional to risk. Use test-first development when requested or useful; claim independent review only when a separate context actually performed it.
4. Implement the complete requested change, including callers, configuration, and relevant documentation.
5. Run the checks required by the user or project and relevant to the change. Fix regressions and report exact commands and results.
6. Review the diff for correctness, compatibility, scope, and missing failure cases.
7. Deliver only within the user's authorization. Report what changed, what was verified, and unresolved limitations.

Ask for a decision only when a material choice or missing authorization prevents progress. Continue independent work while resolving it. Keep local-only, read-only, and review-only boundaries intact.
