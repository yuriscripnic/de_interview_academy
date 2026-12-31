## Key idea

`@contextmanager` turns a generator with a single `yield` into a context manager.
Wrap `yield` in `try/except/else/finally` (or `try/finally`) so cleanup is
guaranteed on success and on exception.

## Transaction semantics

- Clean exit: `conn.commit()` then close.
- Exception: `conn.rollback()` then re-raise; `conn.close()` still runs.
- `with` also runs `__exit__` on early `return`, so the connection is never
  leaked.

## Why it matters

Connection leaks and partially committed transactions are classic pipeline
bugs. Making commit/rollback/close automatic removes an entire class of error
handling from every caller.
