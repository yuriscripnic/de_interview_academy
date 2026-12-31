- **Iterable** — has `__iter__` (lists, dicts, strings, files); each call
  can hand out a fresh iterator, so you can loop it many times.
- **Iterator** — has `__next__` (and `__iter__` returning itself); raises
  `StopIteration` when exhausted. Single-use.

```python
nums = [1, 2, 3]      # iterable
it = iter(nums)       # its iterator
next(it)              # 1
```

A `for` loop is exactly: `iter()`, then repeated `next()` until
`StopIteration`. Files are iterators (one pass, flat memory); lists are
iterables (whole content in memory) — the distinction behind every
"process a huge file" question.
