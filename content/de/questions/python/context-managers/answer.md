`with` guarantees cleanup on success, exception, or early return —
`__exit__` always runs. Protocol: `__enter__` (its return is bound by
`as`) and `__exit__(exc_type, exc, tb)` (return `True` to swallow the
exception).

```python
from contextlib import contextmanager

@contextmanager
def cursor(conn):
    cur = conn.cursor()
    try:
        yield cur            # the `with` body runs here
    finally:
        cur.close()
```

**DE relevance:** transactions, connections, file handles, temp dirs —
every place where a resource leaked on an exception is the bug.
