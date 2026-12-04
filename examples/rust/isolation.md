# Rust — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.

## ISO-1 Filtering by tenant
```rust
// ❌ Looks up by ID only (reaches another shop's order)
sqlx::query_as!(Order, "SELECT * FROM orders WHERE id = $1", id)
// ✅ Also filter by the shop's ID (treat a mismatch as not found)
sqlx::query_as!(Order, "SELECT * FROM orders WHERE id = $1 AND shop_id = $2", id, shop_id)
```

## ISO-3 Whether the key contains the tenant
```rust
// ❌ The cache key is only the item's ID (prices from different shops get mixed)
cache.insert(item_id, price);
// ✅ Put the shop's ID in the key
cache.insert((shop_id, item_id), price);
```

## ISO-7 Shared state a test changes and does not restore
```rust
// ❌ Changes an environment variable (cargo test runs tests side by side, so it leaks into other tests in the same process)
std::env::set_var("TAX_RATE", "0.1");
// ✅ Design it so the value is passed as an argument. If you really must use an environment variable, run those tests one at a time (serial_test or the like)
let config = Config { tax_rate: 0.1, ..Config::default() };
```

## ISO-8 Contention in parallel test runs
```rust
// ❌ Tests running side by side compete for a row with a fixed ID
sqlx::query!("INSERT INTO shops (id, name) VALUES (1, 'test')").execute(&pool).await?;
// ✅ Create a separate row per test and use it only inside that test (or roll back a per-test transaction)
let shop_id = create_shop(&pool, &format!("test-{}", uuid::Uuid::new_v4())).await?;
```
