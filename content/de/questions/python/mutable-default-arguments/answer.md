A default argument is evaluated **once, at function definition** — not on
every call. If the default is mutable, every call shares the same object,
so mutations leak across calls:

```python
def add_row(row, rows=[]):        # BUG: one shared list for all callers
    rows.append(row)
    return rows

add_row({"id": 1})   # [{"id": 1}]
add_row({"id": 2})   # [{"id": 1}, {"id": 2}]  — not [{"id": 2}]
```

**Fix:** default to `None` and create the container inside:

```python
def add_row(row, rows=None):
    rows = [] if rows is None else rows
    rows.append(row)
    return rows
```

**DE relevance:** ingestion helpers that accumulate records into a default
list/dict silently carry state between batches — duplicated rows that only
appear on the second call, exactly when single-call unit tests still pass.
