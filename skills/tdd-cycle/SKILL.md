---
name: tdd-cycle
description: Run the TDD loop until the project's test list is done — single layer, or the double loop with acceptance scenarios outside.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md`, `procedures/tdd.md`, `procedures/cycle.md`, `procedures/accept.md`, `procedures/red.md`, `procedures/green.md`, `procedures/refactor.md` and `procedures/commit.md`.
- Run `git rev-parse --show-toplevel; git branch --show-current; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's (only when the current directory is not the root and the files could not be read, read them again with the root's path).

In the next turn, read `.codence/lists/<branch>.md` (`/` in the branch name becomes `-`) and the rule files in `profile.md`'s `tdd.rules`, plus `lenses/structure.md` and the catalog in `lenses.structure.catalog`, together. Open each as a file only once (the list is edited later; never re-open what you read through shell output).

Then check the activation conditions and run `procedures/cycle.md`. Treat any text after the invocation as the user's instruction for this run.
