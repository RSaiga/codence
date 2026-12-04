# Go — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.
Goroutines for different requests run concurrently. `go test -race` finds data races, but not logical races that go through the database.

## CON-1 A race between checking and acting
```go
// ❌ Reads the stock, then decrements it in a separate statement (two requests see the same stock, and both go through)
var s Stock
db.First(&s, id)
if s.N > 0 {
	s.N--
	db.Save(&s)
}
// ✅ Make it one conditional update (0 rows when the condition does not hold)
res := db.Model(&Stock{}).Where("id = ? AND n > 0", id).UpdateColumn("n", gorm.Expr("n - 1"))
ok := res.RowsAffected == 1
```

## CON-3 Transaction scope and isolation
```go
// ❌ Writes the order and the stock separately (a failure in between leaves only one of them)
db.Create(&order)
db.Model(&Stock{}).Where("id = ?", order.ItemID).UpdateColumn("n", gorm.Expr("n - 1"))
// ✅ Put them in one transaction
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&order).Error; err != nil {
		return err
	}
	return tx.Model(&Stock{}).Where("id = ?", order.ItemID).UpdateColumn("n", gorm.Expr("n - 1")).Error
})
```

## CON-5 State shared across the process
```go
// ❌ Keeps a per-request value in a package variable with no guard (data races corrupt it, and another customer's result comes back too)
var lastCart map[string]Cart

func cart(user string) Cart {
	if c, ok := lastCart["last"]; ok {
		return c
	}
	c := load(user)
	lastCart["last"] = c
	return c
}
// ✅ Keep it inside the request (if you cache, key it by user and guard it with sync.Mutex or sync.Map)
func cart(user string) Cart { return load(user) }
```
