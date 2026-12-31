## Key idea

Walk a grid from the first timestamp to the last, stepping by `step_seconds`,
and advance a pointer over the sorted points to forward-fill the latest known
value. Emit a trailing row at the last actual timestamp if the grid did not
land on it.

## Time arithmetic

Use `datetime` + `timedelta` (or epoch integers) rather than manual string
math; timezone/DST arithmetic is a classic source of bugs. Here inputs are
naive ISO timestamps so arithmetic is exact.

## Edge cases

No rows before the first timestamp or after the last; duplicate timestamps are
disallowed by contract; a point between grid steps becomes the fill value from
the next grid row onward.
