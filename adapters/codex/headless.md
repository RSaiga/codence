# Codex — running the agent without a person

Used by `refactor-rules` 7 to replay past work, inside a throwaway repository the replay script made.

```
codex exec --sandbox workspace-write --skip-git-repo-check --json -
```

- The prompt comes on standard input (`-`). The output does not report a cost; compare token counts from the `turn.completed` events instead.
- Codex loads `AGENTS.md` only from the repository root down to where it starts (`rules-loading.md`), so replays compare deletes and shortenings, never narrowing.
