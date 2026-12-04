# Rust — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.
The borrow checker prevents data races, but not logical races across requests.

## CON-1 A race between checking and acting
```rust
// ❌ Reads, then decrements in a separate statement (two requests see the same stock)
let n: i32 = sqlx::query_scalar("SELECT n FROM stock WHERE id = $1").bind(id).fetch_one(&pool).await?;
if n > 0 { sqlx::query("UPDATE stock SET n = $2 WHERE id = $1").bind(id).bind(n - 1).execute(&pool).await?; }
// ✅ Make it one conditional update
let done = sqlx::query("UPDATE stock SET n = n - 1 WHERE id = $1 AND n > 0").bind(id).execute(&pool).await?.rows_affected() == 1;
```

## CON-3 Transaction scope and isolation
```rust
// ❌ Writes the order and the stock separately (a failure in between leaves only one of them)
create_order(&pool, &o).await?; decrement_stock(&pool, o.item).await?;
// ✅ Put them in one transaction
let mut tx = pool.begin().await?; create_order(&mut *tx, &o).await?; decrement_stock(&mut *tx, o.item).await?; tx.commit().await?;
```

## CON-7 Last write wins
```rust
// ❌ Overwrites without checking the version it read (a concurrent edit silently disappears)
sqlx::query("UPDATE notes SET body = $2 WHERE id = $1").bind(id).bind(body)
// ✅ Make the version a condition, and return a conflict when it does not match
sqlx::query("UPDATE notes SET body = $2, version = version + 1 WHERE id = $1 AND version = $3").bind(id).bind(body).bind(read_version)
```
