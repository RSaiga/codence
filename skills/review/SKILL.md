---
name: review
description: Review through the lenses, read-only. No argument reviews the working change; a branch, commit range or pull request URL reviews that diff; files or directories review the code itself. Add --diagram to draw the design before and after the change and a tour of its code, --second for a second opinion from another AI.
disable-model-invocation: true
---

Plugin root: `${CLAUDE_PLUGIN_ROOT}` (if it has not been substituted, the directory two levels above this SKILL.md). All paths below are relative to it.

In the first turn, do the following **together** (read the kit's files with Read, several Reads side by side; never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission):
- Read `procedures/discipline.md` and `procedures/review.md`. If there is a target after the invocation, also read `procedures/review-more.md`; if there is `--diagram`, also read `procedures/figures.md` (with `diagram: on` in `config.yaml`, in the next turn).
- Run `git rev-parse --show-toplevel; cat .codence/profile.md .codence/config.yaml` **in the project's current directory**, not the plugin's (only when the current directory is not the root and the files could not be read, read them again with the root's path).

Then check the activation conditions and run `procedures/review.md`. Treat any text after the invocation as the review target. Leave `--diagram`, `--second` and words that only say whether to draw a diagram out of the target. If it includes `--second`, also read and follow `procedures/second-opinion.md`.
