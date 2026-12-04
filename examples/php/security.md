# PHP — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.


## SEC-1 Authorization
```php
// ❌ Returns the order with the received ID without checking whose it is
public function show(int $id) { return Order::findOrFail($id); }
// ✅ Look it up among the caller's own orders (404 if absent; do not leak that it exists)
public function show(Request $request, int $id) { return $request->user()->orders()->findOrFail($id); }
```

## SEC-4 No internals leaked through errors
```php
// ❌ Puts the exception's message and trace into the response
catch (\Throwable $e) { return response()->json(['error' => $e->getMessage(), 'trace' => $e->getTraceAsString()], 500); }
// ✅ Details go to the log; outside gets only a fixed message (APP_DEBUG=false in production)
catch (\Throwable $e) { Log::error('order failed', ['exception' => $e]); return response()->json(['error' => 'We could not accept your order'], 500); }
```

## SEC-6 Injection through construction
```php
// ❌ Concatenates an outside value into SQL
DB::select("SELECT * FROM seedlings WHERE name LIKE '%$q%'");
// ✅ Bind it
DB::select('SELECT * FROM seedlings WHERE name LIKE ?', ["%{$q}%"]);
```
