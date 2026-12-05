# second-opinion — A second opinion from another AI

Used only by `review` and `tdd-plan`. It runs only when the invocation contains `--second`. No other entry uses it.

## 1. Pick the second

- Go down `config.yaml`'s `second_opinion_commands` (a list of argument arrays) from the top, skip those that are **the same program as the tool running you** (the array's first element),
  and make the first one left the second.
- If there is no list, say "no second is configured"; if every entry is the same as you, say "there is no candidate for another AI". Go on with the first alone (do not stop).
- Write in the report what you used as the second (the array's first element).

## 2. Run it

- Make what you pass (3 and 4 below) into the prompt and pass it on **standard input**. To pass it, first use a heredoc with a quoted delimiter (`<<'AD_SECOND_EOF'`, which is not expanded).
  Use a temporary file only when you can write outside the repository (many environments cannot).
  If the tool can receive the output of a background run, receive the output that way; do not write it to a file.
  Substitute only `{root}` (the project root). Put the arguments in the array's order and quote only the elements that contain spaces or symbols (quoting all of them
  no longer matches permission rules of the form "starts with the program name"). Do not reassemble them into a shell string. Do not put the prompt in the arguments.
  If the heredoc's body contains something the shell's checks stop (such as a JSON example) and it is stopped, rewrite that part as prose and pass it again.
- The second only reads. Do not ask it to write.
- If the environment's restrictions (a sandbox or the like) keep it from starting, ask for permission the tool's usual way. Do not add settings that loosen the restrictions.
  If permission is not given, treat it as stopped.
- If it does not finish in 10 minutes, exits non-zero, or does not answer in the prescribed form, treat the second as stopped. Use the first's result as it is.

## 3. In review

**Do not pass the first's conclusions.** Pass only the same things as `subagent` in `review-more.md` "Fresh-context runners" (the lens files, the catalog files, the example files,
the project root, `diff_base`, the list of target files) and how to take the target (the range, or `<head>` for a pull request).
Have it read all lenses in one run, split its answer into one `### Lens: <name>` section per lens, and write in each section the findings in the lens file's form and the last line.

**Run them at the same time.** Start the second in the background first; meanwhile the first reads the lenses; when done, wait for the second. If it cannot be started in the background, run it after the first.
While the lenses are reading, no one writes. Take the working tree's fingerprint after the second finishes.

**Match them up.** Pair findings by lens, item number and location (nearby lines in the same file, or the same function).

| Result of the pairing | How to write it |
|---|---|
| Both found it | Merge them into one finding and add `[both]` after the heading. If the confidence differs, list both confidences and each reason, and use `[both, confidence differs]` |
| Only the first | `[first only]` |
| Only the second | Read the code at the finding's location; if you can confirm it, `[second only, confirmed]`. If you cannot, `[second only, unconfirmed: <reason and the place in the code>]` |

- **Never drop a finding.** The first is the one doing the matching, so do not lean toward your own side. When you mark a second-only finding as "cannot be confirmed", write the location of the code you based that on.
- Do not break the finding's heading form (the lens file's "Finding format"). Add the marks after the heading.
- One line before the summary: `Compared: both <n> / first only <n> / second only <n> (confirmed <n>) / confidence differs <n>`.

**The last line.** A pair counts as one finding. Count findings tagged `[second only, unconfirmed: …]` as `UNVERIFIED` and every other finding as `FINDINGS`.
The precedence is the same as `review.md` "Summarize". If the second stopped, write `Second opinion: stopped (<reason>)` before the last line, and decide the last line from the first alone.

## 4. In tdd-plan

**Run it once the draft exists** (not at the same time). Pass the request, the material gathered (file paths) and the draft you plan to show.
Have the second look not for impressions of good or bad but for **gaps and errors**, against these points:

- Are there scenarios or items that cannot be observed from outside or have no value?
- Are scenarios or items missing (on failure, at boundaries, for permissions, when empty)?
- Is a behaviour that already holds made into an item?
- Is it in order of value? Is there little waste wherever it stops?
- Is it big enough that it should be split into stories?

Have it write its answer as lines of `- [P<number>] <finding> — <basis (the place in the request, the material or the draft)>`, with the last line `## PLAN REVIEW <count>`.

The first marks each finding with the word `adopted` (and how the draft was changed) or `rejected` (and why); the two words stay in English, as fixed forms do. Show the revised draft together with a table of findings and answers, one row per finding with its `adopted` or `rejected` (never a count, "the main ones" or a summary in its place),
and go on to `plan.md` 6 as usual (wait only when the request asks for it). If the second stopped, say so and show only the first's draft.
