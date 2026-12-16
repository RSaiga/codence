# plan — Plan the test list

Write no tests and no implementation. The only files you may write are that branch's list (where `tdd.md` "The test list" puts it) and, when you split into stories, the backlog ("Split into stories" below).
Write without waiting for approval (show the draft in the report). Do not write `profile.md` or `config.yaml`. Do not commit.

## 1. Before anything

- **If a list already exists,** show its contents and progress (the counts of `[x]` and `[~]`), ask whether to replace it, add to it, or drop the request, and stop.
  Even if the request says "approved", that is approval of a new draft, not approval to replace the existing list. Never silently delete `[x]` or `[~]` items.
- If the request does not name the target, infer it from the work-in-progress changes and the branch name, write in the report that you inferred it, and go on. If neither lets you infer it, ask and stop.

## 2. Gather

- Read the rules in `tdd.rules`. Identify the sources of the expected values (the request, the spec, the implementation being replaced, the expected values of existing tests).
- **Look for existing mechanisms first.** Search for functions, types and screens that already do the same thing, and list what you can use instead of rebuilding it.
- If `tdd.acceptance` is set (not `none`), check the acceptance tests' format, location and example.
- **Check that it fits in one list.** When the request holds two or more behaviours that are separately valuable from the outside (they can ship separately, they can be stopped separately),
  do "Split into stories" before making the list. If it fits, go straight to 3.

## 3. Kind of work and mode

| Work | Mode | How the outer loop starts |
|---|---|---|
| A new feature | Double loop | Make the first scenario `[skeleton]` (the first path through) |
| A change to an existing feature | Double loop | No first path through (the existing path plays that part) |
| A bug fix, a small change that does not change the screen flow, a change to a single boundary only | Single layer | No outer loop |

- Even if the judgement is split, do not ask and stop. Pick one by whether the path seen from outside changes, write the list, and write the mode you picked and why in the report in 7.
- If `tdd.acceptance` is `none`, the double loop cannot be chosen. Say so, and show whether it can be built as a single layer.
- **For a change to an existing feature, find the existing tests that check the old behaviour.** Search the tests for the values, wording and conditions that change, and
  make an item `[change]` for each that changes and `[remove]` for each that is retired (acceptance tests too). Do not include tests of behaviour that does not change.
  If you miss one, an existing test fails in green and the loop stops.
- **If no test guards a function you change,** put `[pin]` items at the top of the inner items (for a double loop, at the top of the first scenario's inner items), as `tdd.md` "Changing untested code" says.
  Pinned expected values that the change alters follow as `[change]` items.

## 4. Think, then order

Do not rush the list out. The value of this phase is in how you split.

- **Outer (for a double loop):** turn the acceptance conditions into concrete examples seen from outside. One scenario = one acceptance example (it checks one behaviour; checks related to it go together). List only the main actions, and
  send the fine variants of boundaries and exceptions to the inner items. Order: Zero → One → Many.
- **Inner:** for each scenario (for a single layer, for the whole list), work through ZOMBIES.
  - Generalise in the order Z → O → M, and put Boundary and Exceptional in between at the step where they mean something (do not gather them at the end). Decide the Interface (the shape of arguments and response) in the Zero item.
  - One item = one behaviour. For each item, write which boundary's test it is (the kind in `tdd.tests`). Choose the kind by `tdd.md` "How tests are written" 1 (through a surface's entry point; direct tests only for code with no surface). Do not split items by layer.
    Do not make an item of an input or branch that no surface's entry point can produce; write it under `## Out of scope` with the reason, as a branch suspected to be unreachable.
    How a surface's entry point is checked is shown by that kind's example. Do not open other tests or code one by one to choose; read what you need together in one turn.
  - **At least one item per surface you touch.** A surface is a boundary where an outside response or display is checked (an API response, a screen, an outgoing integration, and so on).
    Surfaces break separately, so one surface being green guards nothing on the others. Do not split the layers behind the same surface, but do split separate surfaces.
    If fixing only a shared mechanism makes a surface hold from the start ("Never list a behaviour that already holds" below), name under `## Existing tests` the existing test that checks
    that this surface goes through the shared mechanism. If there is no test you can name, set up that surface's item as `[pin]` (green from the start is fine; it guards that the surface is wired).
  - **A limit only the screen enforces gets an item on the server's surface too.** Even if the screen blocks the length, format or permission of an input, the API can be called without going through the screen.
    Put an item for the server rejecting it (if the server already rejects it, name the existing test that guards that).
  - Order the items so the first passes with a fixed value and the next makes it generalise.
  - For a bug fix, put first a test that reproduces the bug and fails.
