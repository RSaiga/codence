# Rust — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.

## SEC-2 Tenant isolation
```rust
// ❌ Looks up by ID only (reaches another shop's order)
sqlx::query_as!(Order, "SELECT * FROM orders WHERE id = $1", id)
// ✅ Also filter by the shop's ID (treat a mismatch as not found)
sqlx::query_as!(Order, "SELECT * FROM orders WHERE id = $1 AND shop_id = $2", id, shop_id)
```

## SEC-4 No internals leaked through errors
```rust
// ❌ Puts the dependency's error string into the response as is
Err(e) => HttpResponse::InternalServerError().body(e.to_string())
// ✅ Details go to the log; outside gets only a fixed message
Err(e) => { tracing::error!(error = ?e, "order failed"); HttpResponse::InternalServerError().body("We could not take your order") }
```

## SEC-6 Injection through construction
```rust
// ❌ Builds SQL with format!
sqlx::query(&format!("SELECT * FROM seedlings WHERE name LIKE '%{q}%'"))
// ✅ Bind it
sqlx::query("SELECT * FROM seedlings WHERE name LIKE $1").bind(format!("%{q}%"))
```
