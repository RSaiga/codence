# Rust — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Pick the tool:** clippy. The configuration is `clippy.toml` / `.clippy.toml` at the root (or in the crate).

| Setting | What it stops |
|---|---|
| `disallowed-methods` | Calls to functions and methods (by path) |
| `disallowed-types` | Use of a type |
| `disallowed-macros` | Calls to a macro |

```toml
# clippy.toml — take the time from crate::clock
disallowed-methods = [
  { path = "chrono::Utc::now", reason = "Use crate::clock::now()" },
]
disallowed-types = [
  { path = "std::collections::HashMap", reason = "Order matters here, so use IndexMap" },
]
disallowed-macros = [
  { path = "std::println", reason = "Use tracing" },
]
```

- These are warnings by default. If CI runs with `-D warnings`, they fail it. Check whether the way they are run (`tdd.checks` or `tdd.hooks`) stops on warnings, and write accordingly.
- Exempt the replacement itself by putting `#[allow(clippy::disallowed_methods)]` on that function.
