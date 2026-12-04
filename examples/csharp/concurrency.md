# C# — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## CON-1 A race between checking and acting
```csharp
// ❌ Reads the stock, then decrements it with an await in between (two requests see the same stock and both go through)
var s = await db.Stocks.FindAsync(id);
if (s.N > 0) { s.N--; await db.SaveChangesAsync(); }
// ✅ Make it a single conditional update (or optimistic locking with a concurrency token)
var ok = await db.Stocks.Where(x => x.Id == id && x.N > 0).ExecuteUpdateAsync(u => u.SetProperty(x => x.N, x => x.N - 1)) == 1;
```

## CON-3 Transaction scope and isolation
```csharp
// ❌ Saves the order and the stock separately (a failure partway leaves only one of them)
db.Orders.Add(order); await db.SaveChangesAsync();
await db.Stocks.Where(x => x.Id == order.ItemId).ExecuteUpdateAsync(u => u.SetProperty(x => x.N, x => x.N - 1));
// ✅ Put them in one transaction
await using var tx = await db.Database.BeginTransactionAsync();
db.Orders.Add(order); await db.SaveChangesAsync();
await db.Stocks.Where(x => x.Id == order.ItemId).ExecuteUpdateAsync(u => u.SetProperty(x => x.N, x => x.N - 1));
await tx.CommitAsync();
```

## CON-5 State shared across the process
```csharp
// ❌ Keeps a per-request value in a field of a Singleton service (another customer's result comes back)
public class CartService { private Cart? last; public Cart Get(User u) => last ??= Load(u); }
// ✅ Keep it inside the request (make it Scoped, or key it by the user and guard it with ConcurrentDictionary)
public class CartService { public Cart Get(User u) => Load(u); }
```
