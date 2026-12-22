# cycle — Run the loop until the list is done

Run `accept.md`, `red.md`, `green.md`, `refactor.md` and `commit.md` in a fixed order. Cross the stage boundaries, but never loosen any stage's discipline.
For a single-layer list, run only the inner loop; for a double-loop list, run the outer and the inner loop for each scenario.

**Language:** this loop writes many short lines between tool calls, most of them right after English output (test runners, git, lens answers). Write each of them, from the first, in the profile's `language` (`discipline.md`): a line that starts in English because the output above it was English is the slip this rule is about.

**Commits:** if `config.yaml`'s `commit` is `on-request`, calling this entry counts as the request to commit. If it is `never`, do not commit at the commit steps;
record the files to stage and a draft message in the report and **go on** (do not stop).

**When in doubt, choose to stop.** Getting through the loop is not the goal.
But in a run where `on_doubt` is `log`, follow `unattended.md` (stop on anything that cannot be undone; otherwise decide and go on, or park it and move to the next, and write it in the decision log).

## Before the loop

In the first turn, read `discipline.md`, `tdd.md`, this procedure, each stage's procedure and the settings together (`discipline.md`'s rule to batch independent reads into one turn).
In the next turn, read the list and the rules in `tdd.rules` (and, if `on_doubt` is `log`, `unattended.md` and the decision log too), and look at `git status` and `git log --format='%h %s' <diff_base>..HEAD`. Re-read none of these inside the loop.

