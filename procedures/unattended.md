# unattended — When no one is watching

Use this instead of `cycle.md`'s "when in doubt, choose to stop" in a run where `on_doubt` is `log` (an optional key in `discipline.md`; an explicit statement in that run's request wins over the setting).
No discipline is loosened. The only thing that changes is whether, when in doubt, you stop or record it and go on.

## 1. Three kinds of doubt

Apply them from the top. If you cannot tell which it is, put it in the upper one.

**Stop (stop even with no one watching)** — when it matches any of the following, or you cannot go on without doing one of them. Report and stop as `cycle.md` says.
- An operation that cannot be undone: changing anything outside the working branch (push, rewriting history, another branch). Deleting data by any means other than `tdd.stack`'s `reset`. Deleting a file you did not create.
- A process or port that is not yours (`tdd.md` "The stack").
- You do not start green. There are changes unrelated to the work. The list is missing or cannot be written. The stack cannot be prepared. A test suite does not run.
- A commit hook fails. You cannot separate out files you did not touch.
- You cannot go on without changing settings, CI, hooks, permissions or package dependencies.
- Three parks in a row (most likely stuck on the same cause).

**Park and move on** — the stop conditions in `cycle.md` that are not above (the source is missing or disagrees, it does not fail for the intended reason, you judged the test to be wrong,
a second "It cannot be passed by adding alone" on the same item, an existing test fails and is not on the list, the failure asks for a behaviour no scenario has, a lens returns `STOPPED` or a third `FINDINGS`, two rounds on the same item without progress).
1. Write it in the log (2).
2. Set aside that item's changes since the last commit (in a double loop, that scenario's) with `git stash push -u -m "codence D<n>"`. Do not throw them away. If you changed nothing, skip this.
3. In the state of the last commit, confirm that the `fast` suites in the range you touched are green. If red, stop.
4. Set the list's mark back to `[ ]` and add ` — parked D<n>` to the end of that line. For a scenario committed with the in-progress tag, keep the tag (it stays out of the default run).
5. Park the items that depend on that item (the rest of the same scenario, items that assume it) under the same number too. Go on to the next item or scenario that does not depend on it.

**Decide and go on** — when none of the above two applies but you are in doubt (a situation the procedure does not cover, two ways to do it, and so on).
Choose the side that can be undone: the one that does not delete data, the one that does not change existing behaviour, the one with the smaller change, the one that follows how the surrounding work is written. Write it in the log, then go on.

## 2. The decision log

`.codence/decisions/<branch>.md` (a `/` in the branch name becomes `-`). Create it if it is missing. Append one entry at the moment you decide or park; never rewrite earlier entries (so it survives an interruption).
```
## D<n> <decided | parked> — <item or scenario>
- Doubt: <what you were torn between; the stop condition met, if any>
- Chosen: <the way chosen; if parked, "parked" and the items parked under the same number>
- Reason: <why that one, and what you looked at (files, output)>
- Undo: <the commit to revert, or the stash "codence D<n>">
- How to check: <what a person looks at later (tests, files, commands)>
```

## 3. Report

Add the following line to the last block of `cycle.md`'s report. Even when the reason you stopped is "list ran out", if there are parked items, write "list ran out (<n> parked)".
```
Decisions: D1 decided <one line> / D2 parked <one line> (log: .codence/decisions/<branch>.md; "none" if there are none)
```

**Never:** decide and go on with something that falls under "Stop"; throw away parked changes; loosen the discipline in order to go on (implement only after watching it fail, commit only from green, and so on).
