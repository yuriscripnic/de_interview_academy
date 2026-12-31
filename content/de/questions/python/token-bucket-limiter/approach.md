## Key idea

A token bucket allows bursts up to `capacity` while sustaining an average rate
of `refill_rate` tokens/sec. Refill lazily from the elapsed time since the last
call instead of spawning a timer thread.

## Why not leaky bucket?

The bucket can accumulate tokens while idle, so a burst is allowed. A leaky
bucket drains at a fixed rate and smooths traffic but does not allow bursts.
Mention the trade-off.

## Details

- Guard against clocks that jump backwards with `max(0, elapsed)`.
- Cap tokens at `capacity`.
- Take a lock around refill + token consumption for thread safety.
- `allow()` is non-blocking: return `False` when denied (caller decides to wait
  or reject).
