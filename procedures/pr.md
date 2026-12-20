# pr — Open or update the branch's pull request

Write the description of the current branch, push the branch if the remote lacks its commits, and open its pull request, or rewrite the body of the one already open.
Never commit, never merge, never force-push, never run tests, and never change a file in the working tree. Everything the reader sees is in the profile's `language`.
It gathers and writes as `overview.md` does; of overview's own rules, only "no push, no PR" and its report (3) do not apply here.

## Arguments

- `--base <branch>`: the branch the pull request merges into. Without it, the base is `diff_base`. An open pull request keeps its own base; when that is not the base, the body still describes `<base>..HEAD`, so say so in the report.
- `--draft`: open the new pull request as a draft. It does nothing to one already open.
- Anything else is not a target: this entry describes the current branch only. Say what was ignored in the report's first line.

## 1. Gather

In the first turn after the procedures and the profile are read, run overview's first turn (`overview.md` 1.1, with `<diff_base>` replaced by the base when `--base` is given) and, in one more command (`git status -sb` gives the branch, its upstream and how far ahead it is, and the uncommitted changes; `mktemp` the file the body goes in):
```
git status -sb; git remote; mktemp; gh pr view --json number,url,state,baseRefName,isDraft; ls -d .github/pull_request_template.md .github/PULL_REQUEST_TEMPLATE.md .github/PULL_REQUEST_TEMPLATE docs/pull_request_template.md pull_request_template.md
```
A command in it may fail (no pull request, no template); go on with what the others print.

Stop, with one line saying why, when: the branch is `diff_base` or the base, or HEAD is detached; nothing is ahead of the base; there is no remote; `gh` is missing or not signed in (then still write the body as in 2, in a fenced block, so the user can paste it).
Uncommitted changes do not stop you: they are not in the pull request, and the report says so.

Then the turn of `overview.md` 1.2, together with, when the base is not `diff_base`: `gh pr list --head <base> --state open --json number,url` (an open pull request of the base is one to merge first), and the template file if there is one.
Then the figures, as `overview.md` "Figures".

## 2. Write the body

Work out the content of `overview.md` 2's sections without writing them out, and write the body once, straight into the file of 3, laid out as below, in this order, under these headings and no others (in `ja`: 概要, できるようになること, 見てほしいところ, テスト, デプロイで気をつけること, 詳しく). Leave out a section that has nothing. Every rule of `overview.md` still holds:
take nothing from memory, invent nothing, drop no decision and no open question, copy "What was checked" as `evidence.py report` printed it.

1. **Summary** — one or two sentences: what changes, seen from outside, and where the reviewer should look (the number of items in 3).
   - `Closes #<n>` only for an issue the list or a commit message names. Never take one from the branch name or guess it.
   - When the base has an open pull request: a line saying to merge that one first, with its number.
2. **What it does** — overview's 1 only. The rules (overview's 2) go in Details.
3. **Please look at** — overview's 3 (each decision with its reason, each open question with its answer or "still open"), then overview's 7, under a short label saying it was noticed in the code and not checked.
   This is the section the reviewer reads; keep each line short.
4. **Tests** — overview's 8 as printed, without a heading of its own, then one line naming what was not run here, if the record shows it (for example the acceptance scenarios). When nothing was recorded, say so in one line.
5. **Deploy notes** — only what the diff itself shows must happen when this ships: a migration or another data change from overview's 5, a new or renamed environment variable or setting. Never guess at steps.
6. **Details**, folded: `<details><summary>…</summary>` holding overview's 2, 4, 5 and 6 with their headings. Put a blank line after `<summary>` and before `</details>`, so the markdown and the figures' fences inside it render.

The title is one sentence of what changes, seen from outside, short enough to read in a list.

**With a template:** keep its headings and their order. Put each section above under the heading that asks for it (a summary, the changes, how it was tested), and the rest after the template's last heading.
Leave a checkbox unticked unless this run's output shows it is true. Delete the template's comments (`<!-- -->`).

## 3. Push and open

Write the body with the Write tool to the path `mktemp` printed (never inside the project; never through a shell heredoc). Then, in the next turn, in one command:

1. Push only if needed: with no upstream (the first line of `git status -sb` names none), `git push -u <remote> <branch>` (`origin`, or the only remote); with commits ahead of the upstream, `git push`. Never `--force` or `--force-with-lease`.
   If the push is rejected (the remote has commits this branch lacks), stop and say so; never pull, rebase or merge to get past it.
2. With an open pull request for this branch: `gh pr edit <number> --body-file <file>`, and with `--base` that differs from its base, also `--base <base>`. Leave its title, reviewers, labels and draft state alone.
   With none (or only a closed or merged one): `gh pr create --base <base> --title "<title>" --body-file <file>`, with `--draft` when asked.

Check the body as you write it; never read it back, and send it once. If `gh` fails, report its output, and give the body in a fenced block so nothing is lost.

## 4. Report

The first line: the pull request's URL, whether it was opened or its body rewritten, and what the user does next (merge another one first, answer the open questions).
Then at most three short lines: whether the branch was pushed, uncommitted changes left out, anything ignored from the invocation. Do not repeat the body.

**Never:** commit, stage, merge, rebase, pull or force-push; change the title, reviewers, labels or base of an open pull request beyond what is asked; close a pull request;
run tests; write a file in the project; put in the body a behaviour, rule, issue number or step that neither the list, the commits nor the diff gives.
