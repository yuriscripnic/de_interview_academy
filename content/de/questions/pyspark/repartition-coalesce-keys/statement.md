# Repartition Then Coalesce Keys

The input DataFrame `events` has columns `key STRING, value INT`.

1. `repartition` into **5 partitions by `key`** (full shuffle, hash by key).
2. Immediately `coalesce` down to **2 partitions** (merge partitions without a
   shuffle).
3. Tag rows with `spark_partition_id()` and return one row per distinct key with
   the number of distinct partitions its rows occupy: columns `key` and
   `partition_count`.

Because repartitioning already placed equal keys in the same partition and
coalesce only merges partitions, every key should have
`partition_count == 1`. Row order is not significant.

Implement `key_partition_report(spark, events) -> DataFrame`.
