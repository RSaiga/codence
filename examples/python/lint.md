# Python — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Choose the tool:** Ruff, if there is `[tool.ruff]` in `pyproject.toml` or a `ruff.toml`.

| Rule | What it stops |
|---|---|
| `TID251` (banned-api) | Imports of and references to modules or functions (by path, like `"datetime.datetime.now"`) |

```toml
# pyproject.toml — take the time from app.clock
[tool.ruff.lint]
extend-select = ["TID251"]

[tool.ruff.lint.flake8-tidy-imports.banned-api]
"datetime.datetime.now".msg = "Use app.clock.now()"
"requests".msg = "Use httpx"

# Exempt the replacement itself
[tool.ruff.lint.per-file-ignores]
"app/clock.py" = ["TID251"]
```

- In a project that already writes `select`, add with `extend-select` (rewriting `select` drops the other rules).
