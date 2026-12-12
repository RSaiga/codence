# tdd — Shared TDD discipline

The TDD entries (`tdd-plan`, `tdd-cycle`, `tdd-accept`, `tdd-red`, `tdd-green`, `tdd-refactor`, `tdd-commit`) read this after `discipline.md`.
`plan.md` builds the list; the outer stage is in `accept.md`; the inner stages are in `red.md`, `green.md`, `refactor.md` and `commit.md`; the end-to-end flow is in `cycle.md`.

Both the single layer and the double loop (acceptance tests outside) are handled, stage by stage through each entry or end to end with `tdd-cycle`.

**Double loop:** the outer loop is one acceptance scenario; the inner loop is the items that make it green. Per scenario: write the outer test and watch it fail on behaviour (accept) →
run the inner items one at a time through red → green → refactor → when the inner items run out, run the outer test (accept). Each outer failure points at the next missing behaviour.
The first scenario of a new feature is the **first path through** (`[skeleton]`): just the one outer test, wiring every layer as thinly as possible. Write no inner tests for it.

## Hard rules

1. **Do only the stage you were called for.** Never do the next stage "while you're at it" (`tdd-cycle` crosses stage boundaries only; it never loosens what happens inside a stage).
2. **Never delete, skip, or weaken a test.** A failing test is information. The only exceptions are `[change]` and `[remove]` items on the list
   (rewriting or deleting an existing test in red, on the strength of a spec change sourced in the request or the spec).
   The other exceptions are the **outer clean-up** right after the outer test goes green, and in type 2 **withdrawing one new uncommitted test** (both in `refactor.md`).
3. **Touch only the files the stage needs.**
4. **End every stage by actually running the tests and reporting the raw result.** Never finish on "it should pass". How much to run is under "How much to run" below.
5. **Never invent an expected value.** Take every assertion's value, in this order, from (1) the actual behaviour of the implementation being replaced or referenced and the existing tests,
   (2) the spec, schema or documents, (3) the user's explicit instruction (including a written list), and say in the report where it came from. If none gives it, ask and stop.
6. **When in doubt, stop.** Getting through the list is not the goal.
7. **Never guess why something failed.** On an unintended failure (a red that failed for another reason, a green that failed, an outer test still red), look at what the failure left behind before thinking about a fix:
   the full test output, the records `tdd.stack`'s `failure_artifacts` and the output point to (screenshots, DOM snapshots, traces), and the console errors for tests that run in a browser.
   Look at images and text records first (video cannot be read directly). Write the files you opened and what you saw there under "Records" in the report, then read the code and decide the fix.
   **Never edit on a guess and rerun without opening the records.** If there are none or they cannot be opened, say so; if the output does not settle the cause, stop.

## How tests are written

When writing tests (red, accept), follow these before the example and the neighbouring tests. Where the project's rules decide otherwise, follow the rules.

1. **Test what an outsider can observe, through a surface's entry point.** A surface is a boundary where an outside response or display is checked (an API response, a screen, an outgoing integration, and so on);
   the kinds in `tdd.tests` with `surface: true` are surfaces. A test does not call the function being changed directly; it goes through the real path from a surface's entry point.
   Never write tests that mirror the internal structure (calling an internal function with test-only arguments, swapping internal parts).
   Formatting and calculation functions, error text and edge variants of the input are also checked from a surface's entry point (one test per variant is fine). Dependencies outside the surface, such as the clock or an external service, may be substituted inside the surface test.
   **Never fill an input or branch that no entry point can produce with a direct test.** Report its place and why, as a branch that may be unreachable (the user decides whether to remove it).
   Only code with no surface (a library with no entry point, the kinds with `surface: false`) is tested by calling the function directly.
   If `surface` is not written, decide from the kind's name, its location and what its example calls, and say what you decided in the report.
2. **Test length limits with multibyte characters too.** Include Japanese or emoji in tests of a character limit. ASCII alone cannot tell characters, bytes and code units apart.
3. **Never wait for a fixed time.** If you must wait, wait for a condition (it is shown, the response arrived, the file exists).
4. **Give each test data of its own.** A test creates what it needs, and every name and key it creates (accounts, email addresses, tenants, titles, file names) gets a value unique to that test (a random or counted suffix),
   so tests pass in any order and side by side. A list or count the test checks is read within its own data (its own tenant or parent row), never across the whole store.
   Never empty shared data (every table, a shared folder) at the start of a test: it deletes what a test running beside it is using. Emptying everything belongs to the start of a run.
   A store of the test's own (a database or transaction per test, an in-memory store made inside the test) keeps data apart too.

## Project facts

Project-specific facts come from the profile's `tdd` block. Never fill in by guessing what is not written there.

| Key | Contents |
|---|---|
| `tdd.suites` | per suite: `name`, the command to run all of it `all`, the command to run one test `one` (replace `<path>` and `<name>`), and `speed` (`fast` / `slow`; if absent, `tdd-cycle` decides on its first full run, and a single stage treats it as `slow`) |
| `tdd.checks` | what runs besides the tests when confirming green (type checks and the like). `none` if there are none |
| `tdd.tests` | where tests live and the example file to follow, per kind. `surface` says whether the kind checks through a surface's entry point (`true`) or tests code with no surface directly (`false`) |
| `tdd.known_failures` | tests allowed to fail from the start (suite, test name, condition). Exclude **only the ones named here**. `none` if there are none |
| `tdd.hooks` | what the commit hooks do (lint, formatting, re-staging formatted files, and so on). `none` if nothing |
| `tdd.rules` | project rules to read once before starting. Leave out what is loaded automatically |
| `tdd.acceptance` | the acceptance tests' `format`, `path` and `example`; `run_one`, which runs one scenario including the in-progress tag (replace `<name>`); `run_default`, the default run after the tag is removed; and `selected`, how to read how many were selected. `none` for a project without them |
| `tdd.stack` | for the stack acceptance tests need: `up` (including how to tell it is ready and how long to wait), `status`, `down`, `restart_when` (which change restarts what), `migrate`, `reset` (how to empty the test data and how to check it), `owner` (how to tell what you started), `failure_artifacts` (where failure records go). `none` if no stack is needed |

