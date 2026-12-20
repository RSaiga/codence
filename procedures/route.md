# route — Route a request to an entry

The `go` entry reads this after `discipline.md`. Restate the request, pick one existing entry from the request and the current state, copy its steps to a todo, then run it.
This procedure adds no discipline of its own. Use the chosen entry's procedure and discipline as they are.

## 1. Look at the state

In the first turn, run the following together in the project's current directory (`discipline.md` "Batch independent reads and commands into one turn"):
`git rev-parse --show-toplevel; git branch --show-current; git status --short; ls .codence/lists; cat .codence/profile.md .codence/config.yaml`

Of the conditions in `discipline.md` "Activation", only a missing `profile.md` or `config.yaml` does not stop you; route it to `init` in 3. Every other condition stops you as written.

## 2. Restate

At the top of the first report, write the following three lines in `profile.md`'s `language` (when the report starts with a line of its result, as `review`'s does, put them right after that line). Do not wait for confirmation (if they are wrong, the user stops you).
- Goal: who becomes able to do what, or what they want to know
- Problem: what is missing now, or what is wrong
- Expected change: what, when observed, means the work is done

Write "unknown" for a line the request does not tell you; never fill it in by guessing. If both the goal and the expected change are unknown, ask and stop.

## 3. Route

Check the rows from the top and choose the entry of the first row that matches. The list is `.codence/lists/<branch>.md` (a `/` in the branch name becomes `-`).

| Condition | Entry |
|---|---|
| `profile.md` or `config.yaml` is missing | `init` (say that the request is carried over until after setup) |
| A request to bring the kit or settings up to date (update to the latest, align the settings with the current version) | `update` |
| A request for a retrospective or a record (keep a record of what happened, check whether a countermeasure worked) | `retro` |
| A request to turn written rules into lint rules (which rules a machine can check, make the conventions a lint) | `lint` |
| A request to review the project's rules (make them lighter, find stale, duplicate or conflicting rules, cut what the agent reads every time) | `refactor-rules` |
| A request to open or update this branch's pull request (make the PR, push and open it, rewrite its description) | `pr` |
| A request to describe what was built (what this branch does, a PR description, an overview for a reviewer), writing no code | `overview` |
| A request for a review (look at the working change, a branch, a commit range, a PR URL, or files) | `review` |
| A request to tidy up without changing behaviour (refactor, reduce duplication, fix names or where things live) | `refactor` |
| A request that names exactly one TDD stage (write just one failing test, commit, and so on) | that stage's entry (`tdd-red`, `tdd-green`, `tdd-refactor`, `tdd-accept`, `tdd-commit`) |
| This branch has a list and the request continues it (continue, points at a list item, names no new behaviour) | `tdd-cycle` |
| A request to add, change or fix behaviour (there is no list, or the behaviour is not on the list) | `tdd-plan` (`plan.md` 1 asks what to do with an existing list) |

- If two rows seem to match and the choice changes the procedure a lot, show the two candidates and the difference in one line each, ask, and stop.
- After the three lines of 2, write one line: `Entry: <entry> — <the condition met>`.

## 4. Copy the steps to a todo

Copy the headings of the steps the chosen entry runs (for `plan.md`, 1 to 7; for `cycle.md`, from "Before the loop" to "Report") to the todo tool, one line each
(a tool that holds a list of work items; if there is none, a bulleted list in the report).

- Copy only down to the level of the headings. Do not copy the detailed items inside a step.
- Do not delete steps that are not needed this time; write `skip: <reason>` (e.g. `skip: single-layer list, no outer loop`). Never skip without a reason.
- Create every line in one turn. When a step ends, update its line.
- **Never spend a turn on todo operations alone.** Send both creating and updating in the same turn as the call for the next piece of work (reading, writing, running). Every turn re-reads the context, so a todo-only turn is a cost.

## 5. Run

Read everything the chosen entry reads, from the table below, **together in one turn** (do not re-read `discipline.md` or the settings from 1). Then run
the procedure in the last column, just as if that entry had been invoked. Treat the request's text as the string that follows the entry (if there is `--second`, read `procedures/second-opinion.md` too).
For an entry not in the table (a single TDD stage), read `skills/<entry>/SKILL.md` and follow it.

| Entry | Procedures to read | Also read | Procedure to run |
|---|---|---|---|
| `tdd-plan` | `procedures/tdd.md`, `procedures/plan.md` (and `procedures/figures.md` when a diagram is wanted, `discipline.md` "Activation") | the list (may be absent), the rules in `tdd.rules` | `procedures/plan.md` |
| `tdd-cycle` | `procedures/tdd.md`, `procedures/cycle.md`, `procedures/accept.md`, `procedures/red.md`, `procedures/green.md`, `procedures/refactor.md`, `procedures/commit.md`, `lenses/structure.md` | the list, the rules in `tdd.rules`, `lenses.structure.catalog` | `procedures/cycle.md` |
| `review` | `procedures/review.md` (and `procedures/review-more.md` if a target is given, `procedures/figures.md` when a diagram is wanted) | nothing | `procedures/review.md` |
| `refactor` | `procedures/review.md`, `procedures/review-more.md`, `procedures/refactor-only.md`, `procedures/refactor.md`, `procedures/commit.md`, `lenses/structure.md` | `lenses.structure.catalog`, the rules in `tdd.rules` | `procedures/refactor-only.md` |
| `retro` | `procedures/retro.md` | nothing | `procedures/retro.md` |
| `lint` | `procedures/lint.md` | the rules in `tdd.rules` (or the files the request names) | `procedures/lint.md` |
| `refactor-rules` | `procedures/refactor-rules.md` | the rules in `tdd.rules` | `procedures/refactor-rules.md` |
| `overview` | `procedures/overview.md`, `procedures/figures.md` | with no target named: the list (may be absent), and the output of `git log --oneline <diff_base>..HEAD; git diff --stat <diff_base>..HEAD` | `procedures/overview.md` |
| `pr` | `procedures/pr.md`, `procedures/overview.md`, `procedures/figures.md` | the list (may be absent), and the output of `git log --oneline <diff_base>..HEAD; git diff --stat <diff_base>..HEAD` | `procedures/pr.md` |
| `init` | `procedures/init.md` | nothing | `procedures/init.md` |
| `update` | `procedures/update.md` | nothing | `procedures/update.md` |

**After choosing `tdd-plan`:** once the list is written, go on to `tdd-cycle` without stopping.
Do not go on when the request says "plan only" or "stop after writing it", or when `plan.md` stopped (you were asked to show the draft first, or you asked what to do with an existing list).

**Never:** skip or rewrite steps of the chosen entry's procedure; run two or more entries in a row (the `tdd-plan` continuation above is the exception);
add work the request did not ask for; write a guess as a fact in the restatement.
