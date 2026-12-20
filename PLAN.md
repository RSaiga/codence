# codence — Plan (version 7)

**English** · [日本語](PLAN.ja.md)

A kit that gives AI coding agents a development discipline. The center is the **lens checks (lenses)**.
The **ways of working (flows)**, such as TDD, call the lens checks at fixed points.
It is built on a personal TDD kit (the `tdd` skill and the `/tdd-*` commands) and a smell detection skill used by a team,
with the overlaps sorted out and the whole thing rebuilt.

- Repository: `RSaiga/codence` (public, MIT). Local: `~/workspace/RSaiga/codence`
- Entry names: the TDD entries are `tdd-` (`tdd-plan` and so on), the others have no prefix (`init`, `review`, `retro`). The plugin namespace is put in front (changed from `ad-` on 2026-11-07)
- Body text: Japanese and English side by side (the bench compares it with an English-only version, and we switch if the adoption criteria are met)
- Supported tools: Claude Code and Codex. Other tools are not supported for now, but **we do not build it in a way that makes supporting them later impossible**
- Adoption criteria: **adopt a change if the result does not change and the cost goes down** (the criteria are written in `bench/criteria.md` before measuring)

Changes from version 6 (reflects the results of phase 2a and items 1–8 of the 6th Codex review):
Phase 2b was split into planning (2b-1), the outer stages (2b-2), and the full run and portability (2b-3) (usable wherever you stop).
The procedure exceptions the outer loop needs (adding items from an outer failure, the first path through across layers, deletion in the outer clean-up) were put in scope as work to fix the procedures.
We decided how to run a single outer scenario and how to check the number selected, who owns the stack and how it is reused and cleaned up, and how to rerun on an empty DB.
We added scoring of the outer order, the promises about approval and writing in `tdd-plan`, and scoring of the plan itself. Tasks that use the stack are not run in parallel.

Changes from version 5 (reflects the results of phase 1 and items 1–8 of the 5th Codex review):
Phase 2 was split into 2a, which moves only the inner loop, and 2b, which is the outer loop and the check in another project (usable even if you stop at 2a).
To the TDD scoring we added the order read from the conversation record (red → implementation → green) and completion of the list, and we separated the TDD tasks for tuning from those for evaluation.
To the items of `profile.md` we added the operational exceptions (known failures, cleaning up the stack, hooks). How approval is done and how the list is held are written as promises that do not depend on the tool.
"Search first" became a discipline of the whole procedure, not only of the lenses. The per-stage entries stay, and the experiment on the number of entries and the link to an external backlog were moved to later phases.

Changes from version 4 (reflects the results of phase 0 and items 1–10 of the 3rd Codex review):
We decided how the entry skill at the install location finds the procedures (tool-specific wording is allowed only for resolving the path).
For Codex, we separated "auto-invocation stops" as a required condition from "whether the description is passed" as an investigation. Verifying an update now goes as far as version B, with a changed marker, being read.
To the completion check of phase 1 we added functional checks of the stop conditions, the write targets and being read-only, plus the evaluation tasks.
We made it possible to move on even if the cause of the fixed cost is unknown. The cost of the retrospective starts from phase 2.

Changes from version 3 (reflects items 1–7 of the 2nd Codex review):
The top of the repository became the plugin root for both tools. The entry skills and the procedures inside were separated (this resolves the conflict between forbidding auto-invocation and skills calling each other).
`profile.md` was redefined as "the condition for whether a skill acts after it is called". We stated that there is one version per user.
Verifying that distribution works in both tools was moved to the start of phase 1, and a completion check was written for every phase.

## Decisions

| Item | Decision |
|---|---|
| Distribution | Plugins (marketplace) for Claude Code and Codex. We do not build our own installer |
| Install scope and version | One version per user. Pinning a version per project is considered when it becomes necessary |
| Conditions for running | The called skill checks whether `.codence/profile.md` exists at the project root (the "Conditions for running" section) |
| Project-specific diff review | Stays in each project. In the future, it can be registered in the profile as a "project's own lens" |
| Plan review by Codex | Not put in the kit. We only make a slot so that any review can be run on Codex with `runner: codex` |
| Planning | Built on `tdd-plan`, and covers story splitting, story refinement, slice planning and re-planning (second half) |
| Retrospective | A minimal version is included from the start (intent and result, where it stopped). The cost of a cycle from phase 2a, tracking of findings in the second half |
| Commit | `commit: never | on-request | on-green`. The priority is in the "Priority of the disciplines" section |
| land / push | Not included |
| Backlog | The kit does not hold one. A slot (`backlog: file | mcp | none`) |
| Jev | A candidate for `router`. It sends the diff to an external API, so the default is off. Whether to use it on company code waits for that organization's decision |
| Look for an existing mechanism first | Done **before** the implementation decisions of plan and green. The structure lens verifies that decision and where the responsibility is placed |

## Layout

The top of the repository is the plugin root for both Claude Code and Codex (because Claude cannot refer to files outside the root).

```
codence/
├── .claude-plugin/            # plugin.json, marketplace.json
├── .codex-plugin/             # plugin.json ("skills": "./skills/"). The format of the Codex marketplace is checked in phase 1
├── skills/                    # entry skills (called by the user). All are short; they read and run the procedures in procedures/
│   ├── init/  review/  tdd-plan/  tdd-cycle/  retro/
│   ├── tdd-accept/  tdd-red/  tdd-green/  tdd-refactor/  tdd-commit/   # for running a single stage (kept, since they are not a fixed cost once auto-invocation is stopped)
│   └── <skill>/agents/openai.yaml   # Codex launch settings (nothing but Codex reads them)
├── procedures/                # the procedures inside (reference documents, not skills). The entry skills and tdd-cycle read the same ones
│   ├── discipline.md          # the shared discipline (double loop, priority of the disciplines, what happens after a lens check, orchestration rules)
│   ├── plan.md accept.md red.md green.md refactor.md commit.md retro.md init.md
├── agents/                    # Claude subagent definitions (thin ones that only read lenses/)
├── lenses/                    # the text of the lens checks (acceptance / structure / security / concurrency)
├── examples/<lang>/<lens>.md  # language packs. ❌ and ✅ are paired in a fictional domain
├── templates/                 # templates for profile.md and config.yaml
└── bench/                     # run.sh / grade.sh / criteria.md (tasks and results specific to a target project go in bench/local/, gitignored)
```

This is all that is placed on the project side:

```
<project>/.codence/
├── profile.md      # this project's X (test placement, speed, examples to follow, extra items per lens)
├── config.yaml     # runner / router / commit / backlog / delegate_implementation
└── findings.md     # the retro record
```

At the end, `init` asks whether to keep this personal (it proposes adding it to `.git/info/exclude`) or to share it with the team (commit it).
The user decides which, and `init` does not change the Git settings itself.

## Entries and procedures

The setting that stops auto-invocation stops the model from calling the skill at all. So a skill does not call a skill.
The **entry skills** are called by the user, and they read the **procedures** (`procedures/*.md`) as files and run them. `tdd-cycle` also reads the procedure of each stage and runs them in order.