1. **Check the list** (`tdd.md` "The test list"). None, or it cannot be written → stop. Everything is done → confirm green, say "done", and stop.
2. **Confirm that you start green.** Run the `fast` suites in the range the list touches, in full. Excluding only failures named in `tdd.known_failures`,
   if anything else fails, report what fails and **stop** (fixing it is not this loop's job).
   If the working tree has changes unrelated to the work, report that too and stop.
   Also run any suite without `speed` in full here, and decide its speed by the time it takes (within one minute is `fast`). Write the decided value in the declaration in 3; do not rewrite `profile.md`.
3. **Declare in one line how you will run the tests** (which suites run in full every time, and which run narrowed; for a double loop, the outer tests one at a time with the stack left running).
   Follow it inside the loop and do not measure again.

## The inner loop

For each item, until no unstarted items remain (in a double loop, until the inner items of the scenario in progress run out):

1. **red** — `red.md`.
2. **green** — `green.md`. If green stops on "It cannot be passed by adding alone", do not stop; do `refactor.md`'s type 2 (delete the one test, fix only the structure, and leave the item at `[~]`).
   Once you confirm green, put the deleted test back with the same content, and in a single command make a `refactor` commit that adds only the structural files, then run the restored test and watch it fail.
   Do not start again from red; go straight back to green. If the same item hits type 2 a second time, stop.
3. **Commit (behaviour)** — `commit.md`. `feat` or `fix`. Use the result of the green just before as the green check; run the `slow` suites in full once, after the loop.
4. **refactor** — `refactor.md`. If there is nothing to fix, do nothing.
5. **Commit (refactor)** — only when 4 changed something. `refactor`. Never make an empty commit.
6. **Go to the next item.** Do not carry over what you noticed on the previous item.

For a `[pin]` item, skip 2–5 after red and make a single `test` commit (when `commit.md` allows committing).

For a single-layer list, run this until the list runs out, then go to "After the loop".

## The double loop

Run the scenarios **one at a time**, from the top. Never process scenarios together.

1. **Write the outer test and watch it fail** — A in `accept.md`. Write the scenario with the in-progress tag, watch it fail on behaviour, and mark it `[~]`.
   Make the written scenario (and its steps and helpers) a single `test` commit (the in-progress tag keeps it out of the default run, so the whole stays green).
2. **For the first path through** — the first path through in `green.md`. Wire every layer as thinly as possible with just the one outer test. Write no inner tests.
   Once green, make a single `feat` commit. If something needs fixing, fix it with `refactor.md` and make a single `refactor` commit. Go to 3.
   **Otherwise** — run the inner loop until this scenario's inner items run out. Go to 3.
3. **Run the outer test** — B in `accept.md`.
   - Red: for the first path through, go back to 2 to fix the layers not yet wired. Otherwise, add exactly one inner item for the missing behaviour the failure shows, and go back to the inner loop.
   - Green: run the acceptance lens (`accept.md`. On `FINDINGS`, go back to the inner loop with the one item added).
     On `CLEAN` or `UNVERIFIED`, remove the in-progress tag, check that the default run selects the scenario and it passes, and mark it `[x]`. Then do `refactor.md`'s outer clean-up.
     Make the tag removal and the tests deleted in the clean-up a single `test` commit.
4. **Go to the next scenario** (back to 1). When the scenarios run out, do C in `accept.md`; if a scenario was reopened, go back to its inner loop.

## When to stop

If any of these happens, leave the loop on the spot and report. Never work around it and go on.
- The list cannot be written. You do not start green. There are changes unrelated to the work.
- Acceptance lens: it cannot be started, returns `STOPPED`, or is still `FINDINGS` on the third run.
- Outer: it does not fail on behaviour even after fixes (a step or setup problem you cannot solve). The stack cannot be prepared. The port is used by another process. The run selects zero.
  The failure asks for a behaviour no scenario has. The same scenario keeps hitting the same failure without progress.
- red: the source is missing, cannot be read, or disagrees with reality. It does not fail for the intended reason even after fixes (except when you can show it already holds through a previous item or a shared mechanism; `red.md` 6).
- green: you judged the test to be wrong. A second "It cannot be passed by adding alone" on the same item. It does not fit in one responsibility (except for the first path through). **An existing test fails and is not on the list.**
- refactor: it cannot be fixed without changing behaviour or an expected value. You found a bug.
- Commit: still red. A hook fails. You cannot separate out files you did not touch.
- Two rounds on the same item without progress.
- The lens re-read (`final-review.md`): a lens returns `STOPPED`, something to fix remains after the third round, the same finding remains after being fixed twice, or a design decision is needed (when `on_doubt` is `stop`).

## After the loop

Whatever the reason (ran through or stopped), do these in order.
1. **Stop the stack you started** (`tdd.md` "The stack"). Say in the report that you stopped it.
2. **Run the suites in the range you touched in full (including `slow`).**
3. **For a double loop, rerun the acceptance tests you touched from empty data** (start the stack again after `tdd.stack`'s `reset`, then `run_default`. Stop it when done).
   Leave out scenarios that still carry the in-progress tag. This catches misses that leftover data in the running stack was covering for.

Run each command of 2 and 3 (and `tdd.checks`) through the kit's recorder, one call per command, so that what was checked is kept from the command's own output and not from this report:
```
python3 <plugin root>/scripts/evidence.py run <suite name or check> --cwd <dir> -- <the command, its words as arguments>
```
`cd <dir> &&` becomes `--cwd <dir>`; an environment variable goes in as `env NAME=value` before the command. No shell: no `&&`, pipe or redirection (it shows the output and exits with the command's code).
Run them after the last change. The report counts a run only when the files are exactly as they were when it ran (committed or not), so an edit after it leaves it out.
If the recorder cannot run (no `python3`, or the call is refused), run the commands directly and write `Evidence: not recorded (<why>)`; never stop for it.

If red, do not undo the commits; report which change causes it and stop (fixing it is the next red's job).

If green, go on:
4. **Fix documents that have drifted.** Documents no test or build reads (READMEs, agent rules, tool descriptions and so on) break nothing when they drift.
   Search the whole repository, in one search, for the names this branch changed or removed (functions, commands, paths, environment variables, setting keys, ports and so on); do not narrow it by language.
   - Fix only **stale facts** (a name that is gone, a path that moved, a command that fails as written). Make the fixes a single `docs` commit (`commit.md`).
   - Where a document's norm (do this / never do that) disagrees with the code, the document is not stale; the problem is on the code's side. Report it without rewriting.
5. **Re-read through the lenses and fix.** Read `final-review.md` and do as it says (read the whole of the branch's changes in a fresh context with every lens except `acceptance`,
   and fix or dismiss every finding whatever its confidence, until nothing is left to fix, up to three rounds). Do this only when the reason you stopped is "list ran out".
   It is part of this run, not a separate request: it starts the lens runners itself and needs no command from the user (`/codence:review` is another entry).
   **Never write the report before it is done.** A run whose list ran out and that reports without it is unfinished.

## Lint candidates

After the loop (ran through or stopped), look at whether you repeated the same fix. A repeated fix made into a structure, a type or a lint rule, instead of a sentence in a procedure or rule, stops it next time without anyone reading it.

1. **There are only two sources, and both are in context.** What refactor and the acceptance lens fixed in this run, and the `refactor` commits among the subjects you saw in "Before the loop".
   **Count:** the number of `refactor` commits seen before the loop + the number of fixes in this run. **If it is under 2, end here.** If 2 or more, read the earlier commits with `git show` and check whether they are fixes of the same shape
   (check even when the earlier commits alone make 2, and even if this run fixed nothing).
2. **Only a fix of the same shape made twice or more becomes a candidate** (the same call, import, type or way of writing, fixed to the same replacement).
   Fixes that need judgement, such as "long function" or "the name does not tell the intent", are not candidates.
   **Consider the levels from the top, and write it at the highest level that reaches it.**
   - Structure: make the mistake impossible to write (a value cannot be made without going through the replacement; what the caller used to do is done inside the called function).
   - Type: make it a type that accepts only values that went through the replacement (e.g. make the type of checked values the argument type of the function that saves them).
   - Lint: if it can be found by a lexical or syntactic pattern (a call to a particular function, an import of a module, a use of a type), make it a configuration-only rule (3–5).
   For a structure or type candidate, write where it changes (the type or function to add, and the names of the functions whose arguments or body change) and where the past mistake would become a type mismatch or impossible to write.
   Write no code (if it is decided to put it in, run it through refactor). Even if a higher level can rule it out, you may list a lint-level rule alongside if it can go in right away.
   **If there are no candidates, write nothing in the report either** (not even "no candidates". Do not squeeze out a candidate).
3. **Only when there is a lint-level candidate, decide how to write it for the language.** Decide the tool from the root's lint configuration file, read the kit's `examples/<language>/lint.md`
   (read that language's file whatever `profile.md`'s `examples` says), and make it a rule that can be written with that tool's configuration alone.
   Write the replacement itself (such as inside the function that gets the time) as an exemption. If there is no lint tool, or it cannot write the rule with configuration alone, write it as an ast-grep rule for the kit's runner (`lint.md` 3, 4).
4. **Count today's violations.** Count the pattern in one search and add the count and the places (if many, the first few and the count).
5. **Check the proposed rule against the actual past mistake.** A rule you have never seen stop anything may be guarding nothing.
   Do not rewrite the configuration file; pass the rule as an argument to the tool's command (for ESLint, `--rule`), and run it on the file from the commit before the fix (pass `git show <before the fix>:<path>` on standard input)
   and on the exempted replacement. Check in a single turn that the file before the fix shows a violation and the replacement does not.
   If the tool is not installed or cannot take the rule as an argument, do not run it and say so. If it did not stop, fix the rule before listing it (if you cannot fix it, do not list it).
6. **Rewrite nothing.** Change neither the lint configuration nor the list. The user decides whether to put it in (`tdd.md`'s rule "Never add items yourself").
   If it is decided to put it in, put it in as `lint.md` 7 does (the kit's runner checks only added lines, so today's violations do not block it), then fix the violations as a change of their own.

## Report

Write the whole report in the profile's `language` (for `ja`, Japanese): the account of what was done and everything you fill into the lines below. Only the fixed labels (`Done:`, `Stopped because:` and the like) stay in English.
Start with the one-line declaration of how you run the tests. For a double loop, one line per scenario and, under it, one line per inner item:
```
[A<n>] <scenario name> (say so if it is the first path through)
  outer red: FAIL (<where it failed>) / commit: <hash> <subject>
  [<i>/<m>] <behaviour>
    red:      <test name> → FAIL (<reason>) / source: <where from>
    green:    <files touched> → PASS
    commit:   <hash> <subject>
    refactor: <the structure fixed, or "nothing to fix"> (the hash, if committed)
  outer:     FAIL → item added: <…> / PASS → tag removed, clean-up: <tests removed, or none>
  commit:    <hash> <subject>
```
For a single layer, leave out the `[A<n>]` lines and list only the item blocks. Always end with:
```
Done: <n> scenarios, <m> inner items / Left: <n'> scenarios, <m'> inner items (whether the item you stopped on stays [~] or went back to [ ])
Commits: <hashes and subjects> (with commit: never, the proposed commits)
Full run: <the full run after leaving the loop, and the acceptance tests from empty data: commands and results>
Evidence: <the output of `python3 <plugin root>/scripts/evidence.py report --base <base branch> --lang <language>`, its table lines as they are>
Docs:     <stale facts fixed and their commit, and those only reported; "no drift" if none>
Stack:    <stopped | not started>
Stopped because: <which stop condition; "list ran out" if it ran to the end>
```
Add `final-review.md`'s "Re-read:", "Dismissed:" and "Proposed:" lines; when the re-read did not run, write `Re-read: not run (<the reason you stopped>)`.
**In the prose as well, say in one sentence** whether the whole branch was re-read through the lenses, in how many rounds, and how many findings were fixed; if it was not, say why (the prose is read even where the lines are skipped).
In a run where `on_doubt` is `log`, add `unattended.md`'s "Decisions:" line.
Only when there are lint candidates, add them at the end (if none, write nothing):
```
Lint candidates:
- <the shape of the fix> (twice: <which items, which commits>)
  Tool: <ESLint or the like> (<config file>)
  Proposal: <the config snippet, exclusions included>
  Violations now: <count> (<where>)
  Check:    <the command run> → <the violations reported> on <commit>:<path> before the fix, 0 on the replacement (if it could not be run, why)
- <the shape of the fix> (twice: <which items, which commits>)  level: <structure | type>
  Proposal: <the type or function to add, or the function whose arguments or body change>
  Why it closes: <where the past mistake becomes a type mismatch or a form that cannot be written>
```
Use the first entry above (five lines) for a lint-level candidate, and the second entry (three lines) for a structure- or type-level candidate.
