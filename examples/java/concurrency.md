# Java — Concurrency examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
They read the same way in Kotlin.

## CON-1 A race between checking and acting
```java
// ❌ Reads the stock, then decrements it (at the default isolation level, two requests see the same stock and both go through)
Stock s = stocks.findById(id).orElseThrow();
if (s.getN() > 0) { s.setN(s.getN() - 1); stocks.save(s); }
// ✅ Make it a single conditional update (or optimistic locking with @Version)
@Modifying @Query("UPDATE Stock s SET s.n = s.n - 1 WHERE s.id = :id AND s.n > 0")
int decrement(@Param("id") long id);
```

## CON-3 Transaction scope and isolation
```java
// ❌ Calls an @Transactional method from inside the same class (the call does not go through the proxy, so no transaction applies)
public void place(Order o) { saveOrderAndStock(o); }
@Transactional void saveOrderAndStock(Order o) { orders.save(o); stocks.decrement(o.getItemId()); }
// ✅ Put the transaction boundary on the public method that is called from outside
@Transactional public void place(Order o) { orders.save(o); stocks.decrement(o.getItemId()); }
```

## CON-5 State shared across the process
```java
// ❌ Keeps a per-request value in a field of a singleton bean (another customer's result comes back)
@Service class CartService { private Cart last; Cart cart(User u) { if (last == null) last = load(u); return last; } }
// ✅ Keep it inside the request (if you cache, key it by the user and guard it with ConcurrentHashMap or similar)
@Service class CartService { Cart cart(User u) { return load(u); } }
```