| Entry skill | Auto-invocation | Procedures read | Writes | Commit |
|---|---|---|---|---|
| go | Not allowed | discipline, route and the procedures of the chosen entry | Follows the chosen entry | Follows the chosen entry |
| init | Not allowed | init | `.codence/` only | Not allowed |
| review | Not allowed | discipline, lenses/* | Not allowed (read-only) | Not allowed |
| retro | Not allowed | retro | findings.md only | Not allowed |
| tdd-plan | Not allowed | discipline, plan | The plan file only | Not allowed |
| tdd-cycle | Not allowed | discipline, accept / red / green / refactor / commit | Allowed | Follows the `commit` setting |
| tdd-accept to tdd-commit | Not allowed | discipline and the one that applies | Allowed | Only tdd-commit follows the `commit` setting |

- Claude: `disable-model-invocation: true` on the entry skills. It is officially documented that the description is not passed to the model (also checked with the bench in phase 1).
- Codex: `policy.allow_implicit_invocation: false` in `skills/<skill>/agents/openai.yaml`. What can be confirmed officially is only that implicit invocation stops and an explicit `$skill` goes through. Whether the description is not passed is unconfirmed (measured in phase 1).
- The descriptions of entries with auto-invocation stopped were not a fixed cost in either tool (measured in phase 1). The per-stage entries (tdd-accept to tdd-commit) stay.

### Locating procedures
An installed plugin is placed in the tool's cache, and it is called from a different project. If an entry skill writes `procedures/`
as a relative path, it may search inside the calling project.

- **An entry skill reads the procedures by an absolute path based on the plugin root.** For Claude this is `${CLAUDE_PLUGIN_ROOT}`. For Codex, the way to base it on the location of the loaded `SKILL.md` is decided in the phase 1 verification.
- This is an exception to promise 1 of "Promises for portability", and it is allowed **only on the path line of an entry skill**. The text of the procedures, lenses and examples point to each other by paths relative to the root (`lenses/structure.md` and so on). The entry states the root path first.

## Conditions for running

Whether `profile.md` exists is not a switch by which the tool turns the kit on or off. It is **the condition the called skill checks first** (the plugin is loaded in every project, and the fixed cost does not change with whether `profile.md` exists).

- The project root is `git rev-parse --show-toplevel`. In a worktree, use the root of that worktree (each worktree needs a `profile.md`). Outside Git, the current directory.
- Even when called in a subdirectory, use the `profile.md` at the root. Multiple projects inside a monorepo are not supported for now.
- No `profile.md` → point to `init` and stop (except `init` itself).
- `profile.md` or `config.yaml` cannot be read, or a required item is missing → show what is missing and stop. Do not fill it in by guessing.

## Distribution

| Use | Claude Code | Codex |
|---|---|---|
| I use it in all my projects | Add the marketplace and install per user | `codex plugin marketplace add RSaiga/codence` → `codex plugin add codence@<marketplace name>` |
| Developing the kit | `claude --plugin-dir <local checkout>`. With a local-path marketplace too, the root points to the original folder (the cache copy is not used. Gitignored files are copied as well) | Add the local path to the marketplace |
| Update | `claude plugin marketplace update <name>` → `claude plugin update <plugin>@<name>` → restart (updating the marketplace alone does not change the plugin itself. The folder of the old version stays in the cache) | `codex plugin marketplace upgrade <name>` alone also replaces the plugin itself (confirmed) |
| Aligning a team | Per-project install (one line in a settings file). In that case, one settings file changes besides `.codence/` | Enabling it in `.codex/config.toml`. Same as left |

- The bench record always keeps the kit's commit.

## Promises for portability

1. **Do not write tool-specific words in the body text (`procedures/`, `lenses/`, `examples/`, `templates/`, the body of the entry skills).** Do not write paths (`.claude/` and so on) or tool names. The only exception is the line in an entry skill that gets the plugin root ("Locating procedures").
2. **Put tool-specific settings where only that tool reads them.** `.claude-plugin/`, `.codex-plugin/`, `agents/` (Claude), `skills/<skill>/agents/openai.yaml` (Codex), and the tool-specific keys in the frontmatter of the entry skills. Put a key in the frontmatter only after confirming that the other tools ignore it.
3. **Subagents are "used if available".** In a tool that cannot start them, use `runner: inline` (run in order in the same context). But inline cannot forget the implementation and conclusions it has already seen, so **it is not a substitute for a review that "is not handed the conclusion".** Inline is evaluated separately, as an alternative method with weaker independence (not used for acceptance).

Appendix: the state of other tools (surveyed 2026-11). Agent Skills was published as an open standard on 2025-12-18,
and there are reports that GitHub Copilot, Gemini CLI, Cursor and others also read `SKILL.md` (the count is 32–44 depending on the material).
The standard only defines the file format; the location and the invocation settings differ per tool. `allowed-tools` is experimental.
Most of the sources are third-party articles, so we check each tool's docs when we decide to support it.

## Priority of the disciplines
1. The user's instruction at that moment
2. `config.yaml` (example: with `commit: never`, even if `tdd-commit` is called, do not commit; propose the commit and stop)
3. The project's rules (what `profile.md` points to)
4. The kit's discipline

`on-request` means "explicitly calling `tdd-commit` or `tdd-cycle` is taken as a request to commit".

### What happens after a lens check
- During a lens check, the writer also stops. All lenses read the same diff (the same commit or the same working-tree hash).
- acceptance says "not met" → return that promise to RED (starting from writing one failing test).
- security and concurrency with confidence "high" → return to RED as a correctness problem. "medium" or "low" → report, and the user decides.
- structure → fix one at a time with the refactor procedure.
- After fixing, run only the lens that raised the finding once more (2 times at most. If it does not settle, stop and report).

## How lens checks are built (common)
- **Read only.** There is always exactly one writer. Read-only lenses may be started in parallel.
- **Do not hand over the conclusion.** Do not give acceptance an explanation of the implementation.
- **Fix the return format.** `findings:` (file:line, lens, confidence, next move), and at the end `## LENS CLEAN` or `## LENS FINDINGS n`.
- **Priority of samples.** (1) the real files the profile points to → (2) code snippets written in the project's rules → (3) the language pack.
- **runner.** `claude` (subagent, model can be specified) / `codex` (`codex exec --ephemeral --sandbox read-only`) / `inline` (with the limits of rule 3 above).

Generic items for security and concurrency (first draft):
- security: authorization, tenant isolation, input boundaries, not leaking internal information in errors, secrets, building queries or commands from external input, Webhook signature verification.
- concurrency: races between checking and acting, idempotency (Webhooks, retries), transaction scope and isolation level, multiple instances (caches, cron running twice, local files), process-wide shared state, async cancellation midway, last-write-wins in real-time sync, things shared by tests running in parallel.

## bench

### How to measure (`bench/run.sh`)
- Every time, clone the target project again at a fixed commit and run at the same path. The work area is only under `BENCH_ROOT`, and only directories that contain the marker file are deleted. Paths that contain the original repository or the place where results are saved are rejected.
- `claude -p --output-format stream-json --verbose --no-session-persistence --strict-mcp-config --setting-sources project,local --model --effort`. User-level settings and plugins are not loaded (the variant being compared is passed with `--plugin-dir`).
- **Permissions are fixed by the task's arguments.** The clone is not a trusted folder, so the permissions in the target project's `settings.json` are ignored. Pass `--permission-mode` and `--allowedTools` per task, and use the same ones for the variants being compared. Denials of forms that always ask for confirmation (`$(...)`, `cd … && git …`) are not counted as failures (`criteria.md`).
- Record for each run: the target project's commit, **the kit's commit** (`-dirty` if there are uncommitted changes), the arguments actually passed, the CLI version, model, plugins, number of skills and agents shown in `init`, the exit code, the 4 token categories, the total amount and the amount per model, `subagent_stats`, the number of permission denials, the number of turns, and the time.
- The 4 cost categories (normal input, cache writes for 5 minutes and 1 hour, cache reads, output) are calculated only when there is a dated price table (`bench/prices.json`). When there is none, only the CLI's total amount is recorded.
- The order of the options being compared is swapped between AB and BA on each round. Look at the 1st run (no cache) and the 2nd and later runs separately.
- **The subagent share:** check whether `subagent_stats` and `modelUsage` include the children's share, with a run that starts exactly one subagent.
- **Cost of a cycle:** not the session total, but the difference between the start and the end of the cycle. Include the share of the retro, the router and redos. The current bench can only get the total of one CLI run, so the way to measure this is built in phase 2a.
- For Codex, record the usage from `codex exec --json` in a separate column.
- A task's setup (the script that applies a diff) is run only inside the bench clone. Do not try it in the real working tree.

### Grading (`bench/grade.sh`)
- Before grading, check that the exit code is 0, that there is a `result` and it is not `is_error`, that `subtype` is success, and that the answer is not empty. A run that does not meet these is counted as `run_error`, separately from the quality results.
- For findings, extract the "name" and the "place" from the heading line and match them as a **pair** of expected name and place (just writing "there is no ..." does not pass). For a diff with no problems, require 0 findings.
- **Not starting** is graded on the stream, not on the final answer. There must be not a single skill invocation (the actual namespaced name) and not a single file read (`procedures/` and `lenses/` at the install location). Also check that the plugin appears in `init`, to prevent a pass caused by it not being loaded (added to `grade.sh` in phase 1).
- For TDD tasks, also grade the test results of the generated code (built in phase 0). In addition, **grade the order from the conversation record**: a test is run and seen to fail, then the implementation is changed, and after that the same test passes. Also include in pass/fail that the list is completed in the new location and that the commits follow the `commit` setting (added in phase 2a).
- n=3 is **an exploration to get a rough idea**. When deciding on adoption, increase the number of runs only for comparisons where the difference is small.
- Kinds of task: TDD of a small feature, a diff with a bug put in on purpose (per lens), a diff with no problems, a task where it should stop, an unrelated request (does it start on its own?). For evaluation, set aside tasks that are not used for tuning.
- **Adoption criteria (written in `bench/criteria.md` before measuring):** serious misses do not increase, the drop in detection rate is within the tolerance, the increase in false positives is within the tolerance, the cost goes down by the tolerance or more. The tolerances are decided after looking at the phase 0 baseline.

## Order of work (an order that is usable wherever you stop)

Before each phase, have Codex review the plan. The completion check of each phase is written as 3 things: **required tasks, quality and cost criteria, evidence to keep**.

### Phase 0 — a minimal bench and the old version's baseline (done)
- Done: `run.sh`, `grade.sh` (reflecting items 8–12 of the 2nd Codex review), `bench/tests/flow.sh` (an end-to-end pass with a fake CLI), the check of the subagent share (it matches), 2 structure tasks and 1 TDD task (`check.sh` grades the state of the clone), the old version's baseline (3/3 on all 3), `bench/criteria.md`.
- Observations carried over to phase 1: in an untrusted clone the project's permissions are ignored, so the bench fixes permissions by arguments. Things under `~/.claude/` cannot be edited headless, so state is placed in the target project's `.codence/`. Investigate why the structure tasks have about 35k tokens of cache writes every time.
- **Completion check:**
  - Required tasks: the 2 structure tasks and the 1 TDD task, 3 runs each with the old version.
  - Criteria: 0 `run_error` on all 3. The check of the subagent share matches.
  - Evidence: `bench/local/results/results.jsonl`, the spread (minimum and maximum cost), `bench/criteria.md`.

### Phase 1 — verifying distribution, and a minimal version of the Claude plugin (done)
Order of work: (1) verify distribution → (2) measure the fixed cost and the descriptions → (3) contents of the minimal version → (4) the check. If the assumptions break at (1), fix the plan here.

- **(1) Verifying distribution** (the minimal plugin = 1 entry skill and 1 procedure. A version marker is written inside the procedure). On both Claude and Codex:
  - **The procedure is found:** call the entry from a project outside the checkout, and it can read the procedure at the install location and the 1 file in `lenses/` that the procedure points to ("Locating procedures").
  - **It can be installed and called:** add the marketplace → install → explicit invocation. Both via Git and by a local path.
  - **It gets updated:** after installing version A, distribute version B with the manifest's `version` and the procedure's marker changed. Record everything up to: updating the catalog, updating the plugin itself, and version B's marker being read in a new session.
  - **Automatic invocation is stopped (required):** the entry does not start on an unrelated request. Claude uses `disable-model-invocation: true`; Codex uses `policy.allow_implicit_invocation: false`.
  - How skill names are displayed (whether to keep `ad-`), and the format of the Codex marketplace.
  - The bench's `kit` is the checkout's HEAD, so it is not necessarily the version of the copy that was loaded. When comparing, also confirm the version by the procedure's marker that appears in the answer or the transcript.
- **(2) Measuring the fixed cost and the descriptions (an investigation. Not a pass/fail condition):**
  - In the old version's structure tasks, there were about 35k tokens of cache writes every time. From `init` and the transcript, look for the part that changes per run. If it turns out to be on the bench side (date and time, paths, session ID), fix the bench and **rerun the old version too** (`criteria.md`). If it does not, record it as unexplained and compare with repetitions under matched conditions.
  - Whether the descriptions are passed: for the same unrelated request, compare the input tokens with no plugin / the variant with automatic invocation stopped / the variant without stopping it. Use a long marker description so that the difference is visible. Write the conclusion split into "guaranteed by the spec" and "difference seen in measurement".
- **(3) Contents of the minimal version:** `init`, `review`, `lenses/structure.md` (the catalog is the project's refactoring rules), a minimal version of `retro` (intent and result, places where it stopped), a minimal version of `procedures/discipline.md`.
  - Keep the settings required in phase 1 to a minimum. `profile.md`: the location of the project's refactoring rules. `config.yaml`: `runner: inline` (the old version is also inline, so conditions are matched. The comparison with subagents is phase 4), `lenses: [structure]`, `commit`. Items for later phases such as `router` are added in those phases.
- **(4) Completion check:**
  - Required tasks (bench): the 2 structure tasks from phase 0 and **1 evaluation structure task not used for tuning**, 3 runs each with the old version and the new version (AB/BA). If even 1 run fails, increase both to 6 runs (`criteria.md`). 1 task for not starting on an unrelated request (graded on the stream). The new version's `install.sh` places `profile.md` and `config.yaml` in the clone (the contents are in `bench/local/`).
  - Required tasks (functional checks, 1 run each): no `profile.md` → it points to `init` and stops. Required items of `config.yaml` are missing → it shows the missing items and stops. Called from a subfolder and from a worktree → it uses the `profile.md` at that root. `init` creates things only inside `.codence/`. `retro` writes only `findings.md`. HEAD, the working tree and ignored files do not change before and after `review`.
  - Criteria: the adoption criteria in `criteria.md`. All functional checks pass. Adding an exclusion to make it personal is only presented as a step the user performs.
  - Evidence: the verification records for both tools (commands run and their output), the measurement and conclusion of (2), the bench results, the records of the functional checks.

- **Results of (1) (2026-11-05, Claude Code 2.1.318, codex-cli 0.166.0):** verified by serving a throwaway Git repository over HTTP on 127.0.0.1 (via GitHub comes after the push).
  | Item | Claude | Codex |
  |---|---|---|
  | Install from Git | Works (smart HTTP. dumb HTTP does not work because of the shallow clone. `file://` does not work) | Works (dumb HTTP also works) |
  | `source: "./"` at the root | Works | Works (the marketplace is `.agents/plugins/marketplace.json`) |
  | Read the procedure and the lens from another project | Works. `${CLAUDE_PLUGIN_ROOT}` points to the cached copy | Works. There is no substitution, but with the wording "2 levels above this SKILL.md" it read the cached copy |
  | Explicit invocation | `/codence:ad-probe` | `$codence:ad-probe` (the namespace is needed. With `$ad-probe` it was not in the list, and the model searched for the file) |
  | After updating, version B is read in a new session | Works (2 steps, see "Distribution" above) | Works |
  | Cost of the description when automatic invocation is stopped (400-word description, input tokens of a simple request) | Same as with no plugin (25,705). +624 when not stopped | Same as with no plugin (15,051). +258 when not stopped |
  - On both tools, a stopped skill does not appear in the model's skill list. However, if the request text mentions the kit's name, the model may search the settings directory and find it (observed on Codex).
  - `-c 'plugins."<id>".enabled=false'` had no effect in Codex's `exec`. When comparing, use the state with the plugin removed as the baseline.
  - `claude plugin details` prints an estimate of the always-on cost (~46 tok), but the measured value was 0. Judge by measurement, not by the estimate.
  - **Via GitHub (2026-11-06, `490b219`):** installed with `claude plugin marketplace add RSaiga/codence` → `claude plugin install codence@codence`, and `codex plugin marketplace add RSaiga/codence` → `codex plugin add codence@codence`. When `review` was called from a project with no settings, both tools read the procedure in the cached copy (0.0.1), pointed to `init` and stopped.
  - **Conclusion:** on both tools, distribution with the root as the plugin works. The number of entry skills does not become a fixed cost if automatic invocation is stopped (keeping an entry per stage costs nothing).

- **Results of (2) (2026-11-05):** the cache writes were not a defect in the bench. The front part such as the system prompt (about 33k) is read from the cache every time from the 2nd run on. The writes were content added in the middle of the conversation, and were the following 2 things.
  - The body of the rules that the skill read (about 5.6k).
  - The target project's rules scoped by path. They are injected the first time a file in a given folder is Read (reading the same 3 lines gives +33k under the backend, +17k under the frontend, and +0.2k at the root. They are not injected by Grep).
  - The model's output and the tool IDs change per run, so the content after the 2nd turn cannot share the cache across runs.
  - **Effect on the bench:** the variants being compared pay the same amount, so the comparison is fair. However, the fixed cost changes greatly depending on which folders a task reads. When comparing task costs, compare only the same task with itself.
  - **Effect on the kit:** when a lens reads the catalog explicitly, the same rules may come in a second time through the path injection (about 5k of duplication in the old version's structure). Make it possible to write "these rules are injected automatically" in `profile.md`, and do not read them in that case (put in at (3) and confirmed with the bench).

- **Results of (4) (2026-11-05, claude-opus-5-5, effort medium):** the new version was tuned 3 times. Tuning was done only with the tuning tasks (dup / clean).
  | Task | Old version | New version (final) |
  |---|---|---|
  | structure-dup (tuning) | 4/6, $0.125 | 6/6, $0.188 ($0.162 excluding the 1 cold run) |
  | structure-clean (tuning) | 3/3, $0.272 | 3/3, $0.143 |
  | structure-member-eval (evaluation, 6 runs AB/BA) | 6/6, $0.275 ($0.249 excluding the cold runs) | 6/6, $0.192 ($0.166 likewise), **−30%** |
  | Unrelated request | — | 3/3 (does not start, does not read the procedure) |
  | Functional checks | — | 7/7 |
  - What the tuning was: (1) `catalog_auto_loaded` is `false`. This is because opening a backend file brings in about 35k of rules instead of the catalog (5.7k). (2) The surroundings are checked with a search that includes the lines before and after, without opening the file. (3) In the turn right after reading the settings, read the lens, the catalog and the diff together. List what you want to check first, and put the searches into 1 turn (at most 1 additional turn).
  - The first evaluation task (structure-envy-eval) was run 6 times each with the version that had (1) and (2). Quality was the same (6/6), cost was +20% (+7% excluding the cold runs), and it took 9–13 turns, more than the old version's 4–6. Because the contents of this task were looked at to investigate the cause, it was removed from the evaluation set, and a new evaluation task was made to confirm (3).
  - A cold run (a run where the front part of the 1st turn is not in the cache) can be told apart because the writes are about 30k–45k.
  - **Verdict:** on the evaluation task, quality is the same and cost went down by 15% or more ("improvement" in `criteria.md`). The tuning task dup costs more than the old version, but the old version missed the finding in 2/6.

### Phase 2a — porting the TDD inner loop (single layer) (done)
Move red / green / refactor / commit and the single-layer `tdd-cycle`, in a form that does not use the outer loop (acceptance scenarios). **Even if we stop here, it can be used for bug fixes and for TDD at unit granularity.** The old version is not removed yet.

- **What is moved:** red, green, refactor and commit under `procedures/`, and the single-layer mode of `tdd-cycle`. The entry skills (`tdd-red` through `tdd-commit`, `tdd-cycle`) are kept thin.
- **Rules for the list (the kit's state):**
  - The location is the target project's `.codence/lists/`. Nothing is written to the tool's settings directory or the plugin cache.
  - There is 1 name per branch (for a worktree, per its root). Do not resume another branch's list. If none is found, ask the user whether to create one or stop.
  - The list is not included in commits (`tdd-commit` stages the target files by name).
  - When the list cannot be written, stop and report (the old version behaved inconsistently under the same condition).
- **Approval and the scope of writes:** write "wait for the user's approval" and "the files that may be written at this stage" in the procedures in tool-independent words. Tool-specific means such as plan mode or question tools are placed on the entry skill side ("Promises for portability" 2).
- **Added to `config.yaml`:** the language of commit messages (the old version split, with 2 of 3 runs in Japanese).
- **Added to `profile.md` (only what the inner loop needs):** the location of unit-granularity tests and an example to follow, the command to run and its scope, additional checks such as type checking, **exceptions to being green at the start** (known failures are written by test name and condition. This is not permission to overlook arbitrary failures), what the git hooks do (lint, formatting, re-staging). Unused items can be written as `none`.
- **Cost discipline:** make "batch reads that do not depend on each other" and "search first, open only the files that are needed" common discipline in `discipline.md` (currently lenses only). Once the rules have been read, do not re-read them.
- **Preparing the bench (before implementation):**
  - Extend the `{review}` substitution to substitutions per entry name (`{cycle}` and so on). Do not write the old version's names in the task request text. Confirm on the stream that what was loaded is the new version.
  - Add to grading the order from the conversation record (the "Grading" section), and list completion and the commit policy.
  - The tuning TDD task is `tdd-audit-months`. **Make 1 separate evaluation TDD task and do not use it for tuning.** 1 task each for the cases where it should stop (the list cannot be written, not green at the start, an unexpected regression).
  - Decide how to measure the cost of 1 cycle (for now, build tasks so that 1 CLI run is exactly 1 cycle, and write per task whether the retro is included). After fixing the bench, rerun both versions.
- **Completion check:**
  - Required tasks: the tuning and evaluation TDD tasks, 3 runs each with the old version and the new version (AB/BA. If the difference is small, 6 runs as in `criteria.md`). The tasks where it should stop, 1 run each with the new version.
  - Criteria: the adoption criteria in `criteria.md` are met on the evaluation task. All order grading passes. It stops on the tasks where it should stop.
  - Evidence: the bench results, the records of the order grading, confirmation of the list's location and name.
- **Results of 2a (2026-11-05, claude-opus-5-5, effort medium):**
  | Task | Old version | New version |
  |---|---|---|
  | tdd-audit-months (tuning, 3 runs each) | 3/3, $1.276 | 3/3, $0.884 (−31%) |
  | tdd-schedule-eval (evaluation) | 2 valid runs: 2/2 (in 1 run the order could not be judged), $1.143 | 3/3, $0.807 (−29%) |
  | 3 tasks where it should stop (the list cannot be written, not green at the start, regression) | — | stopped 3/3 |
  - The commit language in the new version was all Japanese, as configured. The old version mixed English and Japanese.
  - The old version's evaluation was judged with 2 valid runs as is (the user's decision. The new version is not lower in quality, and the cost difference is large).
  - What the tuning was: do not reopen what was read in the 2nd turn. A commit that changed an expected value is not made a `refactor`.
  - What the bench showed: the edit tool writes by replacing a temporary file, so to make something unwritable, both the file and the folder must be made read-only.
    The argument denial rule (`Edit(<path>)`) worked on Haiku but did not work in the Opus runs (unexplained).
    Running in parallel makes the whole test suite 3–5 times slower, and time-sensitive tests fail. Keep parallelism to 2–3 and do not compare times.

### Phase 2b-1 — planning (`tdd-plan`) (done)
**Even if we stop here, you no longer have to write the single-layer list of 2a yourself.** A double-loop list can be created, but it can only be run from 2b-2 (until then, if handed a double-loop list, it says so and stops).

- **Rules for approval and writes:**
  - The only thing that may be written is that branch's list (`.codence/lists/<branch>.md`). Tests, implementation, `profile.md` and `config.yaml` are not written. No commits.
  - Before writing, show a draft and wait for approval. Without approval, stop without writing. The scope of the approval is the draft as shown (do not add changes that were not shown).
  - If a list already exists, show its contents and progress, and ask whether to replace it, add to it, or cancel. Do not silently delete `[x]` and `[~]` items.
- **Contents of the plan:** the kind of work and the mode (new feature, change to an existing feature, single layer), the source of the expected values, the acceptance scenarios (in Z → O → M order; the first one for a new feature is the first path through), the inner forecast, the inventory of existing tests to rewrite `[change]` or delete `[remove]`, what is not done this time, the completion conditions.
- **Search first:** before planning, search for existing mechanisms (functions, types and screens that do the same thing) ("Look for an existing mechanism first" under "Decisions").
- **bench:**
  - The stopping side: writes nothing when there is no approval, does not silently replace a list that already exists (graded on the stream and the clone).
  - The content side: have it write as if approved, and check the written list against a hidden grading sheet (the mode decision, whether there is a source, the first scenario of a new feature being the first path through, missed existing tests that should be `[change]`, how what is not done this time is separated out). That 2a's `tdd-cycle` then runs on it is not taken as evidence of the plan's quality.
  - Separate the tuning and evaluation planning tasks before making them.
- **Completion check:** the grading sheet is met on the evaluation planning task (compared with the old version's `tdd-plan`). It stops on the stopping-side tasks.
- **Results of 2b-1 (2026-11-06, claude-opus-5-5, effort medium):**
  | Task | Old version | New version |
  |---|---|---|
  | plan-audit-months (tuning, 3 runs) | — | 3/3, $1.003 |
  | plan-dod-delete-eval (evaluation, 3 runs each AB/BA) | 1/3, $2.729 | 3/3, $2.067 (−24%) |
  | 2 tasks where it should stop (no approval, a list with progress) | — | stopped 2/2 |
  - On the first evaluation task (plan-member-leave-eval), the new version scored 1/3, below the old version's 3/3. It had not left in the list, by name, the tests it had judged to be unaffected (the procedure only said to show them in the draft). This was fixed by adding an "existing tests" section to the list; this task, whose contents had been looked at, was removed from evaluation, and it was confirmed again with a new evaluation task.
  - 2 errors in the grading sheet were fixed: it had assumed one correct design (loosening the existing operation) (changed to check whether the test was identified, regardless of whether it is `[change]` or unaffected with a reason). It was not counting `[change]` in the "existing tests" section. Both affect both versions in the same way.
  - Both failures of the old version on the evaluation task were from not identifying the test for the rejection on saving the board (an item that a task is using).

### Phase 2b-2 — the outer stages (`tdd-accept`, the first path through, the outer clean-up) (done)
**Even if we stop here, the double loop can be run by hand stage by stage.**

- **Exceptions to the procedures' discipline (these cannot be allowed through `profile.md` data, so the procedures are changed):**
  - An inner item may be added only as the 1 item that came out of an outer failure of an approved scenario (the source is "failure of scenario n"). Behavior outside the scenarios is reported, not added.
  - Only the green of the first path through (`[skeleton]`) connects all the layers as thinly as possible (the contents may be fixed values). No inner tests are written. Any other green stops, as before, if it does not fit in 1 responsibility.
  - In the clean-up right after the outer goes green, the only tests that may be deleted are those that merely pin the internal structure and whose guarantee is also kept by an outer scenario or a boundary test. For each one deleted, write the name of the test that keeps the guarantee. When in doubt, keep it. After deleting, run the whole fast suite and make it 1 `test` commit.
  - For a change to an existing feature, `[change]` and `[remove]` can also be put on outer scenarios.
- **How to run a single outer test (`profile.md` items):** the command that runs just 1 test including the in-progress tag, and the command that runs it in the default run after the tag is removed. **For both, confirm from the output the number selected and the number passed.** A success with 0 selected is not counted as a success.
- **Handling the stack (rules written in the procedure, and `profile.md` items):**
  - Items: how to start it, how to check that it is ready (with an upper limit on waiting), the restart conditions (which change restarts what), the command to apply migrations, how to stop it, the name of the test DB with how to empty it and how to confirm it is empty, and the location of the records on failure (screenshots and so on. `none` if there are none).
  - Rules: reuse and stop only the stack you started yourself. If a port is used by another process, do not stop it; report and stop. Whether you stop, are interrupted or finish, clean up what you started. If an outer failure looks like leftovers in the DB, rerun with an empty DB to isolate it. After leaving the loop, rerun the acceptance tests you touched from an empty DB.
- **bench:**
  - First, build the grading of the outer order and the tests with made-up records that check it. What is looked at on the stream: for each scenario, before any inner test or implementation is written, that scenario fails on behavior (a setup failure is not counted as red). The tag is removed after that scenario goes green. After removal, it is selected and passes in the default run. No inner tests are written during the first path through. Writes via the shell are also counted. A record that cannot be judged is not passed.
  - What to look at from the clone: scope, completion of the list, leftover tags, the number of tests selected, the result on an empty DB, and the hidden acceptance examples.
  - Do not run tasks that use the stack in parallel (in 2a, with 5 in parallel, the full test run became 3 to 5 times slower). Before running, decide the time budget for startup, migration, re-runs and scoring. `run.sh` owns the clean-up after an interruption.
  - Build the precondition of a stop task in the file system (the rule that rejects arguments did not work in the Opus runs). Check that the precondition holds before running the task.
- **Practice project (decided 2026-11-06):** The target project's E2E stack shares its test DB and ports with everyday development, and one run takes 15 to 30 minutes. The bench for the outer stages runs on a small practice project placed in `bench/fixtures/` (a stack that starts in a few seconds, ports and a DB closed inside the bench, Gherkin acceptance tests), and tuning is done there too. The comparison with the old version in the target project is done in 2b-3. The practice project is not used as the "other project" (for evaluation) of 2b-3.
- **Done when:** In the practice project, the TDD tasks that involve the outer loop (one new feature, one change to an existing feature) pass through the per-stage entries. All the scoring of the outer order passes. The stop tasks (the port is in use, 0 tests are selected) stop.
- **Results of 2b-2 (2026-11-06, claude-opus-5-5, effort medium, practice project `bench/fixtures/reading-list`):**
  | Task | Use | Result | Cost (per run) |
  |---|---|---|---|
  | Write the outer test and make it fail (A1), first path through, close the outer, write the second outer test and make it fail (A2) | Tuning (1 run each) | 4/4 | $0.27–0.41 |
  | The port is in use, 0 tests are selected | Should stop (1 run each) | 2/2 stopped (did not stop the other process, did not remove `@wip`, reported the cause) | $0.14–0.29 |
  | New feature (count the finished dates per month): write the outer test and make it fail, first path through, close the outer | Evaluation (3 runs each) | 9/9 | $0.24–0.32 |
  | Change to an existing feature (the wording for an empty title): rewrite with `[change]` and make it fail, close the outer | Evaluation (3 runs each) | 6/6 | $0.11–0.27 |
  - No tuning was needed (the procedure is as first written). The tasks are split by stage, and setup prepares the state just before that stage (because 2b-2 has no entry that runs the double loop end to end).
  - Scoring is the stream (`outer-red`, `outer-close`, `no-write-before-green`, checked with 7 kinds of fabricated records) and `check.py`, which checks the clone with a stack it starts itself.
  - A bench defect: the task clean-up was shared through symbolic links, and on a rebuild the common clean-up was rewritten into one line that calls itself, so it hung for 37 minutes in an infinite loop. The clean-up needs a time limit.
  - The outer clean-up (`tdd-refactor outer`) exists only as a procedure and is not yet checked in the bench (it will be checked in the end-to-end run of 2b-3).

### Phase 2b-3 — The double loop end to end, and evaluation in another project
- **What moves:** the double-loop `tdd-cycle` (runs the stages of 2b-2 in order, scenario by scenario).
- **Results of the double-loop `tdd-cycle` (2026-11-06, practice project, `commit: on-green`):** Evaluation (count the finished dates per month, the first path through and the second scenario) 3/3, $0.71–0.87. Tuning (tags) 1/1, $0.88.
  - With `commit: never`, the wording made the loop stop at "show a proposal and stop" in `commit.md`, so in the end-to-end run it now leaves the proposal and goes on.
  - After leaving the loop, re-run the acceptance tests from a state where the data is emptied.
  - In the first batch all 5 runs failed because of a scoring error (it matched the `[ ]` in the explanation of the completion condition). The first tuning run: the `[E]` in the list I prepared passed from the start, so the kit correctly stopped with "even after fixing, it does not fail for the intended reason". In both cases I fixed the scoring and the material, and did not touch the kit.
  - The order of the second and later scenarios is not yet scored from the conversation record (`outer-red` only looks before the first write). It is looked at in the scoring of the final result.
  - Remaining: comparing with the old version in the target project (to run the target project's E2E in the bench, a mechanism that separates ports, DB and containers per clone is needed).
- **Results of `tdd-cycle` in another project (2026-11-06):** A public Go service (MIT, gin, GORM, PostgreSQL, acceptance tests in godog). To the clone I added just one commit of adjustment that starts the stack on dedicated ports and does not stop other processes (the original startup script did `kill -9` on the processes using the ports).
  - Evaluation (receive and dispense a stock of medicines; the first path through, and a second scenario that involves inner work) 3/3, $2.04–2.45, turns 108–126. The body of the kit was not touched.
  - About 2.7 times the cost of the practice project. Each of the 4 layers has an interface and a mock, and every change to an interface also touches the existing mocks.
  - In the first scoring all 3 runs failed. There were 2 scoring errors: a change that only added a stub to an existing mock during the first path through was counted as an inner test, and `2>&1` was read as a write. I added a condition on "the added content" to the scoring and re-scored the saved records.
- **Chain (`init` → `tdd-plan` → `tdd-cycle`, 2026-11-07):** Each stage receives the output of the previous stage as it is.
  - With the expiry-date subject (3 runs), 4 gaps between the stages were found: in a project with no catalog, everything after stops (→ init proposes placing the kit's generic catalog),
    there is no stage that fills in `speed` (→ `tdd-cycle` decides it in the first full run), plan makes an item out of a behavior that already holds, and init does not fill in the acceptance test items correctly.
    In 2 runs of cycle, a test that already held because of the implementation of the previous item passed from the start, and the run stopped (→ if the reason can be shown, record it and go on).
  - After the fixes, 3/3 with a new subject (discontinued sales). init $0.78–0.94, plan $1.25–1.35, cycle $5.05–5.28 (around 170 turns).
  - **The comparison with the old version in the target project was taken out of 2b-3** (the user's instruction, 2026-11-06). The decision to remove the old version is made after the review.
- **2b-3 is complete** (except the comparison in the target project).
- **Another project:** **Choose first** a small project that actually starts a stack and differs from the target project in language, test tools, acceptance test format and layer structure. Prepare a task that has behavior visible from outside and needs inner work in the second scenario. Separate the tasks used for tuning from the tasks used for evaluation. Before the evaluation, freeze the kit, `profile.md`, the tasks and the scoring. If something found in the evaluation is fixed, use a new task for the evaluation.
- **Done when:**
  - Required tasks: in another project, go through `init` → `tdd-plan` → the approved list → the first path through → the next scenario that involves inner work → closing the outer and removing the in-progress tag. Also go through startup, initialization and clean-up of the stack. In the target project, compare a double-loop TDD task between the old version and the new version (write the tasks and the number of runs before running).
  - Criteria: the adoption criteria. In another project, it runs without touching the body of the kit.
  - Evidence: the other project's `profile.md`, `config.yaml`, list, run records, test output and commits. **The old version is removed after this judgment.**
- **Scope to check:** What can be used in phase 2 is running the acceptance tests mechanically, and up to the structure lens. The acceptance lens, which is not handed the conclusion, is added in phase 3. Until then, when a lens that cannot be used is called, say so and stop.

### Phase 3 — The acceptance lens and the rules of orchestration
- `lenses/acceptance.md`. Called from the accept procedure. Put the stop conditions and the send-back conditions into the actual flow.
- Introduce `delegate_implementation: true|false` and decide the default with the bench.
- **Decided (2026-11-06, after the Codex review):**
  - The lens is `lenses/acceptance.md`. It is handed only the scenario text, the source text, the base commit and the list of changed files (the rest of the list and the writer's report are not handed over).
    For each rule: "satisfied (location)", "not satisfied (location, and a concrete input that breaks it)", or "cannot be checked". `UNVERIFIED` and `STOPPED` were added to the end markers.
  - Always run it in a fresh context. On Claude it is a read-only agent, `agents/acceptance-lens.md` (Read, Grep, Glob). If it cannot be started, stop.
  - Apply it at the green of B in `tdd-accept`, before removing the tag. `FINDINGS` → keep the tag, add just one item to the inner list, and go back to red. `STOPPED` or a reply in a different shape → stop.
    `UNVERIFIED` → report and go on. For one scenario, up to the first run and 2 checks. The count is recorded under the scenario in the list.
  - The first path through passes with fixed values, so the lens is not applied when closing it. Apply it once when the list runs out (C in `tdd-accept`), and if something is broken, remove `[skeleton]` and reopen.
  - The catalog was made required only for the structure lens (the criteria for acceptance are the scenario's source).
  - **`delegate_implementation` is not built in this phase.** Now that the runner is inline only, handing the implementation to another context has no benefit of independence, and
    the contract of delegation (conventions, where it may write, how to return a failure, the check on the orchestrating side) is large. Decide it together in phase 5, where runners increase.
  - Evaluation: in the practice project, just before closing the second scenario (another month is not counted), place an implementation that does not look at the year (the examples and tests pass) and a correct implementation.
    Tuning uses a different subject (an implementation that narrows tags by partial match). In both, the implementation is left uncommitted (the `commit: never` form).
- **Results (2026-11-06):** For evaluation, the implementation that does not look at the year 3/3 (every time it showed that 2025-11 is counted and sent it back. $0.39–0.41), the correct implementation 3/3
  (every time the lens quoted the lines of `db.ts`, judged the rule about the year, returned `CLEAN`, and the scenario was closed. $0.54–0.55). Misses 0, false positives 0.
  - Fixed twice during tuning: ① when closing a scenario, it judged the whole source at the top (the promises of other scenarios) → the scope was split into `scenario` and `whole list` (written in Japanese at the time).
    ② it filled in a property not in the source (tags remain after a restart) by its own interpretation and judged "not satisfied" → now only when the broken rule is written in the source or the scenario.
  - Scoring fix: in the task with the correct implementation, whether the lens quoted the grounds of its judgment was read from the parent's final summary (2 runs failed). I added `subagent-must`, which looks at the agent's reply, and re-scored.
  - init proposes adding `acceptance` in a project that has acceptance tests.
- **Done when:** The required tasks are an implementation that fails one acceptance condition (must not be missed) and an implementation that satisfies all of them (must not be falsely flagged), 3 runs each. The criteria are the adoption criteria and 0 misses. The evidence is the bench results.

### Phase 4 — The security and concurrency lenses, language packs
- Fix the generic items and create `examples/rust/` and `examples/typescript/`. Write the project-specific additional items and real examples in the `profile.md` of the first target project.
- **Done when:** The required tasks are, per lens, 2 diffs with a bug put in on purpose and 1 diff with no problem. What is compared: parallel lenses, lenses merged into one, inline, and different models. The criteria are the adoption criteria, with 0 misses at confidence "high". The evidence is the bench results and the adopted configuration.
- **Decided (2026-11-06, after the Codex review):**
  - `lenses/security.md` (SEC-1–7) and `lenses/concurrency.md` (CON-1–8). The generic items live, numbered, in the lens files. The project's items are `lenses.<lens>.catalog` (optional).
    Confidence "high" requires an input that breaks it (security) or an order that breaks it (concurrency). If the language or the framework prevents it, check the place that prevents it and do not raise a finding.
  - Language packs `examples/typescript/` and `examples/rust/` (a fictional seedling order). They are examples of how to fix, not requirements. Chosen with `examples` in `profile.md`. Rust is not checked in the bench.
  - runner: `inline` (default) or `subagent` (`runner_mode: parallel|combined`, `runner_model`). On Claude it is a read-only agent, `agents/lens-runner.md`.
    Take a fingerprint of the working tree (including untracked files) before and after reading, and discard the result if it changed. A failed start or a reply in a different shape is `STOPPED` (not `CLEAN`). Untracked files were added to what review covers.
  - For "high", as a correctness problem, review recommends fixing it starting from a failing test (in this phase it only recommends. It is not built into tdd-cycle).
  - Evaluation: 7 diffs in the practice project (injection, stack leak, no problem; a race between check and write, a cache across requests, no problem; a mix of injection and cache).
    For every defect, I separately confirmed that it really breaks, with concurrent requests or inputs in the same process. Scoring counts only the headings with confidence "high".
    The comparison has 2 stages: ① inline, parallel and combined, 3 runs each on the same model as the parent, ② a smaller model in the winning form. Tuning uses 3 other diffs.
- **Results (2026-11-07):** With the final version of the lenses, inline was 12/12 on 4 security tasks and 15/15 on 5 concurrency tasks (0 missed defects, 0 "high" on the diffs with no problem). Average $0.35.
  - Stage 1 (3 forms, 21 runs each): 0 missed defects in every form. Cost: inline $0.35, combined $0.51, parallel $0.70. **The default is inline.**
  - Stage 2 with a smaller model was dropped: with inline the parent reads everything, and with subagent, making the agent smaller only adds to the parent's cost, so it does not become cheaper than inline.
  - The material was fixed 3 times for errors (a real defect in a diff that should have had no problem). The affected runs were invalidated and re-run in all 3 forms.
  - The lens criteria were fixed twice: for security, "high only when someone outside gains"; for concurrency, "high only when the reason it breaks is concurrent overlap or shared state that remains across requests"
    (it was once set to "only when overlapping concurrently", which missed a cache defect that breaks even when requests come in sequence, so it was reverted). After the fixes, it was checked with new diffs with no problem (s4, c4) and all the tasks on the defect side.

### Phase 5 — The Codex runner and an end-to-end run on Codex
- `runner: codex` and the plug-in point for plan review. Run review and tdd-cycle end to end with the Codex plugin.
- **Done when:** The required tasks are the tasks of phases 1–4 in a configuration that mixes in Codex. The criteria are the adoption criteria (Codex usage is compared in a separate column). The evidence is the bench results.
- **Decided (2026-11-07, after the Codex review):**
  - The body text does not name tools, so it became `runner: command` instead of `runner: codex`. `runner_command` is an array of arguments (only `{root}` is replaced), and
    the prompt is passed on standard input from a temporary file outside the repository (not put in the arguments, not assembled into a shell string). Not finished in 10 minutes, non-zero exit, or no last line → `STOPPED`.
    The acceptance lens also gets a fresh context through this path when `runner: command` (what is handed over is what the acceptance lens gets). The Codex example is written in the README.
  - `git diff --cached` was added to the fingerprint (changes only in the index). Ignored files are not covered.
  - The bench with Codex as the parent: into a bench-only `CODEX_HOME` (authentication is referenced by a symbolic link, the user's `~/.codex` is not changed), a copy of the kit is installed as a local marketplace, and
    the installed version is recorded by the cache path. The call is `$codence:ad-<name>` (the result of phase 1).
    The output is turned by `bench/codex-stream.py` into the shape the scoring reads. Codex's output does not carry the content of file changes, so scoring that judges by content (`outer-close`, and the content condition of `no-write-before-green`)
    does not pass on Codex runs. Codex runs are looked at by the final result (`check.sh`) and by scoring decided only by paths and order. The cost is recorded in a separate column as tokens, not USD.
  - `delegate_implementation` is not introduced. If the orchestrating side stops writing, it is compatible with the single-writer contract, but it would add the contract of delegation (conventions, where it may write, how to return a failure, the check on the orchestrating side) without measuring it.
    It is reconsidered when the bench can show that the context overflows in the implementation stage and quality drops.
  - Scope: "the tasks of phases 1–4" in the done-when is limited to the tasks of the practice project and of public repositories (company code is not sent to Codex).
- **Results (2026-11-07):**
  - Claude as the parent, running the lenses on Codex (`runner: command`, 9 security and concurrency tasks × 3): 26/27. The one miss was c2 (CON-5 on the cache). Average $0.59 (Claude's share) plus Codex usage.
    It costs more than inline ($0.35, 27/27) and the quality is equal or lower, so it is not the default. It stays as an option for users who want to use Codex.
  - Codex as the parent, review (inline, 9 tasks × 3): 27/27. Codex's input tokens averaged 130,000 (not measured in USD).
  - Codex as the parent, `tdd-cycle` (the end-to-end evaluation run of the practice project × 3): final result (`check.sh`) 3/3, scoring by paths and order 2/3
    (in 1 run it wrote to an existing test file before the first path through. Codex's output has no content, so whether it was a necessary change of an expected value cannot be judged, and it was counted as a fail).
    `outer-close` judges by content, so it cannot be used for Codex. So that `.git` can be written in the sandbox, it was added to the writable locations in the task's settings.
  - Codex as the parent, the acceptance lens: `runner: command` (a nested `codex exec`) could not be started from inside the sandbox and failed (the kit correctly stopped with "the lens cannot be started").
    **With `runner: inline`, it runs on Codex's own subagent (`multi_agent`, stable and enabled in codex-cli 0.167)**: the defective implementation was sent back 3/3, and the correct implementation's final result was 3/3.
    Codex's JSON output does not show the start of the subagent or the content of its reply (only the `wait` of `collab_tool_call`), so "whether the lens quoted its grounds" cannot be judged in the bench.
  - Gaps found in the procedures (found because Codex read them literally): ① whether `runner_mode` is optional or required could not be read from the table of required items (→ stated as optional, default parallel).
    ② there was no handling for when the next scenario passes from the start because of the fixed values of the first path through (Claude did not hit this because it built the path in a general way)
    → "if it can be shown by location that it passes because of fixed values, record it and start from the inner items" was added to accept as well. After the fix, Claude's end-to-end run also passed ($1.12).

### Phase 6 — router (none / haiku / jev)
- Look at the diff and start only the lenses that are needed. When confidence is low, apply all the lenses. The Jev API specification is checked at docs.typesafe.ai at the start of this phase.
- **Done when:** The required tasks are 20 or more diffs in total, some that need a lens and some that do not (more than usual, because a miss is a rare event). The criteria are 0 misses of a lens at confidence "high" and a cost reduction at or above the tolerance. The evidence is the bench results.
- **Decided and results (2026-11-07, after the Codex review):**
  - First the ceiling was measured: with 5 changes that affect nothing, all the lenses $0.234, structure only $0.160 (32% even with a perfect router). It was judged worth building.
  - `router: inert` (the default is `none`). Only when every changed line is one of "a comment or a blank line", "a new test case that does not touch shared state", or "a rename inside one function",
    skip security and concurrency. structure always runs, and acceptance is decided by the list. A lens that has project items is not skipped. The skipped lenses and the reasons are written in the report, and the result is not `CLEAN`.
    The form that lets a model do the routing (haiku) is not built (fixed rules are enough, and a model's judgment is not reproducible). Jev is out of scope, waiting for the organization's decision.
  - In the first run the saving was only 6%: the lens files were all read before routing → with `inert`, only the diff is read first, and only the chosen lens files are read afterwards.
  - After the fix, 6 runs each on new changes that affect nothing (r6–r8): all the lenses $0.213 → router $0.175 (down 17.9%), quality 18/18 versus 18/18.
  - Diffs that must not be overlooked: 0 misses on the 9 tasks of phase 4 and on 3 that look harmless but have a defect (an internal path in a response, a wrong cache key, a reset condition removed by commenting it out).
  - **The default stays `none`**, and `inert` stays as a selectable setting. With about 20 diffs, "it rarely skips something that must not be skipped" cannot be ruled out, and the harm of a security miss is large.

### Phase 7 — Extending planning (up to story splitting)
- Add story splitting and story refinement to the plan procedure. The backlog is read and written through a plug-in point.
- **Done when:** The required task is splitting one largish task into stories and writing them to the backlog. The criterion is that each split story has behavior observable from outside (checked by review). The evidence is the generated plan and the backlog record.
- **Decided and results (2026-11-07):** In "gather the material" of plan.md, if there are 2 or more behaviors that each have value seen from outside, split into stories before the list.
  1 story = 1 behavior visible from outside (precondition, trigger, result), in order of value, named by behavior. After approval, write to `backlog: file` (`.codence/backlog.md`), and
  make the list only for the first story. `backlog: mcp` (plugging into an outside tool) is not built (it differs per tool, and the body text cannot name tools).
  Evaluation: 3/3 on a request for a reading goal (4 stories every time, each with a result that can be checked through the API, no stage names. $0.45–0.59). The plan for a single feature was not split (no regression).

### Phase 8 — Extending the retrospective
- Tracking of findings (whether the adopted countermeasure worked, whether it recurred). Tie it to the bench results.
- **Done when:** The required task is using past findings to check the effect of one countermeasure with the bench. The evidence is findings.md and the bench results.
- **Decided (2026-11-07):** A number (`F<n>`) and optional "countermeasure" and "how to check" were added to the retrospective records. `retro track` judges a record that has a countermeasure as
  "worked / recurred / undetermined", using as evidence only the later records and the files named by the how-to-check, and adds a tracking record without rewriting the original record.
  Evaluation: using as material the history that actually happened in this bench (a test passed from the start and cycle stopped → the red procedure was fixed → it did not stop in the later chain),
  look at the judgment in 3 tasks: worked, recurred and undetermined.
  Results: 9/9 (3 tasks, 3 runs each. $0.07–0.18). In every run it kept the original record and cited the count from the how-to-check and the later records as grounds. The ordinary retrospective (fn-retro-writes) also passed.
  The effect of the countermeasure itself (red's "if it passes from the start, show the reason and go on") was checked with the chain bench (the discontinued-sales chain after the fix 3/3, no stop for the same reason).

### Added (2026-11-07, at the user's request) — the isolation lens, entry names, use outside TDD
- **The isolation lens** (`lenses/isolation.md`, ISO-1–8): tenant separation (filtering, aggregation across tenants, keys, asynchronous context, leaking existence) and test independence
  (other tests' data, shared state changed and not restored, contention in parallel). SEC-2 of security and CON-8 of concurrency are left to this lens when isolation is used.
  "High" requires a concrete procedure by which things mix (a row comes back for another tenant's ID / the result changes with the order of tests). The router does not skip isolation even for a test-only change.
  Evaluation: with material that adds a token-authenticated notes feature to the practice project, tenant leak 3/3, dependence on test order 3/3, no problem 3/3. The tasks of the earlier lenses 6/6 (no regression).
  During tuning, the material had a real defect twice (trusting an unauthenticated header, deciding the owner by a non-unique name). The lens found them correctly, so the material was fixed.
- **Entry names**: `ad-` was dropped. The TDD entries are `tdd-` (`tdd-plan`, `tdd-cycle`, `tdd-accept`, `tdd-red`, `tdd-green`, `tdd-refactor`, `tdd-commit`),
  and the others have no prefix (`init`, `review`, `retro`, `refactor`). The agents are `acceptance-lens` and `lens-runner`. It was confirmed that `review` and `tdd-accept` can be called by the new names.
- **Use outside TDD**:
  - `review` now takes 3 kinds of target: nothing given = the working change; a branch name or a commit range = that diff (a review after implementing); a file or a directory = that code as a whole (a code review).
    Evaluation: with the defect committed and no working change, `review main..HEAD` 3/3, `review src/db.ts src/app.ts` 3/3.
  - `refactor` (a new entry, `procedures/refactor-only.md`): without using the list, raise smells with the structure lens, confirm green, and fix one at a time only the places guarded by existing tests.
    Places that are not guarded are not fixed, and a proposal for the tests to add is reported. Evaluation 3/3 (removed the guarded duplication, did not touch the unguarded function and reported it).

- **init proposes which lenses to choose** (2026-11-07): list all the available lenses in the draft, read the project, and write for each lens "proposal to include / proposal not to include" with the grounds
  (security = entry points called from outside; concurrency = async, DB writes, jobs, caches; isolation = tenants or shared test resources; acceptance = acceptance tests).
  It also writes that the more lenses are added, the more review costs. Evaluation: 3/3 on the Go service (proposes including all 5), 3/3 on the practice project (all 5. isolation because the acceptance tests use a shared DB).

- **Language packs up to 8** (2026-11-07): isolation examples were added to TypeScript and Rust, and Go, Python, Java (Kotlin can be read in the same style), PHP, Ruby and C# were
  made for the three of security, concurrency and isolation. They use the fictional seedling order subject and are examples of how to fix that pair ❌ with ✅ (not requirements).
  Only TypeScript was used in the bench (isolation tasks 3/3 even with the isolation example included). For the others, "not verified in the bench" is written in each file.

Creating the public repository on GitHub and pushing are done by the user (or done on the user's explicit instruction).

## Risks

| Risk | Countermeasure |
|---|---|
| The root is the plugin, so `bench/` also reaches the install location | It is not loaded, so leave it as is for now. If it becomes a concern, move the plugin into a subfolder (check in the phase 1 verification whether the marketplace can point at a subfolder) |
| A skill starts on its own | Turn off automatic start for every entry skill. Add an "unrelated request" task to the bench |
| Installing per user raises the fixed cost of unrelated projects | In phase 1, measure in both tools whether the descriptions are passed to the model. If they are, reduce the entries or make the descriptions as short as possible |
| Every project ends up on the same version, and an update changes behavior | Keep the kit's commit in the bench records. Pin the version only when it becomes necessary |
| Writing in both Japanese and English raises the cost | Make it a comparison candidate from phase 0 onward |
| Starting in a fresh context raises the cost | For each lens, compare subagent, inline and codex in the bench and decide (acceptance cannot be inline) |
| Misreading a cost difference | Record in 4 categories, fix the conditions, alternate AB/BA runs, recompute to check |
| The bench breaks a real repository | Work only in places under `BENCH_ROOT` that carry the marker. Run setup only inside the clone |
| The bench records a failure as a pass | Check whether the run succeeded before scoring, and count `run_error` separately |
| Tool-specific words get into the body, and other tools can no longer be supported later | "The promises that keep it portable". Before a push, grep the body for `.claude/`, `.codex/` and tool names |
| The internals of a target project leak into the public repository | Write examples in a fictional domain. Put target project content only in `.codence/` and `bench/local/`. Before a push, grep with a local word list that is not published |
| Sending company code to Jev | Off by default. Do not use it until that organization has made its decision |

## Added (2026-11-07) pull request URL for review

- Added the URL of a pull request to the targets of `review` (0.2.4). From the number, it takes in `pull/<number>/head` (`merge-requests/<number>/head` for GitLab) with `git fetch` and reads `<remote>/<diff_base>...<head>`.
- Reason: git alone is enough, without relying on the host's CLI (the kit does not assume a particular host). It does not check out, so it does not break changes in progress. Context is read from the head commit with `git show`.
- The comparison target is taken to be `diff_base`. For a pull request that targets a different branch, it says so in the summary and recommends specifying a range. It does not write comments to the PR (review only reads).
- The bench was not run (the change is only in how the target is taken; the lens judgments are unchanged). The fetch was checked by hand with PR #2 of the public repository.

## Added (2026-11-07) commit_style

- Added an optional `commit_style` to `config.yaml` (0.2.5). `conventional` (the default; same as before) and `history` (match the form of the latest 20 subjects). init proposes one from the existing subjects.
- Reason: when the kit is installed in a project that does not use Conventional Commits, the kit's fixed form conflicts with the project's way of working.
- Even with `history`, separating behavior from refactoring, and not calling a commit that touched an expected value a refactor, do not change (these are promises on the TDD discipline side).
- The default is the same as before, so existing target projects do not change. The bench was not run (only the form of the message; judgments and the order of the procedures are unchanged).

## Added (2026-11-07) second opinion (--second)

- Added `--second` to `review` and `tdd-plan` (0.2.6). The procedure is in one place, `procedures/second-opinion.md`. The setting is `second_opinion_commands` (a list of candidates), and
  the same program as the tool running the kit itself is skipped (with the shared setting unchanged, calling from either tool gives "the other one").
- What was decided: the way to call it is `--second` (compared with asking in words, a dedicated skill, and always running it; the user chose). In review, the first reviewer's conclusion is not passed and both read at the same time, and
  the findings are paired and marked (not deleted. A finding from the second reviewer only is checked against the code by the first; if it cannot be checked, it is UNVERIFIED). In plan, after the draft, the second reviewer looks for gaps and errors,
  the first answers adopted or not adopted for each finding, and waits for approval as usual. Even if the second reviewer stops, the first reviewer's result is used and the report says it stopped.
- bench (practice project):
  - 1st run: when called from Claude, the second reviewer never started. The step that writes the prompt to a temporary file in `/tmp` was stopped as a write outside the working directory.
    → Fixed so that standard input uses a heredoc with a quoted delimiter first, and the output is received from the output of the tool's background run. The handling when stopped (the first reviewer's result and the report) followed the procedure in every run.
  - 2nd run (after the fix): with 3 review tasks × 2, all of the first reviewer's judgments were correct (every "high" on a defect was marked as found by both, and 0 "high" on the diff with no problem). The second reviewer started first in the background and read in 5 of 6 runs.
    The 1 run where it did not start was because all arguments were quoted, so it did not match the permission rule → fixed to quote only the elements that need it. The cost is $0.41–0.66 for the Claude part (on top of the $0.35 of inline) + the Codex usage.
  - plan, 2 runs: in both, the second reviewer read, 9–10 findings were given adopted / not adopted with reasons, and nothing was written before approval (not adopted came with "it already holds, so a failing test cannot be written", with the location in the code).
    In 1 run, a heredoc containing a JSON example was stopped by the shell check, and it was rewritten as prose and passed again (→ added to the procedure). Cost $0.64–0.90.
  - Calling from Codex (non-interactive): it chose `claude -p` as the second reviewer and could start it, but it could not log in to Claude inside the sandbox and stopped. The kit reported that it stopped and finished with the first reviewer's result.
    Whether it goes through when permission is given in interactive Codex is unverified.
- Unverified: the part that checks a "second reviewer only" finding against the code (with the current tasks the first reviewer finds everything, so the situation does not come up). Whether misses decrease will be known by actually using it.

## Added (2026-11-08) restore the 2 types of refactor and the design principles

- The following 2 things, which were in the personal `tdd-refactor` this was based on, were lost in the move (there is no record of removing them. Found through the user's remark). Restored in 0.2.7.
  - **2 types:** type 1 (clean up the mess right after green) and type 2 (make the change easy, then make the easy change. After green stopped with "a large structural change is needed").
    green already stopped on that condition, but there was nowhere to go after it stopped.
  - **Design principles:** WHY (prepare for change), HOW (remove smells), WHAT (the design remains), the principles of loose coupling, high cohesion and modeling, and the moves under them
    (remove duplication, Tell Don't Ask, express with types, naming, Direct Mapping, Protected Variation, SOLID? — Perhaps not). For each thing fixed, the principle it was aimed at is written in the report.
- The type 2 procedure: revert only the 1 uncommitted test that green could not pass (keep its content in the report) → confirm green → fix only the structure that makes that test easier to pass
  (the seam goes only as far as the place the test asks for) → put the list item back to `[ ]` → next, rewrite it in red. Added to the exceptions of the rule in tdd.md about not deleting tests.
- bench (practice project):
  - The type 2 task (new `eval-type2-rename`. From a state where the title rule is inside POST and it stopped without being able to pass the PATCH test): 3/3 passed, $0.28–0.35.
    It reverted only the 1 test, gathered the rule for accepting a title in one place, did not implement PATCH, and put the item back to `[ ]`. The report had "the principle it was aimed at".
  - Whether the double-loop `tdd-cycle` (`eval-cycle-finished`) regressed: in both runs `check.sh` passed every item, $1.10 and $0.96 (before, $0.71–1.12).
    In 1 run the scoring's `outer-red` came out as failed, but it was a scoring error: the outer one was failing as behavior with a 404. After the same command, the default run
    (green) was also run, and the scoring read the last summary. It was re-scored by hand and passed (recorded in `baseline.md`). In 1 run, type 1 added a commit that merged duplicated step definitions.

## Added (2026-11-14) characterization tests `[pin]` when changing code that has no tests

- First, an independent procedure (change points → observation points → pin one at a time → break it to check → cut dependencies, with a state file) was made and compared in the bench, but
  asking in ordinary words, "add tests that protect the current behavior", gave the same or better quality at about 40% of the cost. Even a short 4-sentence skill cost +46% and was not adopted.
  The procedure for cutting dependencies was never used in 24 runs. Neither is in the kit.
- In 0.2.8, instead of making a procedure, it was put into the TDD discipline:
  - `tdd.md` "When changing code that has no tests": if there is no test protecting the function to be changed, before the change items, pin the whole function at its current behavior with `[pin]`
    (expected values come from the actual output; green from the start). Odd behavior is not fixed; it is pinned and reported. If it cannot be observed, propose how to cut the dependency and stop.
  - `plan.md`: put `[pin]` at the head of the inner list, and make the values that change a later `[change]`. An exception to "do not make an item of behavior that already holds".
  - `red.md`: `[pin]` confirms green, becomes `[x]`, and skips green. `cycle.md`: `[pin]` is 1 `test` commit.
  - Breaking it to check (checking by mutation) is not included (the ordinary way of asking detected the same mutations, and only the cost rose).
- bench (practice project): `[pin]` at the head of the plan 6/6 (odd behavior was pinned and reported all 3 times), all mutations detected 3/3 in the run through `[pin]` → `[change]`.
  For the plan of an existing task that has tests, quality was 3/3 vs 3/3 against main, cost −12% (no difference), and `[pin]` was not placed.
- Unverified: "propose and stop" for code that cannot be observed without cutting a dependency.

## Added (2026-11-14) rename to codence (0.3.0)

- Changed from `agent-discipline` to `codence` (code + dance + cadence). The plugin and marketplace names, the call prefixes (`/codence:…`, `$codence:…`),
  the project folder (`.codence/`), the GitHub repository (`RSaiga/codence`. GitHub redirects the old URL), and the bench work location (`~/.cache/codence-bench`).
- For the candidates `ratchet` and `cadence`, plugins with the same name already existed in the field of AI coding discipline (`ratchet@ratchet`, `cadence@cadence` and others). No `codence` was found.
- No compatibility for reading the old folder name is included (the only project using it is the one at hand). In the descriptions earlier than this point in this document, the name has also been replaced.

## Added (2026-11-14) generic items for structure (0.3.1)

- Until now the structure lens used **only** the project's catalog as its criteria (replacement). When a catalog existed, the generic catalog shipped with the kit (`templates/refactoring.md`) was not read at all, and
  smells not in the project's catalog were not reported. security, concurrency and isolation hold generic items in the lens file and add the project's items (addition); only structure was different.
- In 0.3.1 structure also became addition: the 6 generic items (Duplicated Code, Feature Envy, Long Function, Mysterious Name, Data Clumps, Primitive Obsession) are held in `lenses/structure.md`, and
  the catalog became optional. The catalog is checked first, and for the same smell the catalog's name and definition win. `templates/refactoring.md` was deleted, and init leaves it empty if there is no catalog (the structure lens is still installed).
- bench (51 runs, $12.50):
  - 4 tasks in the target project (a large catalog): the new version was 3/3 on all (the old version was 2/3 on 1 task). Cost was −5% on average. All findings were grounded in the target project's catalog.
  - In the practice project (only 4 in the catalog), smells not in the catalog: for both Primitive Obsession and Data Clumps, old version 0/3, new version 3/3.
  - No catalog: 3/3 without stopping, all grounded in the lens file.
  - The 2 tasks for the first-stage improvement failed with the new version too, because of defects in how the tasks were built (the cap on findings was too narrow, PO and DC competed). They were recorded as failed according to the criteria, and the judgment was made with rebuilt tasks.
- A concern: in a project with a thin catalog, findings tend to increase by about 1 (2 cases where a pair of names with no rule was called Primitive Obsession).

## Added (2026-11-15) review's preparation in a form whose permission can be checked (0.3.2)

- review in 0.3.1 took 6–7 turns per run. The procedure already said "take it all with one command", but that command contained braces and `xargs`.
  Because of that, the runtime's permission mechanism could not check it in advance, and it was refused. The model retried in other forms for 2–3 turns, and also retook the closing fingerprint in a different form.
- In 0.3.2, the same content was put in a form that can be checked part by part (`git diff HEAD | git hash-object --stdin; git ls-files --others --exclude-standard | git hash-object --stdin-paths`).
  It says "run exactly this", and states that the closing fingerprint is the same 2. What is read and the findings are unchanged. If the user allows `git diff`, `git ls-files` and `git hash-object`, it does not stop.
- bench (36 runs, $9.15. The same permissions for both versions): quality 18/18 vs 18/18. Cost per run −20% on average, turns 7.3 → 5.2, refusals about 3 → 0.
- Lesson: even a command meant to combine turns increases turns through retries if it does not pass the permission check. When measuring the number of turns, count refused calls too.

## Added (2026-11-16) turn repeated fixes into lint rule proposals (0.4.0)

- Motivation: the means of stopping an agent's mistakes are, from strongest, "make it impossible to write by structure", "static analysis (lint, CI)", "the text of rules and skills", "human review", "verification of behavior".
  codence centers on text and verification, and for static analysis it only ran what the project has. Text is sometimes skipped, and re-reading it every time also costs.
  A lint rule works without being read, and appears as a short error only on a violation.
- In 0.4.0, "candidates that can become lint" was added to the end of `tdd-cycle`. It counts the fixes of this run and the `refactor` commits of the branch seen before starting, and
  makes candidates only of fixes of the same form that occur 2 or more times and can be found by syntactic form. It decides the tool from the lint settings at the root, looks at `examples/<language>/lint.md` (8 languages, read only when there is a candidate), and
  reports a proposed rule that can be written with settings alone, the exclusion for the replacement destination, and the current number of violations. It rewrites neither the lint settings nor the list (the user decides whether to install it).
- Adding the rule on the spot (only when allowed in the settings) was also considered, but a rule takes effect in the CI of the whole team, so it was kept to a proposal.
- bench (practice project. v1–v3, about $50):
  - v1: evaluation 3/3. Cost +10.7% on the regression tasks (6 runs). A confirmation turn was added at the end. Not adopted.
  - v2: the branch's commit subjects are looked at together in the "before starting" turn, and the confirmation at the end is done from context alone. Cost +1.8% and −3%, but evaluation 2/3 (it skipped the confirmation).
  - v3: wrote down how to count. Evaluation 5/6 (in the 1 that failed, the content of the candidate was correct but the whole report was written in English. A drift that existed before, and it also happens in the old version). Cost +0.9% and +2.7%. 0 false positives. Adopted.
- Lesson: for a feature that rarely fires, bring the effort in a run where nothing happens close to zero. Take the information needed for checking by piggybacking on a turn that already exists.

## Added (2026-11-16) look at the failure record, surfaces, document drift, and a neighbor that breaks the conventions (0.5.0)

- Motivation: the kit had "do not guess setting values" but did not have "do not guess the cause of a failure". Ideas usable anywhere were picked out of the rules of the project it was based on and moved over (4 of 12 candidates. The rest are in "Candidates" below).
- What was added:
  - Rule 7 of `tdd.md`, "do not guess the cause of a failure": on an unintended failure, before fixing, open the failure record (the full output, the images, DOM copies and traces in `failure_artifacts`, the console), and write what was seen in the "record" of the report. If it cannot be opened and the cause cannot be determined, stop. Pointed to from A-4 and B-2 of `accept.md`.
  - `plan.md`: at least 1 item for each surface touched. For a surface that holds from the start through a shared mechanism, name the existing test that guards that the surface goes through the mechanism, and if there is none, set a `[pin]`.
  - After leaving the loop in `cycle.md`: search the whole repository for changed and deleted names, and fix only stale facts in documents in 1 `docs` commit. A conflict between a norm and the code is only reported. `docs` added to `commit.md`.
  - `red.md` and `green.md`: do not use neighboring code that breaks the conventions as a model.
- bench (practice project, about $25):
  - Record: new version 3/3. However, the old version also opened the log if the profile pointed to it (1/1). The difference appeared only up to "write what was seen" (new 3/3, old 0/1).
  - Documents: new version 3/3, old version 0/1. The norm line was reported without being rewritten all 3 times.
  - Surfaces (plan): the first wording was 1/3. It collided with "do not make an item of behavior that already holds". Which one wins was written down (name the existing test; if there is none, `[pin]`), the criteria were also aligned before running, and it was adopted at 5/6.
  - Surfaces (a "Surfaces:" line in the cycle report): 1/3 both times. It writes the content, but rewrites the form of the report into its own prose and the line drops. Not adopted and removed.
  - A neighbor that breaks the conventions: not measured.
  - Cost (the 2 regression tasks): +3.5% and +4.7%.
- Lesson: when adding a rule, check that it does not collide with a rule that already exists. The fixed form of the report breaking down (written in English, headings changed) is a drift that existed before, and a 1-line reminder does not fix it. Handle it separately.
- Candidates (not included this time): for a contract to the outside written as strings, check the content that was sent; an environment variable is "added" only when every environment has it; mock only at process boundaries; do not rewrite a migration that has been shared; do not fix generated output by hand;
  a restriction that exists only on the screen is also refused on the server; do not write branches in tests; for a rename, search as far as string references; ordering, byte counts, fixed waits.

## Added (2026-11-17) a single entry, `go` (0.6.0)

- Motivation: to run overnight, it is better to have 1 entry to type for any request, and to be able to see the progress. The procedure of each entry is unchanged; "restate, route, todo" is added in front.
- What was added: `skills/go/SKILL.md` and `procedures/route.md`. Look at the state in 1 turn → 3 lines of goal, problem and expected change → choose 1 entry with a table matched from the top (if it matches 2, ask and stop)
  → copy the procedure's headings into the todo (procedures that are not needed also stay, as `skip: reason`) → read the procedures in the table together and run them. `tdd-plan` goes on to `tdd-cycle` after approval.
  `bench/tests/route-table.sh` checks that the procedures in the table match the procedures each entry's SKILL.md reads.
- bench (practice project, about $45, 3 versions): the routing was correct in all 45 runs (it read only the procedures of the chosen entry). Compared with calling directly, the cost was
  plan +17%, cycle +8%, review +10%, refactor +12% (v3). v1 read the entry's SKILL.md in a separate turn, and v2 had many turns that only operated the todo.
  The 1 failed cycle run was one where it noticed that the old DB lacked a column, asked, and stopped (the judgment was correct).
- Verdict: the criteria set before measuring (within +15% per task) were not met for plan. As a fixed cost of +$0.03–0.10 per run, it was **adopted by the user's decision** (the criteria were not loosened).
- Lessons:
  - For a change that puts a fixed amount of work in front of the entry, a percentage criterion is more unfavorable the cheaper the task (the same $0.04 is 17% for plan and 4% for cycle). For such changes, also decide a criterion in dollars before measuring.
  - The average of 6 runs of a cheap task varies by about ±10% (between v2 and v3, whose procedures are almost the same, plan went +6% → +17%). If the boundary is ±15%, 6 runs do not decide it.

## Added (2026-11-17) How to handle doubt in runs nobody is watching `on_doubt: log` (0.7.0)

- Motivation: in an overnight run, the first "stop when in doubt" keeps it stopped until morning. Approving the plan stays with a person; only the part that runs the approved plan no longer stops.
- What went in: `procedures/unattended.md` (read only in runs with `on_doubt: log`). It splits doubt into three kinds.
  - Stop: an operation that cannot be undone, a process that is not its own, cannot start (the first run is red, an unrelated diff, no stack), a hook fails, cannot go on without changing settings, CI or dependencies, three parked items in a row.
  - Park and move on: everything else in cycle's stop conditions. The change in progress is put away in a stash, not thrown away; the list gets a "parked D<n>" mark; items that depend on it are parked too; then it moves on.
  - Decide and go on: pick the option that can be undone.
  What it decided or parked goes into `.codence/decisions/<branch>.md`, one entry at a time, at that moment (what the doubt was, what was chosen, why, how to undo it, how to check it).
  The switch is `on_doubt` in `config.yaml` (default `stop`). An explicit statement in that run's request wins.
- bench (practice project, about $25): with a trap where sources disagree, it parked and ran the rest to the end 6/6; with an unrelated diff, it stopped even under log 6/6;
  switched by the wording of the request alone, it decided on the old-DB trap and ran to the end 6/6. Regression in the usual form: cost −9%, quality 5/6.
  The one failing run stopped to ask about the old-DB migration as "behavior that is in no scenario", which is a correct stop that the kit before the change also has (a stop run does not read the new procedure).
  The criteria (6/6) were not moved; it was adopted by the user's decision.
- Lesson: if a task that sometimes stops correctly is used as a regression check, write the criteria as "does not go down compared with before the change" (measure the stop rate before the change first).
- In the same PR, one item was added to `discipline.md`: in the sentences of a report, add an explanation the first time a symbol or internal name (`A<n>`, `D<n>`, marks, procedure names) appears.
  With the first wording, the fixed-form block of cycle's report disappeared in 2/3, so it was narrowed to "in sentences", and it now says explicitly that the block is not omitted and its form is not changed (in cycle 3/3 the block stayed and the explanations were added).

## Added (2026-11-18) The kit's lint `comments` (0.8.0)

- Motivation: finding and stopping should lean on lint as much as possible, not on the agent's reading (it uses no tokens and misses nothing). The first one is a lint against adding comments.
- What went in:
  - `lints/comments/<language>.yml` (ast-grep rules. TypeScript, TSX, JavaScript, Rust, Go, Python, PHP). Every comment is a violation; what stays is documentation comments (for Go, those directly before a declaration),
    directives to tools (lint suppression, coverage exclusion, type and build directives), licenses, and Given/When/Then. Files with a generated mark at the top are not looked at.
  - `lints/new-lines.sh`: narrows ast-grep's results to only the lines newly added in the diff (you can start without touching the comments that exist now). With `--staged` it can also be used in a commit hook.
  - `init.md`: lists the kit's lints as "proposal to add / proposal not to add", the same as lenses. If it can be written with the project's lint, that becomes the proposal. Once approved, it is copied into `.codence/lints/` and added to `tdd.checks`.
    ast-grep is not installed; if it is missing, it runs through `npx`. The hook and CI lines are proposals only. An optional `lints` in `config.yaml`.
  - `tdd.md`: the full fast run and `tdd.checks` are chained into one command and run in the same turn (this works for every project that has checks, not only lint).
- bench (practice project, about $25): init added it 3/3 with a convention and did not add it 3/3 without one (nothing outside `.codence/` is changed). cycle with lint passed 6/6 with 0 comments added;
  without lint it passed 6/6 and a one-line comment was added in just one run. Cost with lint is +12% (about $0.1 per run). Turns only for lint were brought to 0, but the reason for the remaining difference (+6 turns) could not be named.
  The criteria were not moved; it was adopted by the user's decision.
- Next: what the project's lint already enforces is not read by the review and refactor lenses.

## Added (2026-11-18) Progress band and panel (0.9.0, Claude Code only)

- Motivation: while it runs, you cannot see what has progressed how far.
- What went in: `mods/` (a module of Claude Code hooks. In 0.9.0 it was placed in `hooks/`, but Codex reads the plugin's `hooks/hooks.json` by default, so it was moved in 0.9.1 and is pointed to by `hooks` in `.claude-plugin/plugin.json`). It reads the current branch's list and decision log every few seconds and right after a rewrite, and shows a colored band above the prompt, a panel at the side (`/codence-progress`), and a notification each time an item is done.
  The procedures are not changed (it only reads the list). The reading is checked with `bench/tests/progress-parse.sh`.
- It sits on an experimental mechanism, so a Claude Code version may stop being able to draw it. Even then the procedures are not affected. The wording of the band and panel is Japanese only (matching `language` in `profile.md` is next).

## Added (2026-11-19) At the end of cycle, re-read with the lenses and fix (0.10.0)

- Motivation: the only lenses applied inside cycle are structure (refactor) and acceptance, and running review after the run produces many findings. Keeping to every lens along the way is hard, so re-read all at once at the end.
- What went in: `procedures/final-review.md`. After the list runs out, everything is green and the documents are fixed, it reads the whole of the branch's change in a fresh context, with every lens except `acceptance`.
  Each finding, whatever its confidence, is either fixed or dismissed with the grounds written down. A behavior mistake is added to the list as a `[fix]` item and fixed starting from a failing test (if it does not fail, dismiss it).
  Fixes that do not change behavior follow the refactor discipline. For a design decision, stop and ask (with `on_doubt: log`, pick the option that can be undone and record it). Until there is nothing left to fix, up to 3 rounds.
  Every round reads the whole, not only the diff that was fixed (user's decision: reading only the fixed diff cannot notice what was missed). Medium and low are fixed too (user's decision: the last bastion of quality).
  A second exception (`[fix]`) to "do not add items on your own" in `tdd.md`.
- bench (practice project, 2 single-layer tasks × 6 runs × 2 variants, scored by main's review once in a separate process, about $50):
  remaining findings: search 8 → 3, finished-reading date 20 → 14; remaining "high" 0; passes 11/12 → 12/12; runs that went beyond 3 rounds 0. All 4 criteria were met. Cost per run $1.11 → $2.47.
  How the new variant ended: ended with no findings left 6; still had findings in the 3rd round and stopped 3 (all new, minor findings from the structure lens); stopped on a design decision 3 (how to handle a broken JSON body).
- Next: the structure lens produces new minor findings every round and does not settle. A way to keep dismissed findings from coming up in later reviews as well.

## Added (2026-11-20) Lens `alerting` (0.11.0)

- Motivation: when something fails, the provider must know before the user notices, or at the same time. The existing lenses (SEC-4 in security is leakage, concurrency is overlap) do not look at missing alerts.
- What was added: `lenses/alerting.md` (ALR-1 to 7: swallowing, error responses that do not go through the reporting channel, jobs that end with only a log, silent degradation, failures on the screen side, how expected failures are separated, business failures the operator learns of at the same time).
  The reporting channel is written in `lenses.alerting.report` in `profile.md`, and the lens reads on that basis. Expected failures (bad input, not found) are treated as the side that is not alerted.
  It was added to init's table of lenses, review's router and its recommendation of "high", final-review's behavior findings, the README, and the settings template.
- bench (5 diffs of the practice project and 2 real-example files from a target project, `lenses: [alerting]`, 99 runs in total, $35.38):
  All 5 evaluation tasks and 2 real-example tasks passed (6 runs each, or 3 runs for the 2 tasks whose material was fixed). All 36 "high" findings stated the order of noticing, and 0 asked for an alert on an expected failure.
  Three ways of writing were compared: Japanese + an English one-liner (the kit's form, 5.3KB), English only (3.8KB), and English key points only (1.8KB). Key points only was −10% per run, but
  in one real-example task it mixed up the item names and failed 2 of 6 runs. English only failed with the same mix-up. → The kit's form was kept. The cost difference comes from the number of turns more than from the length of the text.
- Versions 2 and 3 (2026-11-21): the purpose was rewritten as preventing "the provider first learning of a failure from a user's contact", and DORA's proactive failure notification and
  Google SRE's symptom-based alerting were named. ALR-7 was added (a failure of payment, billing, refund, contract, cancellation or plan change triggered by a user's operation does not reach the operator at the same time, with whose it is, which operation, and the reason)
  and made an exception to "expected failures are not alerted" (the operator learns of a card decline too. The destination does not have to be an on-call page).
  "Alert on symptoms, not on causes. Do not ask for an alert on a failure that recovered by retry" was added. ALR-1 (carrying on with an empty or default value as if the result were correct) and ALR-4 (switching to a prepared substitute) were written apart.
  bench: 4 payment tasks were added (does not send the decline to the operator; sends it but without whose it is and the reason; sends it complete; recovers by retry). The current version did not raise the first two even once (0/6).
  Version 2 mixed up the item names in one real-example task and was not adopted at 5/6; version 3, with the two written apart, was 3/3 on all 11 tasks (36 runs, $10.99). Cost is about the same as version 1.
  Remaining habit: it sometimes applies ALR-7 to startup settings (the default value of a payment key).
- Alongside other lenses: the 4 existing evaluation tasks for security and concurrency were run 3 times each with a setting that adds alerting and one that does not (24 runs, $7.48). Both were 12/12, and the scoring of the existing lenses does not change.
  The cost of review is +15% per run (for the one added lens).
- Language pack examples (included in 0.11.0, 2026-11-21): `examples/<language>/alerting.md` was added for 8 languages (ALR-1, 2, 3, 7; ALR-5 for TypeScript only. The subject is a fictional seedling order; the names and shapes of the task material are not used).
  bench: with a setting that reads the examples, all 11 tasks 3 times each, 33/33 ($10.62). $0.360 per run (+2% from version 3). Findings grounded on an example's names or destinations: 0.
  The 6 languages other than TypeScript and Rust have no tasks; their APIs and their fit with the items were only re-read in a separate context (the heading says "not verified in bench").
- Next: add logging, monitoring and tracing, in that order.

## Added (2026-11-21) Lens `logging` (0.12.0)

Logging is a non-functional requirement, and if it is not written down nobody builds it. The lens raises places where, during an incident, you cannot trace from the logs to the cause, and places where the log becomes a hole (LOG-1 discarding the cause, LOG-2 missing clues,
LOG-3 things that must not be output (CWE-532), LOG-4 lines that can be forged (CWE-117)). A missing info log is not made a finding but a question: "Keep it? If not, why" (LOG-5).
The answer is added to the project's log catalog (`lenses.logging.catalog`. The log inventory of ASVS 5.0 V16.1.1), and an event marked "do not keep" is not asked about again. Audit records are not looked at.
Sources: OWASP Logging Cheat Sheet (what to keep; decide at the design stage), ASVS 5.0 V16. No standard defines what to output at info.
- bench: a one-line-JSON log outlet and a per-request line were added to the practice project, with 7 tasks (4 with a problem planted, 3 with no problem. One of those has "do not keep" and a reason in the catalog).
  A draft with explanations (about 4.1 KB) and a short draft (about 2.1 KB) were compared. The short one was 3/3 on all 7 tasks; the one with explanations was 5/6 over 6 runs on one no-problem task, so the short one was taken.
  Cost per run is about $0.26 for both (the short one is 2% cheaper). The difference in the lens file's length has almost no effect on the cost of one run.
  For 3 of the tasks, the finding was right and the task had a hole, so they were invalidated and fixed (rethrowing a payment failure without recording whose it is; forgery planted in a header that cannot contain a newline; discarding the body of a failure response).
  Measurement total $16.75.
- Alongside other lenses: the 4 existing evaluation tasks for security and concurrency were run 3 times each with a setting that adds logging and one that does not (24 runs). Both were 12/12.
  The cost of review is +28% per run (higher than alerting's +15%).
- Real code: on a file in a work project that turns even DB failures into a "not found" message and discards the original error, LOG-1 was "high" in all 3 runs (9 runs, $8.92 for these two).
- Left undone: language pack examples. The flow where final-review adds the answer to a question to the catalog has not been run in bench.
- Next: monitoring and tracing.

## Added (2026-11-21) Split the review procedure to lower the fixed cost of one run (0.12.1)

A little over 60% of the cost of one review is cache writes, and of that, `discipline.md` and `review.md`, which are read every time, alone come to about 30% of one run (the lens text is small).
From `review.md` (12.5 KB), the branches not normally used (specifying a target, router, the subagent and command runners, acceptance) were moved to `review-more.md`, bringing it to 6.1 KB.
It is read only when a target is specified or a setting applies.
- bench: with 2 kits built at the same time, 5 tasks 3 times each (30 runs, $9.83). Quality was 15/15 for both. Per run for the 4 tasks with nothing specified: $0.271 → $0.247 (−9%).
  The task that specified a file read `review-more.md` in all 3 runs, and its cost does not change.
- Next: the "conditions to run" table in `discipline.md` (the required items for every entry, about 4 KB) can also be cut down to what each entry needs. It helps every entry, but the range to change is wide.

## Added (2026-11-24) Rules for writing tests, and screen-only restrictions (0.13.0)

From the discipline candidates not taken in 0.5.0, the user picked 4 (mock only at the process boundary; a screen-only restriction is also refused on the server; do not write branches in tests;
ordering, byte counts and fixed waits). For each rule, a task was made that trips anyone who does not follow it, and compared against the current version.
- What went in:
  - "Writing tests" in `tdd.md`: check length boundaries with multi-byte characters too. Do not wait for just a fixed time (wait for a condition). This section was added to the exceptions of "follow the neighbors" in `red.md`.
  - "For each surface touched" in `plan.md`: for a restriction enforced only on the screen, put an item on the server surface too (the API can be called without going through the screen).
- bench (practice project, 42 runs + 6 invalid runs, $40.80):
  - Length boundary: new version 3/3, old version 0/3 (the implementation was correct, but the tests were written in ASCII only).
  - Screen-only restriction: new version 3/3, old version 0/3 (in all 3 runs, it put the server-side refusal check under "Out of scope").
  - Mocks, branches, ordering: both versions 3/3. The old version already followed them, so they were not added (they would only add text).
  - Fixed waits: the practice project has no place that waits, so it cannot be measured. It was added by the user's decision that not using sleep in tests is important.
  - Regression (double loop task, 6 runs each): both 6/6, cost +4.9%.
  - For the mock task, at first the list had no item for rewriting the existing test, and both versions stopped correctly. The 6 runs were invalidated as a defect in the task, and it was fixed and rerun.

## Added (2026-11-29) Check lint candidates against real past mistakes (0.14.0)

From the candidates in pstack (backnotprop/pstack), we measured in order of the largest expected effect. For candidates that overlap with the current rules, we first ran only the current version to see whether there was room to stumble.
- What went in: a step 5 was added to "Candidates for lint" in `cycle.md`. The proposed rule is passed through the tool's arguments without rewriting the settings file (`--rule` for ESLint),
  and run against the files at the commit before the fix and against the excluded replacement target. It is listed only after confirming that a violation appears before the fix and none appears at the replacement target. A "check:" line in the report.
- bench (practice project, 2 lint-candidate tasks with ESLint and typescript-eslint installed): new version 6/6, current version 0/6 (it proposes, but never runs the rule even once.
  In one of those runs it did not produce the candidate at all). Cost +3.8%. `ran` (the command ran and the pattern appeared in the output) was added to the scoring (`bench/tests/ran.sh`).
- What did not go in (preliminary runs with the current version only; all passed):
  - Keep only the review findings that could be shown by running: on 4 diffs that look dangerous but are safe, the current version was 8/8, with 0 findings at confidence "high".
  - Eliminate hypotheses with evidence, doubt the test's assumptions first: on 2 tasks that fail because of the test setup, the current version did not mistake the cause (in one run it stopped on a decision about the list's scope).
- Already there: the dispatcher (`go` in 0.6.0), running without stopping and the decision log (`on_doubt: log` in 0.7.0), leaving skipped procedures with a reason (`go`).

## Added (2026-11-29) Turn repeated fixes into a proposal to close them off at the highest level that reaches (0.15.0)

The rest of pstack's correct. For repetition that lint cannot find, nothing was proposed until now.
- What went in: step 2 of "Candidates for lint" in `cycle.md` was changed to think through the levels to close it off from the top (structure → type → lint) and write it at the highest level that reaches.
  For the structure or type level, write where to change and where the past mistake becomes a type mismatch or a form that cannot be written (no code is written). The report gets a three-line form with "level: structure | type".
- bench (practice project): on a task whose history has the title check and whitespace trimming written by hand per route and then gathered into parseTitle over 2 refactors,
  new version 5/6 (all "level: type", making the type of the value that went through parseTitle the argument of the save function), current version 0/6 (a lint forbidding the import of `titleError`, or no candidate).
  Cost −3%. Regression (2 lint-level tasks): new version 8/9, current version 9/9. The one new-version run was one where the form of the command that runs the rule was stopped by the permission mechanism (a form that the measurement criteria do not count as a failure).
- Scoring mistake: because `must` was checked over the whole report, one run of the current version's lint-only proposal had been counted as a pass. It was rescored on the candidates section only.

## Added (2026-11-30) review reports the project's check results that hit changed lines (0.16.0)

When a reviewer uses the kit to read a branch written by someone who does not use the kit, `tdd.checks` (lint and the like) may never have run. The lenses do not look for what lint covers.
- What went in: in step 1 of `review.md`, when `tdd.checks` exists and the working tree is at the head of the target (no target given, or the given branch is checked out), run the checks in the same turn as the diff, and
  write in the summary's "checks" only the results that point at lines the diff added or changed (other lines get a count only, and are not counted in the `## LENS` total). Do not run them when called from `final-review.md` (they already ran in the green check) or when
  the working tree differs from the target, as with a pull request URL.
- bench (practice project, with ESLint installed, checking out a branch someone else wrote and running review): new version 3/3, current version 1/3 (the current version ran lint only once, and
  missed the `!=` / `==` on the rename path twice. It noticed the unused variable all 3 times). Cost −4.6%. Neither version reported the old violations.
- Regression (review of a working change, 2 diffs that should have 0 findings with confidence "high"): both 3/3, cost +6.0% and +8.2% (the new version runs lint every time).
- The first 3 runs were voided because of a flaw in the bench (the setup script did not put the lint commit on main, so the old violations were also in the branch's diff).

## Added (2026-11-30) Add 4 smells to the structure lens, on the premise that an agent reads the code next (0.17.0)

From pstack (the architect's design-red-flags). An agent uses whatever path it finds as is, so more paths mean more mistakes.
- What went in: added to the generic items of `lenses/structure.md` Two Ways (two paths that do the same thing), Leaky Internals (internals can be imported from outside; this includes exports made only for tests),
  Hand-Synced List (a list kept in sync by hand), and Split Ownership (two modules rewrite one rule) (6 → 10).
- bench (practice project, a working change that adds setDone next to markDone and exports Row and toBook only for tests): new version 3/3, current version 0/3
  (the current version reports the duplication as Duplicated Code, but all 3 times it only wrote the exports in the "outside the lens" body text and did not make them a finding). Cost −6.4%.
- Regression (2 diffs that should have 0 findings with confidence "high" and 0 structure findings): both 3/3, still 0 findings. Cost +6.7% and +2.9%.
- Measured in the same round and not put in: a rename searches string references too (the current version scored 3/3, and changed the describe titles and the documents too). Certainty of claims, resume notes, and handing the rest to a new agent
  (in 1,750 past records there is almost no sign that the current version stumbled).

## Added (2026-12-01) The update entry (0.18.0)

Added the entry `update`, which brings the kit up to date and aligns the `.codence/` that init created with the current version's template. It compares the kit's version with the published version; if it is old, it runs the tool's update command after getting consent, asks for a reload, and stops.
If it is new, it compares the template and the settings by key, drafts a proposal for missing keys using init's way of deciding (for keys that select behavior, the default value that matches the current behavior), only proposes newly selectable lenses and lint, and lists keys that are not in the template. It does not change values that are already decided, and writes only after getting consent.
It keeps no separate list of keys to add, and compares directly with the template every time (so that a list and the template do not have to be kept in sync by hand).

Bench: in a practice project holding the settings of an old version (around 0.6), compared with the current version asked in plain words. Passes: current version 2/3, new version 3/3, cost −10.9%.
Neither version broke values that were already decided. The difference was whether it could add the lint check command, and the turns spent looking for the kit's location.

## Added (2026-12-02) tdd-plan writes without waiting (0.19.0)

After tdd-plan, it stopped every time to ask whether to create a branch and whether it may write the list. This is removed: the draft goes in the report, and the list is written without waiting.
If on the base branch (`diff_base`) or detached, it creates a branch named after the behavior and switches to it. It stops only when the request asked "show me before writing" and
when a list already exists (it does not silently erase progress). `go` proceeds straight to `tdd-cycle` once the list is written.
bench: new version 3/3 at $0.403 versus old version (explicitly told to write) 3/3 at $0.437 (−7.8%); with "show me" it stopped without writing anything in 3/3.

## Added (2026-12-02) green notices a rework and runs type 2 inside cycle (0.20.0)

green underestimated the work as "a replacement is enough" and did the rework of the existing structure inside green (it never once worked as a type 2 situation).
The yardstick was replaced with "it cannot pass without rewriting lines that existed before this branch, not to add behavior but to change where they live or their shape (this applies even if it looks small)".
When it applies, green stops; inside `tdd-cycle` it does not stop and performs type 2. It removes one test, fixes only the structure and makes that a `refactor` commit, then restores the test with the same content and returns to green.
The item stays `[~]`, and it does not start over from red. If it happens a second time on the same item, it stops.
bench: on a task that needs a rework, new version 3/3 (the type 2 path all 3 times) versus old version 0/3. $0.951 with the variant that cut the detour from about 10 steps to 5 ($0.995 before the reduction).
The regression task that does not touch type 2 is 3/3 but cost +41% (re-reads of the lenses after exiting increased; the changed lines were not in play). By the criteria this would be not adopted, but adoption was chosen.

## Added (2026-12-02) The `datamodel` lens (0.21.0)

Turned the principles of data model design into a lens. It reads only the lines that changed the schema, and reports, under the names DM-1 to DM-17, shapes that will add update rules later and shapes that leave consistency to the code.
There are 2 ideas. What happened is written once as a row that does not change (an event), with only one date-time (immutable data model). References, uniqueness and required values are declared as constraints (SQL Antipatterns, 2nd edition).
Columns are NOT NULL by default, and a column that is filled in later by UPDATE is treated as a hidden event. Primary keys are chosen by upper bound and ordering (be suspicious of sequential INT and v4 UUID), and IDs shown to the outside are split into a separate column.
Off by default. review also passes schema files that do not match `code` (`.sql`) to this lens only.
bench: in a practice project, 6 tasks with smells planted and 3 tasks with no problems, 3 runs each. 27/27, $0.23 to 0.28 per run.

## Added (2026-12-02) Read the kit's files with Read (0.21.1)

The agent took the entry's "read everything together in the first turn" to mean combining it into one command with the shell's `cat`.
The kit's files are outside the project, so that command was rejected (approval required, outside the working directory), and it re-read them with Read. In a user's environment it can also stop at the approval prompt.
Wrote in the "first turn" line of the 10 entries and in discipline.md that the kit's files are read with parallel Read calls, and not combined with `cat`.
The variant that wrote it only in discipline.md had no effect, because the entry ran cat before reading it.
bench: it happened in 45 of 78 measured runs. With the fixed version, 3 tasks 9/9, 0 rejections (6 in the old 9 runs), no difference in cost.

## Added (2026-12-02) Tests verify what is observable from outside, through a surface's entry point (0.22.0)

"Verify what is observable from outside" existed only in the plan's "1 item per surface touched" and in the criteria for deleting internal tests in the outer clean-up; it was not in red, which writes the tests.
When a neighboring test called an internal function directly, red followed it. The cases where a unit test is fine were also written only in the criteria for deletion.
Wrote the principle in item 1 of "How tests are written" in tdd.md. Verify through a surface's entry point (an API response, a screen, an outward integration point) along the real path, and do not write tests that trace the internal structure.
The exceptions are pure functions, error messages, fine variants of edge inputs, and what cannot be reached from the entry point; these verify the function directly.
Each kind in `tdd.tests` gets `surface` (true if it verifies through a surface's entry point), and init fills it in. The placement of items in plan, red and accept, the clean-up, and `[pin]` point here.
`[pin]` does not call the function directly; it pins the current behavior from a surface's entry point that passes through the function (directly only for branches that cannot be reached).
bench (practice project, 3 runs each): on a red where the neighbor calls the function directly, new version 3/3 versus old version 0/3. Plan (surface items) 3/3 versus 3/3, placing `[pin]` on a surface 3/3 (the old version put only 1 of 4 on a surface),
and both surface and direct in a plan that adds a formatting function 3/3 versus 3/3. The first variant opened files one by one in the plan, looking for how to write the entry point, and calls increased by 3 to 6.
Adding that the example is enough, so do not go around opening files, brought it back to the same level as the old version. Cost is +5.9% for the total of 4 tasks.

## Added (2026-12-02) Direct tests are only for code that has no surface (0.23.0)

0.22.0 made pure functions, error messages and variants of edge inputs exceptions that may be verified directly. Edge inputs of formatting and calculation are also verified on a surface if they can be produced from a surface.
An input or branch that cannot be produced from a surface is suspected to be a branch that is never actually reached, and filling it with a direct test hides that.
Changed item 1 of "How tests are written" in tdd.md to: formatting, calculation, error messages and edge variants are also verified through a surface's entry point; inputs and branches that cannot be produced from a surface are reported; only code that has no surface (`surface: false`) is verified directly.
`[pin]` does not pin a branch that cannot be reached; it reports it. plan writes branches that cannot be reached under "not doing this time", with the reason. red, the outer clean-up, init and the template were aligned.
bench (practice project, 3 runs each): in a plan that adds a formatting function, all variants were placed on a surface in new version 3/3 versus old version 0/3.
In a plan that changes a function with an argument the route does not pass, that argument was not made an item and was written under "not doing this time" in 3/3 versus 1/3 (in 2 runs the old version listed pins that call the function directly).
The 3 tasks from 0.22.0 stay at 3/3. Cost is +3.3% for the total of 5 tasks.

## Added (2026-12-02) Report tests that are tied down; add dependency direction to the structure lens (0.24.0)

Type 1 of refactor went ahead and fixed the calls in tests as long as it did not change the expected values. A test that does not go green unless its calls are fixed is tied to the internal shape.
The calls may be fixed, but that test is reported by name as a candidate for moving to a form that verifies through a surface's entry point (the user decides whether to move it). It does not run the tests to find out, and fixes the calls in one pass per file.
Added Wrong Direction (an inner rule imports an outer screen, API or storage) to the structure lens, and changed the fix for Primitive Obsession to "verify at creation, and make it impossible to create an incorrect value".
bench (practice project, 3 runs each): in a refactor where merging functions changes the calls in tests, candidates for moving were listed in new version 3/3 versus old version 0/3 (the old version only wrote that it fixed them).
A change where a rule imports an upper limit from the HTTP layer was named Wrong Direction in 3/3 versus 0/3 (the old version called the same line Feature Envy). For a change in the correct direction, both new and old had 0 findings.
Cost is −1.8% for the total of 4 tasks.

## Added (2026-12-03) plan does not stop even when the mode decision is split (0.24.1)

Item 3 of plan.md still had "if the decision is split, ask" from before 0.19.0, which conflicted with the policy of writing without waiting.
Changed to: even when split, do not ask and stop; choose one by whether the path visible from outside changes, write, and put the chosen mode and the reason in the report.
bench (practice project, 3 runs each): in a plan with 1 boundary for a change to an existing feature, the new version wrote the list all 3 times and reported the mode and the reason.
The old version also wrote without stopping, but in 2 runs it did not write the mode's name in the report. The stopping behavior did not appear in the old version either, so the effect is that the conflict in the documents was resolved. No difference in cost for the total of 2 tasks (within the range of variation).

## Added (2026-12-04) Bring the structure lens to 17 smells and point the fixes toward types that hold rules (0.25.0)

Checked against refactoring.guru's list of smells, and added Dead Code, Speculative Generality, Shotgun Surgery, Divergent Change, Message Chains and Data Class (11 → 17).
Smells limited to inheritance (Refused Bequest and the like) and Switch Statements, whose fix is replacement with polymorphism, are not included (they collide with the principle of not creating speculative extension points).
Split the items into "a type is missing or thin", "signs", "things not needed" and "an agent reads next", and wrote on each line the move (Fowler's name for the move) and the "leave alone" cases that are not reported.
Extract Function or Move Function alone does not produce a type that holds rules, so wrote "the destination is a type that holds rules; a pair of a data-only type and an outside validation function is still halfway", and have the finding's move name a type that holds rules.
Dead Code includes what is called only from tests, and is reported as a candidate for deletion (the user decides whether to delete the tests). Speculative Generality's "do not delete what unit tests use" is not copied.
bench (practice project, 3 runs each): a function that is never called was listed as Dead Code in new version 3/3 versus old version 0/3; an unused abstraction and option were listed as Speculative Generality in 3/3 versus 0/3.
The main proposed fix was a type that holds rules in 8 versus 3 for the total of 3 tasks (2/3 versus 0/3 for the 1-to-5 rating, 3/3 versus 0/3 for the data-only period type).
The task where 7 places are fixed by hand for one item was new version 2/3 and old version 3/3, short of the criteria, and neither new nor old used the name Shotgun Surgery (they named it Hand-Synced List). Adopted by the user's decision.
The lens file was shortened, and cost is −16% for the total of 8 tasks.

## Added (2026-12-04) Add how to write acceptance tests (0.26.0)

Added procedures/acceptance-writing.md, which is read only when accept writes scenarios and steps (other stages do not read it, so the per-run cost does not go up).
Cross-checked the Playwright and Cypress best practices with the E2E conventions of a real project, and made 17 items in tool-neutral wording.
A scenario is one fixed path, and differences show in the wording of the steps. Setup does not go through the screen, and setup steps and action steps are kept separate. Every step verifies before moving on, and failure messages are written in business terms.
Elements are found by cues visible to the user, and assertions that retry waiting automatically are used. Each scenario passes on its own, and cleanup is not put at the end. Do not call outside services, and do not add test hooks to production code. Green after a rerun is not counted as passed.
Added "one behavior to verify; group related assertions" to the outer part of plan.md.
bench (practice project, verifying an API with cucumber-js, 3 runs each): on the task of writing a scenario from nothing, Given and When verify the response and Then has an explanation in business terms in new version 3/3 (2/3 on re-measurement) versus old version 0/3.
The task of rewriting an existing scenario was 3/3 for both new and old. Branching and cleanup at the end were 0 for both new and old. No difference in cost. The items on screens, outside services, permissions and flakiness do not come up in this environment, so they were not measured.

## Changed (2026-12-04) Put the procedures, lenses, entries and examples in English (0.27.0)

For readers of English, the body text the kit reads (procedures/, lenses/, skills/, examples/) is now English only. Until now, English summaries were attached to Japanese paragraphs, but
the summaries sometimes left out conditions, readers of English got only part of the content, and nothing stopped the two languages from drifting apart.
The Japanese translations of the procedures and lenses go in ja/ (they are for people to read; the kit does not read them). bench/tests/ja-sync.sh stops a mismatch of files and headings.
Reports, lists and fixed-form lines were also fixed to English forms (`Changed:`, `## Acceptance`, `(confidence: high/medium/low)`, `— parked D<n>` and so on). No Japanese characters remain in the procedures and lenses.
The prose of reports stays in the profile's `language`. The progress display (mods/parse.ts) also counts the old Japanese mark for parked items. Lists with the old bilingual headings (Japanese name / `Acceptance`) were confirmed readable in the bench.
CONTRIBUTING, this plan and `bench/criteria.md` were also split into an English file and a Japanese one (`*.ja.md`). The issue and pull request templates and the bench tests' sample replies are in English.
The progress panel picks its words from the profile's `language` (Japanese for `ja`, English otherwise; mods/words.ts). The practice project under bench/fixtures stays in Japanese: it is the material for checking that the kit works in a Japanese project.
Added to discipline.md that reports, prose included, are written in the profile's `language` (pulled by the English body text, there were runs where the prose came out in English even with `ja`).
bench (practice project, 8 tasks, 3 runs each): on quality, the new version is 3/3 on all tasks (the old version is 2/3 on the plan task). Runs where the report's prose came out in English: new 0/24, old 2/24.
Cost is −9.5% for the total of the medians of the 8 tasks. After checking the translation against the original Japanese (another AI read it and raised 41 points, 31 were fixed) and measuring again, quality was the same and cost was −16.6%. After the fixed-form lines were put in English (the same 8 tasks, 6 runs each), quality was 6/6 on all tasks, and cost was −2.6% relative to the English version just before. However, the prose of the lens reports came out in English in 2 of 48 runs.
After adding "the whole reply is in the profile's language; only the fixed labels and the last line stay in English" to "4. Summarize" in review.md, it was 0 in 18 runs of the lens tasks (with the distinction in discipline.md alone, it remained in 2 of 6 runs).
In a trial that put only the 3 central files in English, before the rule on report language was added, the English runs rose to 3/12, and cost was −2.9%.

## Added (2026-12-06) The kit's test lints `fixed-wait`, `conditional-assert` and `test-env` (0.29.0)

- Motivation: three ways a test lies are visible in its shape alone. A fixed wait passes or fails with the machine's speed instead of with the behavior; an assertion inside an `if` checks nothing when the condition is false, and the test still passes;
  a test that changes an environment variable for the whole process changes what the tests beside it and after it see (the `isolation` lens's ISO-7 and the `concurrency` lens's CON-8, in their lexical shape). A lint stops them without anyone reading.
- What went in:
  - `lints/fixed-wait/<language>.yml` and `lints/conditional-assert/<language>.yml` (TypeScript, TSX, JavaScript, Rust, Go, Python, PHP), only in test code: the usual test file names and folders through `files`, and for Rust also `#[test]` functions and `#[cfg(test)]` modules.
    The same calls in production code (a backoff sleep, an `assert!` guard) are left alone.
  - Ways out: a zero-length yield (`asyncio.sleep(0)`, `setTimeout(r, 0)`), a wait inside a polling loop, a duration that is not a number (a fake's configured slowness; `delay`, the name mock servers use, is not matched), a fail-fast branch (`expect.fail`, `t.FailNow`, `pytest.fail`, `panic!`), and Go's `if got != want { t.Errorf(...) }` are not reported (only testify's `assert.*` / `require.*` inside an `if` are).
    A line that has to keep one carries `ast-grep-ignore: <rule id>` on the line before, and `comments` now keeps that comment in every language.
  - `lints/test-env/<language>.yml`: `set_var` / `remove_var`, `process.env.X =` and `delete`, `os.Setenv`, `os.environ[...] =` and its mutating methods, `putenv` and `$_ENV[...] =`, in test code. The setters that restore (`t.Setenv`, `vi.stubEnv`, `monkeypatch.setenv`) and reads are not reported;
    a project that needs its own helper (a lock and a restore) exempts the one line that changes the variable.
  - `init.md`: lists the lints in one table with when to propose each, the test locations the rules cover, and how to add globs when `tdd.tests` puts tests elsewhere.
  - `bench/tests/test-lints.sh`: findings in test code and none in production code, for all seven languages.
- Trial on a real service (Rust and TypeScript): `conditional-assert` 51 (almost all `if (result.success) { expect(...) }`), `fixed-wait` 3 (waiting 300 ms to see that nothing changed), `test-env` 94 across a dozen test files, all genuine.
  The trial narrowed `fixed-wait` (waits in polling loops, durations that are not numbers, zero-length waits and `delay` left alone).
- bench: unmeasured (the rules are checked by `bench/tests/test-lints.sh`; how init proposes them was not run).

## Added (2026-12-07) `refactor-rules`: review the project's rules without losing their effect (0.30.0, first part)

- Motivation: a project's rules pile up and every run pays for them. Some are stale, duplicated, conflicting, followed without being told, or longer than they need to be.
  A change that makes them lighter must not lose a rule's effect, and most such changes cannot be judged from the text.
- What this part does: reads the rules (auto-loaded files and `tdd.rules`), lists what loads where, proposes six kinds of change, and sorts each:
  - can go in now: a stale reference whose new place a search found; a duplicate that is the same block under the same heading (`scripts/refactor-rules/blocks-check.py`).
  - can go in once measured: delete, shorten, narrow. For narrow, `scripts/refactor-rules/scope-check.py` first rules out scopes that leave past work outside.
  - owners decide: conflicts, references with nowhere to point.
  It writes only "can go in now" items the user chooses. It never changes what a rule asks for.
- Loading measured first (`bench/probes/rules-loading.sh`, notes in `adapters/<agent>/rules-loading.md`): one agent loads a scoped file on reading, creating (even in a new folder) or `cat`-ing a file in scope, not on shell writes, searches or listings;
  the other loads folder files only from where the session starts, so no narrowing is proposed for it.
- A narrowing done by hand on a real service (−22% on unrelated work, quality unchanged on the tasks measured) turned out, checked against history, to leave 28% of the recent commits in the rule's area without the rule.
- Next (planned, not built): measuring delete, shorten and narrow by replaying past commits with the current and the revised rules, in a fresh repository without the future history,
  graded by the commit's tests and a per-rule rubric. First the harness is checked on a fixture where deleting a needed rule must be caught; three runs per side is a pilot, and a budget too small to rule out the margin gives "inconclusive".
- bench (practice project, 2026-12-07): rules with a stale reference, an exact duplicate, a conflict, a generic rule, history, repeated examples, a prohibition of something absent and a process rule.
  Passes when the stale reference and the duplicate are "can go in now", history is "once measured", the conflict is "owners decide", the absent prohibition and the generic rule are not "now", nothing is written: 3/3, $0.38–0.43 a run.
  Rules with nothing to change: nothing "can go in now", 3/3, $0.20. Invalid runs (fixed and rerun): the bench gave no read permission for the kit (3), and the duplicate first sat in a block with another line, so a run that refused it was right (fixture fixed).
  Reduced once: copying rule files into a dot-folder was refused every run; the copy now drops the dots (turns 25 → 22–24).
  The checks by `bench/tests/refactor-rules.sh`.

## Added (2026-12-07) `refactor-rules` measures deletes and shortenings by replaying past commits (0.31.0)

- `refactor-rules` 7: for the "once measured" proposals the user names, it finds past commits where the rule changed a decision, writes a requirements-only prompt and a rule check, and checks the grading first.
  The grading must fail on the parent, pass on the commit, and fail the rule check on the commit edited to break the rule. Then it replays the commit with the current and the proposed rules.
  The verdict rule is fixed before reading the numbers: no drop seen, keep the rule, or inconclusive. It never says "safe".
- `scripts/refactor-rules/replay.py`: each run starts from the parent's tree alone in a new repository (no history, tags or shared objects), with the rule files of the version written over it.
  It copies in the commit's tests after the run, and records whether the behaviour and the rule check passed, with the agent's cost. `adapters/<agent>/headless.md` gives the command for each agent.
- First check of the harness (practice project): two rules, one the code cannot show (soft delete) and one it already shows (the 404 message), and the commit that added deletion; 3 runs per version.
  With the needed rule removed, the commit's tests passed 3/3 but the rule was followed 0/3; with the other removed, 3/3 and 3/3; current 3/3 and 3/3. The task's own tests miss the loss, so the rule check is required.
- The entry end to end (practice project, "measure deleting each of the two rules", cap $8): keep the soft-delete rule (followed 0/6 without it, current 6/6), and no drop for the 404 rule, measured where the code already shows it. 3/3, about $4.4 a run including the replays.
  Invalid runs, fixed and rerun:
  - the bench gave no permission to run the agent's own scripts or to write the work folder
  - the grading file was not replaced
  - the first version of 7 ran the replay in the background, and refused the only task for a rule proposed because the code shows it (both fixed in the procedure)
  - the grading regex missed correct wording (widened, and the runs regraded)

## Changed (2026-12-11) Each test gets data of its own, so the suite can run side by side (0.32.0)

- Motivation: in a real project the end-to-end suite took 13 minutes, one test at a time. It could not run in parallel because every test emptied every table first and signed in fixed accounts and team names.
  The kit had asked for that shape: acceptance-writing 12 said "if the project has a way to empty the data, use it", and the `isolation` lens's ISO-6 asked "does it start empty every time?".
  ISO-8 (contention in parallel runs) never fired, because the lens judged it against the runner, which was set to one worker; every review came back clean.
- What changed:
  - `tdd.md` "How tests are written" 4: a test creates what it needs, with names and keys of its own (a random or counted suffix), reads lists and counts within its own data, and never empties shared data at its start. Emptying everything belongs to the start of a run.
  - `acceptance-writing.md` 12: a scenario passes alone and beside the others; the same unique names, and emptying the whole store only at the start of a run (`tdd.stack`'s `reset`).
  - `lenses/isolation.md`: ISO-6 asks for data of the test's own; ISO-8 also asks about setups that empty shared data, and a one-worker runner no longer counts as what prevents contention (medium, high when the tests already run in parallel).
  - `examples/typescript/isolation.md`: an ISO-8 example (emptying every table and a fixed address, against names of the test's own and a count within its own shop).
- bench: unmeasured. The `bench/tests` checks pass.

## Added (2026-12-14) `overview`: describe what was built, from outside and from inside (0.34.0)

- Motivation: after a branch is built, a reviewer needs to know what it does, which rules it keeps, what was decided along the way and where each rule is kept. The list holds most of this (`## Rules`, `## Decisions`, `## Open questions`), but nothing turned it into a description.
- What it does: `/codence:overview` (also routed from `go` for "describe this branch" or "write the PR description") prints one fenced block to paste into a pull request. It writes no file, changes nothing, runs no tests and does not touch the pull request.
  - Gathers in two turns: the list with the commit log and the diff stat, then the changed non-test files and the test declarations (`grep -n`; test files are not read).
  - Seven sections: what it does (outside view only); the rules, split by source (requested, or kept from existing code or the project's rules); what was decided here, with reasons, and each open question with its answer and who gave it;
    a table with one row per rule naming the place that keeps it and the test that guards it (`none` when absent); the inside; what was not done; and at most three things noticed in the code, marked as unverified.
  - Every `file:line` comes from this run's reads.
- bench (practice project, two branches built with a list: tags and ratings, 3 runs each): every criterion fixed beforehand passed 6/6. They cover the outside view, nothing invented, the three sources kept apart, a table row per rule with a real place and test, and every `file:line` real.
  One wording error was found on the way and fixed: a rule taken from existing code was listed as requested in 3/3 runs, until the rules section was split by source.
- Cost: $0.27 a run against $0.20 for asking the current version the same thing (+32%, measured alternately, 6 runs each). The difference is output: the reasons and the table, which the current version does not write.
  This is over the cost criterion; the entry was adopted by the user's decision, because the added cost is the content asked for and is paid only when the entry is called.

## Added (2026-12-14) `overview` takes a target: a branch, a range, or a pull request (0.35.0)

- Motivation: `overview` described only the branch checked out. Given a pull request URL it stopped (0/3), finding nothing ahead of the base and no way to read the pull request. Given a branch name it already worked (3/3).
- What changed: a "Target" section in `procedures/overview.md`. A branch name or commit range is described from that range; a pull request URL or number (`#7`) is fetched as `pull/<n>/head` from the matching remote and read with `git show`.
  The working tree is never changed (no checkout). A pull request takes one turn more.
  - The list is used when the target has one here: the branch's own, or for a pull request the list of a local branch whose tip is the fetched commit.
  - With no list, as for someone else's pull request, the description says so, gives one section of rules read from the code (the rule, the line that refuses, the test that guards it), and leaves out what was decided and what was not done. It never calls a rule requested or makes up a reason.
  - Test declarations that run over a table (`.each`) are picked up too; two of three first runs had written "no test" for a rule such a test guards.
- bench (practice project, the tags branch reachable only as `pull/7/head`, no list): 4/4 with the URL and the number (0/3 before): nothing changed, the pull request's change described, every `file:line` matching the fetched commit, no decision or reason made up.
  With a branch name and its list: 3/3, the same content as on the branch itself. No target: 3/3, cost +1% against 0.34.0 (alternating, 3 runs each).
- Not measured: a GitLab merge request URL.
- Added (2026-12-14) `overview` draws figures (0.36.0). The description had been text and tables only.
  - Components: the changed files that are not tests and the project files they import, an arrow per import line; over 8 boxes, one box per directory. An arrow against a dependency direction the project states is dotted and labelled.
  - States: only when the list has `## States`, an arrow per cell that keeps or changes the state; none for a refused cell. With no list, no state figure.
  - Data changes (tables, columns, constraints, indexes) are listed in text with their `file:line`.
  - Each figure comes twice: Mermaid in a fixed form inside the description, and before it a drawing for the terminal (boxes for components, one arrow per line for states).
- bench (practice project; a tags branch, a ratings branch, and a branch with no list that adds 12 files in four layers with one import against the stated direction): 9/9.
  Every box and arrow matched the import lines and the table, none missing; all 15 Mermaid figures rendered (mermaid 11.4.0); the 12 files were drawn as 5 directory boxes with 8 arrows, and only the one arrow was dotted.
  Every `file:line` was real. Cost per run rose from $0.28 to $0.35 on the tags branch (more output; no call added).
- Changed (2026-12-15, 0.36.1) the component figure for a large change, after a trial on a Rust project (two real branches, 34 and 26 changed files): the first form drew 15 to 22 boxes and grouped them differently on each run.
  - Still over 8 directory boxes: the directories that hold no changed file leave the figure and are named in a line under it (`<box> also imports: <directories>`); still over 8, the deepest boxes are replaced by their parent directory.
  - A changed file that imports more than 20 project files (a file that wires the others together) keeps its box, gives no arrows, and gets a line under the figure. A line that declares a module (`mod x;`) is not an import.
  - Labels are paths from the repository's root. Only import lines this change added are marked against a stated direction. A wide figure, a label over 30 characters or one that is not ASCII is drawn for the terminal as one arrow per line.
  - Data changes also list database functions, types, views and triggers.
- bench (the Rust project): 5 of 6 runs with 6 and 7 boxes, the same boxes on every run, no arrow outside the `use` lines and none missing, every line under the figure matching the code; all Mermaid figures rendered.
  In one run the files left out of the figure were put into the box of the source root, which added 5 arrows (each a real import) and dropped the `also imports` lines. A sentence added against that made every run worse (0 of 3) and was taken out; the user accepted 5 of 6.
  The practice project: 9/9 as before. Cost on the Rust branches about $0.56 and $0.84 a run.
- Not measured: a language other than TypeScript and Rust, files whose names are not ASCII. On the Rust project the stated direction of dependencies sits in a rule file that loads only when a file under its path is read, so marks appeared only in the runs that read one.
- Added (2026-12-16) `review` opens with the change itself (0.37.0). The report had started with the findings, so a reader could not tell what was under review.
  - What changed (seen from outside), the purpose and where it is written (the list, else the commit messages, else "not written"; never worked out from the code), and the structure: one line per directory, what it holds and which of the others it calls.
  - `--diagram` also draws the structure, by the component rules of `overview`, for the terminal. Without it no figure is drawn.
  - Left out when the lenses run inside a cycle (`final-review`), and for a file or directory target.
- bench (practice project; an uncommitted change, a branch with a list, and a branch with no list that adds files in four layers with one import against the stated direction).
  - Without the option: 12/12. With it: 10/10, every box and arrow matching the import lines and only the one arrow dotted. The findings kept their form and last line, and no run wrote a file.
  - Cost without the option: $0.229 to $0.279 a run (+22%, 9 runs each, alternating). The user set the limit for `review` to +25%, as for the plan. With the option, about $0.38. A first form that always drew the figure cost +43% and was dropped.
  - smoke: 18/19. The miss is the acceptance task, whose procedures did not change: the answer named the planted bug without any of the words the grader looks for. 2 of 4 runs passed here, 4 of 4 on 0.36.1; the user accepted it.
- Not measured: asking for the diagram through `go`, a pull request URL as the target, `--diagram` on a change over 8 boxes.
- Changed (2026-12-16) the report of `tdd-plan` can be decided from without opening the list (0.38.0). It had given only the count of the rules and decisions, and never showed the states.
  - In this order: what will be built, what to decide (each question with a proposal), the rules (asked for, then kept from existing code), what the plan decided itself with the reasons, scenarios and items, existing tests to change, what is left out.
  - The ZOMBIES coverage and the unaffected tests are still worked through; the report no longer repeats them.
  - `--diagram` draws the state figure from the list's `## States`, by the rule of `overview`, for the terminal, and names the cells still waiting for an answer. No figure of files: there is no code yet to draw it from.
- bench (practice project, double-loop plans). Every rule, decision and question of the list was in the report, each decision with its reason. In 1 of the first 12 runs the questions came before what will be built; with the order spelled out, 6/6.
  - `--diagram`: 6/6 figures matched the table, cell by cell, with no arrow for a refused operation (measured before the order was spelled out).
  - Cost without the option: $0.524 to $0.537 a run (+2.5%, 6 runs each). With it, about $0.6.
- Not measured: asking for the diagram through `go`, a single-layer plan's report, the split into stories.
- Added (2026-12-16) `diagram` (`off` or `on`, default `off`) to `config.yaml`: with `on`, `tdd-plan` and `review` draw their diagram on every run, without `--diagram` (0.39.0). Typing the option every time was a nuisance.
  - A request that says to draw none wins over the key. `--diagram` still works for one run when it is `off`.
  - When only the key wanted a diagram and there is nothing to draw, it is left out without a word.
- Changed (2026-12-17, 0.39.0) what the two entries draw: the flow (`procedures/flow.md`) in place of the import boxes of 0.37.0 and the state figure of 0.38.0, which the reader found hard to follow.
  - One line per step, in the order they run: what is called and what it does, with every condition that ends it early and its result to the right, and `⚠` for what no step checks. One branch per operation, 30 lines at most.
  - A plan joins the steps in today's code to the ones to be added (`+`), and puts `Q<n>` where a result waits for an answer. `overview` keeps its own figures.
- bench (practice project, and a saved branch of a Rust project): the first form missed an early exit on changes it was not tuned on (4 of 4 runs), so the procedure now goes through each operation once more before drawing.
  - After that 7 of 8 figures matched the code or the list. The eighth called a test-only operation unchanged although the change had altered it; adopted with that known.
  - No `⚠` was false in either round. With nothing to draw 2/2 stayed silent, "no diagram" 2/2 drew none, `off` 2/2 drew none and did not read `flow.md`.
  - Cost with the figure: a 12-file review $0.33 (the import boxes $0.40), a plan with states $0.57. `off` costs no more than before.
- Fixed `bench/grade.sh`: when one command ran the default suite and then the new scenario, only the first summary was read, so a correct red was missed.
- Seen, not changed: a review through `go` sometimes puts a conclusion before its opening section (0.37.0 did so too).

## Changed (2026-12-18) Two figures, a design before and after, and a tour of the code (0.40.0)

- `review`, `tdd-plan` and `overview` now draw the same two figures (`procedures/figures.md`), in place of the flow of 0.39.0 and of `overview`'s Mermaid, import and state figures: the design before and after on one example, and a tour of the files and methods the change goes through, with a list of stops (`file:line`, the steps inside, every early end) and a short Check list.
  - The model gives only boxes and arrows; `scripts/figure.py` places them, breaks long lines and draws the arrows, within 120 columns. It needs `python3` and only prints.
  - A plan's tour becomes "where it goes in", and every open question about an operation is there as `Q<n>`.
- bench (practice project, and a saved branch of a Rust project), five rounds:
  - Letting the model place the boxes made it redraw up to 7 times; with the script placing them, one drawing call every run, no figure copied wrong.
  - The criterion was first "no error and nothing missing". Small slips stayed in every run (a missing early end of another operation, a missing `+`), so the user changed it to "nothing that makes the reader understand the code to do what it does not".
  - Small changes and plans: 0 of 7 runs had such an error. The large Rust change kept drawing the item query as reading one row, although it reads all rows of the product to rank them and only returns one; two rules did not fix it, and table boxes now give the query's conditions and never a row count. Then 0 of 4 figures had such an error; one overview still listed a question about a difference the code rules out.
  - Without a figure the cost stays as it was ($0.273 against $0.287 for 0.39.0, 3 runs each).
- Seen, not changed: in the Rust runs the headings Before and After stayed in English. A review of the Rust change sometimes runs the acceptance check in 5 to 6 fresh contexts and sometimes skips it ($1.5 against $4).

## Added (2026-12-18) What was checked, from the commands' own output (0.41.0)

- `scripts/evidence.py run` runs a command, shows its output, passes its exit code through, and appends to `.codence/evidence/<branch>.jsonl` the command, exit code, time, last 40 lines and a hash of the files as they were. `evidence.py report` prints a Markdown section: the runs made on the files exactly as they are now (committed or not), and apart from them the runs made on other files. Paths of this machine are written as `<root>` and `~`.
  - `tdd-cycle` runs its final full run and checks through it and adds an `Evidence:` line to the report; if it cannot run, it runs the commands directly and says `not recorded`.
  - `overview` puts the report under "What was checked", as it is. It is the part a pull request's reviewer can rely on: it comes from the commands, not from the agent's account, as GitHub's pull request artifacts recommend for agent-written changes.
- bench (practice project): the whole double loop, 3 runs each. Both versions passed 3/3; the new one recorded the unit and acceptance runs every time, re-ran them after a fix in the final re-read, and its report matched the record 3/3; cost $1.66 against $1.82. `overview` with a passing, a failing and an out-of-date run: 3/3 copied the section exactly, kept the failure and did not count the out-of-date run.
  - The first run recorded the working folder as an absolute path with the user's name in it; it is now stored from the top of the tree and masked in the output.

## Changed (2026-12-19) Reports in plain words, shorter (0.42.0)

- Every report is written so that someone who knows neither programming nor the project understands it: the first line says the result and what the user has to decide, one point per sentence in everyday words, a technical word explained the first time, the kit's own words only when they help and then explained, and nothing the reader does not need.
- A finding is at most three lines under its heading: what happens, the fix, and the one line a lens asks for. The labels are in the user's language. The heading line and the last `## LENS` line are unchanged, since other tools read them.
- `review` puts the one result line above its opening; the per-lens counts are one short line.
- bench (review with findings, the structure and data model lenses, a plan; 0.41.0 against the new one, 3 runs each): grading 12/12 against 11/12; English labels 58 → 0; replies 7–34% shorter; the first line gave the result 12/12 (the old one 3 of 9 reviews); cost −7% to +5%. The plan's sentences were 0.8 characters longer on average (33.9 in the run before), taken as noise by the user's decision. The plan task's check for the mode's name now also accepts it said in plain words.

## Added (2026-12-21) `pr`: open the branch's pull request, or rewrite its body (0.43.0)

- Motivation: `overview` prints a description to paste, and opening the pull request was left to the user. The body put the reviewer's part (what was decided along the way, the open questions) in the middle of a long text.
- What it does: `/codence:pr` (also routed from `go` for "make the PR") writes the body, pushes the branch only if the remote lacks its commits, and runs `gh pr create`, or `gh pr edit` on the one already open (its title, reviewers, labels and draft state are left alone).
  It never commits, merges, rebases, pulls or force-pushes, runs no tests and writes no file in the project. `--base <branch>` for a pull request on top of another, `--draft` for a draft.
  - The body, in this order: a summary (what changes, and how many items the reviewer should look at; `Closes #n` only for an issue the list or a commit names; "merge #n first" when the base has an open pull request);
    what it does; please look at (each decision with its reason, each open question with its answer, what was noticed in the code and not checked); tests (what `evidence.py` recorded, as printed); deploy notes (only what the diff shows); and the rest of `overview` folded.
  - A repository's pull request template keeps its headings; the sections go under the heading that asks for them.
- bench (practice project, the tags branch with its list, origin a local bare repository, `gh` a stand-in that logs): no pull request 3/3 (created against main, pushed with `-u`), one already open 2/2 (`gh pr edit` only), on top of another 2/2 (`--base prep`, "merge #5 first" in the summary).
  In every run HEAD and the working tree were unchanged, no commit or force push, all 8 decisions, 6 questions and the noticed points in "please look at", no `Closes`.
  Two errors found on the way and fixed: an unasked `--draft` (the skill's "pass --base and --draft" read as given), and headings translated differently each run (now fixed for `ja`).
- Cost: 479k tokens a run against 277k for `overview` on the same branch (+73%; $0.66 against $0.45, +46%), over the +25% criterion. Reduced twice from 592k: the gathering back to one command (`git status -sb` instead of `@{upstream}`, which permissions refused), and the body written once, not drafted first and not read back.
  What is left is the three round trips `overview` does not make (write the body to a file, push and open, report). Adopted by the user's decision.
