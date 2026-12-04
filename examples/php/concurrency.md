# PHP — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.


## CON-1 A race between checking and acting
```php
// ❌ Reads the stock, then decrements it in a separate statement (two requests see the same stock and both go through)
$stock = Stock::find($id);
if ($stock->n > 0) { $stock->decrement('n'); }
// ✅ Make it a single conditional update
$ok = Stock::where('id', $id)->where('n', '>', 0)->decrement('n') === 1;
```

## CON-2 Idempotency
```php
// ❌ Creates a shipment every time the queued job is re-run (a retry after a failure ships twice)
public function handle() { Shipment::create(['order_id' => $this->orderId]); }
// ✅ Make it happen only once with a unique key
public function handle() { Shipment::firstOrCreate(['order_id' => $this->orderId]); }
```

## CON-3 Transaction scope and isolation
```php
// ❌ Writes the order and the stock separately (a failure partway leaves only one of them)
Order::create($data); Stock::where('id', $data['item_id'])->decrement('n');
// ✅ Put them in one transaction
DB::transaction(function () use ($data) { Order::create($data); Stock::where('id', $data['item_id'])->decrement('n'); });
```
