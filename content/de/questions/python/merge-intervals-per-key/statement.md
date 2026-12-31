# Merge Overlapping Intervals per Key

Each span is `[key, start, end]` where `key` is a string (or int) and `start`,
`end` are integers with `start <= end`.

Merge overlapping or touching intervals **within each key**:

- Two intervals for the same key merge when the next interval starts at or
  before the current merged interval's end (`start <= current_end`), including
  exactly touching endpoints.
- Overlapping and nested intervals merge; the merged end is the maximum end.
- Intervals with different keys never merge.
- Return merged spans as `[key, start, end]` sorted by `key` ascending, then
  `start` ascending.
- Empty input returns `[]`.
