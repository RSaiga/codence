# TypeScript — Concurrency examples

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.
Even on a single thread, another request can cut in at every `await`.

## CON-1 A race between checking and acting
```ts
// ❌ Reads the stock, then decrements it with an await in between (two requests see the same stock, and both go through)
const stock = await db.stock.get(id); await audit(id); if (stock > 0) await db.stock.set(id, stock - 1)
// ✅ Make it one conditional update (0 rows when the condition does not hold)
const changed = await db.run('UPDATE stock SET n = n - 1 WHERE id = ? AND n > 0', id)
```

## CON-2 Idempotency
```ts
// ❌ Creates a shipment every time a payment notification arrives (a redelivery ships twice)
onPaid(async (ev) => db.shipment.create({ orderId: ev.orderId }))
// ✅ Make it happen once per notification ID (a unique constraint rejects the second one)
onPaid(async (ev) => db.shipment.createIfAbsent({ eventId: ev.id, orderId: ev.orderId }))
```

## CON-5 State shared across the process
```ts
// ❌ Keeps a per-request value in a module variable (another customer's result comes back)
let lastCart: Cart | undefined
export const cart = async (user: User) => (lastCart ??= await load(user))
// ✅ Keep it inside the request (if you cache, put the user in the key)
export const cart = async (user: User) => load(user)
```
