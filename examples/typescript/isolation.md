# TypeScript — Isolation examples

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.

## ISO-1 Filtering by tenant
```ts
// ❌ Looks up by ID only (reaches another shop's order)
const order = await db.order.findUnique({ where: { id } })
// ✅ Also filter by the shop's ID (treat a mismatch as not found)
const order = await db.order.findFirst({ where: { id, shopId: session.shopId } })
```

## ISO-3 Whether the key contains the tenant
```ts
// ❌ The cache key is only the item's ID (prices from different shops get mixed)
cache.set(`price:${itemId}`, price)
// ✅ Put the shop's ID in the key
cache.set(`price:${shopId}:${itemId}`, price)
```

## ISO-6 Independence of test data
```ts
// ❌ Shares one app across the file and relies on the row an earlier test added (running that test alone fails)
const app = createApp(openStore(':memory:'))
test('adds an order', async () => { await app.post('/orders', { item: 'rose' }) })
test('lists one order', async () => { expect(await app.get('/orders')).toHaveLength(1) })
// ✅ Start each test from empty, and set up what it needs inside that test
test('lists one order', async () => {
  const app = createApp(openStore(':memory:'))
  await app.post('/orders', { item: 'rose' })
  expect(await app.get('/orders')).toHaveLength(1)
})
```

## ISO-7 Shared state a test changes and does not restore
```ts
// ❌ Changes process.env and leaves it changed (leaks into later tests in the same process)
process.env.TAX_RATE = '0.1'
// ✅ Remember the previous value and restore it at the end
const before = process.env.TAX_RATE
beforeEach(() => { process.env.TAX_RATE = '0.1' })
afterEach(() => { if (before === undefined) delete process.env.TAX_RATE; else process.env.TAX_RATE = before })
```
