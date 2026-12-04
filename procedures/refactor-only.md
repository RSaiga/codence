# refactor-only — Restructure outside TDD

Do not change behaviour. Do not change tests' expected values. Do not add tests.
Change only places that existing tests guard.

1. **Decide the target.** Follow what the call specifies (the same as `review.md` "1. Scope"; if a target is given, `review-more.md` "Targets"): with nothing given, the changes in progress; for a branch name or a range of commits, that diff;
   for a file or folder, all of its code.
2. **List the smells.** Run `lenses/structure.md` against `lenses.structure.catalog` and the rules in `tdd.rules` (read only).
   Write how many smells you listed and where. If there is nothing to fix, say so and stop. Never invent a refactoring.
3. **Confirm it is green to start with.** Run the `fast` suites of `tdd.suites` in full. Excluding only failures named in `tdd.known_failures`,
   if anything else fails, report what is failing and stop. If there is no `tdd.suites`, there is no way to check behaviour, so stop.
4. **Find the guarding tests.** For each smell, search for tests that go through that place (search by its calls, its names, and the tests at its boundaries). Do not fix a smell for which none is found;
   leave it in the report as "not guarded by a test" (with a one-line proposal for the test to add).
5. **Fix one at a time** (the same discipline as `refactor.md` 4 to 6). After each fix, run the tests for the area that move touched.
   If it will not go green without changing an assertion or expected value, if behaviour changes, or if you find a bug → do not fix it; stop and report.
6. **Confirm green at the end.** Run the `fast` suites in full, and the `slow` suites only for the paths you touched.
7. **Commit** — `commit.md`. The type is `refactor`. You may split commits per smell. With `commit: never`, leave the proposed commit.
8. **Report.** The smells you fixed (place, move, tests run), the smells you did not fix and why (not guarded by tests, behaviour would change), and the commits.

**Never:** add or delete tests or change expected values, add features, make "while I'm at it" fixes, change places not guarded by tests, or fix several things together and run the tests only once at the end.
