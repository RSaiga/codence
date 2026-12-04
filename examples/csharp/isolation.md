# C# — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## ISO-1 Filtering by tenant
```csharp
// ❌ Looks up by ID only (reaches another shop's orders)
await db.Orders.FindAsync(id);
// ✅ Also filter by the shop (if you filter with a global query filter, suspect the places that call IgnoreQueryFilters)
await db.Orders.SingleOrDefaultAsync(o => o.Id == id && o.ShopId == tenant.ShopId);
```

## ISO-3 Whether the key contains the tenant
```csharp
// ❌ The cache key is only the item's ID (prices of different shops get mixed)
cache.Set($"price:{itemId}", price);
// ✅ Put the shop's ID in the key
cache.Set($"price:{shopId}:{itemId}", price);
```

## ISO-6 Independence of test data
```csharp
// ❌ Relies on the number of rows other tests created in a DB shared across the class
[Fact] public void ListsOrders() => Assert.Equal(3, service.List().Count);
// ✅ Use a separate DB per test (or a transaction rollback), and create what you need inside the test
[Fact] public async Task ListsOrders() {
    await using var db = TestDb.CreateFresh();
    var shop = Seed.Shop(db); Seed.Orders(db, shop, 3);
    Assert.Equal(3, new OrderService(db).ListFor(shop.Id).Count);
}
```
