# Ruby — Alerting examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
`Sentry` stands in for the project's reporting path (`lenses.alerting.report`). If the project uses Rails' `Rails.error.report`, that is fine.

## ALR-1 Swallowed error
```ruby
# ❌ Turns the failure into an empty list (the user sees "No delivery dates available", and no report goes out)
slots = SlotClient.fetch(shop_id) rescue []
# ✅ Do not catch; let it throw (the exception handling reports it, and the user sees an error)
slots = SlotClient.fetch(shop_id)
```

## ALR-2 An error response that bypasses the reporting path
```ruby
# ❌ Catches and only returns 500 (because it caught the exception, the automatic report never sees it)
rescue => e
  Rails.logger.error(e)
  render json: { error: "We could not accept your order" }, status: :internal_server_error
# ✅ Send it to the reporting path before returning the response
rescue => e
  Sentry.capture_exception(e)
  render json: { error: "We could not accept your order" }, status: :internal_server_error
```

## ALR-3 Failures in processing nobody watches
```ruby
# ❌ A job that used up its retries only stays in the log
class ReadyMailsJob < ApplicationJob
  retry_on StandardError, attempts: 3 do |job, e| Rails.logger.warn(e) end
end
# ✅ Send the used-up failure with the job's name
class ReadyMailsJob < ApplicationJob
  retry_on StandardError, attempts: 3 do |job, e| Sentry.capture_exception(e, tags: { job: job.class.name }) end
end
```

## ALR-7 Business failures operators learn of at the same time
```ruby
# ❌ Only tells the user the refund failed (the operators learn of it from a support inquiry)
rescue PaymentError
  render json: { error: "We could not refund your order. Please try again later" }, status: :bad_gateway
# ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
rescue PaymentError => e
  Sentry.capture_exception(e, level: :warning,
    tags: { operation: "refund", shop_id: shop.id, customer_id: current_user.id, order_id: order.id },
    extra: { reason: e.code })
  render json: { error: "We could not refund your order. Please try again later" }, status: :bad_gateway
```
