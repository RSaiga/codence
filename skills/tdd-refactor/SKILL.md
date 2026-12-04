---
name: tdd-refactor
description: TDD refactor: restructure while green, without changing behavior or assertions. No argument tidies the last green; type2 makes the change easy after green stopped for a big structural change; outer reviews the inner tests after a scenario goes green.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md`, `procedures/tdd.md` and `procedures/refactor.md`.
- Run `git rev-parse --show-toplevel; git branch --show-current; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's (only when the current directory is not the root and the files could not be read, read them again with the root's path).

In the next turn, read `.codence/lists/<branch>.md` (`/` in the branch name becomes `-`) and the rule files in `profile.md`'s `tdd.rules`, plus `lenses/structure.md` and the catalog in `lenses.structure.catalog`, together. Open each as a file only once (the list is edited later; never re-open what you read through shell output).

Then check the activation conditions and run `procedures/refactor.md`. Of the text after the invocation, treat `type2` or `outer` as the kind of refactoring, and anything else as the place to restructure.
