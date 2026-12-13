# overview — Describe what this branch built

Write no file and change nothing: no edit, no commit, no push, no PR. Run no tests. The description is the report itself, in the profile's `language`,
inside one fenced block that can be pasted as a PR description.

## 1. Gather

Two turns, each one batched (`discipline.md` "Batch independent reads and commands into one turn"). Then write; read nothing more.

1. In the same turn as reading this procedure: the list (`<root>/.codence/lists/<branch>.md`, a `/` in the branch name becomes `-`), and
   `git log --oneline <diff_base>..HEAD; git diff --stat <diff_base>..HEAD`. If nothing is ahead of `diff_base`, say so and stop.
2. Together: Read each changed file that is not a test (for a long file, `git diff <diff_base>..HEAD -- <file>` instead), and
   grep the changed test files for their test declarations with line numbers (`grep -n`). Do not read the test files: the name and the line are enough.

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
5. **Inside** — each changed file that is not a test, one line: what it does now.
6. **Not done** — the lines of `## Out of scope`.
7. **Noticed, not verified** — what the code shows that the list does not decide (a response nobody chose, an ordering between checks): three at most, one line each. Say that it was not run. Never mix it into the sections above.

With no list for this branch, write 1, 5 and 7 from the commits and the diff, and say that without a list what was requested and what was decided cannot be told apart.

## 3. Report

Before the block, one line: how many scenarios, rules, decisions and questions the description carries, and that tests were not run here (the marks in the list are the record).
After the block, write nothing: what needs a decision is already in 3 and 7.

**Never:** write or change a file; commit, push or open a PR; run tests; describe a behaviour, rule or entry point that neither the list nor the code has;
drop a decision or a question; write a `file:line` that is not in this run's Read or grep output.
