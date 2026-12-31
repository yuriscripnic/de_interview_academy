# Max Concurrent Sessions via Sweep Line

Each interval is a two-element list `[start, end]` of integer times
representing a half-open interval `[start, end)`.

Return the maximum number of intervals that overlap at any single time.

- Because intervals are half-open, an interval ending at time `t` and another
  starting at time `t` do **not** overlap (process end events before start
  events at the same timestamp).
- Intervals with `start >= end` cover no time and can be ignored.
- Empty input returns `0`.
