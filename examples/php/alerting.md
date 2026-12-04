# PHP — Alerting examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
Laravel's `report()` sends to the exception handling (Sentry or similar). The example that sends with context uses `\Sentry\withScope`. If the project has its own reporting path (`lenses.alerting.report`), use that.

## ALR-1 Swallowed error
```php
// ❌ Turns the failure into an empty list (the user sees "No delivery dates available", and no report goes out)
try { $slots = $this->slots->forShop($shopId); } catch (\Throwable) { $slots = collect(); }
// ✅ Do not catch; let it throw (the exception handling reports it, and the user sees an error)
$slots = $this->slots->forShop($shopId);
```

## ALR-2 An error response that bypasses the reporting path
```php
// ❌ Catches and only returns 500 (because it caught the exception, the exception handling's report never sees it)
catch (\Throwable $e) { Log::error('order failed', ['e' => $e]); return response()->json(['error' => 'We could not accept your order'], 500); }
// ✅ Send it to the reporting path before returning the response
catch (\Throwable $e) { report($e); return response()->json(['error' => 'We could not accept your order'], 500); }
```

## ALR-3 Failures in processing nobody watches
```php
// ❌ When a queued job uses up its retries, it only leaves a log line
public function failed(\Throwable $e): void { Log::warning('ready mails failed', ['e' => $e]); }
// ✅ Send the used-up failure with the job's name
public function failed(\Throwable $e): void { \Sentry\withScope(function (Scope $scope) use ($e) { $scope->setTag('job', 'ready-mails'); \Sentry\captureException($e); }); }
```

## ALR-7 Business failures operators learn of at the same time
```php
// ❌ Only tells the user the refund failed (the operators learn of it from a support inquiry)
catch (PaymentException $e) { return response()->json(['error' => 'We could not refund your order. Please try again later'], 502); }
// ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
catch (PaymentException $e) {
    \Sentry\withScope(function (Scope $scope) use ($e, $shopId, $customerId, $orderId) {
        $scope->setLevel(Severity::warning());
        $scope->setTags(['operation' => 'refund', 'shop_id' => (string) $shopId, 'customer_id' => (string) $customerId, 'order_id' => (string) $orderId]);
        $scope->setExtra('reason', $e->getCode());
        \Sentry\captureException($e);
    });
    return response()->json(['error' => 'We could not refund your order. Please try again later'], 502);
}
```
