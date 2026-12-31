# Retry Decorator with Exponential Backoff and Jitter

Implement a decorator factory `retry(max_attempts=3, base_delay=0.1, max_delay=1.0, jitter=True, rng=None)`
that retries a decorated function when it raises an `Exception`.

- The wrapped function is called up to `max_attempts` times in total.
- After a failed attempt (when attempts remain), sleep for
  `min(max_delay, base_delay * 2 ** (attempt - 1))` where `attempt` is 1-based,
  then retry.
- When `jitter=True`, replace the delay with `generator.uniform(0, delay)` where
  `generator` is `rng` if provided, otherwise the `random` module.
- When `jitter=False`, sleep exactly for the computed delay.
- After the final attempt fails, re-raise the last exception.
- Preserve function metadata with `functools.wraps`.
- Call `time.sleep(delay)` so tests can patch `solution.time.sleep`.
- Raise `ValueError` if `max_attempts < 1`.
