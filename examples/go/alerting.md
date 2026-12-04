# Go — Alerting examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.
`sentry` stands in for the project's reporting path (`lenses.alerting.report`). If the project has its own path, use that.

## ALR-1 Swallowed error
```go
// ❌ Discards err (on failure the list is empty, and the user sees "No delivery dates available")
slots, _ := h.repo.DeliverySlots(ctx, shopID)
// ✅ Return it to the caller (it reaches the layer that sends returned errors to the reporting path, and the user sees an error)
slots, err := h.repo.DeliverySlots(ctx, shopID)
if err != nil {
	return fmt.Errorf("delivery slots: %w", err)
}
```

## ALR-2 An error response that bypasses the reporting path
```go
// ❌ Only returns a 500 (it stays in the log, but reaches no one)
if err != nil {
	log.Printf("order failed: %v", err)
	c.JSON(http.StatusInternalServerError, gin.H{"error": "We could not take your order"})
	return
}
// ✅ Send it to the reporting path before returning the response
if err != nil {
	sentry.CaptureException(err)
	c.JSON(http.StatusInternalServerError, gin.H{"error": "We could not take your order"})
	return
}
```

## ALR-3 Failures in processing nobody watches
```go
// ❌ The scheduled job's failure only stays in the log
c.AddFunc("0 3 * * *", func() { if err := sendReadyMails(ctx); err != nil { log.Println(err) } })
// ✅ Send the failure with the job's name
c.AddFunc("0 3 * * *", func() {
	if err := sendReadyMails(ctx); err != nil {
		hub := sentry.CurrentHub().Clone()
		hub.Scope().SetTag("job", "ready-mails")
		hub.CaptureException(err)
	}
})
```

## ALR-7 Business failures operators learn of at the same time
```go
// ❌ Only tells the user the refund failed (the operators find out from a support inquiry)
if err != nil {
	c.JSON(http.StatusBadGateway, gin.H{"error": "We could not refund you. Please try again later"})
	return
}
// ✅ At the same time as telling the user, send it to the operators' path with whose it is, which operation, and the reason
if err != nil {
	hub := sentry.CurrentHub().Clone()
	hub.Scope().SetLevel(sentry.LevelWarning)
	hub.Scope().SetTags(map[string]string{"operation": "refund", "shop_id": shopID, "customer_id": customerID, "order_id": orderID})
	hub.CaptureException(err)
	c.JSON(http.StatusBadGateway, gin.H{"error": "We could not refund you. Please try again later"})
	return
}
```
