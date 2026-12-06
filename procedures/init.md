# init — Set up a project

Write only inside `<root>/.codence/`. Never change Git config, `.gitignore`, or any other file.

1. **Find the root** (`discipline.md` "Activation", step 1).
2. **Check whether it already exists.** If `profile.md` or `config.yaml` exists, show its contents and ask the user whether to overwrite it. If there is no answer, stop.
3. **Make a draft.** Start from the templates in the kit root's `templates/`, read the project, and fill in the values.
   - `language`: the language of the conversation so far.
   - `diff_base`: the default branch (`git symbolic-ref refs/remotes/origin/HEAD` or the like).
   - `code`: the implementation file extensions that actually exist in the repository.
   - `examples`: every language in the repository that has a language pack in the kit's `examples/`, as a list (e.g. `[rust, typescript]`; the packs are `typescript`, `rust`, `go`, `python`, `java`, `php`, `ruby`, `csharp`; Kotlin uses `java`). If there are none, `none`.
   - `lenses.structure.catalog`: the project's refactoring conventions or catalog. Never invent one.
     If none is found, leave it empty and say that the structure lens then works with only the generic items in the lens file.
   - `lenses.structure.catalog_auto_loaded`: `true` if those conventions are set up to load automatically for a folder. If you cannot tell, `false`.
   - `tdd.suites`: the test commands the project actually uses (README, task runner, package scripts and the like). Write only the forms for the whole suite and for a single test that you can write without trying them.
     If you do not know `speed`, leave it out and say so (`tdd-cycle` decides it on the first full run; a standalone step treats it as `slow`).
   - `tdd.tests`: where existing tests live, and test files that can serve as models to follow. For each kind, decide `surface` by what the model test calls
     (`true` if it goes through an API, a screen, or an entry point for an outside integration; `false` if it calls code with no surface directly, such as a library with no entry point). If surface tests and direct tests are mixed in the same place, split them into separate kinds.
   - `tdd.checks`, `tdd.known_failures`, `tdd.hooks`, `tdd.rules`: only what you can read from the project. If there is nothing, `none`. Never guess known failures.
   - `tdd.acceptance`, `tdd.stack`: if there are acceptance tests (tests that drive the stack from outside to check it), fill in every key in the table in `tdd.md` "Project facts".
     If there are none, `acceptance: none`. In particular, confirm the following by reading the scripts and settings that run them:
     - In `format`, write the in-progress marker for a scenario (a tag or the like) and the mechanism that excludes it from the default run.
     - Write `run_one` using a unit the tool can actually narrow to (name, tag, file, line). If it cannot narrow by name, say so and write the alternative way to narrow.
     - In `selected`, write how to read the number selected, and what the output looks like when zero are selected (whether the exit code stays 0).
   - `commit_language` (`config.yaml`): the language of the existing commit subjects.
   - `commit_style` (`config.yaml`): `conventional` if most existing subjects have the form `<type>(<scope>): `, otherwise `history`. Show 2–3 subjects as evidence.
   - `lenses` (`config.yaml`): list **every** available lens in the draft, read the project, and for each lens write a proposal to turn it on or off, with the evidence (the files you found).
     | Lens | When to propose turning it on |
     |---|---|
     | `structure` | Always |
     | `security` | There is an entry point called from outside (HTTP routes, CLI input, webhooks, message receivers) |
     | `concurrency` | There is asynchronous processing, DB writes, jobs or scheduled runs, or an in-process cache |
     | `isolation` | There are tenants (data per organisation or per user), or tests share a DB, files, or environment variables |
     | `alerting` | Users use it in production, and there is the initialisation of an error tracking service (Sentry or the like) or an entry point called from outside |
     | `logging` | A service running in production with a logging entry point (logger initialisation, a wrapper that writes a line per request) |
     | `datamodel` | This repository changes a relational database schema (migrations, DDL, ORM model declarations) |
     | `acceptance` | `tdd.acceptance` is not `none` (it starts one fresh context each time an outer scenario closes) |
     If you propose turning `alerting` on, write in `profile.md`'s `lenses.alerting.report`, from the files you found, the reporting entry point (the function that sends, the wrappers and exception handling that send automatically) and whether a notification reaches a person from there (including whether logs raise notifications). If the notification settings live outside the code and you cannot confirm them, say so and ask the user.
     If you propose turning `logging` on, write in `profile.md`'s `lenses.logging.logger`, from the files you found, the logging entry point (the function, the format, the fields added automatically, the line written per request, how long logs are kept).
     `lenses.logging.catalog` is the project's list of logs (what is kept and what is not, with reasons), if there is such a file. If not, leave it empty and say that the list grows each time a review question is answered. Never invent one.
     If you propose turning `datamodel` on, write in `lenses.datamodel.catalog` the file of the project's database conventions (rules for writing schemas and migrations), if there is one. If not, leave it empty. Never invent one.
     Write one line in the draft saying that each lens added increases the cost of `review`. List the lenses that meet none of the conditions too, as "off" proposals with reasons (never drop them silently).
   - `lints` (`config.yaml`): list **every** lint in the kit's `lints/` in the draft, with a proposal to turn each on or off and the evidence. Each looks only at newly added lines, so it leaves what is there today alone.

     | Lint | What it stops | When to propose turning it on |
     |---|---|---|
     | `comments` | Adding a comment | The project's conventions ask to hold back on comments |
     | `fixed-wait` | A fixed wait in test code (a sleep, a timer promise, an E2E wait for a number of milliseconds) | The conventions forbid fixed or hardcoded waits in tests |
     | `conditional-assert` | An assertion inside an `if` in test code (when the condition is false, nothing is checked and the test passes) | The conventions forbid conditionals or conditional assertions in tests |
     | `test-env` | A test changing an environment variable for the whole process (`set_var`, `process.env.X =`, `os.Setenv`, `os.environ[...] =`, `putenv`) | The conventions ask tests to restore what they change, or tests run in parallel and share environment variables |

     For each, also when the user wants it. If you find neither, propose "off".
     - If the project's lint tool can express the same rule, propose adding it there instead (do not install the kit's lint).
     - Languages: the extensions in `code` that have a rule in `lints/<lint>/` (all of them have `typescript`, `tsx`, `javascript`, `rust`, `go`, `python`, `php`). Say that it has no effect on languages without a rule.
     - Test code (`fixed-wait`, `conditional-assert`, `test-env`): the rules' `files` cover the usual places (`*.test.*`, `*.spec.*`, `*.steps.*`, `*.stories.*`, `test/`, `tests/`, `__tests__/`, `e2e/`, `*_test.go`, `test_*.py`, `*Test.php`, and Rust's `#[test]` functions and `#[cfg(test)]` modules).
       If `tdd.tests` or `tdd.acceptance` puts tests elsewhere, write in the proposal the globs to add to `files` in the copies.
     - A line that has to keep what a lint stops (a test of a timeout, a fake clock the rule cannot see, the one helper that changes an environment variable under a lock and restores it) carries a comment `ast-grep-ignore: <rule id>` on the line before; `comments` keeps that comment.
     - Tool to run it: `ast-grep` if it is installed; if not and node is available, `npx -y -p @ast-grep/cli@0.51.3 ast-grep` (runs without installing). If neither, write how to install it and propose "off".
     - Comments kept (`comments`): by default the rules keep documentation comments (`/**`, `///`, and in Go the comment right before a declaration), directives to tools (lint suppressions, coverage exclusions, type or build directives and the like), licences, and Given / When / Then. Generated files are not checked. If the project's conventions ask for something different, write it in the proposal.
   Never invent a catalog, a command, or a known failure.
4. **Show the draft, and write only after the user agrees.**
   In the draft and in the report, write lens names, keys and values as they go in the files (`structure`, `security`, `on_doubt: stop`), with a short note on what each is; never a translation in their place.
   If any lint is turned on, copy the kit's `lints/new-lines.sh` into `.codence/lints/`, and for each lint turned on, the `lints/<lint>/<language>.yml` for the languages in use into `.codence/lints/<lint>/`;
   write the lints turned on in `ruleDirs` in `.codence/lints/sgconfig.yml` (e.g. `ruleDirs: [comments, fixed-wait]`), and add `AST_GREP="<tool>" bash .codence/lints/new-lines.sh <diff_base>` to `tdd.checks`.
   If `.codence/lints/project/` already exists (the project's own rules, `lint.md`), keep it and keep `project` in `ruleDirs`.
   Only propose, in the report, the lines for the commit hook (with `--staged`) and for CI (change nothing outside `.codence/`; if the setup is personal, also say that the hook and CI cannot use it).
5. **Ask whether it is personal or shared.**
   - Personal: **only explain** how to add `/.codence/` to `.git/info/exclude` (do not add it yourself).
   - Shared with the team: say that it may be committed (do not commit).
6. Report the files written and the items still empty.
