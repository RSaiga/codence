# Codex — when rule files are loaded

Measured with `bench/probes/rules-loading.sh` on codex-cli 0.174.0 (2026-12-07). Run the probe again after an update and change this file when the result moves.

- From the documentation (not measured): at the start, Codex loads `AGENTS.md` (or `AGENTS.override.md`) from the repository root down to the folder the session starts in, with a combined size limit. `~/.codex/AGENTS.md` comes first.
- Measured: reading a file later does **not** load the `AGENTS.md` of that file's folder: a session started at the root that read `app/a.txt` used one token more than one that read `other/o.txt`, while a session started inside `app/` loaded `app/AGENTS.md` (about 14k tokens more).

## What this means for narrowing a rule's scope

Moving rules into a folder's `AGENTS.md` makes them reach only sessions started inside that folder. Sessions started at the root, the usual case, lose them. Do not narrow rules for Codex.
