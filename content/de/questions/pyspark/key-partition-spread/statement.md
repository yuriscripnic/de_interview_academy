# Key Partition Spread

Spark partitions data across executors; hash partitioning by a key sends all
rows with the same key to the same partition.

The input DataFrame `events` has columns `key STRING, value INT`.

1. `repartition` the DataFrame into **4 partitions by `key`**.
2. Tag each row with its partition id using `spark_partition_id()`.
3. Return one row per distinct `key` with the number of distinct partitions
   that key's rows occupy: columns `key` and `partition_count`.

Because `repartition(4, "key")` hashes on `key` and keeps equal keys together,
every key should report `partition_count == 1`. Row order is not significant.

Implement `key_partition_spread(spark, events) -> DataFrame`.
