# overview — Describe what a branch built

Write no file and change nothing: no edit, no commit, no push, no PR. Run no tests. The description is the report itself, in the profile's `language` (the section headings too),
inside one fenced block that can be pasted as a PR description.

## Target

The invocation may name what to describe. Never change the working tree for it: no checkout, no switch, no merge.

| Given | `<range>` | `<head>` | The list |
|---|---|---|---|
| Nothing | `<diff_base>..HEAD` | the working tree | the current branch's |
| A branch name or a commit range | `<diff_base>..<branch>`, or the range | the branch, or the range's end | that branch's, if `.codence/lists/` has it |
| A pull request URL or number (`#7`) | `<remote>/<diff_base>...<head>` | the commit the fetch prints | the list of a local branch whose tip is `<head>`, if there is one |

- With nothing given, do 1 as written and skip the rest of this section.
- **A pull request takes one turn more.** In the same turn as reading this procedure, run `git config --get-regexp '^remote\..*\.url$'; ls .codence/lists`.
  Turn the number into a ref (`pull/<n>/head`; for a `/merge_requests/<n>` URL, `merge-requests/<n>/head`). The remote is the one whose URL names the URL's host and repository;
  for a bare number, `origin`, or the only remote. If no remote fits, say so and stop. Then, as turn 1, this one command:
  ```
  git fetch -q <remote> <diff_base> && git fetch -q <remote> <ref> && git rev-parse FETCH_HEAD && git branch --points-at FETCH_HEAD; git log --oneline <remote>/<diff_base>..FETCH_HEAD; git diff --stat <remote>/<diff_base>...FETCH_HEAD
  ```
  The commit it prints is `<head>`. If the fetch fails, report its output and stop; never check the branch out instead.
- **When `<head>` is not the working tree, read nothing from the working tree but the list.** In turn 2, read each changed file with `git show '<head>:<path>' | cat -n`
  and take the test declarations with `git show '<head>:<path>' | grep -n …`, one command per file in the same turn.
- **With no list,** follow the last line of 2. Say in the line before the block that the target has no list here, so what was requested, what was decided and why cannot be given.
  Never make up a decision, a reason, a question or who answered.

## 1. Gather

Two turns, each one batched (`discipline.md` "Batch independent reads and commands into one turn"), then the script that draws the figures. Then write; read nothing more, but for what `figures.md` allows.

1. In the same turn as reading this procedure: the list (`<root>/.codence/lists/<branch>.md`, a `/` in the branch name becomes `-`), and
   `git log --oneline <diff_base>..HEAD; git diff --stat <diff_base>..HEAD`. If nothing is ahead of `diff_base`, say so and stop.
   When `<head>` is the working tree, also `python3 <plugin root>/scripts/evidence.py report --base <diff_base> --lang <language>` in this turn (it runs nothing; it prints what was recorded).
2. Together: Read each changed file that is not a test (for a long file, `git diff <diff_base>..HEAD -- <file>` instead), and
   grep the changed test files for their test declarations with line numbers (`grep -n`). Do not read the test files: the name and the line are enough. Catch table-driven declarations too (`.each`), whose name sits on the line that closes the table.
   For the before side of the figures, also `git diff --diff-filter=MDR <range> -- <the changed files that are not tests>` in this turn (for a long diff, only the files the change is about).

Take every `file:line` you write from this run's Read and grep output, never from the list (its line numbers are from when it was written) or from memory.
Say each thing once: a value already written in an earlier section is not repeated in a later one.

## 2. Write

Write these sections in this order. Leave out a section that has nothing; never fill one by guessing.

1. **What it does** — seen from outside only: no file, function, table or column names in this section or the next two.
   Every acceptance scenario of the list (for a single layer, every behaviour item that changes what an outsider sees), one line each, with what triggers it and what comes back.
   Every entry point the change adds or alters (method and path, screen, command).
2. **Rules** — every line of `## Rules`, with the same values, and what the refusal looks like from outside (status, message). Split them by the source the list gives:
   the ones the request asked for first, then, under their own label, the ones kept from existing code or the project's rules.
3. **Decided here** — what the request did not say. This is where the reviewer should look, so drop none and merge none:
   - every line of `## Decisions`, one line each, with its reason as the list gives it;
   - every line of `## Open questions`, one line each: the answer and who gave it, or "still open".
   Sort by where the list says it came from: a rule goes to 2, never here; a decision the agent made never goes to 2.
4. **Where each rule is kept** — a table, one row per `R<n>`: the rule, where the code enforces it (`file:line`), and the test that guards it (`file:line "name"`).
   One place and one test per row: the line that refuses, and the test that checks the refusal most directly. If nothing enforces a rule, or no test guards it, write `none` in that cell.
5. **Inside** — the two figures ("Figures"). Then each changed file that is not a test and has no stop in the tour, one line: what it does now.
   Then, if the diff has any, **data changes**: each table, column, constraint, index or database function, type, view or trigger it adds, alters or drops, one line each with its `file:line`.
6. **Not done** — the lines of `## Out of scope`.
7. **Noticed, not verified** — what the code shows that the list does not decide (a response nobody chose, an ordering between checks): three at most, one line each. Say that it was not run. Never mix it into the sections above.
8. **What was checked** — what `evidence.py report` printed, as it is: never reword, reorder, drop a failure or add a run it does not show. When it says nothing was recorded, keep that line;
   that absence is what the reviewer needs to know. Leave the section out only when `<head>` is not the working tree.

With no list for the target, write 1, 5 and 7 from the commits and the diff, and say that without a list what was requested and what was decided cannot be told apart.
In place of 2 and 4, write one section, **Rules read from the code**: each limit or condition the changed code refuses on, as the code shows it, in the same table as 4 (the rule, the line that refuses, the test that guards it).
Never call one requested or decided. Leave out 3 and 6.

## Figures

Draw the two figures of `figures.md`, **Design** and **Code tour**, each once, inside the block: in 5, under headings of their own, with the tour's lists under it. Read `figures.md` in the same turn as this procedure.
With nothing to draw, leave both out without a word.
A condition already in the table of 4 is named by its rule (`R2`) at its stop, not written out again. What would go on the tour's Check list goes to 7 instead, with its stop, and the list is left out.
Fence the whole description with four backticks, so the figures' own fences inside it stay intact.

## 3. Report

Before the block, one line: how many scenarios, rules, decisions and questions the description carries, and that tests were not run here (8 is the recorder's record; the marks in the list are the rest).
After the block, write nothing: what needs a decision is already in 3 and 7.

**Never:** write or change a file; commit, push or open a PR; run tests; describe a behaviour, rule or entry point that neither the list nor the code has;
drop a decision or a question; write a `file:line` that is not in this run's Read or grep output;
draw a box, an arrow or a value that neither the code nor the list gives.
