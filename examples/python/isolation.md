# Python — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## ISO-1 Filtering by tenant
```python
# ❌ Looks up by ID only (reaches another shop's orders)
order = Order.objects.get(pk=order_id)
# ✅ Also filter by the shop (if it does not match, treat it as not found)
order = get_object_or_404(Order, pk=order_id, shop=request.user.shop)
```

## ISO-3 Whether the key contains the tenant
```python
# ❌ The cache key is only the item's ID (prices of different shops get mixed)
cache.set(f"price:{item_id}", price)
# ✅ Put the shop's ID in the key
cache.set(f"price:{shop_id}:{item_id}", price)
```

## ISO-6, ISO-7 Independence of test data / Shared state a test changes and does not restore
```python
# ❌ Shares a module-scoped fixture and relies on rows a previous test added. Changes an environment variable and does not restore it
@pytest.fixture(scope="module")
def db(): ...
def test_list(db):
    os.environ["TAX_RATE"] = "0.1"
    assert len(list_orders(db)) == 3
# ✅ Build from empty with a per-test fixture. Change environment variables with monkeypatch (restored when the test ends)
@pytest.fixture
def db(): ...
def test_list(db, monkeypatch):
    monkeypatch.setenv("TAX_RATE", "0.1")
    shop = make_shop(db); make_orders(db, shop, 3)
    assert len(list_orders(db, shop)) == 3
```
