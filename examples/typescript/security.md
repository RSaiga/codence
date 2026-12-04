# TypeScript — Security examples

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.

## SEC-1 Authorization
```ts
// ❌ Returns the order for the received ID without checking whose it is
app.get('/orders/:id', async (req) => db.order.find(req.params.id))
// ✅ Look among the caller's own orders (404 if absent; do not reveal that it exists)
app.get('/orders/:id', async (req) => db.order.findFirst({ where: { id: req.params.id, customerId: req.user.id } }) ?? notFound())
```

## SEC-4 No internals leaked through errors
```ts
// ❌ Returns the raw error as is (SQL and the stack show)
catch (e) { return Response.json({ error: String(e), stack: e.stack }, { status: 500 }) }
// ✅ Details go to the log; outside gets only a fixed message
catch (e) { log.error('order failed', e); return Response.json({ error: 'We could not take your order' }, { status: 500 }) }
```

## SEC-6 Injection through construction
```ts
// ❌ Concatenates an outside value into SQL (`' OR '1'='1` returns every row)
db.query(`SELECT * FROM seedlings WHERE name LIKE '%${q}%'`).all()
// ✅ Pass it through a placeholder
db.query('SELECT * FROM seedlings WHERE name LIKE ?').all(`%${q}%`)
```
