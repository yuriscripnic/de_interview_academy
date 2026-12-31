## Key idea

Sort spans by `(key, start, end)`, then walk once carrying the current merged
interval. If the next span has the same key and `start <= current_end`, extend
`end = max(end, current_end)`; otherwise emit the current span and start a new
one. O(n log n) for the sort.

## Per-key twist

The standard interval merge groups by key implicitly via sorting `(key, start)`.
Carrying the key through the walk avoids building separate per-key lists; either
works, but do not accidentally merge across keys.

## Edge cases

Touching endpoints merge (`<=`); nested intervals keep the larger end; duplicate
intervals collapse; preserve the key value type.
