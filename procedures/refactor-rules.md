# refactor-rules — Review the project's rules without losing their effect

Rules pile up: each one is added for a reason and few are taken out, and every run pays for the text the agent reads.
This entry reads the project's rules, proposes changes that make them lighter or right again, sorts each by what it takes to show the change keeps the rule's effect,
and writes only what the user agrees to and what has been shown safe. It never changes what a rule asks for: that is the owners' call.
Reading and proposing write nothing in the project (no file, no commit).

## 1. Read

In one turn, read:
- The loading notes for the agent you run as: `adapters/<agent>/rules-loading.md` (which files load at the start, which load when a file in their scope is touched, and which operations count as touching).
- Every rule file the notes say loads automatically in this project, with its scope (the folders it applies to; none means it always loads), and the files in `tdd.rules`.
- The conventions on how rule files are kept (a translation to update in the same change, an index of rule files), and `tdd.suites`.

Treat a translation or copy the agent does not load as a copy: never a place a rule moves to, never merged with, but kept in step when the conventions say so.

## 2. Make the inventory

For each folder that has its own scoped rules, the bytes that load when a file there is touched; separately, what always loads and what `tdd.rules` adds.
Estimate tokens as bytes / 4 for English and bytes / 3 for lines with Japanese or Chinese.

## 3. Find proposals

Look for these, and give each its evidence (the lines, the search, the commits):
- **Stale reference:** a path, file, command, setting or name the rule points at that no longer exists. Search the whole repository for it, and for where it went.
- **Duplicate:** the same block in two files.
- **Conflict:** two rules that ask for opposite things in the same situation.
- **Delete:** a rule the agent would follow without being told (general good practice, what the code around it already shows), or a paragraph that is not a rule (history, migration notes, background).
- **Shorten:** a long explanation, or several examples that show the same thing.
- **Narrow:** a file, or a section split into a new file, loaded only for the folders its rules are about (only when the loading notes say files load on touch).

Never propose a change to what a rule asks for, and never treat a prohibition of something absent as stale ("never add a service layer" holds while there is none).
Never narrow a file that always loads, or a rule about how work is done (planning, review, commits, pull requests): it is needed in work that touches no file.

## 4. Sort each proposal

Work in a temporary directory outside the project: copy the rule files there as `after/`, keeping their paths but dropping the leading dot of every folder name
(agents refuse writes under such folders even in a copy), and apply the proposals to it. The project itself is `before`; give the copy's globs with `--after-files`.

- **Can go in now:**
  - A stale reference whose new place the search found, fixed to point there with nothing else changed.
  - A duplicate whose two copies are the same block under the same heading, kept in the copy that loads at least as widely.
    `python3 <plugin root>/scripts/refactor-rules/blocks-check.py --before . --after <tmp>/after --files '<the loaded rule files, as globs>' --after-files '<the same globs without the dots>' --skip '<the copies>'` must exit 0 (exit 1: a block is lost; exit 3: a block now loads more narrowly, which is a narrowing).
- **Can go in once measured:** delete, shorten, narrow. Their effect cannot be read off the text. For narrow, first run
  `python3 <plugin root>/scripts/refactor-rules/scope-check.py --repo . --old '<old globs>' --new '<new globs>' --ident '<names the rule mentions, joined with |>' --place '<the code places it is about>'`:
  any file outside (exit 1) rules the scope out (offer the narrowest of `covering` only if it leaves out at least 15% of recent commits, and check it again); nothing matched (exit 2) means no evidence, so do not propose it.
  List them with what a measurement needs (a past commit where the rule changed a decision, a way to tell the rule was followed); they are measured in 7 when the user asks.
- **Owners decide:** a conflict (which side wins), a stale reference with no new place (fix or remove), anything whose evidence is unclear.

Run `blocks-check.py` once more with every "can go in now" proposal applied together. A fixed reference changes its block, so that block shows as missing: pass the old block with `--approved` after checking that only the reference changed.

## 5. Report and stop

