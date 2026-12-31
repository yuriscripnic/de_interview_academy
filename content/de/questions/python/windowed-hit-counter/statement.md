# Windowed Hit Counter

Design a class `HitCounter(window_seconds)` that counts hits in a sliding time
window using caller-supplied integer timestamps.

- `HitCounter(window_seconds)` stores the window size; raise `ValueError` if
  `window_seconds < 1`.
- `hit(timestamp) -> None` records a hit at `timestamp`.
- `count(timestamp) -> int` returns the number of recorded hits whose
  timestamps satisfy `timestamp - window_seconds < hit_ts <= timestamp`.
  Hits with `hit_ts <= timestamp - window_seconds` fall out of the window and are
  evicted (use a `deque`, not a full scan).
- Calls receive non-decreasing timestamps (integer seconds).
- Complexity: O(1) amortized per operation, O(number of hits in the window)
  space.

The tests drive operation sequences: the first op is the constructor and its
expected return is always `null`.
