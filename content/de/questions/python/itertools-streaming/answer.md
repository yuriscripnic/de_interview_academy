Lazy, memory-flat building blocks that compose with generator pipelines:
`islice` (head/window), `chain` (concatenate sources), `groupby`
(consecutive grouping — sort by key first or groups fragment), `tee`
(split one stream into n consumers — it buffers), `batched` (3.12+,
fixed-size chunks). Pair with `heapq.merge` for k-way merges.
