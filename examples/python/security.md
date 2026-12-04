# Python — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## SEC-1 Authorization
```python
# ❌ Returns the order with the received ID without checking whose it is
@app.get("/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    return db.get(Order, order_id)
# ✅ Look it up among the caller's own orders (404 if absent; do not leak that it exists)
@app.get("/orders/{order_id}")
def get_order(order_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    order = db.scalar(select(Order).where(Order.id == order_id, Order.customer_id == user.id))
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
```

## SEC-4 No internals leaked through errors
```python
# ❌ Puts the exception's string and traceback into the response
except Exception as e:
    return JSONResponse({"error": str(e), "trace": traceback.format_exc()}, status_code=500)
# ✅ Details go to the log; outside gets only a fixed message
except Exception:
    logger.exception("order failed")
    return JSONResponse({"error": "We could not accept your order"}, status_code=500)
```

## SEC-6 Injection through construction
```python
# ❌ Builds SQL with an f-string (`' OR '1'='1` returns every row)
cur.execute(f"SELECT * FROM seedlings WHERE name LIKE '%{q}%'")
# ✅ Pass it as a parameter
cur.execute("SELECT * FROM seedlings WHERE name LIKE %s", (f"%{q}%",))
```
