# Circuit Breaker State Machine

Implement `CircuitBreaker(failure_threshold=3, recovery_timeout=30.0, clock=None)`
and `CircuitOpenError(Exception)`.

States: `"closed"`, `"open"`, `"half_open"`.

- `clock` is an injectable zero-argument callable (default `time.monotonic`).
- `state` attribute starts as `"closed"`; `failure_count` starts at 0.
- `call(fn, *args, **kwargs)` invokes `fn` and returns its result:
  - **closed**: on success reset `failure_count = 0` and return. On exception
    increment `failure_count`; if it reaches `failure_threshold`, set
    `state = "open"` and record the time it opened; re-raise the original
    exception.
  - **open**: if `clock() - opened_at < recovery_timeout`, raise
    `CircuitOpenError` without invoking `fn`. Otherwise transition to
    `"half_open"` and allow one probe call.
  - **half_open**: invoke the probe. On success reset `failure_count = 0`, set
    `state = "closed"`, and return the result. On exception set
    `state = "open"`, record the new opened time, and re-raise.
- Validate `failure_threshold >= 1` and `recovery_timeout >= 0` with `ValueError`.
