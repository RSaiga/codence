# green — Make the failing test pass

No refactoring. Never change the test.

1. **Check that there is a failing test.** If the red just before reported red in the same working tree, use that result.
   If everything is green, there is nothing to write. Report what is happening and stop.
2. **Make it pass with the simplest implementation.** It need not be clean.
   - If a fixed value passes that test alone, pass it with a fixed value (Fake It). Generalise only when an earlier fixed value no longer passes this test (Triangulate).
   - Do not add processing, error handling, settings or abstractions the test does not ask for. Do not get ahead of the next behaviour.
   - Even if the surrounding code breaks the rules in `tdd.rules`, do not copy it. Write by the rules and report the mismatch (do not fix the surroundings).
   - `[remove]`: delete the code of the behaviour being retired and the code that is no longer used because of it. If the remaining tests are green, it is green.
   - **First path through (the scenario in progress is `[skeleton]`):** the target test is the outer scenario itself. Only **wire every layer as thinly as possible**.
     The contents may be fixed values. **Write no inner tests.** The rule below that stops you when the change "does not fit in one responsibility" is the only rule that does not apply here.
     Before running, restart as `tdd.stack`'s `restart_when` says.
3. **When to stop:**
   - **It cannot be passed by adding alone** → a structural change is needed. This is the case when passing it means rewriting lines that existed before this branch, not to add behaviour but
     to change where something lives or its shape (changing how data is held, moving a rule elsewhere, changing a function's arguments or return shape).
     However small it looks ("it's just a replacement", "it stays inside one function"), if it matches, it counts. Fixing lines you added on this branch (generalising a fixed value and the like) does not count.
     Do not implement; report what makes the change hard and stop. Say that next is `refactor` type 2 (make the change easy, then make the easy change; `refactor.md`)
     (inside `tdd-cycle`, `cycle.md` does type 2 directly and goes on).
   - The change does not fit in one responsibility (except the first path through) → the item is too big. Propose how to split it into smaller examples and stop (do not rewrite the list).
   - You judged that the test side is wrong → do not fix it; stop (red is redone).
4. **Run the tests** (green in `tdd.md` "How much to run").
   **If an existing test fails, do not fix it; stop.** If a test that checks old behaviour and is not on the list's `[change]` or `[remove]` items fails,
   report which test disagrees with the new spec. The user decides whether to add it to the list.
5. **Mark the item `[x]`.** The first path through gets no mark (`tdd-accept` marks it `[x]` when the outer test goes green). If you notice a newly needed behaviour, report it without adding it.
6. **Stop.** Report, and list the refactoring candidates you noticed **without doing them**. Say that next is refactor (`tdd-accept` for the first path through).

**Never:** refactor, rename, or extract functions; rewrite the test; add processing nobody asked for.
