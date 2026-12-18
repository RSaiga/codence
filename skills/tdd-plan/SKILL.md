---
name: tdd-plan
description: Plan the TDD test list for a change (mode, scenarios, inner items, existing tests to change). Writes only the list (and a branch when on the base branch), without waiting for approval. Add --diagram to draw the design before and after and where the work goes in, --second for a second opinion from another AI.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md`, `procedures/tdd.md` and `procedures/plan.md`. If there is `--diagram`, also read `procedures/figures.md`.
- Run `git rev-parse --show-toplevel; git branch --show-current; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's (only when the current directory is not the root and the files could not be read, read them again with the root's path).

In the next turn, read `.codence/lists/<branch>.md` (`/` in the branch name becomes `-`; it may be absent) and the rule files in `profile.md`'s `tdd.rules`, together (and `procedures/figures.md` when `config.yaml` has `diagram: on`, unless the request says to draw none or it is already read). Open each as a file only once (the list is edited later; never re-open what you read through shell output).

Then check the activation conditions and run `procedures/plan.md`. Treat any text after the invocation as the planning target and the user's instruction for this run. Leave `--diagram`, `--second` and words that only say whether to draw a diagram out of the target. If it includes `--second`, also read and follow `procedures/second-opinion.md`.
