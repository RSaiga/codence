# Ruby — Security examples (not yet validated by the bench)

Remedy examples. A fictional plant-nursery ordering service. Not project requirements.

## SEC-1 Authorization
```ruby
# ❌ Returns the order with the received ID without checking whose it is
def show = render json: Order.find(params[:id])
# ✅ Look it up among the caller's own orders (404 if absent; do not leak that it exists)
def show = render json: current_user.orders.find(params[:id])
```

## SEC-4 No internals leaked through errors
```ruby
# ❌ Puts the exception's message and backtrace into the response
rescue => e
  render json: { error: e.message, trace: e.backtrace }, status: 500
# ✅ Details go to the log; outside gets only a fixed message
rescue => e
  Rails.logger.error(e.full_message)
  render json: { error: "We could not accept your order" }, status: 500
```

## SEC-6 Injection through construction
```ruby
# ❌ Interpolates an outside value into SQL
Seedling.where("name LIKE '%#{params[:q]}%'")
# ✅ Pass it through a placeholder
Seedling.where("name LIKE ?", "%#{Seedling.sanitize_sql_like(params[:q])}%")
```