- **Rules (for a double loop).** Before the States table and the items, write under `## Rules` the rules the behaviour keeps, one numbered line each (`R1 …`); a rule is a limit or a condition (what is allowed or refused), not the feature itself. Each has where it comes from:
  the request (quote it), or existing code or the project's rules (name the file or rule). Then think of the rules nobody wrote but the work needs: for each thing the request adds or changes, ask
  how many at most (per what), how long or how large, whether the same one can be added twice, whether two spellings are the same (case, width, spaces around it), whether it can be changed or undone afterwards, and who or what state may not do it.
  Each of these that the request and the code leave open goes to "What the request does not say" below, not to `## Rules`.
  Each rule gets an example on each side that matters (allowed and refused) as an item, or as the scenario when it is a main action; the item's source names the rule (`source: R2`).
- **What the request does not say.** Whatever the request, the code and the rules leave open (a rule nobody wrote, a `?` cell in `## States`, a value such as an error message) goes to one of two places:
  `## Open questions` (`Q1 …`, with a proposal if you have one) or `## Decisions` (`D1 … — reason: …`). Never settle it silently in an item, a table cell or a source.
  An item that needs an answer names the question as its source and leaves the value until it is answered.
- **States and operations (when the request adds or changes the states of something, or a limit across things such as "only one at a time").**
  Before the items, write a table under `## States` in the list: one row per state seen from outside, one column per operation that changes it, existing operations included (not only the new ones).
  Fill every cell with what happens: the new state, `refused`, or `?` (the request does not say). Then, for each limit, go through the operations once more and answer two questions:
  after this operation, is the limit still kept, and can the operations it holds back (starting another one, and so on) still happen? A state that holds the others back for good is the usual miss.
  Every cell and every answer becomes an inner item (or an outer scenario, when it is a main action), or goes to "What the request does not say". None is dropped.
  The table is seen from outside only (states and operations a user can observe and do); never the code's fields or functions.
- **Limit it to paths actually used.** Put branches and parameters nobody calls under `## Out of scope`, with the reason.
- **Never list an item without a source:** the request, a rule (`R<n>`), existing code or tests, a decision (`D<n>`) or an open question (`Q<n>`).
- **Never list a behaviour that already holds.** What holds naturally through a shared mechanism (authentication middleware, shared input validation, error translation and so on) or through
  the implementation of a previous item cannot get a failing test. Do not make it an item; under the `## Existing tests` section, write which mechanism guards it (and the name of that test).
  `[pin]` is the exception (its purpose is to fix the current behaviour, and it is green from the start).

## 5. Present the draft

The reader decides from this alone, without opening the list. Write these parts in this order, each under its own heading in the profile's `language`; leave out a part that has nothing.
Before part 1 goes one sentence at most, on where things stand; the questions themselves wait for part 2, even when they are what the reader must answer:
1. **What will be built** — two or three lines, seen from outside: what someone will be able to do, and what will be refused. No file, function or table names.
2. **To decide** — every open question in full, with its proposal.
3. **Rules** — every `R` line, one line each, with its values: first the ones the request asked for, then, under their own label, the ones kept from existing code or the project's rules.
4. **Decided here** — every `D` line, one line each, with its reason in a few words. The reader overturns these, so drop none, give no count in their place, and never put one under 3.
5. **Scenarios and items** — each scenario (for a double loop) and under it each inner item: the behaviour in a few words, with its boundary and source.
6. **Existing tests** — each `[change]` and `[remove]`, with the reason. The unaffected ones stay in the list only.
7. **Not this time** — what is left out, and why.

Say each thing once: a value already written in 2 to 4 is named by its number (`R2`, `Q1`) in 5. Go through the ZOMBIES coverage (for each of Z/O/M/B/E, the matching item, or "not applicable" and why) before showing,
and report only a letter left without an item although it applies.

