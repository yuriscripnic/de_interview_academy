## Key idea

Understand nulls before touching them. Profile every column in a single pass:
aggregate `sum(col(c).isNull().cast("long"))` for all columns in one `agg`, then
reshape the single result row into `(column_name, null_count)` rows. Handle an
empty DataFrame because `sum` over zero rows returns NULL, so wrap it in
`coalesce(..., 0)`.

## Senior-level checklist

1. Profile nulls per column first; decide whether null means unknown, zero, or
   not applicable.
2. Choose a policy **per column**: drop rows only when nulls are few; fill with
   domain defaults; forward-fill time series; leave nulls where aggregates
   ignore them.
3. Remember: `count()` counts rows while `count(col)` skips nulls; aggregates
   ignore nulls, and `sum` of an all-null column is null, not 0; `col != 5`
   silently drops nulls; null join keys never match.
