---
name: go
description: One entry for any request. Restates the goal, picks the right codence entry from the request and the project's state (plan, cycle, review, overview, pr, refactor, retro, init, or one TDD stage), copies its steps to a todo, and runs it. After writing a plan, goes on into the cycle.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md` and `procedures/route.md`.
- Run `git rev-parse --show-toplevel; git branch --show-current; git status --short; ls .codence/lists; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's (only when the current directory is not the root and the files could not be read, read them again with the root's path).

Then run `procedures/route.md`. Treat any text after the invocation as the user's request.
