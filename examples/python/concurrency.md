# Python — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
The GIL protects Python objects, but it does not prevent logical races across an await or the database.

## CON-1 A race between checking and acting
```python
# ❌ Reads the stock, then decrements it with an await in between (two requests see the same stock and both go through)
stock = await repo.get_stock(item_id)
await audit(item_id)
if stock > 0:
    await repo.set_stock(item_id, stock - 1)
# ✅ Make it a single conditional update
result = await session.execute(update(Stock).where(Stock.id == item_id, Stock.n > 0).values(n=Stock.n - 1))
ok = result.rowcount == 1
```

## CON-2 Idempotency
```python
# ❌ Creates a shipment every time a payment notification arrives (a resend ships twice)
def on_paid(event):
    Shipment.objects.create(order_id=event["order_id"])
# ✅ Make it happen only once per notification ID (a unique constraint rejects the second one)
def on_paid(event):
    Shipment.objects.get_or_create(event_id=event["id"], defaults={"order_id": event["order_id"]})
```

## CON-5 State shared across the process
```python
# ❌ Keeps a per-request value in a module variable (another customer's result comes back)
_last_cart = None
def cart(user):
    global _last_cart
    if _last_cart is None:
        _last_cart = load(user)
    return _last_cart
# ✅ Keep it inside the request (if you cache, put the user in the key)
def cart(user):
    return load(user)
```
