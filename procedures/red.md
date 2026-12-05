# red — Write one failing test

Do not implement.

1. **Pick one item from the list.** Take the first not-started `[ ]` item from the top that is not parked and mark it `[~]` (if you cannot write it, stop as `tdd.md` says).
   If everything is done, say "done" and stop. Do not dream up new tests.
   In a double-loop list, take it from inside the scenario in progress (`[~]`). If there is no scenario in progress, its inner items have run out,
   or it is the first path through (which has no inner items), do not write a red. Point to `tdd-accept` (`tdd-green` for the first path through) and stop.
   A `[fix]` item under `## Review findings` (`final-review.md`) is taken as it is, with no scenario in progress.
2. **Open the source and check the expected value.** Actually look at the item's source and read the value. If the list's source disagrees with what is really there, report it without rewriting it and stop.
3. **Decide where it goes and what example to follow.** Put it where `tdd.tests` says, and follow the example and the neighbouring tests in how they are written (names, setup, assertions).
   Let the test's name tell the behaviour. Go through the item's surface entry point (`tdd.md` "How tests are written" 1). Even if a neighbour calls the function being changed directly, do not copy it (only code with no surface may be called directly).
   If the example or a neighbour disagrees with the rules in `tdd.rules` or with `tdd.md` "How tests are written", follow those and write the mismatch in the report (do not fix the neighbour).
4. **Write only the test.** One behaviour per test. Failing to compile (calling a function that does not exist yet) is also a valid red.
   Make a stub, empty and minimal, only when red cannot be seen otherwise in that language.
   - `[change]`: do not write a new test; rewrite the existing test's expected value to the new spec in the source. Failing because of the old implementation is the right red.
   - `[remove]`: delete the existing test. There is no test to fail, so 5 and 6 are replaced by checking that the rest of the same file stays green. Do not delete code (that is green's job).
   - `[pin]`: one item may pin the function's current behaviour (from the surface entry point; split the tests by branch and boundary). Copy the expected values from the output of actually running the target, copy odd behaviour as it is too, and list it in the report.
     5 and 6 are replaced by checking that the tests you wrote are green and that the production code has no diff; mark it `[x]` and skip green.
5. **Run only the one test you wrote and watch it fail** (`one`; for an item whose red is seen by a type check, run that check).
6. **Check that it failed for the intended reason.** Failing because of a typo, a setup mistake or a wrong import is not red. Fix the test and run it again.
   **If it passes from the start, look for the reason.**
   - If an implementation written for an earlier item on this list, or a mechanism shared across the project, already satisfies this behaviour (and you can show where, as file:line),
     keep the test (delete it if another test already guards the same thing), mark the item `[x]`, write "passed without a red (<where it already holds>)", report and move on (skip green).
   - If you cannot show the reason (you suspect the test checks nothing, or the setup is wrong), stop.
7. **Stop.** Report (including the source and the number remaining) and say that next is green.

**Never:** implement; put several behaviours in one test; make the test green; write an assertion with no source; add items to the list.
