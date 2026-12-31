# Cache Reused Customer Summary

The input DataFrame `orders` has columns `customer_id STRING, amount INT, status STRING`.

Return a per-customer summary for **completed** orders:

- Filter `orders` to `status == "completed"`.
- Return one row per `customer_id` with columns:
  - `customer_id`
  - `order_count` — number of completed orders for that customer
  - `total` — sum of `amount` over completed orders
- Row order is not significant.
- If there are no completed orders, return an empty DataFrame with those columns.

The filtered/completed data is needed twice (for the count and the sum); avoid
recomputing it twice by caching the reused intermediate and unpersisting it when
done.

Implement `customer_summary(spark, orders) -> DataFrame`.
