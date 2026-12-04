# Go — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant nursery's ordering service. Not the project's requirements.

## SEC-1 Authorization
```go
// ❌ Returns the order for the received ID without checking whose it is
func (h *Handler) GetOrder(c *gin.Context) {
	var o Order
	h.db.First(&o, c.Param("id"))
	c.JSON(http.StatusOK, o)
}
// ✅ Look among the caller's own orders (404 if absent; do not reveal that it exists)
func (h *Handler) GetOrder(c *gin.Context) {
	var o Order
	if err := h.db.Where("id = ? AND customer_id = ?", c.Param("id"), currentUser(c).ID).First(&o).Error; err != nil {
		c.JSON(http.StatusNotFound, gin.H{"error": "Order not found"})
		return
	}
	c.JSON(http.StatusOK, o)
}
```

## SEC-4 No internals leaked through errors
```go
// ❌ Puts the dependency's error string into the response as is (SQL and constraint names show)
if err != nil {
	c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
	return
}
// ✅ Details go to the log; outside gets only a fixed message
if err != nil {
	log.Printf("order failed: %v", err)
	c.JSON(http.StatusInternalServerError, gin.H{"error": "We could not take your order"})
	return
}
```

## SEC-6 Injection through construction
```go
// ❌ Concatenates an outside value into SQL (`' OR '1'='1` returns every row)
h.db.Raw(fmt.Sprintf("SELECT * FROM seedlings WHERE name LIKE '%%%s%%'", q)).Scan(&rows)
// ✅ Pass it through a placeholder
h.db.Where("name LIKE ?", "%"+q+"%").Find(&rows)
```
