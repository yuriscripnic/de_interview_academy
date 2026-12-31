## Key idea

Use a window function with `Window.partitionBy("dept").orderBy(F.col("salary").desc(),
F.col("name").asc())` and `F.row_number()` to assign a rank within each
department, then filter `rn <= n` and select `dept, name, salary`.

## Window functions vs groupBy

A window function computes over related rows **without collapsing them**, which
is why it can return the top N rows per group. `groupBy` would give one row per
department, not per employee.

## Gotchas

- Window functions cannot be filtered in `WHERE` directly in SQL; in DataFrame
  code, add the rank column first (`withColumn`) and then `filter`.
- Prefer `row_number()` for strict top-N; `dense_rank()`/`rank()` keep ties and
  can return more than N rows.
- Window partitioning is a wide operation: Spark shuffles data by `dept`.
