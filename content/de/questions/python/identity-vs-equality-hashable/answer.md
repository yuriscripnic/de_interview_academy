- `==` compares **values** (calls `__eq__`); `is` compares **identity**
  (same object in memory). In application code `is` is for `x is None` /
  `is not None` and sentinels — everything else should use `==`.
- Small ints and short strings are interned, so `a is b` can be
  accidentally true for equal values. Never rely on it.

**Hashability:** dict keys and set members must be hashable — `hash(k)`
stable for the object's lifetime and consistent with `__eq__`
(`a == b` implies `hash(a) == hash(b)`). Mutable builtins (list, dict,
set) are unhashable because mutating a key in place would strand it in
the wrong hash bucket:

```python
{[1, 2]: "x"}     # TypeError: unhashable type: 'list'
{(1, 2): "x"}     # fine — tuple of immutables
{(1, [2]): "x"}   # TypeError — a tuple is only as hashable as its contents
```

**DE gotcha:** dataclasses as dict keys. `@dataclass` with `eq=True`
(default) sets `__hash__ = None` unless you also use `frozen=True` —
define `__eq__` without `__hash__` and instances become unhashable.
