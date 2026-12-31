## Key idea

Count streaming in a hash map, then select the top K with a min-heap of size K:
O(n + v log k) time, O(v) memory where v is distinct IPs (v ≤ n). Sorting
distinct `(count, ip)` pairs with the tie-break pinned is simpler when v fits
memory; say both and note the heap variant when v is large.

## When exact memory breaks

If distinct IPs exceed memory, use a Count-Min sketch for heavy-hitter counts
plus a heap, accepting approximation. Name the exact-vs-approximate trade-off
in interviews.
