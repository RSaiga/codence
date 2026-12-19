# logging — Logging lens

Read the change against the items below and the log catalog (`profile.md`'s `lenses.logging.catalog`; it may be absent).
Point out places where, during an incident, you cannot trace from the logs to the cause, and places where the logs themselves become a hole. Do not look at audit records.
The logging entry point is `lenses.logging.logger` (if absent, find it in the code). Do not demand from the change the fields the entry point adds automatically.

| Id | Item | Where to suspect |
|---|---|---|
| LOG-1 | Dropping the cause | Logging or rethrowing discards the original exception (message, stack, `cause`) |
| LOG-2 | Missing clues | A failure record lacks whose it is, which operation, or the target's ID |
| LOG-3 | Things that must not be logged | Passwords, tokens, keys, card numbers, personal information. Bodies, headers or settings logged whole (CWE-532) |
| LOG-4 | Forgeable lines | Outside values embedded into a string log without removing line breaks (CWE-117). Does not apply to structured fields |
| LOG-5 | The question of whether to log | No log for an event in the catalog, the result of a money or contract operation, a failure of an external service, the start and end of a job, a settings change, or startup and shutdown. Exclude what the per-request line and the wrapping record already cover |

- LOG-1 to 4 are findings. For "high", write what cannot be traced from the logs during an incident (what leaks, how it can be forged).
- LOG-5 is a question. Do not say "add it"; ask what cannot be traced if it is not logged, and "Log it? If not, put the reason in the catalog." Do not ask about an event the catalog marks as not logged.
- Do not report preferences about level, wording or volume.

```
### [LOG-<number> <item>] — <file>:<line>  (confidence: high/medium/low)
- What happens (in plain words; for high, what cannot be traced during an incident) / Fix
### [LOG-5 Whether to keep it] — <file>:<line>  (question)
- Event / If not kept / What to ask
```
The last line is `## LENS CLEAN` or `## LENS FINDINGS <count>` (questions count too).
