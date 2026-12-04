# Ruby — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## CON-1 A race between checking and acting
```ruby
# ❌ Reads the stock, then decrements it (two requests see the same stock and both go through)
stock = Stock.find(id)
stock.update!(n: stock.n - 1) if stock.n.positive?
# ✅ Make it a single conditional update (or hold the row with lock!)
ok = Stock.where(id: id).where("n > 0").update_all("n = n - 1") == 1
```

## CON-2 Idempotency
```ruby
# ❌ Creates a shipment every time the job is re-run
def perform(order_id) = Shipment.create!(order_id: order_id)
# ✅ Make it happen only once with a unique constraint and find_or_create_by
def perform(order_id) = Shipment.create_or_find_by!(order_id: order_id)
```

## CON-5 State shared across the process
```ruby
# ❌ Keeps a per-request value in a class variable (another customer's result comes back across threads)
class CartService
  @@last = nil
  def self.cart(user) = (@@last ||= load(user))
end
# ✅ Keep it inside the request (put per-request values in Current attributes)
class CartService
  def self.cart(user) = load(user)
end
```
