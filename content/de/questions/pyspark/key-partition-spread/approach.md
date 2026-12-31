## Key idea

A DataFrame is split into partitions — the unit of parallelism and task
scheduling. `repartition(4, "key")` is a wide transformation that hash-partitions
rows by key, so every row with the same key lands in the same partition.

Tag rows with `spark_partition_id()` and aggregate `countDistinct("pid")` per
key: the result is 1 for every key, proving the key is not spread across
partitions.

## Why it matters in interviews

- Partition count controls parallelism; aim for partitions roughly 100–200 MB
  and 2–4× the number of cores.
- Skew: a hot key concentrates rows into one partition and one task dominates
  runtime. Fixes include salting keys, broadcast joins, and AQE skew handling.
- `repartition` shuffles and can increase or decrease partitions; `coalesce`
  only decreases without a shuffle.
- Data locality: tasks prefer the node holding their partition.