## The test list

- **Where:** `<root>/.codence/lists/<branch>.md` (a `/` in the branch name becomes `-`). In a worktree, that worktree's root.
  Never write it under a tool's settings folder or a plugin's folder.
- **With no branch (detached) or no list for this branch, stop and say so.** Never use another branch's list.
- **If the list cannot be written** (no permission, the write failed), **stop and report.** Never go on without being able to keep the state.
- **Never commit it.** Stage only the files the work touched, by name.
- **Format:**
  ```
  # <target>
  Mode: single layer
  Source: <where the expected values come from>
  Done when: <no [ ] left under Behaviors; which suites are green>

  ## Behaviors
  - [ ] [<mark>] <where>: <the behaviour in one sentence> — source: <where it is taken from>

  ## Out of scope
  - <item> — reason: <why>
  ```
- **Marks:** `[ ]` not started, `[~]` in progress (red sets it), `[x]` green (green sets it). The kind is a ZOMBIES initial (`[O/B]` and so on),
  or `[change]` to rewrite an existing test, `[remove]` to delete the test of a behaviour being retired, `[pin]` to pin today's behaviour ("Changing untested code" below),
  or `[fix]`, added by the lens re-read (`final-review.md`).
- **A double-loop list** puts scenarios (`### [ ] A<n> <name>`) under `## Acceptance`, with their inner items beneath them (format in `plan.md`).
- **A list may carry `## Rules`, `## Open questions`, `## Decisions` and `## States`** before the items (`plan.md` 4, "Rules", "What the request does not say", "States and operations").
  Scenario marks: `[ ]` not started, `[~]` written with the in-progress tag and seen failing on behaviour, `[x]` green with the tag removed. **There is always only one `[~]` scenario in progress.**
  Inner items are taken from under the scenario in progress.
- **A line ending in ` — parked D<n>`** (`unattended.md`) is set aside: no stage picks it until a person removes the note. It is still unfinished, so it counts in `Left:`.
- **Never add items yourself.** When you notice a behaviour that is needed, report it; the user decides whether to add it. Three exceptions:
  one missing behaviour shown by a listed scenario's outer failure is added inside that scenario (`accept.md`; its source is "failure of scenario A<n>");
  one promise the acceptance lens found broken is added inside its scenario (`accept.md`; its source is "acceptance lens on A<n>", or "acceptance lens on the whole list");
  and the lens re-read after the list runs out adds one `[fix]` per finding that shows a wrong behaviour (`final-review.md`).

## Changing untested code

- If no test guards the function you are changing, put `[pin]` items before any change item and pin the function's current behaviour through the surface entry point that reaches it
  ("How tests are written" 1). Do not pin a branch the entry point cannot reach; report it as possibly unreachable. Only a function with no surface is pinned by calling it directly.
  Copy the expected values from the actual output of running it (hard rule 5 (1)). Green from the start is fine.
- If you find odd behaviour, pin it as it is and report it; do not fix it. Whether to fix it is a separate item the user decides on.
- If it cannot be observed from an entry point or by substituting a dependency, propose how to cut the dependency and stop. If there is no way to run tests, stop without building one.

## How much to run

| Stage | Scope |
|---|---|
| accept | only the one outer scenario (`run_one`). When closing, remove the tag and then run the default (`run_default`) |
| red | only the one test written (`one`) |
| green | ① that test → ② the `fast` suites in full (`all`) and `tdd.checks` → ③ the `slow` suites, only the paths touched |
| refactor | after each move, what that move touched. At the end of the stage, green's ② and ③ |
| commit | the `slow` suites in full as well |

- In the same working tree, if the previous stage ran the same scope and its result is still valid, do not rerun (say you skipped it and which result you used).
- Chain the `fast` suites and `tdd.checks` into one command in the same turn (like `<all> ; <checks>`, so one failing still shows the other's result).
- Leave lint and formatting to the hooks if `tdd.hooks` does them.
- Exclude only the failures named in `tdd.known_failures`. If any other test unrelated to the work fails, stop.
- **Always check how many were selected.** Even if the run succeeds, zero tests selected is not green. Check the count as `selected` says;
  if it is zero, stop and report (the command is not selecting its target).

## The stack

Rules for when acceptance tests need a stack. Read the commands from `tdd.stack`.
- **Reuse and stop only what you started.** Check `status` before starting. If another process holds the port, report it and stop **without stopping it**.
  Never stop a process that is not yours.
- **Check it is ready before running.** If it is not ready within the limit `up` waits for, report and stop.
- **After a change, restart as `restart_when` says and apply `migrate`** before running. Never use a result run against old code.
- **Suspect leftover data.** If an outer failure looks like leftovers from a previous run, empty it with `reset` and rerun to tell them apart.
- **Clean up:** when the list runs out, when you stop, or when you break off, stop the stack you started with `down` and report that you did.
  When only one stage entry was called, you may leave it running for the next stage (say so in the report).

## Report

End the stage in this form (leave out lines that do not apply). Write the report in the profile's `language`.
```
Changed: <files touched, a few words each>
Tests:   <the command run> → <the gist of the raw output>
Records: <records opened for an unintended failure, and what they showed>
Source:  <where the expected values were taken from>
Left:    <n not yet [x] (in progress and parked included); "done" if 0>
Next:    <the next stage>
```
