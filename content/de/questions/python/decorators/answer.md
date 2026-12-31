A decorator is a callable that takes a function and returns a
replacement — syntax sugar for `fn = wrapper(fn)`, built on closures and
first-class functions:

```python
import functools, time

def timed(fn):
    @functools.wraps(fn)              # preserves name/docstring
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            print(fn.__name__, time.perf_counter() - t0)
    return wrapper
```

A decorator *with arguments* (`@retry(times=3)`) is three levels deep:
the outer call returns the actual decorator. Stacked decorators apply
bottom-up. `functools.wraps` matters for introspection and debugging.
