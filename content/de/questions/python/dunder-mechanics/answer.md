- **`__new__`** creates the instance (static, receives `cls`); **`__init__`**
  initializes it. Override `__new__` for singletons, interning, or subclasses
  of immutables (`tuple`, `str`) — you can't mutate them in `__init__`.
- **Dunder methods for data objects** — `__repr__` (debuggable rows),
  `__eq__`/`__hash__` (dict keys, dedup), `__len__`/`__iter__` (container
  behavior), `__lt__` (sorting via `functools.total_ordering`). Frameworks
  duck-type on these; that's why they're asked.
- **Monkey patching** — replacing attributes on a module/class at runtime.
  Legitimate in tests (`mock.patch`); a liability in production (invisible
  behavior changes, upgrade breakage). Say "tests yes, prod no, and prefer
  dependency injection."
