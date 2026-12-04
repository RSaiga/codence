# Rust — Alerting examples

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.
`sentry` stands in for the project's reporting path (`lenses.alerting.report`). If the project has its own path, use that.

## ALR-1 Swallowed error
```rust
// ❌ Turns a database failure into an empty list (the user sees "No delivery dates available", and nothing is reported)
let slots = repo.delivery_slots(shop_id).await.unwrap_or_default();
// ✅ Return it with ? (the error type goes through the reporting path)
let slots = repo.delivery_slots(shop_id).await?;
```

## ALR-2 An error response that bypasses the reporting path
```rust
// ❌ Catches and only returns a 500 (it stays in the log, but reaches no one)
Err(e) => { tracing::warn!(error = ?e, "order failed"); HttpResponse::InternalServerError().body("We could not take your order") }
// ✅ Send it to the reporting path before returning the response
Err(e) => { sentry::capture_error(&e); HttpResponse::InternalServerError().body("We could not take your order") }
```

## ALR-3 Failures in processing nobody watches
```rust
// ❌ Discards the scheduled job's failure
tokio::spawn(async move { loop { interval.tick().await; let _ = send_ready_mails(&pool).await; } });
// ✅ Send the failure with the job's name
tokio::spawn(async move { loop { interval.tick().await;
    if let Err(e) = send_ready_mails(&pool).await {
        sentry::with_scope(|s| s.set_tag("job", "ready-mails"), || sentry::capture_error(&e));
    }
} });
```

## ALR-7 Business failures operators learn of at the same time
```rust
// ❌ Only tells the user the refund failed (the operators find out from a support inquiry)
Err(e) => HttpResponse::BadGateway().body("We could not refund you. Please try again later")
// ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
Err(e) => {
    sentry::with_scope(|s| {
        s.set_level(Some(sentry::Level::Warning));
        s.set_tag("operation", "refund"); s.set_tag("shop_id", shop_id); s.set_tag("customer_id", customer_id); s.set_tag("order_id", order_id);
    }, || sentry::capture_error(&e));
    HttpResponse::BadGateway().body("We could not refund you. Please try again later")
}
```
