# Chunk a Stream into Fixed-Size Batches

Implement `chunked(iterable, size)`, a generator yielding lists of at most
`size` items from `iterable`, in order.

- Do not materialize the whole iterable: hold only the current batch (O(size)
  memory) and consume the source lazily.
- Yield full chunks as soon as `size` items are collected; yield the final
  shorter chunk if any items remain.
- Empty input yields nothing.
- Raise `ValueError` if `size < 1` (when the generator is consumed or called).
