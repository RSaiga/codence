# Java — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.
They read the same way in Kotlin.

## SEC-1 Authorization
```java
// ❌ Returns the order with the received ID without checking whose it is
@GetMapping("/orders/{id}")
Order get(@PathVariable long id) { return orders.findById(id).orElseThrow(); }
// ✅ Look it up among the caller's own orders (404 if absent; do not leak that it exists)
@GetMapping("/orders/{id}")
Order get(@PathVariable long id, @AuthenticationPrincipal Customer me) {
    return orders.findByIdAndCustomerId(id, me.getId()).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
}
```

## SEC-4 No internals leaked through errors
```java
// ❌ Puts the exception's message and stack into the response
@ExceptionHandler(Exception.class)
ResponseEntity<Map<String, String>> handle(Exception e) {
    return ResponseEntity.status(500).body(Map.of("error", e.getMessage(), "trace", Arrays.toString(e.getStackTrace())));
}
// ✅ Details go to the log; outside gets only a fixed message
@ExceptionHandler(Exception.class)
ResponseEntity<Map<String, String>> handle(Exception e) {
    log.error("order failed", e);
    return ResponseEntity.status(500).body(Map.of("error", "We could not accept your order"));
}
```

## SEC-6 Injection through construction
```java
// ❌ Builds JPQL by string concatenation
em.createQuery("SELECT s FROM Seedling s WHERE s.name LIKE '%" + q + "%'", Seedling.class)
// ✅ Pass it as a parameter
em.createQuery("SELECT s FROM Seedling s WHERE s.name LIKE :q", Seedling.class).setParameter("q", "%" + q + "%")
```
