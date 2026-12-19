# structure — Structure lens

Read the change against the generic items below and the project's refactoring catalog (`profile.md`'s `lenses.structure.catalog`; it may be absent),
point out structural problems (code smells) **by name**, and show the move to take. Behavior problems (bugs) are out of scope for this lens.

## The rubric

- **The rubric is only the items below and the project's catalog.** Do not use a list of smells from memory. Use the catalog's definitions and the sources it points to (where each smell lives).
- **Suspect the catalog first.** In the catalog's order (in priority order, if priorities are written). After that, suspect the items below that the catalog lacks.
- **The catalog wins.** If the catalog has a smell of the same name, use the catalog's definition. If a different name points to the same smell, raise the finding under the catalog's name.

## Items

Suspect these seventeen even without a catalog. The "Move" column gives Fowler's names for the moves. If "Leave it" applies, do not flag.
**The destination is a type that owns the rule.** Extracting or moving a function is a move along the way. Stop when the rule sits inside the type and an invalid value can no longer be made.
A data-only type paired with an outside validation function is still halfway. The type may take the language's form (a class, a module holding a type and the functions that make it, a struct and its `impl`).

Missing or anemic types:

| smell | Where to suspect | Move | Leave it |
|---|---|---|---|
| Primitive Obsession | A value with meaning and rules stays a bare string or number | Replace Primitive with Object (make it a type that checks on creation, and move the rule functions into the type) | A value with neither rules nor meaning |
| Data Clumps | A group of values always passed together | Introduce Parameter Object; Move Function the rules that use the group into the type | Grouping them adds needless dependencies |
| Data Class | A data-only type whose rules are scattered elsewhere | Move Function the rules into the type. Encapsulate Record so outsiders cannot rewrite it | A shape that only crosses a boundary (a response, a row) |
| Feature Envy | A function that reads mostly another module's data | Move Function into the type that holds the data (Extract Function first if only part of it) | Intentionally swapped out |
| Message Chains | `a.b().c()`, walking through the insides of other types | Hide Delegate; move the computation on what you reach into that type | It adds types that only relay |
| Wrong Direction | The inside (rules, types) imports the outside (screens, APIs, storage, outside services) | Move Function / Move Field to put it inside, and call the inside from the outside | — |

Indicators (a missing type often lies beneath; decide first which type should own it):

| smell | Where to suspect | Move | Leave it |
|---|---|---|---|
| Duplicated Code | The same rule or computation in two places | Put one in the type that should own it and call it from both | Same shape, but different reasons to change |
| Shotgun Surgery | One change means small edits in many places (the diff itself looks like that) | Move Function / Move Field to gather them into one type (Extract Class if there is none) | A feature that spans layers adds one place in each layer |
| Divergent Change | One module changes again and again for unrelated reasons | Extract Class / Split Phase to split it by reason | There is in fact only one reason |
| Long Function | A function that does several things in turn; a module that is too big | Extract Function step by step, and Move Function into the type of the data it handles | A long function that does only one thing |
| Mysterious Name | A name that does not tell its purpose | Rename. If no name fits, suspect how it was cut | A conventional short name |

Dispensables:

| smell | Where to suspect | Move | Leave it |
|---|---|---|---|
| Dead Code | Unused variables, parameters, functions, branches. Including things called only from tests | Remove Dead Code, Remove Parameter. Report things only tests call as candidates for removal | The API of a public library |
| Speculative Generality | Abstractions, parameters or settings the current callers do not use (an interface with one implementation, a parameter never passed) | Inline Function / Inline Class / Remove Parameter back to the shape that is needed | It is in a public library and someone uses it |

Assuming an agent reads it next (it uses the path it finds as is, so more paths mean more mistakes):

| smell | Where to suspect | Move |
|---|---|---|
| Two Ways | Two paths that do the same thing (functions, routes, settings, types with different names but the same job) | Bring them to one; delete the other or make it only call the one |
| Leaky Internals | Internals can be imported from outside (including exports only for tests); something reads another part's internal values directly | Stop exposing them; check through an entry point visible from outside |
| Hand-Synced List | A list you must fix by hand when the other side changes (constants and branches, a list and its document) | Derive one from the other, or stop omissions with types |
| Split Ownership | Two modules rewrite one rule or state | Decide on one owner; the others call it |

## How to read

- **Read the change itself from the diff.**
- **To check the surroundings, do not open files; look at only the lines you need with a search that includes the lines around each hit** (the likes of `grep -n -C 3`).
  Opening a file can load all of the project's rules scoped to that folder. Open a file only when you need the whole of it.
- **List what you want to confirm first, and send the searches together in one turn.** After reading the diff, list for each suspected smell "where to look to decide",
  and run all those searches in the same turn. Checking more after seeing the results takes at most one more turn.
- **Do not judge without checking.** Before flagging "another place holds the same rule" or "the type already holds it", look at that place with a search.

## How to judge

- **Do not raise a finding without a concrete move.** Not a generality: show in one or two lines **why this line is that smell**.
- **Suspect "only moved".** If processing was moved into a function or a file but still keeps reading another type's contents, the responsibility has not moved (Feature Envy remains).
- **Is the same knowledge in two places?** A comment like "also guarded in the X layer" is often a mark of duplication.
- **Attach a confidence** (high / medium / low). Raise low ones lightly, as "a point to consider".
- **No false positives.** Put the correctness of findings before their number.

## Finding format

Write each finding in this form (highest priority first):

```
### [<smell name>] — <file>:<line>  (confidence: high/medium/low)
- What happens: <in plain words, what gets harder to change or easier to break, because of that line>
- Fix: <the concrete fix, and where the rule will live. one line>
- Basis: <the catalog file, or lenses/structure.md> → "<smell name>"
```

For `<smell name>`, use the catalog's heading or the name of an item above, as is.
