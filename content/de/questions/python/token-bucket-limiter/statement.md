# Token Bucket Rate Limiter

Implement `TokenBucket(capacity, refill_rate, clock)` where `clock` is an
injectable zero-argument callable returning a non-decreasing time in seconds.

- The bucket starts full with `capacity` tokens (a number).
- `allow() -> bool` first refills lazily: `elapsed = max(0, clock() - last_time)`;
  `tokens = min(capacity, tokens + elapsed * refill_rate)`; update `last_time`.
  Then if `tokens >= 1`, consume 1 token and return `True`; else return `False`.
- No background thread: refill happens lazily on each `allow()` call.
- Protect state with a `threading.Lock` for concurrent callers.
- Raise `ValueError` for `capacity <= 0` or `refill_rate <= 0`.
