# Go — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Pick the tool:** golangci-lint. The configuration is `.golangci.yml`. If it starts with `version: "2"` it is v2; otherwise v1 (the syntax differs).

| linter | What it stops |
|---|---|
| `forbidigo` | Identifier shapes (regular expressions): calls to a specific function |
| `depguard` | Package imports |

```yaml
# .golangci.yml (v2) — take the time from the clock package
version: "2"
linters:
  enable: [forbidigo, depguard]
  settings:
    forbidigo:
      forbid:
        - pattern: '^time\.Now$'
          msg: Use clock.Now()
    depguard:
      rules:
        main:
          deny:
            - pkg: github.com/pkg/errors
              desc: Use the standard errors package
  exclusions:
    rules:
      # Exempt the replacement itself
      - path: internal/clock/
        linters: [forbidigo]
```

- In v1, the settings go under `linters-settings:`, the pattern key is `p:`, and exclusions go in `issues.exclude-rules`.
