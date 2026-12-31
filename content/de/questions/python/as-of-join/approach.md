## Key idea

An as-of join matches each event to the latest reference row at or before its
timestamp within a tolerance. With both sides sorted by `(key, ts)`, keep a
pointer per key into the right side and advance it while `right.ts <=
left.ts`: O(n + m) total, never restarting scans.

## Why latest-preceding, not nearest

Point-in-time correctness means "what did we know at event time": a future
right row is leakage, even if it is closer in absolute time. Tolerance bounds
how stale a match may be; exact boundary is inclusive here.

## Tie rule and generalization

On equal right timestamps, advance `<=` to let the later row in input win.
This is the pandas `merge_asof(direction="backward")` / bitemporal join
pattern; for weighted time differences use a priority queue or per-key binary
search.
