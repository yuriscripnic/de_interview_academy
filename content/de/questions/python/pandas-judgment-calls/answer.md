- **`apply` vs `transform`** — `apply` on a group can change shape
  (aggregation or anything); `transform` returns a same-indexed result for
  broadcasting back onto rows. Vectorized column ops beat both; `apply` is the
  last resort.
- **`merge` vs `join` vs `concat`** — `merge` is column-keyed SQL-style joins;
  `join` is index-keyed convenience; `concat` stacks frames (axis, and whether
  the index aligns).
- **100GB CSV, 16GB RAM** — `chunksize=` streaming, `usecols`/`dtype` to cut
  memory (categories for low-cardinality strings), or don't use pandas:
  DuckDB/Polars/Spark out-of-core. Naming the escape hatch is the senior move.
- **`loc` vs `iloc`** — label-based vs positional; `.loc[a:b]` is inclusive,
  `.iloc` is not. Missing data: `pd.NA`/`NaN` truthiness traps, `isna()`
  checks, not `== None`.
