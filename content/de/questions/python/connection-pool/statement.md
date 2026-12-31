# Bounded Connection Pool with Health Checks

Implement `ConnectionPool(size, factory, health_check)`:

- `factory()` creates a new connection object; the pool pre-creates `size`
  connections at construction (`size >= 1` else `ValueError`).
- `health_check(conn) -> bool` defaults to `lambda conn: True`.
- `acquire()` is a context manager that fits `with pool.acquire() as conn:`.
  On acquire, take a connection from the pool; if `health_check(conn)` is false,
  call its `close()` if present, create a replacement with `factory()`, and hand
  out the replacement. Release always returns the connection to the pool, even
  if the block raises.
- Track `in_use` and `max_in_use` so concurrency never exceeds `size`.
- Use `queue.Queue(maxsize=size)` or equivalent blocking mechanism for bounded
  size; concurrent callers may block until a connection is released.
