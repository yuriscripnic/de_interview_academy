## Key idea

Filtering on an aggregate such as `COUNT(*)` cannot happen in `WHERE`, because
`WHERE` runs before grouping. Use `GROUP BY department` and `HAVING COUNT(*) > 5`.

## WHERE vs HAVING

- `WHERE` filters rows *before* grouping.
- `HAVING` filters groups *after* aggregation.

## Counting variants

`COUNT(*)` counts rows, while `COUNT(column)` skips NULLs. If departments or
ids can be NULL, be explicit about which count the question wants; also mention
`COUNT(DISTINCT id)` if duplicate employee rows are possible.
