## Key idea

- `repartition(n, "key")` is a **wide** transformation: a full shuffle that
  hash-partitions rows by key and can increase or decrease the partition count.
- `coalesce(n)` is **narrow**: it only decreases the count by merging adjacent
  partitions without a shuffle, so same-key rows stay together.

## Decision rule

- Need more parallelism, key-based layout, or skew relief → `repartition`.
- Writing outputs / merging small partitions without rebalancing keys →
  `coalesce` (but beware `coalesce(1)` funnels everything through one task and
  narrow fusion can reduce upstream parallelism).
- AQE (Spark 3+) coalesces shuffle partitions automatically; check whether you
  need manual tuning at all.

## Why partition_count stays 1

Hash partitioning guarantees one partition per key. Coalesce maps each old
partition to a new partition without moving rows between keys, so each key is
still confined to a single partition.
