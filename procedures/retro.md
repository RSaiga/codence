# retro — Record one retrospective

The only file you may write is `<root>/.codence/findings.md`. If it is missing, create it. Append only; never change existing lines.

If the call carries `track`, do only "Track countermeasures" below.

1. From what was done in this conversation, write the following three briefly. Write "unknown" for anything you do not know (never fill it in by guessing).
   - **Intent**: what was being attempted
   - **Result**: what happened (take test and lens results from the actual output)
   - **Where it stopped**: where and why work stopped. If it did not stop, "none"
   Write the next two only when they are decided (if not, leave out the whole line).
   - **Countermeasure**: what was changed or will be changed (the kit's procedures, the settings, the project's rules)
   - **How to check**: which result shows it worked (e.g. the next three `tdd-cycle` runs do not stop for the same reason)
2. Append it at the end in this form (the number `F<n>` is the largest number in the file + 1):
   ```
   ## F<n> <YYYY-MM-DD> <one-line title>
   - Intent: …
   - Result: …
   - Where it stopped: …
   - Countermeasure: … (if any)
   - How to check: … (if any)
   ```
3. Report what you appended, verbatim.

## Track countermeasures (`track`)

1. Read `findings.md` and pick the records that have `Countermeasure` and `How to check` and have no "Tracking" record yet (or whose previous verdict was "undetermined").
2. For each, look at the result `How to check` points to. The only evidence is the records **after** that record and the files `How to check` names (test or bench output).
   Never fill anything in by guessing.
   - **worked**: the condition of `How to check` is met, and no later record stopped for the same reason.
   - **recurred**: a later record stopped for the same reason (the same problem happened). Say which record.
   - **undetermined**: the evidence is not enough (the later records fall short of the count `How to check` asks for, or a file is missing). Say what is missing.
3. Append one entry per verdict at the end (never rewrite the original record):
   ```
   ## <YYYY-MM-DD> Tracking F<n>
   - Verdict: worked / recurred / undetermined
   - Basis: <which record or file, and what in it>
   ```
4. Report what you appended, verbatim. If no record has a countermeasure, say so and append nothing.
