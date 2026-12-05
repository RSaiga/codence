# review-more — Review: the less common branches

Read this only when `review.md` points here.

## Targets

The invocation picks one of four targets and ways of reading.

| Given | Target | What is looked at |
|---|---|---|
| Nothing | The working change (committed, unstaged and staged combined) | Changed lines |
| A branch name or commit range (`main..HEAD`, `HEAD~3..`, a PR's branch) | The diff of that range (a review after implementing) | Changed lines |
| A pull request URL | That pull request's diff (read without bringing it into the working tree) | Changed lines |
| A file or directory | **All of that code** (a code review, not limited to a change) | Every line of the files |

- For a branch name or commit range, use `git diff --name-only <range>` and `git diff <range>` for that range in place of `<diff_base>` and the working diff in the command below.
- For a pull request URL, take the number from the URL and turn it into a ref name (`/pull/<number>` becomes `pull/<number>/head`,
  `/merge_requests/<number>` becomes `merge-requests/<number>/head`). If it is in neither form, tell the user to give a branch name or range instead, and stop.
  From `git remote -v`, pick the remote that matches the URL's host and repository (if there is none, stop). Fetch with this one command:
  ```
  git fetch -q <remote> <diff_base> && git fetch -q <remote> <ref> && git rev-parse FETCH_HEAD
  ```
  Take the commit it prints as `<head>`, and read the range `<remote>/<diff_base>...<head>` the same way as a range above. Do not change the working tree (do not check out).
  Read the surrounding context with `git show '<head>:<path>'` too, not from the working tree (the working tree may be on another branch).
  Treat `diff_base` as the base to compare against. If the pull request targets a different branch, say so in the summary, and add that the user can give a range instead.
- For a file or directory, read the files themselves, not a diff. If more than 30 files match `profile.md`'s `code`,
  show a way to split them (by folder, by feature) and stop (reading them all at once makes every lens shallow). Do not run `acceptance` on it (that lens applies only when the list has scenarios).
- When the target is a change, focus on the changed lines. When the target is a file or directory, every line is in scope.

## Route

Do this only when `config.yaml`'s `router` is `inert` (with the default `none`, run every lens). Decide from the diff in 1 alone, before reading the lens files.
- **You may skip security, concurrency, isolation, alerting, logging and datamodel only when every changed line falls under one of the following.** If even one line does not, run them all. When in doubt, run.
  - A change of comments or blank lines only.
  - Only adding new test cases to test files (the places in `tdd.tests`), touching no shared setup, environment variables, time, module variables or files.
    Even in this case, do not skip `isolation` (keeping tests' data independent of each other is what this lens looks at).
  - Only renaming, inside one function (every other token unchanged).
- Always run `structure`. `acceptance` is decided by the list (regardless of `router`). Never skip a lens that has items the project added (`catalog`).
- Write in the report the lenses skipped and the condition met ("skipped: security, concurrency — comment-only change"). A skipped lens is not `CLEAN`.

## Fresh-context runners

- **`subagent`**: run the lenses in a fresh context. If the tools have a `lens-runner` agent, use it; otherwise use a fresh-context agent.
  Pass only the absolute path of the lens file, the catalog, the example files, the project root, `diff_base`, and the list of target files (including untracked ones).
  When passing `datamodel`, also include in the list of target files the schema files that do not match `code` (the ones kept in `review.md` step 1).
  The agent reads the diff itself with `git diff <diff_base>` (read-only commands only).
  - `runner_mode: parallel` (default): start one agent per lens, at the same time.
  - `runner_mode: combined`: give all the lenses to one agent. Have it split its answer into a `### Lens: <name>` section per lens, with a last line for each section.
  - `runner_model`: the agent's model. If absent, the same as the parent.
  - A lens whose agent cannot start, whose answer has no last line, or whose answer has the wrong form is treated as `## LENS STOPPED` (never `CLEAN`).
  - Copy the agent's findings into your answer in their heading form (do not summarize them and break the form).
- **`command`**: run the lenses with an outside command (another tool's CLI or the like). `runner_command` is an argument array, and only `{root}` is substituted.
  Make a prompt of what is passed (the same as for `subagent`), write it to a temporary file outside the repository, and pass it on **standard input**. Never put the prompt in an argument.
  Quote each argument as its own element; never reassemble them into a shell string. Treat `runner_mode` the same as for `subagent`.
  A lens that does not finish within 10 minutes, exits non-zero, or has no last line is `## LENS STOPPED`. With `combined`, check that there is exactly one section per lens requested.

## acceptance

Only `acceptance` is handled separately. If the current branch has no list (`tdd.md` "The test list"), skip this lens and say so.
If there is one, for each `[~]` or `[x]` scenario (except `[remove]`), start a fresh context as in steps 1 and 2 of `accept.md` "The acceptance lens" with the scope `scenario`, and list the answers as they are.
