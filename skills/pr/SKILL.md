---
name: pr
description: Open the current branch's pull request, or rewrite the body of the one already open. The body starts with what changes and what the reviewer should look at (the decisions made along the way, the open questions, what was noticed and not checked), then what was tested, deploy notes, and the details folded. Pushes the branch if the remote lacks its commits; never commits, merges or force-pushes. --base <branch> sets the branch it merges into, --draft opens it as a draft.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md`, `procedures/pr.md`, `procedures/overview.md` and `procedures/figures.md`.
- Run `git rev-parse --show-toplevel; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's.

Then check the activation conditions and run `procedures/pr.md`. Only what is written after the invocation is an argument: with nothing after it, there is no `--base` and no `--draft`.
