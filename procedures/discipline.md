# discipline — Shared discipline

Every entry reads this first. If a condition below is not met, stop before going further.

**Batch independent reads and commands into one turn.** Every turn re-reads the whole context so far.
Read the kit's files (procedures, lenses, examples) with Read; when there are several, put the Reads in the same turn.
Never batch them with shell `cat`: they sit outside the project, and the shell stops to ask for permission.

**Read as little as you can.** To find a place, narrow it with a search (grep or the like) first and open only the files you need.
To check the surroundings, a search with a few lines of context is usually enough.
Opening a file can pull in the project's rules scoped to that folder. Never re-read a rule or procedure you have already read.

**Write everything the user reads in the profile's `language`**: the short lines you write between tool calls (what you found, what you do next), every question, and every report, all of their prose (`ja` means Japanese), even though this kit, the lens answers and the tools' output are in English. A line between tool calls is no exception, and an earlier line written in another language is no reason to go on in it. Only the lines other tools read stay in English exactly as the procedures write them: a finding's heading line (`### [SEC-1 <item>] — <file>:<line>  (confidence: high)`), the last `## LENS …` line, and the fixed lines of a report form (such as `Done:`). The labels inside a finding (`What happens:`, `Fix:` and the like) are written in the profile's `language`, as is everything you fill in.

**In report prose, never use a symbol or internal name without saying what it is.** The first time a sentence mentions a scenario `A<n>`,
a decision `D<n>`, an item mark, or a procedure or file name, add a short note on what it is (e.g. "A2 (the scenario that counts a book
finished when no date is sent)"). Write the report's fixed forms that a procedure prescribes (lines in a code block, lines such as "Done:")
in full and unchanged; put explanations in the prose outside them.

**Write every report so that someone who knows neither programming nor this project understands it, and keep it short.**
- The first line says the result and what the user has to decide, if anything (e.g. "Two problems found. One needs your decision: …"). Details come after, only as much as the user needs to act.
- One point per sentence, in short sentences and everyday words. When a technical word is needed, say the first time what it does ("an index (a lookup table that makes searching faster)").
  Prefer everyday words to the kit's own working words (entry, lens, surface, single layer, double loop, the item marks). Use one only when it helps, and then say what it means.
- Say what happens and what to do first; file names and line numbers come after, as places to look.
- Cut whatever does not help the reader act: no restating, no list of what went as expected, no background the user did not ask for. Shorter is better when nothing needed is lost.

## Activation

1. **Find the project root.** It is the output of `git rev-parse --show-toplevel`; outside Git, the current directory.
   Use the root's settings even when called from a subdirectory. In a worktree, use that worktree's root.
2. **Read `<root>/.codence/profile.md`.** If it is missing, say "this project is not set up yet; `init` sets it up" and stop.
3. **Read `<root>/.codence/config.yaml`.** If it is missing, stop as in 2.
4. **Check the required keys.** If a key is missing or its value cannot be read, name **the file and the key** and stop. Never fill it in by guessing.

| File | Required key | Value | Needed by |
|---|---|---|---|
| `profile.md` (leading YAML) | `language` | language of the reports (e.g. `ja`, `en`) | all |
| | `diff_base` | the branch diffs are taken against | all |
| | `code` | list of patterns counted as implementation files | all |
| | `lenses.<lens>.catalog` | for each lens listed in `config.yaml`'s `lenses`, the file holding its criteria (relative to the root). **Optional, the one row here that is:** a lens with no entry in `profile.md`, or with an empty value, has no catalog to read (the generic items live in the lens file). Never stop for that. `acceptance` needs none (its criteria are the scenario's source) | all |
| | `tdd.suites` | the list of test suites (`tdd.md` "Project facts") | the TDD entries, `refactor` |
| `config.yaml` | `runner` | `inline`, `subagent` or `command` (`review-more.md` "Fresh-context runners"). `subagent` optionally takes `runner_mode` (`parallel` or `combined`, default `parallel`) and `runner_model`; `command` requires `runner_command` (an argument array) and optionally takes `runner_mode` | all |
| | `lenses` | the lenses in use (`structure`, `acceptance`, `security`, `concurrency`, `isolation`, `alerting`, `logging`, `datamodel`). `[]` means none (`review` says there are no lenses and stops). `acceptance` always runs in a fresh context, whatever `runner` says | all |
| | `commit` | `never` / `on-request` / `on-green` | all |
| | `commit_language` | language of commit messages (e.g. `ja`, `en`) | the TDD entries |

Optional keys: the profile's `examples` (a language pack name or a list of them: `typescript`, `rust`, `go`, `python`, `java`, `php`, `ruby`, `csharp`, `none`);
in `config.yaml`, `backlog` (`file` or `none`, default `none`; `plan.md` "Split into stories"), `router` (`none` or `inert`, default `none`; `review-more.md` "Route"),
`commit_style` (`conventional` or `history`, default `conventional`; `commit.md`), `second_opinion_commands` (a list of argument arrays: the other AIs `--second` may use; `second-opinion.md`),
`lints` (the lints installed: the kit's `comments`, `fixed-wait`, `conditional-assert` and `test-env`, and `project` for the project's own rules in `.codence/lints/project/`; default empty. They live in `.codence/lints/` and run from `tdd.checks` on added lines only; `init.md`, `lint.md`),
`on_doubt` (`stop` or `log`, default `stop`; used only by `tdd-cycle`. A request that explicitly says to keep going without stopping, such as "don't stop" or "until morning", means `log`;
"stop if in doubt" means `stop` (precedence 1); `unattended.md`),
`diagram` (`off` or `on`, default `off`; used only by `tdd-plan` and `review`. A diagram is **wanted** when the call has `--diagram`, the request asks for a diagram or a figure, or the key is `on`;
a request that says to draw none, such as "no diagram", means it is not, whatever the key says (precedence 1)). Language packs (the kit's `examples/`) default to `none` when absent.

The prose after the profile's YAML is free-form notes about this project. Read it when a procedure tells you to.

## Precedence

1. The user's instruction in the moment
2. `config.yaml`
3. Project rules (what `profile.md` points to)
4. This kit's discipline

## The lens contract

- **Read only.** While running a lens, write no files. Do not change Git state (branch, index, commits, stash). Run no command that writes.
- **If the criteria file is loaded automatically, do not open it yourself.** When `lenses.<lens>.catalog_auto_loaded: true`,
  open one of the changed files first (you will read it anyway, and opening it loads the catalog). Open the catalog only if it is still not in context after that.
- **Fix the return format.** Write findings with the heading form the lens prescribes, and make the last line `## LENS CLEAN` (no findings) or `## LENS FINDINGS <count>`.
  Under the heading, at most three lines, each in plain words for someone who does not program: what happens (who sees what go wrong), the fix, and the one more line the lens asks for, if any.
  `acceptance` adds `## LENS UNVERIFIED <count>` and `## LENS STOPPED` (`lenses/acceptance.md`).
- Write the report in the profile's `language`.
