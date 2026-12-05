# final-review — Read the branch through the lenses and fix, until clean

Do this in `cycle.md` "After the loop", once the full run is green and the documents that drifted are fixed. Most lenses do not apply inside the loop,
so this is the last line of defence. Fix every finding, whatever its confidence, or dismiss it with a written reason for not fixing it.

## 1. Read

- **Every round, read the branch's whole change** (the target `review.md` takes when no target is given: committed and in-progress work together). Never read only the diff of the fixes
  (you would miss problems the fixes pushed out elsewhere and what the previous round overlooked).
- The lenses are all of `config.yaml`'s `lenses`, except `acceptance` (it has already run each time a scenario went green). Whatever `router` says, skip no lens.
- **Read in a fresh context.** Even if `runner` is `inline`, run as `subagent` in this procedure (reading in the context that wrote it, you overlook what you wrote).
  In a tool that cannot start a fresh context, read `inline` and say so in the report.
- Run as `review.md` 1 and 3 say (read only, compare the fingerprints). If any lens returns `STOPPED`, stop.

## 2. Sort the findings

Apply these to each finding, one at a time, from the top. Do not count a finding with the same place and the same content as one dismissed or proposed in a previous round.

1. **A finding that the behaviour is wrong** (findings from security, concurrency, isolation, alerting and logging, and findings from other lenses that can be written as "this input breaks it this way"):
   add each one to `## Review findings` at the end of the list (create it if it is not there):
   `- [ ] [fix] <where>: <the right behaviour in one sentence> — source: lens re-read <round> <lens> <heading>`
   Fix it through `cycle.md`'s inner loop (red → green → commit → refactor → commit).
   - If in red you cannot write a test that fails for the reason the finding gives, treat the finding as mistaken. Delete the test you wrote (do not commit it),
     mark the line `[x]`, and write ` — dismissed: does not reproduce (<the input tried and the result>)` at its end.
2. **A finding that can be fixed without changing behaviour** (a structural smell, names, where things live, duplication and so on): fix it under the discipline of `refactor.md` 4 to 6, as one `refactor` commit.
   If no test passes through that place, do not fix it; leave it in the report as `dismissed: not guarded by a test (test to add: <one line>)`.
3. **A finding whose fix would add a behaviour the list does not have** (a new check on an input, a new rejection, a new response; not a wrong behaviour of what the list asked for, which is 1):
   do not stop and do not add it. Fix as 2 the part that changes no behaviour, if there is one (give the value a type that carries today's rule as it is, move the duplicated code),
   and leave the new behaviour in the report as `proposed: <the behaviour it would add>`. The user decides whether to add it (`tdd.md` "Never add items yourself").
4. **A finding that needs a design decision** (there are two or more ways to fix it, and the choice changes the behaviour or structure a lot):
   if `on_doubt` is `stop`, stop here and ask (in the profile's `language`, like the rest of the report). If it is `log`, choose the reversible way as `unattended.md` "Decide and go on" says, fix it as 1 or 2, and write it in the decision log.
   `datamodel` findings (which change the schema's shape) go here too. Even with `log`, do not rewrite an applied migration; fix it with a new migration.
   `logging` questions (LOG-5) go here too. With `stop`, ask, add the answer (keep it, or do not keep it and why) to the list of logs, and if it is kept, fix it as 1.
   With `log`, choose to keep it (never leave it silently missing) and write it in the decision log as a question.
5. **A mistaken finding** (a misreading, existing code outside the change, something you can show is already guarded): do not fix it; leave it in the report as `dismissed: <the file and line that show it>`.
   Never dismiss one without showing the reason. When in doubt, fix it as 1 or 2.

The `[fix]` items this procedure adds are the exception to `tdd.md` "Never add items yourself". Add only one per lens finding.

## 3. Repeat

- If you fixed anything in 2, run `cycle.md` "After the loop" 2 and 3 (the full run of the area touched, and for a double loop the acceptance tests from empty data), then go back to 1. If red, stop.
- **Finish when there is nothing to fix** (no findings, or only dismissed and proposed ones).
- **If something is still left to fix after the third round, stop.** Report the remaining findings as they are.
- Also stop when you try to fix the same finding two rounds in a row and it is not fixed (the way of fixing it is wrong).

## 4. Report

The lens answers you read may be in English; the report is not. Write all of it in the profile's `language` (for `ja`, Japanese), the question you stop on included. Only the fixed labels stay in English.
Add the following lines to the last block of `cycle.md`'s report:
```
Re-read:   round 1 FINDINGS <n> (fixed <a>, dismissed <b>) / round 2 … / round <n> CLEAN (if it could not be read in a fresh context, say so)
Dismissed: <the finding's heading> — <reason> ("none" if there are none)
Proposed:  <the finding's heading> — <the behaviour it would add> ("none" if there are none)
```

**Never:** read only the diff of the fixes; finish without fixing a finding because its confidence is medium or low; dismiss one without writing the reason; leave as `proposed` a wrong behaviour of what the list asked for;
fix behaviour without writing the test first; make a lens finding go away by changing the expected value.
