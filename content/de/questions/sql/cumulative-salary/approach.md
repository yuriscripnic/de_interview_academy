## Key idea

A running total is `SUM(monthly_salary) OVER (PARTITION BY employee_id ORDER BY
pay_date, monthly_salary ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`.

## Window frame gotcha

With `ORDER BY` and no frame clause, SQL defaults to
`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, which includes *peers*
(rows with the same ORDER BY values). If two payments share a date, the default
frame gives both rows the combined total. The explicit `ROWS` frame adds each
row individually. Adding `monthly_salary` to the ORDER BY makes the row order
deterministic for same-date ties.

## Alternative

A correlated self-join or correlated subquery can compute the same total, but
it is O(n^2) or harder to read; a window function is O(n log n) and clearer.
