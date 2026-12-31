## Key idea

Keep a `collections.deque` of hit timestamps in arrival order. `hit` appends
O(1). `count` evicts from the left while `hits[0] <= timestamp - window_seconds`
(each hit is evicted once, so O(1) amortized), then returns `len(hits)`.

## Why a deque of every hit?

It computes the exact sliding-window log. A plain list would make popping from
the front O(n). This is the sliding-window-log algorithm; contrast it with a
token bucket/counter, which allows bursts and uses O(1) space but is not an
exact per-timestamp count.

## Semantics

The window is half-open on the old side: for `window_seconds=3`, `count(4)`
counts hits with timestamps 2, 3, and 4 (not 1, since `4 - 3 = 1` is evicted).
Because eviction is monotonic, non-decreasing timestamps let a single pointer
suffice.
