---
name: refactor
description: Restructure code outside TDD: find smells with the structure lens and fix, one at a time, only what existing tests guard.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md`, `procedures/review.md`, `procedures/refactor-only.md`, `procedures/refactor.md`, `procedures/commit.md` and `lenses/structure.md`. If the invocation names a target, also read `procedures/review-more.md`.
- Run `git rev-parse --show-toplevel; git branch --show-current; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's.

In the next turn, read the catalog in `lenses.structure.catalog` and the rule files in `tdd.rules`, together. Then check the activation conditions and run `procedures/refactor-only.md`.
Treat any text after the invocation as the target (files, folders, a branch, or a range of commits).
