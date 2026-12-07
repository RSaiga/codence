# Claude Code — running the agent without a person

Used by `refactor-rules` 7 to replay past work. The command runs inside a throwaway repository the replay script made, so it may skip permission prompts there and nowhere else.

```
claude -p --model <the model you work with> --setting-sources project,local --permission-mode bypassPermissions --no-session-persistence --output-format json
```

- The prompt comes on standard input. The last line of the output is JSON with `total_cost_usd`, which the replay script records.
- `--setting-sources project,local` keeps the user's own rules (`~/.claude`) out, so both versions see only the project's rules.
- Run replays in a folder under home, not under the system temp folder: there no project rule loads at all (`rules-loading.md`).
