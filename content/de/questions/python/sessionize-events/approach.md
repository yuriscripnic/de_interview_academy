## Key idea

Sort by `(user, timestamp)`, then one pass tracks the previous event timestamp
and starts a new session when `ts - prev_ts > gap`. O(n log n) for the sort and
O(1) per event after.

## Streaming variant

For a live stream, keep a per-user last-seen state map and emit/expire sessions
using a timer or watermark. The batch answer above is the same state machine
after sorting.

## Edge cases

Use strict `>` on the gap (exact boundary continues the session), handle
duplicate timestamps (gap 0 continues), and ignore input order by sorting.
Parse with `datetime.fromisoformat` so the gap math is exact.
