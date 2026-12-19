# review — Review a change through the lenses

As `discipline.md` "The lens contract" says, only read throughout. Do not fix anything (fixing is the job of the refactor procedure).

If `config.yaml`'s `lenses` is empty (`[]`), say there are no lenses to use and stop.

## 1. Scope

If the invocation names a target (a branch name, a commit range, a pull request URL, a file or a directory), follow `review-more.md` "Targets".

- If no target is given, review the working change.
  In the turn after reading the configuration, do the following three **together** (with `router: inert`, run only the third, the command, first, and read the lens files and catalogs
  afterwards, all together, only for the lenses chosen in 2; reading them and then skipping saves nothing):
  - For each lens in `config.yaml`, read `lenses/<lens>.md`.
  - Read each lens's catalog (`profile.md`'s `lenses.<lens>.catalog`), except for lenses with `catalog_auto_loaded: true`.
    If `profile.md`'s `examples` is anything other than `none`, for each language pack listed read the kit's `examples/<language>/<lens>.md` (examples of how to fix; not requirements).
    Examples exist only for `security`, `concurrency`, `isolation` and `alerting`. Do not look for examples for other lenses (the one lookup is wasted).
    When there are several language packs, read only the ones matching the language of the target files (if the change is TypeScript only, only `typescript`).
  - Run the following one command **exactly as written** (what comes after the last `---` is the working tree's fingerprint; it includes untracked files).
    Do not change its form. Adding braces, `xargs` or redirects can make it impossible to check for permission before running, and it may be blocked.
  ```
  git diff --name-only <diff_base>...HEAD; echo ---; git diff --name-only; echo ---; git diff --name-only --cached; echo ---; git ls-files --others --exclude-standard; echo ---; git diff <diff_base>; echo ---; git diff HEAD | git hash-object --stdin; git ls-files --others --exclude-standard | git hash-object --stdin-paths
  ```
- **Report the project's checks only for the lines changed.** If `profile.md`'s `tdd.checks` is not `none` and the working tree is at the target's head
  (no target given, or the named branch is checked out), run the `tdd.checks` commands separately, exactly as written, in the same turn as the command above.
  A change written without the kit may never have had these checks run. Do not run them when called from `final-review.md` (they already ran in the green check).
  Of the results, write under "Checks" in the summary only those that point at lines the diff added or changed (known from the diff's `@@ … +<line>,<count> @@`). For those pointing at other lines, write only the count.
  The lenses do not repeat these results as findings. When the working tree differs from the target, as with a pull request URL, do not run them, and say so in the summary.
- Keep only the files that match `profile.md`'s `code`. New untracked files are in scope too (read their content as files, not as a diff).
  When `datamodel` is in use, keep schema files (migrations, `.sql`, schema definitions) even if they do not match `code`, and pass them to `datamodel` only.
- **Focus on the changed lines.** You may read the surrounding context, but never flag existing code unrelated to the change.
- If there are zero files in scope, report so and end with `## LENS CLEAN`.
- If the invocation has `--second`, follow `second-opinion.md` "In review" and have another AI read the same target too, then compare.

## This change

Open the reply with this section, right after the one result line of 4: the reader needs to know what is under review before the findings.
Leave it out when called from `final-review.md`, when the target is a file or a directory (there is no change to describe), and when zero files are in scope.

- In the same turn as the command in 1, run this too (for a named range or a pull request, that range in place of `<diff_base>..HEAD`):
  ```
  git branch --show-current; ls .codence/lists; git log --format='%h %s%n%b' <diff_base>..HEAD
  ```
  If `ls` showed the branch's list (`.codence/lists/<branch>.md`, a `/` in the branch name becomes `-`), read it in the next turn with whatever else is read there. Read nothing else for this section.
- Write three parts, ten lines at most in all, each only from what this run read. The heading and the three labels are in the profile's `language` too; they are not fixed labels.
  - **What changed** — what someone who uses it now sees differently: an entry point added or altered, what is now refused or returned.
    For a change nobody outside can see, say so, and say what was rearranged.
  - **Purpose** — one line, and where it is written: what the list says was requested; with no list, what the commit messages say.
    With neither, say that it is not written. Never work a purpose out from the code.
  - **Structure** — one line per directory that holds a changed file which is not a test (per file, when there are three or fewer): what it holds now, how many files were added or removed, and which of the others it calls
    (from the import lines in the diff). Say which import goes against a direction the project states, if a lens found one.
- **When a diagram is wanted** (`--diagram`, a request for one, or `diagram: on`; `discipline.md` "Activation"), add two parts between Purpose and Structure, **Design** and **Code tour**: the figures and lists of `figures.md`. They do not count toward the ten lines.
  Read `figures.md` in the first turn with `--diagram`, otherwise in the same turn as the command in 1. When none is wanted, draw none and do not read it.

## 2. Route

Only when `config.yaml`'s `router` is `inert`, follow `review-more.md` "Route" (with the default `none`, run every lens).

## 3. Run the lenses

Follow `config.yaml`'s `runner`. Nobody writes while the lenses read.

- **`inline`** (default): in the order of `lenses`, read `lenses/<lens>.md` and run it in the same context.
- **`subagent`, `command`**: follow `review-more.md` "Fresh-context runners".
- **When done, take the fingerprint again.** Run only the last two commands of the command in 1 (`git diff HEAD | git hash-object --stdin; git ls-files --others --exclude-standard | git hash-object --stdin-paths`), exactly as written, and compare. If it changed, discard the results, report "the working tree changed while the lenses were reading", and end with `## LENS STOPPED`.

If `lenses` includes `acceptance`, follow `review-more.md` "acceptance".

## 4. Summarize

Write the whole reply in the profile's `language` (for `ja`, Japanese): the opening, the text of every finding and this summary. Only each finding's heading line and the last line stay in English.
The very first line of the reply, above the opening's heading and above anything else, says how many problems were found (or that none were) and what the user has to decide, if anything (`discipline.md` "Write every report so that someone who knows neither programming nor this project understands it").

After the lenses' findings, write:

- One short line: each lens and its count (e.g. "structure 2, security 0"). Every sentence of this summary is short and says one thing.
- Checks (only when run in 1): one line per result pointing at a changed line, `<file>:<line> <rule> <message>`; for those pointing at other lines, "N on unchanged lines left out".
  Check results do not count toward the `## LENS` total.
- Which findings "can be fixed without changing behaviour" and which "need a design decision"
- For security, concurrency, isolation and alerting, recommend fixing `high` confidence findings as correctness problems, **starting from a failing test** (`tdd-red`). Only report `medium` and `low`.
  Fixing is not this procedure's job (it only reads).
- If there are zero findings, **say so plainly**, e.g. "no structural findings". Never squeeze findings out.

The last line is one line combining every lens that ran (for skipped lenses, write "skipped: …" on the line before it): `## LENS STOPPED` if any is `STOPPED`; `## LENS FINDINGS <total>` if there are findings;
`## LENS UNVERIFIED <total>` if there are only `UNVERIFIED`; otherwise `## LENS CLEAN`.
