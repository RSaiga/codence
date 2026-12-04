# Ruby — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## ISO-1 Filtering by tenant
```ruby
# ❌ Looks up by ID only (reaches another shop's orders)
Order.find(params[:id])
# ✅ Look it up through the shop's association (if you filter with default_scope, suspect the places that remove it with unscoped)
Current.shop.orders.find(params[:id])
```

## ISO-3 Whether the key contains the tenant
```ruby
# ❌ The cache key is only the item's ID (prices of different shops get mixed)
Rails.cache.fetch(["price", item_id]) { compute_price(item_id) }
# ✅ Put the shop's ID in the key
Rails.cache.fetch(["price", shop_id, item_id]) { compute_price(shop_id, item_id) }
```

## ISO-6, ISO-7 Independence of test data / Shared state a test changes and does not restore
```ruby
# ❌ Relies on the number of rows other tests created. Changes ENV and does not restore it
it "lists orders" do
  ENV["TAX_RATE"] = "0.1"
  expect(Order.count).to eq 3
end
# ✅ Create the data inside the test (the transaction rollback cleans it up), and stub ENV
it "lists orders" do
  stub_const("ENV", ENV.to_h.merge("TAX_RATE" => "0.1"))
  shop = create(:shop); create_list(:order, 3, shop: shop)
  expect(shop.orders.count).to eq 3
end
```
