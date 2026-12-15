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

Two turns, each one batched (`discipline.md` "Batch independent reads and commands into one turn"). Then write; read nothing more.

1. In the same turn as reading this procedure: the list (`<root>/.codence/lists/<branch>.md`, a `/` in the branch name becomes `-`), and
   `git log --oneline <diff_base>..HEAD; git diff --stat <diff_base>..HEAD`. If nothing is ahead of `diff_base`, say so and stop.
2. Together: Read each changed file that is not a test (for a long file, `git diff <diff_base>..HEAD -- <file>` instead), and
   grep the changed test files for their test declarations with line numbers (`grep -n`). Do not read the test files: the name and the line are enough. Catch table-driven declarations too (`.each`), whose name sits on the line that closes the table.
   The import lines of the changed files (`import`, `use`, `require`, `include`) are in the same Read; for a file read as a diff, grep them in this turn too.

Take every `file:line` you write from this run's Read and grep output, never from the list (its line numbers are from when it was written) or from memory.
Say each thing once: a value already written in an earlier section is not repeated in a later one.

## 2. Write

Write these sections in this order. Leave out a section that has nothing; never fill one by guessing.

1. **What it does** — seen from outside only: no file, function, table or column names in this section or the next two.
   Every acceptance scenario of the list (for a single layer, every behaviour item that changes what an outsider sees), one line each, with what triggers it and what comes back.
   Every entry point the change adds or alters (method and path, screen, command).
2. **Rules** — every line of `## Rules`, with the same values, and what the refusal looks like from outside (status, message). Split them by the source the list gives:
   the ones the request asked for first, then, under their own label, the ones kept from existing code or the project's rules.
   If the list has `## States`, end with the state figure ("Figures").
3. **Decided here** — what the request did not say. This is where the reviewer should look, so drop none and merge none:
   - every line of `## Decisions`, one line each, with its reason as the list gives it;
   - every line of `## Open questions`, one line each: the answer and who gave it, or "still open".
   Sort by where the list says it came from: a rule goes to 2, never here; a decision the agent made never goes to 2.
4. **Where each rule is kept** — a table, one row per `R<n>`: the rule, where the code enforces it (`file:line`), and the test that guards it (`file:line "name"`).
   One place and one test per row: the line that refuses, and the test that checks the refusal most directly. If nothing enforces a rule, or no test guards it, write `none` in that cell.
5. **Inside** — each changed file that is not a test, one line: what it does now. Then the component figure ("Figures").
   Then, if the diff has any, **data changes**: each table, column, constraint, index or database function, type, view or trigger it adds, alters or drops, one line each with its `file:line`.
6. **Not done** — the lines of `## Out of scope`.
7. **Noticed, not verified** — what the code shows that the list does not decide (a response nobody chose, an ordering between checks): three at most, one line each. Say that it was not run. Never mix it into the sections above.

With no list for the target, write 1, 5 and 7 from the commits and the diff, and say that without a list what was requested and what was decided cannot be told apart.
In place of 2 and 4, write one section, **Rules read from the code**: each limit or condition the changed code refuses on, as the code shows it, in the same table as 4 (the rule, the line that refuses, the test that guards it).
Never call one requested or decided. Leave out 3 and 6, and the state figure: never work states out from the code.

## Figures

Draw each figure only from what this run read: the import lines and the list's table, never how such code is usually arranged.

- **Components** (in 5): a box per changed file that is not a test, and per project file one of them imports. An arrow per import line of a changed file, from the file that imports to the file it imports, each pair once.
  No box for a test, a package or the standard library. Every changed file that is not a test is in exactly one box, and no two boxes have the same label.
  A label is the path from the repository's root, never shortened.
  Keep the figure to 8 boxes. Take these steps in order and stop at the first that fits:
  1. Over 8 boxes: one box per directory instead (the directory each file is in; its label: the directory and how many of its files are drawn, as `src/api (3)`),
     an arrow where a file of one imports a file of another, and none inside a box.
  2. Still over 8: leave out the boxes that hold no changed file, and under the figure write one line per remaining box that imports them: `<box> also imports: <their directories>`.
     Each name there is a directory: for an imported file, the directory it is in, never the file's name without its extension. From here on a label's number counts the changed files in the box.
  3. Still over 8: replace the boxes whose paths have the most segments by their parent directory, all of them at once, merging equal ones; a file belongs to the deepest box that holds it. Repeat until 8 or fewer.
  After the last step, go through the import lines once more: every pair of boxes left where a file of one imports a file of the other has its arrow, and every box left that imports a box left out has its `also imports` line.
  A changed file that imports more than 20 project files wires the others together: it keeps its box (or its directory's), its imports give no arrows,
  and under the figure always goes `<file> imports <n> project files (not drawn)`. A line that declares a module (`mod x;`) is not an import and is not counted.
  A changed file (or a directory holding one) is a square box, an unchanged one a rounded box.
  When the profile or a rule already in context says which way dependencies must point, mark the import lines this change added that go against it (an import that was there before is not marked):
  the arrow such a line gives is dotted, labelled `against: <the rule in a few words>`, and when the boxes are directories, each such line is also written under the figure,
  `against: <file> → <file> — <the rule in a few words>`.
  Read no file to look for such a rule; with none stated, no arrow is dotted.
- **States** (in 2, only with `## States`): a box per row of the table. An arrow per cell that keeps or changes the state, to the row it leads to (to each, when it can lead to more than one; to itself, when the state stays),
  labelled with the operation. A refused cell, a `?` cell, and a cell of an operation that only reads get no arrow.

Inside the block a figure is Mermaid in this form only, so that it draws where the description is pasted:
```mermaid
flowchart LR
  n1["src/api.ts"] --> n2["src/rules.ts"]
  n1 --> n3("src/store.ts")
  n2 -.->|"against: rules import nothing from the store"| n3
```
Ids are a letter and a number; every label is in double quotes and holds no double quote, in boxes and on arrows alike.
Fence the whole description with four backticks, so the Mermaid fences inside it stay intact.

Before the block, draw the same figures for the terminal, with the same boxes and arrows as the Mermaid ones:
- Components: boxes of box-drawing characters (`┌─┐│└┘`), one line of text each, placed left to right so that a file stands left of what it imports where it can;
  arrows of `─`, `│` and a head (`▶ ◀ ▲ ▼`), an arrow against a rule drawn `╌╌▶` with its label under the figure. Every line of a box is the same width.
  An unchanged file's name is in parentheses.
- States, and components with more than 5 boxes, a label over 30 characters, or a label holding a character that is not ASCII (such figures do not line up): one arrow per line,
  `[from] ──operation──▶ [to]` for states and `[from] ──▶ [to]` for components (`╌╌▶` against a rule), an unchanged box as `(name)`, a box with no arrow on a line of its own.
- The lines written under a figure (`also imports`, `imports <n> project files`, `against:`) follow it here and in the block alike.

## 3. Report

Before the block, one line: how many scenarios, rules, decisions and questions the description carries, and that tests were not run here (the marks in the list are the record).
Then the terminal figures ("Figures"), each under a one-line caption.
After the block, write nothing: what needs a decision is already in 3 and 7.

**Never:** write or change a file; commit, push or open a PR; run tests; describe a behaviour, rule or entry point that neither the list nor the code has;
drop a decision or a question; write a `file:line` that is not in this run's Read or grep output;
draw a box, an arrow or a state that the import lines and the list's table do not give.
