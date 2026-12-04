# Java — Alerting examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
They read the same way in Kotlin. `Sentry` stands in for the project's reporting path (`lenses.alerting.report`).

## ALR-1 Swallowed error
```java
// ❌ Turns the failure into an empty list (the user sees "No delivery dates available", and no report goes out)
List<Slot> slots;
try { slots = slotClient.fetch(shopId); } catch (Exception e) { slots = List.of(); }
// ✅ Do not catch; let it throw (the exception handling reports it, and the user sees an error)
List<Slot> slots = slotClient.fetch(shopId);
```

## ALR-2 An error response that bypasses the reporting path
```java
// ❌ The exception handler only returns 500 (because it caught the exception, the automatic report never sees it)
@ExceptionHandler(Exception.class)
ResponseEntity<String> handle(Exception e) { log.error("order failed", e); return ResponseEntity.status(500).body("We could not accept your order"); }
// ✅ Send it to the reporting path before returning the response
@ExceptionHandler(Exception.class)
ResponseEntity<String> handle(Exception e) { Sentry.captureException(e); return ResponseEntity.status(500).body("We could not accept your order"); }
```

## ALR-3 Failures in processing nobody watches
```java
// ❌ A scheduled job's failure only stays in the log
@Scheduled(cron = "0 0 3 * * *")
void readyMails() { try { mailer.sendReady(); } catch (Exception e) { log.error("ready mails failed", e); } }
// ✅ Send the failure with the job's name
@Scheduled(cron = "0 0 3 * * *")
void readyMails() { try { mailer.sendReady(); } catch (Exception e) { Sentry.captureException(e, scope -> scope.setTag("job", "ready-mails")); } }
```

## ALR-7 Business failures operators learn of at the same time
```java
// ❌ Only tells the user the refund failed (the operators learn of it from a support inquiry)
catch (PaymentException e) { return ResponseEntity.status(502).body("We could not refund your order. Please try again later"); }
// ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
catch (PaymentException e) {
    Sentry.captureException(e, scope -> {
        scope.setLevel(SentryLevel.WARNING);
        scope.setTag("operation", "refund"); scope.setTag("shop_id", shopId); scope.setTag("customer_id", customerId); scope.setTag("order_id", orderId);
        scope.setExtra("reason", e.getCode());
    });
    return ResponseEntity.status(502).body("We could not refund your order. Please try again later");
}
```
