## Key idea

Adjacency list + in-degree counts. Push all zero-in-degree nodes into a min-heap
so the smallest name is emitted first; pop, append to order, decrement
neighbors, push newly zero in-degree nodes. O(V + E log V).

## Cycle detection

If the emitted order has fewer than `len(nodes)` nodes, some nodes were part of
or blocked by a cycle — return `None`. This is Airflow/Prefect scheduling and
dbt dependency resolution in miniature.

## Details

- Deduplicate edges before counting in-degree, otherwise counts are wrong.
- Unknown nodes in edges make the graph invalid -> `None`.
- DFS three-color is the alternative; both must mention cycle detection.
