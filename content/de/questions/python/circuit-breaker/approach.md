## Key idea

A three-state machine: closed counts failures; reaching the threshold trips to
open so calls fail fast without touching a dead dependency; after the cooldown
the next call becomes a half-open probe. Probe success closes the circuit;
probe failure re-opens it and restarts the cooldown.

## Why fail fast

When a dependency is down, retrying every call wastes threads/connections and
adds load. The breaker trips on systemic failure; pair it with bounded retry
for transient errors (retry the transient, trip on systemic).

## Details

- Use an injectable clock so cooldown transitions are deterministic in tests.
- Re-raise the original exception from the failing call (do not swallow it).
- Validate inputs and expose `state`/`failure_count` for observability.
