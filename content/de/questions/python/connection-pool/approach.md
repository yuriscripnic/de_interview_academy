## Key idea

A fixed pool bounded by a `queue.Queue(maxsize=size)` limits concurrency to
`size`. Acquire pops a connection (blocking when empty) and a context manager
guarantees release even when the caller raises.

## Health checks

Validate on acquire (a cheap ping) and replace dead connections with
`factory()` instead of returning a broken one to the caller. Releasing a dead
connection back is acceptable only if the next acquire re-checks it — checking
on acquire keeps the invariant simple.

## Why it matters

Unbounded connection creation exhausts database/server connection limits and
causes cascading failures. A bounded pool plus context-manager release is the
standard production pattern.
