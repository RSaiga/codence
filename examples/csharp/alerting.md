# C# — Alerting examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
`SentrySdk` stands in for the project's reporting path (`lenses.alerting.report`). If the project has its own path, use that.

## ALR-1 Swallowed error
```csharp
// ❌ Turns the failure into an empty list (the user sees "No delivery dates available", and no report goes out)
List<Slot> slots;
try { slots = await slotClient.FetchAsync(shopId); } catch { slots = []; }
// ✅ Do not catch; let it throw (the exception-handling middleware reports it, and the user sees an error)
var slots = await slotClient.FetchAsync(shopId);
```

## ALR-2 An error response that bypasses the reporting path
```csharp
// ❌ Catches and only returns 500 (because it caught the exception, the automatic report never sees it)
catch (Exception e) { logger.LogError(e, "order failed"); return Results.Problem("We could not accept your order"); }
// ✅ Send it to the reporting path before returning the response
catch (Exception e) { SentrySdk.CaptureException(e); return Results.Problem("We could not accept your order"); }
```

## ALR-3 Failures in processing nobody watches
```csharp
// ❌ A background service's failure only stays in the log
protected override async Task ExecuteAsync(CancellationToken ct) {
    while (!ct.IsCancellationRequested) { try { await SendReadyMailsAsync(ct); } catch (Exception e) { logger.LogWarning(e, "ready mails failed"); } await Task.Delay(TimeSpan.FromHours(24), ct); }
}
// ✅ Send the failure with the job's name
catch (Exception e) { SentrySdk.CaptureException(e, scope => scope.SetTag("job", "ready-mails")); }
```

## ALR-7 Business failures operators learn of at the same time
```csharp
// ❌ Only tells the user the refund failed (the operators learn of it from a support inquiry)
catch (PaymentException) { return Results.Problem("We could not refund your order. Please try again later", statusCode: 502); }
// ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
catch (PaymentException e) {
    SentrySdk.CaptureException(e, scope => {
        scope.Level = SentryLevel.Warning;
        scope.SetTags(new Dictionary<string, string> { ["operation"] = "refund", ["shop_id"] = shopId, ["customer_id"] = customerId, ["order_id"] = orderId });
        scope.SetExtra("reason", e.Code);
    });
    return Results.Problem("We could not refund your order. Please try again later", statusCode: 502);
}
```
