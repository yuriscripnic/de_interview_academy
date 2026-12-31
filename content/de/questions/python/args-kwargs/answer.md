Python uses **pass-by-object-reference**: arguments are references to
objects. Mutating a passed-in mutable is visible to the caller; rebinding
the parameter is not (the root of the mutable-default pitfall).

```python
def run(*args, **kwargs): ...    # accept any signature
run(*rows, **cfg)                # unpack at the call site

def f(a, /, b, *, c): ...        # positional-only | normal | keyword-only
```

Keyword-only args (`*,`) let APIs grow new options without breaking
existing callers — a genuine senior-level API-design point.
