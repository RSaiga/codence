# lint — Turn written rules into lint rules

A rule written in a document is kept only while someone reads it; a lint rule is kept without anyone reading it. This entry reads the project's rules,
picks the ones a machine can check, writes each as a rule that can go in as it is, runs it, and proposes it. Until the user agrees, write nothing (no file, no commit).

The rules to read: the files the call names, or else the documents in `tdd.rules`. If there are neither, ask which document holds the rules and stop.

## 1. Read

In one turn, read the rule documents, the project's lint configuration at the root (`eslint.config.*`, `.eslintrc*`, `biome.json(c)`, `clippy.toml`, `.golangci.*`, `ruff.toml` / `pyproject.toml` and the like),
`tdd.checks` and `tdd.hooks` with the scripts they run, `.codence/lints/` if it exists, and the source tree's file list.

## 2. Sort each rule

Put every rule of the documents in exactly one of three groups (never drop one silently):
- **Already checked:** a lint rule, a check script, a type or a test already stops it. Name what stops it. Do not propose it again; if what stops it has a gap you can show (files it does not look at, words it mistakes for the pattern), say so in one line.
- **Lint:** it is about a lexical or syntactic pattern you can point at: a call, an import, a property, a global, a shape of syntax, in which files, with which exemptions (the one place allowed to do it, such as the function that wraps it).
  If a type or a structure would make it impossible to write, say so alongside (`cycle.md` "Lint candidates" 2), but still write the lint rule.
- **Not lint:** it needs judgement (naming, what a message says, how much a function does). Say why in one line. Do not offer a rule that only approximates it (a line count for "does one thing").

## 3. Choose where each rule goes

- **The project's lint tool**, if the root has one and it can express the rule with configuration alone: read the kit's `examples/<language>/lint.md` for how.
- **The kit's runner** (`.codence/lints/`, an ast-grep rule in `.codence/lints/project/`), when there is no lint tool, when the tool cannot express it, or when the rule has violations today and the tool would fail on all of them:
  the runner reports only the lines a change adds (`lints/new-lines.sh`), so the rule can go in today and stop new violations while the old ones are fixed when their code is touched.
  The tool to run it: `ast-grep` if installed; if not and node is available, `npx -y -p @ast-grep/cli@0.51.3 ast-grep`. If neither, say how to install it.

## 4. Write each rule out

Write each Lint rule in full, as the text that goes in: the configuration entry with its exemptions, or the ast-grep YAML
(`id`, `language`, `severity: error`, a `message` that names the replacement, `files` and `ignores` for where it applies, `rule`). Never describe a rule in words instead of writing it.

## 5. Run each rule as written

Run every rule without writing it into the project. Keep to these commands: rule text quoted on the command line (`--inline-rules`), a script, `cd` to another directory or a copy of the tree elsewhere each stop for a permission prompt.
- ast-grep: write all the rules, joined by `---`, to one new file outside the project (a temporary directory, not one that contains the project: there `files` and `ignores` are read from that directory and match nothing), and from the root run `<tool> scan --rule <that file> --json=compact .` once.
- ESLint: pass it with `--rule` (and `--no-config-lookup` only if the project's config would get in the way; say so).
Then:
- **Violations now** are what the rule reports, with their places; never a count from grep or from reading.
- **Exemptions:** none of the reports is in an exempted file (the run over the tree shows this; `files` and `ignores` apply only there).
- **It stops something:** for a rule that reports nothing today, pipe lines written to break it, with `printf`, to `<tool> scan --rule <that file> --stdin` (no `--json` with `--stdin`). Standard input has no path, so this checks the pattern, not `files` or `ignores`. Send the lines for all such rules in one command.
If a rule reports what it should not, or stops nothing, fix it and run it again before listing it. If you cannot fix it, move it to Not lint with the reason.

## 6. Report and stop

Write in the profile's `language`; the labels below stay in English, and rules, file names and commands as they are.
```
Rules: <the documents read>
Lint:
- <the rule, quoted or numbered as in the document>
  Where: <tool (config file)> | kit runner (.codence/lints/project/<id>.yml, added lines only)
  Rule: <the text from 4>
  Violations now: <count> (<places, the first few if many>)
  Check: <the command> → <what it reported, exemptions clean, the broken line stopped if it was needed>
Already checked:
- <the rule> — <what stops it> (<the gap, if any>)
Not lint:
- <the rule> — <why>
```
End by asking which rules to put in, and stop here. If the request already says which to put in ("all of them", or by number), that is the user's choice: do not ask, and go on to 7 in the same run.

## 7. Put in what the user chose

Only after the user names the rules:
- **Kit runner:** write each rule to `.codence/lints/project/<id>.yml` and add `project` to `ruleDirs` in `.codence/lints/sgconfig.yml`.
  If `.codence/lints/` does not exist yet, set it up as `init.md` 4 does (copy `lints/new-lines.sh`, write `sgconfig.yml` with `ruleDirs: [project]`, add the `new-lines.sh` line to `tdd.checks`). Add `project` to `lints` in `config.yaml`.
- **The project's tool:** add the entries to its configuration file. If it would now fail on today's violations, say so before writing, and offer the kit runner instead.
Then, in one turn, run the check the rule now sits in (`tdd.checks`, or the tool's command) and see it pass with today's violations left as they are (they are on old lines),
and run the rule over the whole tree again to see it still reports them. Do not fix the violations (that is a change of its own, through `refactor` or TDD) and do not commit.
Report the files written, the two runs, and the violations left.