Write in the profile's `language`; the labels below stay in English, file names as they are.
```
Loaded: <folder> <tokens> (<file> <tokens>, ...) | always <tokens> | tdd.rules <tokens>
Can go in now:
1. <kind>: <file:line> — <the change in one line>  (<evidence>; blocks-check: K kept, 0 missing, 0 narrowed)
Can go in once measured:
2. <kind>: <file:line> — <the change>  → saves about <tokens> when <folders> are touched
   Evidence: <why it looks unneeded or too long> | Measure with: <the past commit, how to tell the rule was followed> | <scope-check result, for narrow>
Owners decide:
3. <file:line> — <the conflict or the missing target, both sides quoted>
Not proposed:
- <file> <change> — <why: files outside, always loaded, a rule about how work is done, no evidence>
```
End by asking which of "Can go in now" to apply and which of "Can go in once measured" to measure, and stop. If the request already names them, do not ask; go on to 6 in the same run.

## 6. Apply what the user chose

Only after the user names them, and only from "Can go in now": write them as they are in `after/`, with the translation, index and links the conventions keep in step.
Copy the rule files to `<tmp>/before/` first (dots dropped the same way); after writing, run `blocks-check.py --before <tmp>/before --after .` with the copy's globs as `--files` and the project's as `--after-files`, and report its result and the files written. Do not commit.

## 7. Measure what the user names

Only for proposals the user names from "Can go in once measured". A measurement can show that a change lowered the rule's effect on these tasks; when it shows no drop, say "no drop in N runs on these tasks", never that the change is safe.

1. **Before anything runs:** `tdd.suites` must run the tests in a fresh checkout, and `adapters/<agent>/headless.md` must give the command that runs the agent without a person.
   If either is missing, say the proposal cannot be measured and stop. Estimate the cost (tasks × 2 versions × 3 runs × the cost of one run of this kind of task), ask for a spending cap, and stop if the estimate is over it.
2. **Find tasks:** up to two past commits per proposal where the rule changed a decision: the commit changes what the rule is about (`scope-check.py --ident` finds it), adds tests in the places `tdd.tests` names, and its code follows the rule in a way the surrounding code does not already show.
   Prefer a commit whose surrounding code does not already show the rule. If the only commits are ones where it does (the usual case for a rule proposed for deletion because the code shows it), use one and say in the verdict "measured where the code already shows the rule".
   Write the prompt from the commit's message and pull request as requirements only: no file or function names from the change, and nothing of the rule's text.
3. **Write the rule check:** a shell command run in the replayed repository that reads only the run's changes (`git diff HEAD` and untracked files) and exits 0 when the rule was followed: the shape the rule asks for is there, the shape it forbids is not.
4. **Check the grading before using it,** each in a fresh tree of the commit's parent: the parent fails the commit's tests; the commit's own change passes them and the rule check; the commit's change edited to break the rule fails the rule check. If any differs, drop the task and say why.
5. **Two versions of the rules:** `current`, the rule files as they are now; `proposed`, the files from `after/` with only the measured proposals applied. Write both without the leading dots, as in 4; the replay puts them back. Both are written over the parent tree, so neither compares against the rules of that time.
6. **Run:** `python3 <plugin root>/scripts/refactor-rules/replay.py --repo . --commit <sha> --prompt-file <prompt> --agent-cmd '<headless command>' --variant current=<dir> --variant proposed=<dir> --hidden <each test file the commit added> --test-cmd '<the suite command for them>' --check-cmd '<the rule check>' --runs 3`.
   Run it in the foreground with a long enough timeout and wait for it: a run left in the background ends this entry before the verdict.
   Each run starts from the parent's tree alone in a new repository, so the commit and its tests are out of reach until grading. A run where the agent did not exit 0 is invalid: fix the cause and rerun both versions.
7. **Verdict, fixed before reading the numbers:**
   - `current` follows the rule in fewer than 2 of 3 runs: the task cannot show this rule; drop it.
   - `proposed` passes the tests and the rule check in every valid run, as often as `current`: **no drop seen**.
   - `proposed` fails either in any run: run both versions 3 more times. If `proposed` is still lower: **keep the rule**. If the cap stops the reruns: **inconclusive**.
8. **Report** per proposal: the tasks (commit, prompt), the grading check from 4, a line per version with tests and rule check passed out of valid runs and the cost, and the verdict. Ask which "no drop seen" proposals to apply.
   Apply only the exact set that was measured together, the same way as 6, and check first that the rule files have not changed since the measurement; if they have, measure again.