**With `--diagram`** (or when a request that came through `go` asks for a diagram or a figure), read `overview.md` in the first turn (only its "Figures" is used here) and, between 4 and 5, draw the state figure from the list's `## States`,
by its rule for **States**, in its form for the terminal only (no Mermaid). Under it, one line per `?` cell or cell waiting for a question: `<state> × <operation>: Q<n>`.
With no `## States`, say that there are no states to draw. Draw no figure of files or parts: there is no code yet to draw it from. Without `--diagram`, draw nothing and do not read `overview.md`.

If the call has `--second`, follow `second-opinion.md` "In tdd-plan" before showing it (show the other AI's findings and your answers to them together with the draft).

**Go on to 6 without waiting for approval.** Put the draft in the report in 7, with the same contents as the list you wrote.
Stop without writing only when the request asks you to wait, such as "show me before you write" or "write after I approve" (`discipline.md`'s precedence 1). The scope of the approval after that is exactly the draft you showed.

## 6. Write

**Decide the branch.** If the current branch is the same as `diff_base`, or there is no branch (detached), create a new branch from where you are and switch to it (`git switch -c <name>`).
Name it after the behaviour, following the shape of the existing names you see in `git branch -a` (prefixes such as `feat/`, separators). Carry the work-in-progress changes over as they are.
If a branch with the same name already exists, choose another name (do not switch to the existing branch). If you cannot create it, stop and report.


Write in `tdd.md`'s format. **Keep the existing tests you found in the list too** (showing them only in the draft leaves them invisible to the next stages).
Before `## Out of scope`, put the following section. Even for work that does not touch existing behaviour, write what you searched for and did not find:
```
## Existing tests
- [change] <path>:<line> "<test name>" — <how it changes>
- [remove] <path>:<line> "<test name>" — <which behaviour is retired>
- unaffected <path>:<line> "<test name>" — <why it does not change>
- none found — searched for: <…>
```
Put the `[change]` and `[remove]` lines as behaviour items too (red rewrites or deletes them).

For a double loop, write `Mode: double loop` and `Done when: <every scenario [x] and no [ ] inside; which suites and the acceptance default run are green>`, and put the following section instead of `## Behaviors`:
```
## Acceptance
### [ ] A1 [skeleton] <scenario name> — <acceptance test file> — source: <…>
    Given … / When … / Then …
### [ ] A2 <scenario name> — <file> — source: <…>
  - [ ] [O/E] <boundary>: <the behaviour in one sentence> — source: <…>
```
If you cannot write it (permissions, a write failure), stop and report.

## Split into stories

1. **Split by behaviour.** One story = one behaviour seen from outside. Write its pre-condition, trigger and result (what is seen from outside), one line each.
   Do not split by layer or by task (screen, API, DB). A story that only prepares the internal structure gets only what the story right after it needs, and goes right before that story.
2. **Order by value.** Order them so that stopping after the earlier stories alone still leaves something usable (wherever you stop, the value left matches the number finished).
3. **Name them by behaviour.** Do not name them by phase number or the order of the work.
4. **Write them, and put the draft in the report** (as in 5, wait only when the request asks you to). Where to write is `config.yaml`'s `backlog`:
   - `file`: in `.codence/backlog.md`, for each story write a heading (the name), its pre-condition, trigger and result, and the source. If the file already exists, do not replace it; ask about a proposal to add to it.
   - `none` (default): write it nowhere, and leave the draft in the report.
5. **For the first story only, go on with 3 onwards and make its list.** For the other stories, call `tdd-plan` when that story starts.

## 7. Stop

Report the draft from 5, opening with its part 1, and after it, in a few lines: "mode / n scenarios / m inner items / k out of scope", the done-when condition, where the list is, and the branch (if you created it, that you created it) (with `--second`, the table of findings and answers from `second-opinion.md` "In tdd-plan" too, one row per finding).
Next is `tdd-cycle` (end to end). To go stage by stage, a single layer goes to `tdd-red` and a double loop to `tdd-accept`.

**Never:** write tests or implementation; settle the implementation approach (the design is decided in green and refactor); pile variants of boundaries and exceptions onto the outer loop;
put unused paths on the list; list an item without a source; write before showing when you were asked to show first; replace the existing list without asking; write the list on top of `diff_base`.
