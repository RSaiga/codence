# Claude Code — when rule files are loaded

Measured with `bench/probes/rules-loading.sh` on Claude Code 2.1.337 (2026-12-07). Run the probe again after an update and change this file when the result moves.

## Always loaded at the start

Measured: `CLAUDE.md` above the start folder, and a rule file with no `paths:`. The rest is from the documentation and was not measured.

- `CLAUDE.md` in the folder the session starts in and in every folder above it (inside the home folder too: a repository under `~` also gets `~/.claude/CLAUDE.md`), and `CLAUDE.local.md`.
- Files those pull in with `@path`.
- `.claude/rules/**/*.md` that have no `paths:` front matter.
- The user's own `~/.claude/CLAUDE.md` and `~/.claude/rules/`.

## Loaded when the agent touches a file in scope

A rule file with `paths:` loads the first time the session touches a file its globs match:

| Operation on a file in scope | Loaded |
|---|---|
| Read the file | yes |
| Create a file with the write tool, even in a folder that does not exist yet | yes |
| Read the file with a shell command (`cat`) | yes |
| Write the file with a shell command (`echo … >`) | **no** |
| Search inside the folder (Grep) | **no** |
| List the folder (Glob) | **no** |

The `InstructionsLoaded` hook reports each load with `load_reason` (`session_start`, `path_glob_match`) and `trigger_file_path`, so a run can be checked file by file.

## What this means for narrowing a rule's scope

- A narrowed rule still reaches a task that reads, creates, or `cat`s a file in the new scope before deciding.
- It does not reach a task that only searches, lists, or writes through the shell. A rule a task needs before touching any file (planning, review, commit messages) must stay always loaded.
- Under the system temp folder (`/tmp`, `/private/tmp`) no project rule loaded at all, with or without `paths:`. Measure in a folder under home.
