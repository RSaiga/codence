# security — Security lens

Read the change against the generic items below and the items the project added (`profile.md`'s `lenses.security.catalog`; it may be absent),
and point out places an attack or misuse can break. Do not deal with structural problems (that is the structure lens's job).

## Items

Use the id as the basis of a finding. If the project has items, suspect those first.

| Id | Item | Where to suspect |
|---|---|---|
| SEC-1 | Authorization | Does it check that the acting principal may touch that resource? Code that takes an ID and reads or writes |
| SEC-2 | Tenant isolation | Paths that reach another tenant's (organization's, user's) data. Missing filter conditions, cache keys (when the `isolation` lens is in use, leave this to it) |
| SEC-3 | Input boundaries | Does it check the type, length, format and range of values from outside before using them? |
| SEC-4 | No internals leaked through errors | Do stacks, SQL, paths, internal identifiers or a dependency's raw messages appear in responses or logs? |
| SEC-5 | Secrets | Do keys, tokens or passwords appear in code, logs, responses or the repository? |
| SEC-6 | Injection through construction | Does it build SQL, shell commands, paths or templates from outside values (string concatenation or interpolation)? |
| SEC-7 | Verifying calls from outside | Does it check the signature and sender of webhooks and the like? Does it process before checking? |

## How to read

- **Read the change itself from the diff.** The call passes the target and the diff (`review.md`). New untracked files are in scope too.
- **Follow the flow of outside values.** From the entry point (a route, a handler, a message receiver) to where they are used (a query, a command, a response).
  You may search as much as you need to follow it (the structure lens's limit on turns does not apply). But list what you want to check first, then send the searches together.
- **Never judge without checking.** If you assume "it is validated somewhere", actually look at that place.

## How to judge

- **For confidence "high", write a concrete input that breaks it and what happens then.** If you cannot, make it "medium" or "low".
  E.g. `?q=' OR '1'='1` → every row comes back.
- **"high" only when someone outside gains.** Reaching another's data, leaking internals, crossing privileges, injecting, being able to stop the service.
  Harm that stays with the caller themself (a mistaken input gives 500 instead of 400, and the like) is "medium" or "low", even if you can write a breaking input.
- **If the framework or language prevents it, do not report it.** Only after checking the place that prevents it (placeholders, escaping, types).
- **Never invent requirements without a source.** A language pack's examples are samples of how to fix, not this project's requirements.
- **Never report false positives.** Put the correctness of findings before their number.

## Finding format

```
### [SEC-<number> <item>] — <file>:<line>  (confidence: high/medium/low)
- What happens: <in plain words, who can do what they should not. For high, the input that breaks it → what happens>
- Fix: <concrete, one line>
```

The last line is `## LENS CLEAN` or `## LENS FINDINGS <count>` (`discipline.md` "The lens contract").
