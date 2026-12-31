Declares a fixed set of attributes as a static tuple — no per-instance
`__dict__`, roughly 2–3x less memory and faster attribute access for
millions of row objects. Cost: no dynamic attributes, and a parent class
without `__slots__` reintroduces the dict in subclasses.

```python
class Row:
    __slots__ = ("id", "ts", "value")
```
