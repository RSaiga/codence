# Java — Isolation examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
They read the same way in Kotlin.

## ISO-1 Filtering by tenant
```java
// ❌ Looks up by ID only (reaches another shop's orders)
orders.findById(id)
// ✅ Also filter by the shop's ID (if it does not match, treat it as not found)
orders.findByIdAndShopId(id, currentShopId())
```

## ISO-3 Whether the key contains the tenant
```java
// ❌ The cache key is only the item's ID (prices of different shops get mixed)
@Cacheable(value = "price", key = "#itemId")
// ✅ Put the shop's ID in the key
@Cacheable(value = "price", key = "#shopId + ':' + #itemId")
```

## ISO-6 Independence of test data
```java
// ❌ Relies on the number of rows other tests created (the result changes with the run order)
@Test void listsOrders() { assertThat(service.list()).hasSize(3); }
// ✅ Create the test's own shop and orders inside the test, and roll back at the end of the test with @Transactional
@Test @Transactional void listsOrders() {
    Shop shop = shops.save(new Shop("test"));
    orders.saveAll(List.of(new Order(shop), new Order(shop), new Order(shop)));
    assertThat(service.listFor(shop.getId())).hasSize(3);
}
```
