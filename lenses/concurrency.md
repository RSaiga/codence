# concurrency — Concurrency lens

Read the change against the generic items below and the items the project added (`profile.md`'s `lenses.concurrency.catalog`; it may be absent),
and point out places that break when things running at the same time (requests, workers, instances, tests) overlap. Structural problems are out of scope.

## Items

Use the ids as the basis of a finding. If the project has items, suspect those first.

| Id | Item | Where to suspect |
|---|---|---|
| CON-1 | A race between checking and acting | Can another request cut in between reading and deciding, and writing (`await`, I/O, outside a lock)? |
| CON-2 | Idempotency | When the same request comes twice through a Webhook, a retry or a double click, does it take effect twice? |
| CON-3 | Transaction scope and isolation | Are writes that must hold together in separate transactions or outside the scope? Is the isolation level enough? |
| CON-4 | Multiple instances | Do in-process caches, scheduled runs or local files disagree when instances increase? |
| CON-5 | State shared across the process | Are module variables, singletons or environment variables used as the place for per-request values? |
| CON-6 | Interruption midway | When asynchronous processing stops midway, is a half-done state left behind? |
| CON-7 | Last write wins | With simultaneous updates, does one side's change silently vanish (overwriting without checking the version read)? |
| CON-8 | Parallel test runs | Do results change when tests run side by side, through what they share (DB rows, environment variables, files, time)? (When the `isolation` lens is in use, leave this to it.) |

Language safety (memory safety, types) does not prevent logical races.

## How to read

- **Read the change itself from the diff.** New untracked files are in scope too.
- **List what is shared first.** What the change reads or writes that outlives a request (DB rows, module variables, caches, files, outside services).
  For each, look at where it is read, where it is written, and the interruption points between them (`await`, I/O, another transaction).
- You may search as much as tracing needs. List what you want to confirm first, then send the searches together.
- **Do not judge without checking.** Before assuming "it is locked" or "it is one transaction", look at that place.

## How to judge

- **For confidence high, write the order in which it breaks.** Line up the steps of two requests (or processes), and show where a cut-in causes what. If you cannot write it, make it medium or low.
  Example: request A reads unread → request B reads unread → A adds 1 to the count → B adds 1 to the count → one book counted as 2.
- **High only when the cause of breaking is "things running at the same time overlapping" or "shared state that outlives a request".**
  Shared state means module variables, in-process caches, singletons and the like (even if requests come one at a time in order, it is high if a previous request's value leaks into the next).
  A missing step in processing, such as an entry point that forgets to add to a count, breaks regardless of timing or shared state, so it is not a concurrency problem. Only touch on it as medium or low.
- **If the runtime serializes the work, do not flag.** For example, purely synchronous processing with no interruption points. Only after confirming the evidence that it serializes.
- **Do not invent requirements without a source.** The language pack's examples are samples of how to fix, not requirements of this project.
- **No false positives.**

## Finding format

Confidence is written high/medium/low.

```
### [CON-<number> <item>] — <file>:<line>  (confidence: high/medium/low)
- What happens: <in plain words, what goes wrong when two things happen at once. For high, the steps joined with →>
- Fix: <concrete, one line>
```

The last line is `## LENS CLEAN` or `## LENS FINDINGS <count>` (`discipline.md` "The lens contract").
