# Ruby — Lint examples

How to write it when you stop a repeated fix with lint configuration alone. `cycle.md` "Lint candidates" reads this only when there is a candidate.

**Choose the tool:** `.rubocop.yml` (RuboCop).

RuboCop has no generic cop that bans an arbitrary method call through configuration alone. There are two ways to stop it, and neither is configuration alone.

- **When an existing cop fits:** rubocop-rails' `Rails/TimeZone` (stops `Time.now`), `Rails/Date`, and so on. If the project has rubocop-rails installed, enabling it in `.rubocop.yml` is enough.
- **When none fits:** a custom cop (Ruby code) is needed. Write that it cannot be done with configuration alone, and leave whether to build one to the user.

```yaml
# .rubocop.yml (when rubocop-rails is present) — take the time with a time zone
plugins:        # older versions: require:
  - rubocop-rails
Rails/TimeZone:
  Enabled: true
  EnforcedStyle: strict
```
