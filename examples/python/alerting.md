# Python — Alerting examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
`sentry_sdk` stands in for the project's reporting path (`lenses.alerting.report`). If the project has its own path, use that.

## ALR-1 Swallowed error
```python
# ❌ Turns the failure into an empty list (the user sees "No delivery dates available", and no report goes out)
try:
    slots = repo.delivery_slots(shop_id)
except Exception:
    slots = []
# ✅ Do not catch; let it throw (the framework's exception handling reports it, and the user sees an error)
slots = repo.delivery_slots(shop_id)
```

## ALR-2 An error response that bypasses the reporting path
```python
# ❌ Catches and only returns a 500 response (it never surfaces as an exception, so the automatic report never sees it)
except Exception:
    logger.exception("order failed")
    return JSONResponse(status_code=500, content={"detail": "We could not accept your order"})
# ✅ Send it to the reporting path before returning the response
except Exception as e:
    sentry_sdk.capture_exception(e)
    return JSONResponse(status_code=500, content={"detail": "We could not accept your order"})
```

## ALR-3 Failures in processing nobody watches
```python
# ❌ A failure that used up its retries only stays in the log
@shared_task(autoretry_for=(Exception,), max_retries=3)
def send_ready_mails(): ...
@task_failure.connect
def on_failure(sender=None, exception=None, **_): logger.error("task failed: %s", exception)
# ✅ Send the used-up failure with the job's name (if the Celery integration is installed, it arrives automatically)
@task_failure.connect
def on_failure(sender=None, exception=None, **_):
    with sentry_sdk.new_scope() as scope:
        scope.set_tag("job", sender.name)
        sentry_sdk.capture_exception(exception)
```

## ALR-7 Business failures operators learn of at the same time
```python
# ❌ Only tells the user the refund failed (the operators learn of it from a support inquiry)
except PaymentError:
    return JSONResponse(status_code=502, content={"detail": "We could not refund your order. Please try again later"})
# ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
except PaymentError as e:
    with sentry_sdk.new_scope() as scope:
        scope.set_level("warning")
        scope.set_tags({"operation": "refund", "shop_id": shop_id, "customer_id": customer_id, "order_id": order_id})
        scope.set_extra("reason", e.code)
        sentry_sdk.capture_exception(e)
    return JSONResponse(status_code=502, content={"detail": "We could not refund your order. Please try again later"})
```
