## Key idea

Narrow transformations (`filter`, `select`, `withColumn`, `map`, `flatMap`,
`union`) operate partition-by-partition with no network shuffle. Wide
transformations (`groupBy`, `join`, `distinct`, `repartition`, `orderBy`)
redistribute data across partitions and create stage boundaries.

Filter and select first so the expensive shuffle carries fewer rows, then run
one `groupBy("category")` with `agg(sum("amount"))`.

## Interview payoff

Shuffles dominate Spark job cost. Minimize shuffles by filtering early, using
broadcast joins for small dimensions, and preferring map-side combine
(`reduceByKey`) over `groupByKey` on RDDs. Narrow lineage is also cheaper to
recompute after a failure.

## Anti-pattern

Doing a `groupBy` on the full table and filtering afterward, or collecting to
the driver to aggregate in Python, wastes a shuffle and loses parallelism.
