## Key idea

Hash join: build a dict from the smaller/right side keyed by the join key, then
stream the left side in chunks and probe the index. Time O(n + m); memory O(m)
(the build side).

## Sort-merge trade-off

If neither side fits in memory or sorted output is needed, external-sort both
files in chunks, write sorted runs, then merge the runs in lockstep (sort-merge
join): O(n log n) time and near-O(1) memory (bounded buffers). Hash join is the
right call when one side's index fits in memory.

## Details

- Reading in chunks via a generator keeps the I/O bounded; never call
  `readlines()` on a multi-GB file.
- Handle duplicate keys on the build side by storing a list of rows per key.
- Define collision policy explicitly; here right non-key columns overwrite left.
