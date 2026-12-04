# TypeScript — Alerting examples

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.
`Sentry` stands in for the project's reporting path (`lenses.alerting.report`). If the project has its own path, use that.

## ALR-1 Swallowed error
```ts
// ❌ Turns a database outage into an empty list (the user sees "No delivery dates available", and nothing is reported)
const slots = await db.deliverySlot.findMany({ where: { shopId } }).catch(() => [])
// ✅ Let it throw instead of catching it (the exception handling above reports it, and the user sees an error)
const slots = await db.deliverySlot.findMany({ where: { shopId } })
```

## ALR-2 An error response that bypasses the reporting path
```ts
// ❌ Catches and only returns a 500 (because it was caught, it never reaches the automatic reporting above either)
catch (e) { log.error('order failed', e); return Response.json({ error: 'We could not take your order' }, { status: 500 }) }
// ✅ Send it to the reporting path before returning the response
catch (e) { Sentry.captureException(e, { tags: { operation: 'order.create' } }); return Response.json({ error: 'We could not take your order' }, { status: 500 }) }
```

## ALR-3 Failures in processing nobody watches
```ts
// ❌ The nightly job's failure only stays in the log (you find out the next morning, from the "Your order is ready" mails that never arrived)
cron.schedule('0 3 * * *', () => sendReadyMails().catch((e) => console.error(e)))
// ✅ Send the failure with the job's name
cron.schedule('0 3 * * *', () => sendReadyMails().catch((e) => Sentry.captureException(e, { tags: { job: 'ready-mails' } })))
```

## ALR-5 Failures on the screen side
```tsx
// ❌ The error boundary only shows it on screen
<ErrorBoundary fallback={<p>Could not display this</p>}><Cart /></ErrorBoundary>
// ✅ Send what the boundary catches
<Sentry.ErrorBoundary fallback={<p>Could not display this</p>}><Cart /></Sentry.ErrorBoundary>
```

## ALR-7 Business failures operators learn of at the same time
```ts
// ❌ Only tells the user the refund failed (the operators find out from a support inquiry)
catch (e) { return Response.json({ error: 'We could not refund you. Please try again later' }, { status: 502 }) }
// ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
catch (e) {
  Sentry.captureException(e, { level: 'warning', tags: { operation: 'refund', shopId, customerId, orderId }, extra: { reason: (e as { code?: string }).code } })
  return Response.json({ error: 'We could not refund you. Please try again later' }, { status: 502 })
}
```
