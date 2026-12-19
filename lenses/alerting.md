# alerting — Alerting lens

Read the change against the generic items below and the items the project added (`profile.md`'s `lenses.alerting.catalog`; it may be absent),
and point out places where the provider would first learn of a failure from a user's contact (learns late, or never learns). An alert must arrive before the user notices, or at the same time
(DORA's proactive failure notification, Google SRE's symptom-based alerting).

## The reporting path

`profile.md`'s `lenses.alerting.report` describes the project's reporting path (the function that sends to the error-tracking service, the wrappers and exception handlers that send automatically),
that a notification reaches a person from there, and the notification channel the operators watch (if any). Read with this as the premise. Only writing to a log does not reach anyone (it does if `report` says logs raise notifications).
If there is no `report`, look for the reporting path in the code (the initialization of Sentry or the like, the function that sends). If none is found, write one line "no reporting path" in the report, and raise no `ALR` finding with high confidence.

## Items

Use the ids as the basis of a finding. If the project has items, suspect those first.

| Id | Item | Where to suspect |
|---|---|---|
| ALR-1 | Swallowed error | A failure is turned into a default, an empty value or `null`, and processing continues as if the result were correct (an empty `catch`, `.catch(() => …)`, `.ok()`, `unwrap_or_default()`, a discarded `err`). The user sees a strange result not recognizable as a failure, and no report goes out |
| ALR-2 | An error response that bypasses the reporting path | A failure is caught and an error response or message is returned, but the reporting path is not called. Because it was caught, it does not reach the automatic reporting above either |
| ALR-3 | Failures in processing nobody watches | A failure of a job, a scheduled run, a Webhook receiver, a queue consumer, or after retries are used up, is only written to a log |
| ALR-4 | Silent degradation | It switches to a fallback prepared for failure (a stale cache, the previous value, an alternative path, skipping a part) and continues, with no alert. The user sees stale or partial content. Continuing with an empty or default value rather than a prepared fallback is ALR-1 |
| ALR-5 | Failures on the screen side | Error boundaries, communication failures and unhandled Promise rejections only show on the screen and are not sent |
| ALR-6 | Sorting expected from unexpected | An unexpected failure (an outage of a dependency, corrupt data, a state that should be impossible) is treated as an expected one (an input error, not found) and not reported |
| ALR-7 | Business failures operators learn of at the same time | A failure in processing of money, contracts or rights triggered by a user's action (payment, billing, refund, contract, cancellation, plan change) is told to the user but not notified to the operators. Or the notification lacks whose it is (the user, the tenant, the product), which operation, or the reason for the failure. Processing not triggered by a user's action (startup, loading settings) is covered by the other items |

## How to read

- **Read the change itself from the diff.** The caller passes the target and the diff (`review.md`). New untracked files are in scope too.
- **List the places that can fail first.** The I/O the change calls (DB, outside services, files), parsing, jobs. For each failure, trace where it is caught, what the user sees, and whether it reaches the reporting path.
- **Check whether it is sent automatically further up.** If a wrapper, the framework's exception handling or the job platform sends it, do not flag a change that throws without catching. Look at that place.
- You may search as much as tracing needs. List what you want to confirm first, then send the searches together.

## How to judge

- **For confidence high, write the order of noticing.** The failure (an input or an event) → what the user sees → what reaches the provider (nothing, a log only). If you cannot write it, make it medium or low.
  Example: the outside catalog goes down → the user sees "not found" → nothing reaches the provider.
- **High only when the provider has no way to learn before the user's contact.** It arrives but lacks clues, the severity is set wrong, and the like are medium or low (except ALR-7's missing clues).
- **Alert on symptoms, not on causes.** What to alert on is a failure the user sees and a failure that used up its retries. Do not ask for an alert on a single failure a retry recovered from, or on an internal cause (a single timeout, CPU).
- **Do not alert on expected failures.** Not reporting what the user fixes themselves (an input error, not found, no permission, a conflict, a limit) is correct. Do not ask for an alert (too many alerts bury the real ones).
  - **The exception is ALR-7's business.** Even for a failure the user fixes, such as a declined card, the operators learn of it at the same time. The destination need not be an on-call page (the notification channel the operators watch is enough). What to check is whether it arrives at the same time and whether the clues are complete.
    Treat business the project added in `catalog` the same way.
- **Do not invent requirements without a source.** The language pack's examples are samples of how to fix, not requirements of this project.
- **No false positives.** Put the correctness of findings before their number.

## Finding format

Confidence is written high/medium/low.

```
### [ALR-<number> <item>] — <file>:<line>  (confidence: high/medium/low)
- What happens: <in plain words, what fails without anyone being told. For high, the failure → what the user sees → what reaches the provider>
- Fix: <concrete, one line>
```

The last line is `## LENS CLEAN` or `## LENS FINDINGS <count>` (`discipline.md` "The lens contract").
