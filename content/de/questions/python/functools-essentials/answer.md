- `lru_cache(maxsize=...)` — memoization; turns exponential recursion
  into linear. Args must be hashable. `cached_property` = one-time
  computed attribute.
- `partial(fn, *a, **kw)` — freezes arguments; the clean fix for the
  closure late-binding pitfall and for adapting callbacks.
- `reduce` — folds a stream into one value; mostly superseded by
  comprehensions, still asked in interviews.
