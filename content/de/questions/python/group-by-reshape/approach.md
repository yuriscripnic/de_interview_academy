## Key idea

`defaultdict` keyed by a tuple of group keys accumulating count and total; a
second pass reshapes each group into the requested output shape, sorted by the
key tuple. This is SQL `GROUP BY` + pivot written by hand — the pattern behind
most DE take-home tasks.

## Details

- Tuple keys let you group by multiple fields; dict keys must be hashable.
- Pin coercion for an aggregation column: missing/None as 0.0, numeric strings
  parsed, bools rejected, and round the float total for deterministic output.
- Sort output by the key tuple for deterministic results.

## SQL parallel

That is effectively `GROUP BY keys` selecting `COUNT(*)` and `SUM(amount)`; if a
group key is NULL, GROUP BY treats NULLs as one group, matching `.get(key)`
returning None here.
