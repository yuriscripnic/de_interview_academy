# LRU Cache

Implement a Least Recently Used (LRU) cache class `LRUCache`.

- `LRUCache(capacity)` creates a cache that holds at most `capacity` key/value
  pairs. Raise `ValueError` if `capacity <= 0`.
- `get(key) -> int` returns the value stored for `key` and marks the key as
  most recently used. Return `-1` when the key is missing.
- `put(key, value) -> None` inserts or updates the key and marks it as most
  recently used. When inserting a new key would exceed capacity, evict the
  least recently used key. Updating an existing key must not evict anything.
- Both `get` and `put` must run in average O(1) time.

The tests drive operation sequences: the first operation is the constructor
call and its expected return is always `null`.
