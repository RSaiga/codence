# Go — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.

## ISO-1 Filtering by tenant
```go
// ❌ Looks up by ID only (reaches another shop's order)
db.First(&o, id)
// ✅ Also filter by the shop's ID (treat a mismatch as not found)
db.Where("id = ? AND shop_id = ?", id, shopID).First(&o)
```

## ISO-3 Whether the key contains the tenant
```go
// ❌ The cache key is only the item's ID (prices from different shops get mixed)
key := fmt.Sprintf("price:%d", itemID)
// ✅ Put the shop's ID in the key
key := fmt.Sprintf("price:%d:%d", shopID, itemID)
```

## ISO-6 Independence of test data
```go
// ❌ Relies on the number of rows other tests created (the result changes with order and parallelism)
func TestListOrders(t *testing.T) {
	orders := listOrders(testDB)
	assert.Len(t, orders, 3)
}
// ✅ Create the test's own shop inside the test, and count only within that shop
func TestListOrders(t *testing.T) {
	shop := createShop(t, testDB) // cleaned up with t.Cleanup
	createOrders(t, testDB, shop.ID, 3)
	assert.Len(t, listOrdersFor(testDB, shop.ID), 3)
}
```

## ISO-7 Shared state a test changes and does not restore
```go
// ❌ Changes it with os.Setenv and does not restore it (leaks into later tests and parallel tests)
os.Setenv("TAX_RATE", "0.1")
// ✅ t.Setenv restores it at the end of the test (and also enforces that it cannot be combined with t.Parallel)
t.Setenv("TAX_RATE", "0.1")
```
