## Key idea

`heapq.merge(*iterators)` merges k already-sorted iterators lazily using a heap
of size k. Iterate each file line-by-line as a generator so memory is O(k)
buffered lines rather than the total file size. This is the final pass of
external merge sort.

## Details

- Time O(N log k): each of N lines is pushed/popped from a k-element heap.
- Space O(k), plus the open file handles.
- Open all files and close them in `finally` so early generator close does not
  leak descriptors.
- For integer keys parsed from lines, use `key=int` in `heapq.merge`; here the
  contract is lexicographic string order.

## Alternative

The naive `sorted(line for path in paths for line in open(path))` loads
everything into memory and is the wrong answer for files that do not fit.
