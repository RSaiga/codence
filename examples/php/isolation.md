# PHP — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.


## ISO-1 Filtering by tenant
```php
// ❌ Looks up by ID only (reaches another shop's orders)
Order::findOrFail($id);
// ✅ Also filter by the shop (a global scope that filters by shop automatically is also fine; in that case, suspect the places that remove it)
Order::where('shop_id', $request->user()->shop_id)->findOrFail($id);
```

## ISO-3 Whether the key contains the tenant
```php
// ❌ The cache key is only the item's ID (prices of different shops get mixed)
Cache::put("price:{$itemId}", $price);
// ✅ Put the shop's ID in the key
Cache::put("price:{$shopId}:{$itemId}", $price);
```

## ISO-6 Independence of test data
```php
// ❌ Relies on the number of rows other tests created
public function test_list() { $this->assertCount(3, Order::all()); }
// ✅ Start empty every time with RefreshDatabase, and create what you need inside the test
use RefreshDatabase;
public function test_list() { $shop = Shop::factory()->create(); Order::factory()->count(3)->for($shop)->create(); $this->assertCount(3, $shop->orders); }
```
