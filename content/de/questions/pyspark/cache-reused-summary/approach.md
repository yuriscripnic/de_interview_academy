## Key idea

`cache()` is `persist()` with the default storage level; for DataFrames the
default is `MEMORY_AND_DISK_DESER` (Spark 4) / `MEMORY_AND_DISK` (Spark 3).
Both are **lazy**: nothing is stored until an action runs. Cache only when data
is reused more than once, and call `unpersist()` when done.

Here the completed-orders DataFrame feeds two aggregations (a count and a sum),
so caching it avoids scanning and filtering the source twice.

## Storage levels

- `MEMORY_ONLY`: fast but evicts when memory fills (recompute on reuse).
- `MEMORY_AND_DISK` / `MEMORY_AND_DISK_DESER`: spill to disk; the safe default.
- Serialized levels save RAM at CPU cost (mostly relevant to RDDs).
- `DISK_ONLY` / `OFF_HEAP`: special cases; rarely needed.

## Caching vs checkpointing

Caching keeps lineage and stores partitions for reuse. Checkpointing truncates
long or unreliable lineage by writing to reliable storage. Don't cache
single-use DataFrames or raw inputs blindly — cache after the widest expensive
step and verify with `explain()` / the Spark UI storage tab.
