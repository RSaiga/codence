# Contributing

**English** · [日本語](CONTRIBUTING.ja.md)

Issues and pull requests are welcome, in English or Japanese.

## Issues

- **Bug**: which entry you invoked, what you expected, and what happened. The tool you used (Claude Code / Codex) and its version, and the relevant parts of `profile.md` and `config.yaml`.
- **Proposal**: start with the problem you have (what actually happened). Your idea for a fix comes after.

## Pull requests

1. One purpose per pull request. If you change a procedure (`procedures/`) or a lens (`lenses/`), say what changes and why.
2. `bench/tests/*.sh` must pass (they also run in GitHub Actions).
   ```
   bench/tests/flow.sh          # end-to-end check of run.sh with a fake CLI
   bench/tests/figure.sh        # the figure script: alignment, arrows, labels, refusals, random figures
   bench/tests/tdd-order.sh     # the TDD order grader
   bench/tests/outer-order.sh   # the outer-loop order grader
   bench/tests/subagent-must.sh # grading what a fresh-context lens returned
   bench/tests/readme-sync.sh   # the English and Japanese READMEs match in sections, entries and lenses
   bench/tests/test-lints.sh    # the kit's test lints report fixed waits, assertions inside an if and environment changes in test code only
   bench/tests/refactor-rules.sh  # refactor-rules refuses a narrower scope that leaves past work outside and a rewrite that loses a rule block; replays see no future history
   bench/tests/examples-list.sh # the lenses review.md lists as having examples match the language-pack files
   bench/tests/ja-sync.sh       # the Japanese translations under ja/ match the English files and headings
   bench/codex-stream.py        # converts Codex output into the form the grader reads (when running the bench with Codex)
   bench/summary.py             # per task and version: cost (mean, median, min, max) next to the four token counts
   bench/tests/evidence.sh      # the evidence recorder keeps exit codes and output, and counts a run only while the files are the same
   bench/tests/summary.sh       # the summary groups runs and shows the token counts
   bench/fixtures/              # a practice project for checking the outer-loop stages
   ```
3. If you change how a procedure or lens behaves, include bench results. The adoption rule is in `bench/criteria.md` (adopt when results do not drop and cost goes down, or when it gets simpler at the same cost).
   If a change is unmeasured, say so.
4. Do not write tool names or local paths in the bodies (`procedures/`, `lenses/`, `examples/`, `templates/`, and the entries' bodies).
   Write examples in a fictional domain; never name real organizations, products or people.
5. Write the bodies (procedures, lenses, entries, examples) in English. English is the only text the kit reads. Procedures and lenses have a Japanese translation for people under `ja/`; update it in the same change as the English (`bench/tests/ja-sync.sh` catches missing files and mismatched headings).
   The README is split into `README.md` (English) and `README.ja.md` (Japanese), this guide into `CONTRIBUTING.md` and `CONTRIBUTING.ja.md`, the plan into `PLAN.md` and `PLAN.ja.md`, and the adoption criteria into `bench/criteria.md` and `bench/criteria.ja.md`; change both in the same change (`bench/tests/readme-sync.sh` catches mismatched sections, entries and lenses in the README).

## Versions

When you change procedures, lenses or entries, bump `version` in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json`.
