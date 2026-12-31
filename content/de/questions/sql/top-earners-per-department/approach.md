## Key idea

Use a window function with `PARTITION BY department` to rank rows *within* each
department inside a CTE, then filter `rn <= 3` in the outer query.

## Row number vs dense rank

- `ROW_NUMBER()` gives strict top-3 with deterministic tie-breaking by name;
  exactly up to 3 rows per department.
- `DENSE_RANK()` lets tied salaries share a rank, so a "top 3" filter can return
  more than 3 rows. Be ready to say which one you want and why.

## Anti-pattern

You cannot filter a window function in `WHERE` because window functions are
computed after `WHERE`. Use a CTE / subquery (portable) or `QUALIFY` on engines
that support it.
