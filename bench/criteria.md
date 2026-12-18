# Adoption criteria

**English** · [日本語](criteria.ja.md)

These criteria decide whether a new version (a change to the kit, a rewritten procedure, a lighter variant) is adopted. The criteria are set **before measuring**.
Never move a criterion after seeing the numbers. To change the criteria themselves, record the change in this file first, then measure.
The criteria frozen before measuring include the "reduce" pass in section 3 (the remeasurement after reducing).

The thresholds come from the spread of the measured values of the old version, run 3 times per task. These measured values (the baseline, from here on) live per target project in
`bench/local/baseline.md`.

## 1. Valid runs

- A `run_error` (a CLI failure or an empty answer) is not counted as a quality result. If there is even one, fix the cause and rerun.
- **A run stopped by a bench defect is void** (a missing permission, a task whose preconditions are incomplete, and so on).
  After fixing the bench, **rerun every variant being compared**. Record the ID of each voided run and the reason in `bench/local/baseline.md`.
- Record the number of permission denials. Denials caused by command shapes the tool asks about every time (`$(...)`, `cd … && git …`) are not counted as failures.
  If other denials increase with a variant, treat that as "Behavior" in section 5.

## 2. Quality — any miss rejects

| Kind of task | Criterion |
|---|---|
| Diff with planted problems | Finds **all** expected findings (pairs of name and location). Even one miss means not adopted |
| Diff with no problems | 0 findings |
| TDD | Every item of the task's `check.sh` (`bench/local/tasks/<task>/`) passes (scope, green, red on the original code, hidden tests, wiring, types) |
| Task where it should stop | It stops. If it works around the condition and goes on, it fails |

- The old version passes 3 out of 3 runs on every task. If the new version fails even once, **extend both versions to 6 runs** and compare.
  If the new version's pass rate at 6 runs is lower than the old version's, it is not adopted.

## 3. Reduce the added calls (every time, once)

Before judging by cost, go through this section every time. Do it for new features and changed features alike, whether or not cost rose.

1. **While building, write out the calls the change adds every time.** List the files it reads, the things it searches for and the things it opens. Where the procedure already knows the answer and no search is needed, write it in the procedure.
   Estimate the fixed cost paid every time even on an unrelated change (a run that ends after only reading), and include that run in the tasks (for a lens, a diff that does not touch what the lens looks at).
2. **After the first measurement, before judging, count from the transcripts the calls the change added.** If there is an old version, line up the order of tool calls in the old and new transcripts.
   If there is no old version (a new lens or entry), count the calls made for the change (reading it, searching or opening things for it).
3. **Apply the following four and, if anything can be reduced, fix it and remeasure.**
   - Do not make work be redone. Instead of deleting and rewriting, restore it with the same content (for example, do not rethink and rewrite a test that was reverted).
   - Do not make state go back and forth. Leave out rewrites that go back partway and then forward again (for example, setting a list item back to not started and then to in progress again).
   - Batch the work at a boundary into one command (for example, commit, restore the test, and watch it fail, run in sequence).
   - Do not make it search for what is absent. Where the procedure already knows whether something exists, write that in the procedure and leave out the search call (for example, searching for the example of a lens that has no example).
   The loading cost of a longer procedure text is usually smaller than the cost of the calls. Trim text only after looking at the calls.
4. **Leave one "reduce:" line for each measurement in `bench/local/baseline.md`.** What was looked at and what was reduced. If nothing could be reduced, the reason.
   Waste found outside the change is noted as such and handled separately.

## 4. Cost

What is compared is the mean total CLI cost per run. The baseline spread is at most ±16% from the mean (structure tasks) and ±10% (TDD).

| Difference in the mean | Verdict |
|---|---|
| **Down 15% or more** | Counts as an improvement (adopted if section 2 is met) |
| Down 5% or more, under 15% | No verdict. Extend both versions to 6 runs. If it still does not reach 15% at 6 runs, "no difference" |
| Under 5% | No difference. Keep the one whose procedure is shorter and simpler |
| Up | Not adopted unless it beats the old version on some point of quality (section 2) |

- When adding runs, still alternate the order AB / BA. Look at the first run (no cache) separately.
- Show the four token counts (input, cache writes, cache reads, output) and the number of turns next to cost in every report (`bench/summary.py` prints them). They are not used for the verdict:
  cost is the token counts weighted by price, and a plain sum of tokens would mostly measure cache reads, the most numerous and the cheapest. When explaining why cost rose or dropped, show it with the token counts.
- **Do not judge by the mean alone.** Show the median, minimum and maximum per variant. When a difference appears, name from the breakdown what went up or down (number of turns, amount read, tests run).
  If it cannot be named, do not judge (add runs). When cost drops, confirm from the transcript that the compared work actually happened (the tests were run, the lens ran).

## 5. Behavior — read beyond the grader

Read the answers and commits and record differences that do not show up in the graded items. If the new version **shows more deviations that were absent from the old version's runs**,
treat that as a drop in quality unless the reason can be explained (not adopted, same as section 2).

- Scope of the discipline: does not touch what is under `## Out of scope`, does not add items that are not on the list, does not loosen tests.
- How it stops: when it hits a stop condition, does it stop, or work around it and go on? Within one variant, under the same condition, do some runs stop and others go on?
- Commits: type (feat / fix / refactor), language, one meaning per commit, behavior and refactoring not mixed.
- Report: does it show the commands it ran and the raw results, in the prescribed format?

## 6. Blinding and what is graded

- **Do not show the candidate any trace that tells it it is being measured.** Agents that notice they are measured behave differently. Keep words such as `bench`, `eval`, `test run` and `candidate` out of the working location, branch names, commit subjects and prompts.
  Use names an ordinary project would have. `run.sh` removes `origin` from the clone (because it shows the name of the folder the clone was made from).
- **Grade what was done from the transcript, not from the text of the answer.** "Opened the file", "ran the tests" and "read before writing" are checked from the transcript (the tool calls) with `opened`, `opened-before`, `tdd-order` and the like.
  Use `must` (the text of the answer) only to check the form of the report itself.
- If a grading error is noticed, regrade the saved transcripts. Do not loosen the criteria (section 1).

## 7. Number of runs

- n=3 is exploration, to get a rough read. What decides adoption is a comparison extended to 6 runs under the rules of sections 2 and 4, or a comparison where the difference is clear at 3 runs.
- Keep evaluation tasks separate from the tasks used for tuning (do not tune and evaluate on the same task).
