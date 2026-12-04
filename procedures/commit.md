# commit — Commit one meaning at a time, from green

Change neither the implementation nor the tests.

1. **Decide whether you may commit** (`config.yaml`'s `commit`).
   - `never`: do not commit; show the proposed commit (the files to stage and the message) and stop.
   - `on-request`: an explicit call to `tdd-commit` or `tdd-cycle` counts as the request.
   - `on-green`: commit at every point where things turned green.
2. **Confirm green.** Run `slow` suites in full too (`tdd.md` "How much to run"). If red, do not commit; report what is failing and stop.
3. **Read the whole diff.** If it includes files you did not touch in this work, do not stage them. If you cannot separate them, stop.
4. **Stage the files you touched by name.** Never stage everything at once. Never include the list (`.codence/`).
5. **Never put a behaviour change and a refactoring in the same commit.** If there are both, split them: behaviour first, then refactoring. If two kinds come to mind, make two commits.
6. **Message:** `config.yaml`'s `commit_style` (default `conventional`) decides the form; `commit_language` decides the language of the subject.
   - `conventional`: one line of Conventional Commits (https://www.conventionalcommits.org/) (`<type>(<scope>): <subject>`). Use no body and no breaking-change mark.
   - `history`: read `git log -20 --format=%s` and write one line matching the form of the existing subjects (prefixes and tags, upper and lower case, verb form, length).
     Keep the type distinction below as it is; if the history has a way of writing the kind, express it that way. If not, make it clear from the subject's words (so a refactoring reads as one).
   - type: `feat` new behaviour / `fix` a bug fix / `refactor` a structural change that keeps behaviour / `test` tests only / `docs` documents only / `chore` dependencies, settings and the like.
     A commit that rewrote a test's expected value or added a test (including `[change]`) is never `refactor`. `refactor` is only for a commit that did not touch an expected value.
   - Read what was achieved from the items that became `[x]` since the previous commit. Write what changes for the product; do not write the development history ("made the test green" and the like).
7. **Never bypass the hooks.** If they fail, report the cause and stop. If `tdd.hooks` re-stages files it formatted, check after the commit that no unintended diff is left.
8. **Never push.**
9. **Stop.** Report the commit hash and subject.

**Never:** commit while red, stage everything at once, bypass the hooks, push, mix behaviour and refactoring, or change the implementation or tests to get the commit through.
