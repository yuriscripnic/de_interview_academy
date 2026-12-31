# Narrow Filter Then Wide Aggregate

The input DataFrame `sales` has columns `category STRING, amount INT, status STRING`.

Complete the transformation:

1. Filter to rows where `status == "completed"` (a **narrow** transformation).
2. Select `category` and `amount` (still narrow).
3. Aggregate `amount` per `category` with `sum`, returning a DataFrame with columns
   `category` and `total` (the wide `groupBy` step).

Row order is not significant. If no rows are completed, return an empty DataFrame
with the same two columns (`category`, `total`).

Implement `category_totals(spark, sales) -> DataFrame`.
