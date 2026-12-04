# refactor — Restructure while green

Do not change behaviour. Do not change the tests' expected values.

The invocation picks one of three kinds.

| Given | Kind | When to use |
|---|---|---|
| Nothing | type 1 — tidy the mess | Right after green, to remove the smells from the latest diff |
| `type2` | type 2 — make the change easy, then make the easy change | After green stopped with "It cannot be passed by adding alone" |
| `outer` | Outer clean-up | Right after an outer scenario turns green |

## Why, how, what

- **WHY — get ready for change.**
- **HOW — remove smells.** The criteria are the items in `lenses/structure.md` and `profile.md`'s `lenses.structure.catalog`.
- **WHAT — a design is left behind.** Not by setting aside separate time for design, but a little at a time inside the loop. Refactoring is tidying, and it is design too.

## Design principles

When you change something, say **which principle you are moving it toward** (write it in the report, for each thing changed). The principles fall into three groups, and **design that holds up under change** (Dynamic Design) ties low coupling and high cohesion together.

- **Low coupling**
- **High cohesion**
- **Modeling**

| Move | Principle | Where it comes from |
|---|---|---|
| No duplicate | Low coupling, high cohesion | HOW (removing smells) |
| Tell, Don't Ask | High cohesion | HOW |
| Typing | High cohesion, modeling | HOW |
| Show your intent — naming | Modeling | HOW |
| Direct Mapping | Modeling | WHAT (design) |
| Protected Variation | Low coupling | type 2 |
| SOLID? — Perhaps not | Low coupling | — |

- **Direct Mapping** — Map the domain to the code. But the domain model is for inspiration; do not carry it over as it is.
- **Protected Variation** — Put the seam where the change **actually arrived**. Never where you predict it.
- **SOLID? — Perhaps not** — The real measures of low coupling are coupling and cohesion. SOLID is only one form of them, and the open-closed principle tends to invite speculative extension points.
  Never build abstractions or interfaces for changes that might come.

## type 1 — Tidy the mess green just left

1. **Confirm it is green.** If the result of the preceding green is still valid, use it. If it is not green, stop.
2. **Read the latest change and list the structural problems worth fixing.** The criteria are the items in `lenses/structure.md` and `profile.md`'s `lenses.structure.catalog`
   (follow `lenses/structure.md` "How to judge"; if `structure` is not in `config.yaml`'s `lenses`, do not use them), and the conventions in `tdd.rules`.
   Fix places that break the project's conventions first. If neither set of criteria exists, say so and do nothing.
   Test code is in scope too (merge duplicated setup, fix names). But never change what is checked with which values (assertions, expected values, the number of tests).
   **If there is nothing to fix, say there is nothing and do nothing.** Never squeeze out a refactoring.
3. **If you find a bug, do not fix it.** Report it, and say to start again from red, writing a failing test.
4. **Fix one thing at a time, and each time run the tests for the area that move touched.**
5. **If it cannot be green without changing an assertion or an expected value, that is a design change.** Stop and report.
   If it cannot be green without changing a test's calls (function names, arguments, imports), while the expected values stay the same, that test is tied to the internal shape.
   You may fix the calls, but name that test in the report as a candidate to move toward checking from a surface's entry point (the user decides whether to move it).
   You can tell whether this applies by whether the test calls a function you deleted or whose name or arguments you changed (no need to run it to find out). Fix the calls in one edit per file.
6. **At the end of the step, confirm green over the same scope as green.**
7. **Stop.** Report, and name the next step (commit if anything was changed; red if unstarted items remain; otherwise done).

## type 2 — Make the change easy, then make the easy change (`type2`)

Use after green stopped because it cannot pass by adding alone.

1. **Undo the new failing test.** Undo only the addition of the one uncommitted test that green could not pass. Touch no other change.
   Delete only that one test, and keep its file, name and body in the report (later you put the same body back exactly; never rethink or rewrite it).
   Do not use stash or checkout (they may stop to ask for permission). If you cannot pin down the one test to undo (there are several, or it is committed), stop.
2. **Confirm it is back to green.** If it is not, stop.
3. **Change only "the structure that makes the undone test easier to pass".** Start from what green reported as "what makes the change hard".
   Put the seam where that test actually asks for it, and go no further ahead (Protected Variation). Fix things the same way as type 1, steps 3–6.
4. **Stop.** Report, and say that the structural change is one `refactor` commit (add only the structural files), and that next you put the undone test back exactly as it was, watch it fail, and then go to green.
   The list item stays `[~]`.

## Outer clean-up (`outer`)

Right after an outer scenario turns green, review the tests written inside that scenario.
1. **Keep:** surface tests (the kinds with `surface: true` in `tdd.tests`) and tests of code with no surface (the kinds with `surface: false`).
2. **May delete:** tests that only pin the internal structure, where the outer scenario or a boundary test guards the same thing.
   For each one you delete, write **the name of the test that guards the same thing** in the report. When in doubt, keep it.
3. After deleting, run the fast suite in full and confirm green. If there is nothing to delete, do nothing.
4. Make the deleted tests one `test` commit, separate from behaviour changes (`commit.md`).

**Never:** add or delete tests or change expected values, add features, fix surrounding things "while you are at it", or fix everything at once and run the tests only once at the end.
The only exceptions are undoing the one uncommitted new test in type 2, and the deletions in the outer clean-up.
