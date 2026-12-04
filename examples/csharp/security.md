# C# — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## SEC-1 Authorization
```csharp
// ❌ Returns the order with the received ID without checking whose it is
app.MapGet("/orders/{id}", (int id, AppDb db) => db.Orders.Find(id));
// ✅ Look it up among the caller's own orders (404 if absent; do not leak that it exists)
app.MapGet("/orders/{id}", async (int id, ClaimsPrincipal me, AppDb db) =>
    await db.Orders.SingleOrDefaultAsync(o => o.Id == id && o.CustomerId == me.CustomerId()) is { } o ? Results.Ok(o) : Results.NotFound());
```

## SEC-4 No internals leaked through errors
```csharp
// ❌ Puts the exception's string into the response as is
catch (Exception e) { return Results.Problem(e.ToString()); }
// ✅ Details go to the log; outside gets only a fixed message
catch (Exception e) { logger.LogError(e, "order failed"); return Results.Problem("We could not accept your order"); }
```

## SEC-6 Injection through construction
```csharp
// ❌ Passes an interpolated string to FromSqlRaw
db.Seedlings.FromSqlRaw($"SELECT * FROM seedlings WHERE name LIKE '%{q}%'");
// ✅ Write it with FromSql (interpolation becomes parameters) or LINQ
db.Seedlings.Where(s => EF.Functions.Like(s.Name, $"%{q}%"));
```
