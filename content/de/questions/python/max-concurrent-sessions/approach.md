## Key idea

Sweep line: emit `+1` at each start and `-1` at each end, sort events by time
with `-1` before `+1` on ties (half-open intervals), and track the maximum
prefix sum. O(n log n) time and O(n) event space.

## Why ends before starts

For `[1, 3)` and `[3, 5)` the end at 3 must be processed before the start at 3
so the peak count is 1, not 2. Sorting `(time, delta)` automatically puts -1
before +1.

## DE connection

This is the same sweep line used for meeting rooms, rate windows, and
concurrent session limits; interval merging (sort by start) is the related
pattern when you need the resulting ranges rather than the peak.
