# Fill Missing Timestamps in a Time Series

Input `points` is a list of `[iso_ts, value]` pairs sorted ascending by
timestamp (naive ISO-8601 strings, unique timestamps).

Return a regularly spaced series at `step_seconds` intervals using
**forward fill**:

- Start the grid at the first point's timestamp and step forward by
  `step_seconds` while the grid timestamp is `<=` the last point timestamp.
- At each grid timestamp emit `[grid_iso, value]`, where `value` is the most
  recent point value at or before that timestamp (forward fill). There are no
  rows before the first point or after the last point.
- If the last point's timestamp is not exactly on the grid (not reached by
  stepping from the first timestamp), append one final row at that last point's
  timestamp with its value.
- If multiple points fall between grid steps, the latest one before the grid
  time supplies the filled value.
- Format timestamps with `datetime.isoformat()`.
- Empty input returns `[]`. Raise `ValueError` if `step_seconds <= 0`.
