## Key idea

A decorator with arguments is three nested levels: `retry(...)` returns a
decorator, which wraps the function with a retry loop.

## Backoff and jitter

Exponential backoff (`base * 2**(attempt-1)`) with a cap (`max_delay`) avoids
hammering a failing service. Full jitter (`uniform(0, delay)`) spreads retries
from concurrent clients so they do not synchronize into a thundering herd.
Injecting `rng` makes tests deterministic.

## Details interviewers check

- Re-raise the last exception after `max_attempts`.
- Use `functools.wraps(fn)` to keep `__name__` and docstrings.
- Keep the loop count and delay calculation off-by-one-free: attempt 1 fails and
  sleeps `base_delay`, attempt 2 sleeps `2 * base_delay`, and so on.
- Call `time.sleep` (not a local alias) so it is patchable.
