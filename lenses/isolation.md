# isolation — Isolation lens

Read the change against the generic items below and the items the project added (`profile.md`'s `lenses.isolation.catalog`; it may be absent),
and point out places where **data mixes**. It mixes with two kinds of others: another tenant's (organization's, user's) data, and another test's data. Structural problems are out of scope.

## Items

Use the ids as the basis of a finding. If the project has items, suspect those first.

| Id | Item | Where to suspect |
|---|---|---|
| ISO-1 | Filtering by tenant | Does processing that reads, writes or deletes look things up by id alone? Does it filter by the calling principal's tenant? |
| ISO-2 | Aggregates and lists across tenants | Do counts, totals, lists, searches or exports count or return the rows of all tenants? |
| ISO-3 | Whether the key contains the tenant | Do the keys of caches, sessions, temporary files and storage locations contain the tenant or the user? |
| ISO-4 | Context of asynchronous processing | Do jobs, events, Webhooks and scheduled runs carry over the tenant they were started for (and not act on all tenants)? |
| ISO-5 | Not leaking existence | Is another tenant's resource answered with the same response as "does not exist" (404 or the like)? Does it reveal existence by answering "no permission"? |
| ISO-6 | Independence of test data | Does a test rely on rows or ids other tests created, or on the order tests run in? Does it create what it needs inside itself, with names and keys of its own, and read lists and counts only within its own data? |
| ISO-7 | Shared state a test changes and does not restore | Does a test hand environment variables, time, module variables, files or singletons on to the next test while still changed? |
| ISO-8 | Contention in parallel test runs | Would tests running side by side contend for the same DB rows, ports, file names or fixed ids (a fixed email address or tenant name)? Does a test empty shared data (every table) in its setup? |

When this lens is in use, it handles `security`'s SEC-2 (tenant isolation) and `concurrency`'s CON-8 (parallel test runs).

## How to read

- **Read the change itself from the diff.** New untracked files (new tests and the like) are in scope too.
- **Trace the flow of the tenant.** Does the principal decided at the entry point (the logged-in user, the organization) reach the queries, the cache keys and the job arguments?
  Before assuming a common mechanism (middleware, a repository base, row-level constraints) filters, look at that place.
- **For tests, list what is shared first.** Look at the DB rows, environment variables, time, files and module variables the test reads or writes, and their setup and cleanup.
- You may search as much as tracing needs. List what you want to confirm first, then send the searches together.

## How to judge

- **For confidence high, write the concrete steps by which data mixes.** For tenants: "a user of tenant A specifies tenant B's id and gets B's row".
  For tests: "when test X runs first, test Y counts the rows X created and fails" (show that the result changes with order or parallelism). If you cannot write them, medium or low.
- **High only when data actually mixes.** A filter written differently from your taste, redundant cleanup and the like are medium or low.
- **If a common mechanism or the runtime prevents it, do not flag.** Only after confirming the place that prevents it (row-level constraints, a per-test transaction rollback, a per-test DB).
- **Running one test at a time does not prevent ISO-8.** A runner set to one worker or no file parallelism hides the contention; it is what keeps the suite from running in parallel.
  Judge ISO-8 as if the tests ran side by side: flag fixed names and keys a new test shares with others, and a setup that empties shared data. Medium, or high when the tests already run in parallel.
- **Do not invent requirements without a source.** In a project with no concept of tenants, do not apply ISO-1 to ISO-5.
- **No false positives.**

## Finding format

Confidence is written high/medium/low.

```
### [ISO-<number> <item>] — <file>:<line>  (confidence: high/medium/low)
- What happens: <in plain words, whose data reaches whom. For high, the steps joined with →>
- Fix: <concrete, one line>
```

The last line is `## LENS CLEAN` or `## LENS FINDINGS <count>` (`discipline.md` "The lens contract").
