# accept — One step of the outer loop

Write no application code. You may write only acceptance tests (scenarios, steps and their helpers) and the list.

The list's state decides exactly one thing to do:

| State | What to do |
|---|---|
| No list | Report, point to `tdd-plan`, and stop |
| No `## Acceptance` section (single layer) | There is no outer loop. Report, point to `tdd-red`, and stop |
| `tdd.acceptance` is `none` | There is no way to run the outer test. Report and stop |
| No `[~]` scenario, and `[ ]` scenarios that are not parked remain | **A. Write the scenario and watch it fail** |
| A `[~]` scenario with `[ ]` or `[~]` left inside it | Run nothing. Report what remains, point to `tdd-red`, and stop |
| A `[~]` scenario with every inner item `[x]` (always the case for the first path through, which has no inner items) | **B. Run the scenario** |
| Every scenario `[x]` and no `[ ]` inside | **C. Done** (below) |

## A. Write the scenario and watch it fail

1. **Check the source.** Open the source of the listed scenario and check that the list's Given / When / Then and their wording agree with it. If they disagree, stop without writing.
2. **Write the scenario.** Write it where `tdd.acceptance` says, with the in-progress tag (add to an existing file if there is one). Reuse existing steps and helpers; add only what is missing.
   Before writing, read `acceptance-writing.md` (in the same `procedures/` folder as this file) and write as it says. **Never decide an expected value inside a step** (expected values are the ones written in the scenario). Write no application code.
   - A `[change]` scenario: rewrite the existing scenario to the new spec and tag it. The behaviour is still the old one, so failing is the right red.
   - A `[remove]` scenario: delete the existing scenario and any steps nothing else uses any more. There is nothing to fail, so skip 3 and 4 and check that the rest of the same file is green.
3. **Prepare the stack and run that one scenario** (`tdd.md` "The stack", `run_one`). Check that at least one was selected.
4. **Check it is the right red.** The right red **fails on the application's behaviour** (a different response, a missing element, nothing saved).
   An undefined step, a syntax error, a failed setup or login, or zero selected are not red. Fix the acceptance test's side and rerun.
   Decide which kind of failure it was by looking at the records, as `tdd.md` 7 says.
   **If it passes from the start (except the first path through):** if a fixed value from the first path through or the like happens to satisfy this example (and you can show where, as file:line),
   write under the listed scenario that it passed without a red and where, mark it `[~]`, and start from the list's inner items (the ones that generalise).
   If there are no inner items or you cannot show where, stop.
5. **Mark the scenario `[~]`.**
   - For the first path through (`[skeleton]`), make no inner items. This red is what green works on.
   - Otherwise, confirm the missing behaviour the failure shows ("Reading the failure" below). If the list has an expected item for it, put that first; if not, add exactly one.
6. **Stop.** Report where it failed. Next is `tdd-green` for the first path through, `tdd-red` otherwise. You may leave the stack running (say so in the report).

## B. Run the scenario

0. A `[remove]` scenario has nothing to run. If all its inner `[remove]` items are `[x]`, mark it `[x]` and stop.
1. **Prepare the stack.** If anything changed in the inner loop, restart as `restart_when` says and apply `migrate`. Run that one scenario and check how many were selected.
2. **If red:** decide the missing behaviour by looking at the records (screenshots, DOM snapshots, console), as `tdd.md` 7 says. Never judge from the text of the output alone.
   - For the first path through, add no item. Report the layers not yet wired, point to `tdd-green`, and stop.
   - Otherwise, add the missing behaviour as **exactly one inner item**, at the end of that scenario's inner items, with the source "failure of scenario A<n>". Report, point to `tdd-red`, and stop.
   - If the failure asks for a behaviour no scenario has, add nothing; report and stop (the user decides).
3. **If green:**
   0. **Run the acceptance lens** ("The acceptance lens" below). Do not run it here for the first path through or `[remove]`.
      On `FINDINGS`, keep the tag and the `[~]` mark, add the broken promise as **exactly one inner item** (source: "acceptance lens on A<n>" and the input that breaks it),
      write all the other findings in the report, point to `tdd-red`, and stop. On `STOPPED`, report why and stop. On `CLEAN` or `UNVERIFIED`, go on.
   1. Remove the in-progress tag.
   2. Run the default run (`run_default`) and check that **this scenario is selected and passes** (the count went up).
   3. Mark the scenario `[x]`.
   4. Report, point to `tdd-refactor outer` (the outer clean-up), and stop. If no scenarios remain, stop the stack you started.

## C. Done

1. **Run the acceptance lens with the scope `whole list`** (when `acceptance` is in `lenses`). This catches what was left as a fixed value on the first path through,
   and promises in the source that no scenario checks. Write the record at the top of the list (under the done-when line).
   On `FINDINGS`, add the broken promise as exactly one inner item of the closest scenario (source: "acceptance lens on the whole list" and the input that breaks it) and set that scenario back to `[~]` (remove its `[skeleton]` mark if it has one:
   every layer is wired by now, so treat it as an ordinary scenario); write all the other findings in the report, point to `tdd-red`, and stop.
   If the promise fits no scenario, add nothing; report and stop (the user decides). On `STOPPED`, report why and stop.
2. Stop the stack you started, report "done", and stop.

## The acceptance lens

Run it only when `acceptance` is in `config.yaml`'s `lenses`. So as not to hand over the writer's conclusions, start it **in a fresh context** (never in the same context).

1. **Gather what to pass.** The scope (`scenario` for B, `whole list` for C), the scenario text, the text of its source (the list's source at the top and the scenario's source), the base commit (the fork point from `diff_base`),
   the list of changed files (`git diff --name-only <base>` plus untracked files), and where `tdd.rules` is, if it is set. **Never pass the rest of the list, your own report, or your thinking.**
2. **Start it.** If `config.yaml`'s `runner` is `command`, use `runner_command` (passed the same way as `command` in `review-more.md`, with 1's input as the content).
   Otherwise, use the tool's `acceptance-lens` agent if it has one, or else a fresh-context agent, passing only the absolute path of the kit's `lenses/acceptance.md` and 1's input.
   If you cannot start a fresh context, say so and stop (removing `acceptance` from `lenses` lets you go on without the lens). Write nothing until the lens returns.
3. **Record it.** Under the scenario's heading, write `    acceptance lens: run <n> — <last line>` (rewrite it if it is there).
4. **How many times.** Run it on one scenario at most three times: the first, and two checks after fixes. If the third is still `FINDINGS`, stop and report.
   A reply with no last line, or a reply in the wrong form, counts as the lens not having run; stop.

## Reading the failure

After the first path through, every layer is wired, so an outer failure does not mean "a layer is missing"; it shows **which behaviour is missing on the wired path**.
- Write the item as a behaviour and put it on the surface where that behaviour is seen from outside (`tdd.md` "How tests are written" 1). Do not split it by layer.
- Add exactly one. Do not line up items ahead of time.

## Stop and report

- The source cannot be opened, or disagrees with the list's wording.
- The stack cannot be prepared (it never becomes ready, or another process holds the port). You suspect leftover data but cannot tell it apart.
- The run cannot select its target (zero selected).
- The failure asks for a new behaviour no scenario has.
- The acceptance lens cannot be started, returns `STOPPED` or a reply in the wrong form, or is still `FINDINGS` on the third run.

**Never:** write application code; leave a red scenario without the tag; count an undefined step, a failed setup or zero selected as red;
add two or more inner items at once; add inner items to the first path through; remove the tag before it is green; stop a process that is not yours.
